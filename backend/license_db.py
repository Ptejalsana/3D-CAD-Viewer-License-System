import os
import sys
import re
import json
import socket
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Optional, List
import psycopg2

logger = logging.getLogger("LicenseDB")


def _load_env_files() -> None:
    """Load key=value pairs from project/backend .env files without requiring python-dotenv."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(base_dir, ".env"),
        os.path.join(os.path.dirname(base_dir), ".env"),
        os.path.join(os.getcwd(), ".env"),
    ]
    if getattr(sys, "frozen", False):
        candidates.insert(0, os.path.join(os.path.dirname(sys.executable), ".env"))

    for env_path in candidates:
        if not os.path.isfile(env_path):
            continue
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                for raw_line in f:
                    line = raw_line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, val = line.split("=", 1)
                    key = key.strip()
                    val = val.strip()
                    if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
                        val = val[1:-1]
                    if key and key not in os.environ:
                        os.environ[key] = val
        except Exception as e:
            logger.debug(f"Could not read env file {env_path}: {e}")


_load_env_files()


def get_db_config() -> Dict[str, Any]:
    """Resolve PostgreSQL connection config across PGHOST/PGDATABASE/PGSCHEMA, PG_*, and DB_* env vars."""
    host = (
        os.environ.get("PGHOST")
        or os.environ.get("PG_HOST")
        or os.environ.get("DB_HOST")
        or "localhost"
    ).strip()
    port_raw = (
        os.environ.get("PGPORT")
        or os.environ.get("PG_PORT")
        or os.environ.get("DB_PORT")
        or "5432"
    ).strip()
    dbname = (
        os.environ.get("PGDATABASE")
        or os.environ.get("PG_DB")
        or os.environ.get("DB_NAME")
        or "LMS"
    ).strip()
    user = (
        os.environ.get("PGUSER")
        or os.environ.get("PG_USER")
        or os.environ.get("DB_USER")
        or "postgres"
    ).strip()
    password = (
        os.environ.get("PGPASSWORD")
        or os.environ.get("PG_PASSWORD")
        or os.environ.get("DB_PASSWORD")
        or "Sana#123"
    )
    schema = (
        os.environ.get("PGSCHEMA")
        or os.environ.get("PG_SCHEMA")
        or os.environ.get("DB_SCHEMA")
        or "LMS_schema"
    ).strip() or "LMS_schema"
    return {
        "host": host,
        "port": int(port_raw),
        "dbname": dbname,
        "user": user,
        "password": password,
        "schema": schema,
    }


_cfg = get_db_config()
PG_HOST = _cfg["host"]
PG_PORT = _cfg["port"]
PG_DB = _cfg["dbname"]
PG_USER = _cfg["user"]
PG_PASSWORD = _cfg["password"]
PG_SCHEMA = _cfg["schema"]


def _safe_ident(name: str) -> str:
    """Sanitize SQL identifier (database/schema name)."""
    cleaned = "".join(c for c in name if c.isalnum() or c == "_")
    return cleaned or "LMS_schema"


_PORT_FAIL_CACHE: Dict[str, float] = {}


def is_port_open(host: str, port: int, timeout: float = 0.25) -> bool:
    """Fast socket check to avoid blocking connect timeouts on systems without PostgreSQL."""
    import time
    cache_key = f"{host}:{port}"
    now = time.monotonic()
    last_fail = _PORT_FAIL_CACHE.get(cache_key)
    if last_fail is not None and (now - last_fail) < 15.0:
        return False

    probe_host = "127.0.0.1" if host.lower() == "localhost" else host
    try:
        with socket.create_connection((probe_host, port), timeout=timeout):
            _PORT_FAIL_CACHE.pop(cache_key, None)
            return True
    except Exception:
        _PORT_FAIL_CACHE[cache_key] = now
        return False


def get_connection():
    """Get direct psycopg2 connection to PostgreSQL and SET search_path TO configured schema."""
    cfg = get_db_config()
    if not is_port_open(cfg["host"], cfg["port"], timeout=0.35):
        return None

    schema = _safe_ident(cfg["schema"])
    dbname = _safe_ident(cfg["dbname"])
    conn = None
    try:
        conn = psycopg2.connect(
            host=cfg["host"],
            port=cfg["port"],
            dbname=cfg["dbname"],
            user=cfg["user"],
            password=cfg["password"],
            connect_timeout=2,
        )
    except psycopg2.OperationalError as op_err:
        # Auto-create target database if local server is up but DB doesn't exist yet
        if "does not exist" in str(op_err).lower():
            try:
                admin_conn = psycopg2.connect(
                    host=cfg["host"],
                    port=cfg["port"],
                    dbname="postgres",
                    user=cfg["user"],
                    password=cfg["password"],
                    connect_timeout=2,
                )
                admin_conn.autocommit = True
                with admin_conn.cursor() as acur:
                    acur.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (cfg["dbname"],))
                    if not acur.fetchone():
                        acur.execute(f'CREATE DATABASE "{dbname}";')
                admin_conn.close()
                conn = psycopg2.connect(
                    host=cfg["host"],
                    port=cfg["port"],
                    dbname=cfg["dbname"],
                    user=cfg["user"],
                    password=cfg["password"],
                    connect_timeout=2,
                )
            except Exception as inner_err:
                logger.warning(f"Could not auto-create PostgreSQL database {cfg['dbname']}: {inner_err}")
                return None
        else:
            logger.warning(f"Could not connect to PostgreSQL ({cfg['dbname']}.{schema}): {op_err}")
            return None
    except Exception as e:
        logger.warning(f"Could not connect to PostgreSQL ({cfg['dbname']}.{schema}): {e}")
        return None

    try:
        if schema != "public":
            with conn.cursor() as cur:
                cur.execute(f'CREATE SCHEMA IF NOT EXISTS "{schema}";')
                cur.execute(f'SET search_path TO "{schema}", public;')
            conn.commit()
        return conn
    except Exception as e:
        logger.warning(f"Could not set search_path to {schema}: {e}")
        try:
            conn.close()
        except Exception:
            pass
        return None


def init_database_tables() -> bool:
    """Ensure LMS / LMS_schema tables exist with columns compatible with portal and multi-device desktop activations."""
    conn = get_connection()
    if not conn:
        return False

    try:
        with conn.cursor() as cur:
            # 1. Companies Table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS companies (
                    id SERIAL PRIMARY KEY,
                    company_id VARCHAR(100) NOT NULL UNIQUE,
                    company_name VARCHAR(255) NOT NULL,
                    supervisor_name VARCHAR(255) NOT NULL,
                    supervisor_email VARCHAR(255) NOT NULL,
                    supervisor_phone VARCHAR(50),
                    logo_path VARCHAR(500),
                    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # 2. Licenses Table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS licenses (
                    id SERIAL PRIMARY KEY,
                    company_id INTEGER NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
                    license_key TEXT NOT NULL,
                    license_id VARCHAR(100),
                    product_name VARCHAR(100) DEFAULT '3D Model Viewer',
                    target_mac VARCHAR(100),
                    fingerprint VARCHAR(255),
                    number_of_licenses INTEGER NOT NULL DEFAULT 1,
                    issue_date DATE NOT NULL DEFAULT CURRENT_DATE,
                    expiry_date DATE NOT NULL DEFAULT (CURRENT_DATE + INTERVAL '365 days'),
                    is_suspended BOOLEAN NOT NULL DEFAULT FALSE,
                    suspension_reason TEXT,
                    notes TEXT,
                    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # 3. License Activations Table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS license_activations (
                    id SERIAL PRIMARY KEY,
                    license_id INTEGER REFERENCES licenses(id) ON DELETE CASCADE,
                    company_id INTEGER NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
                    device_name VARCHAR(255) NOT NULL,
                    mac_address VARCHAR(100) NOT NULL,
                    system_uuid VARCHAR(100),
                    motherboard_serial VARCHAR(255),
                    bios_serial VARCHAR(255),
                    disk_serial VARCHAR(255),
                    fingerprint VARCHAR(255),
                    status VARCHAR(50) NOT NULL DEFAULT 'ACTIVE',
                    activation_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                    last_seen TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                    deactivated_at TIMESTAMP WITH TIME ZONE,
                    rejection_reason TEXT,
                    license_file_path VARCHAR(500),
                    submitted_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
            """)

            alter_queries = [
                "ALTER TABLE licenses ALTER COLUMN license_key TYPE TEXT;",
                "ALTER TABLE licenses ADD COLUMN IF NOT EXISTS license_id VARCHAR(100);",
                "ALTER TABLE licenses ADD COLUMN IF NOT EXISTS product_name VARCHAR(100) DEFAULT '3D Model Viewer';",
                "ALTER TABLE licenses ADD COLUMN IF NOT EXISTS target_mac VARCHAR(100);",
                "ALTER TABLE licenses ADD COLUMN IF NOT EXISTS fingerprint VARCHAR(255);",
                "ALTER TABLE license_activations ADD COLUMN IF NOT EXISTS system_uuid VARCHAR(100);",
                "ALTER TABLE license_activations ADD COLUMN IF NOT EXISTS motherboard_serial VARCHAR(255);",
                "ALTER TABLE license_activations ADD COLUMN IF NOT EXISTS bios_serial VARCHAR(255);",
                "ALTER TABLE license_activations ADD COLUMN IF NOT EXISTS disk_serial VARCHAR(255);",
                "ALTER TABLE license_activations ADD COLUMN IF NOT EXISTS fingerprint VARCHAR(255);",
            ]
            for aq in alter_queries:
                cur.execute(aq)

            conn.commit()
            logger.info("License database tables verified successfully.")
            return True
    except Exception as e:
        logger.error(f"Error initializing license database tables: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()


def _parse_date(val: Any, default_date) -> datetime.date:
    if not val:
        return default_date
    clean = str(val).strip().rstrip("Z")
    for candidate in (clean, clean.split("T")[0], clean.split()[0]):
        try:
            return datetime.fromisoformat(candidate).date()
        except Exception:
            pass
    return default_date


def _normalize_raw_mac(val: Any) -> str:
    return re.sub(r"[^0-9a-fA-F]", "", str(val or "")).upper()


def _format_colon_mac(val: Any) -> str:
    raw = _normalize_raw_mac(val)
    if len(raw) == 12:
        return ":".join(raw[i:i + 2] for i in range(0, 12, 2))
    text = str(val or "").strip().upper().replace("-", ":")
    return (text or "00:00:00:00:00:00")[:17]


def _host_identifiers(machine_info: Dict[str, Any]) -> Dict[str, Any]:
    raw_macs = set()
    for m in machine_info.get("AllMacs", []) or []:
        rm = _normalize_raw_mac(m)
        if rm:
            raw_macs.add(rm)
    for k in ("MacAddress", "RawMac"):
        rm = _normalize_raw_mac(machine_info.get(k))
        if rm:
            raw_macs.add(rm)
    colon_mac = _format_colon_mac(machine_info.get("MacAddress") or machine_info.get("RawMac"))
    fp = str(machine_info.get("Fingerprint") or machine_info.get("Sha256Checksum") or "").strip().upper()
    sys_uuid = str(machine_info.get("SystemUuid") or "").strip().upper()
    hostname = socket.gethostname()[:200]
    return {
        "raw_macs": raw_macs,
        "colon_mac": colon_mac,
        "fingerprint": fp,
        "system_uuid": sys_uuid,
        "hostname": hostname,
    }


def _row_matches_host(row_mac: str, row_fp: Optional[str], row_device: Optional[str], row_uuid: Optional[str], host: Dict[str, Any]) -> bool:
    norm_row_mac = _normalize_raw_mac(row_mac)
    if norm_row_mac and norm_row_mac in host["raw_macs"]:
        return True
    if row_fp and host["fingerprint"] and str(row_fp).strip().upper() == host["fingerprint"]:
        return True
    if (
        row_device
        and row_uuid
        and host["system_uuid"]
        and not host["system_uuid"].startswith("UUID-")
        and str(row_device).strip().lower() == host["hostname"].lower()
        and str(row_uuid).strip().upper() == host["system_uuid"]
    ):
        return True
    return False


def _upsert_company(cur, license_payload: Dict[str, Any]) -> int:
    company_name = str(
        license_payload.get("CompanyName")
        or license_payload.get("Customer")
        or license_payload.get("company")
        or "CMTI"
    ).strip() or "CMTI"
    contact_number = str(license_payload.get("ContactNumber") or "+917259250838").strip()
    email_id = str(license_payload.get("EmailId") or "radhachandu2001@gmail.com").strip()

    cur.execute("SELECT id FROM companies WHERE company_name = %s LIMIT 1;", (company_name,))
    comp_row = cur.fetchone()
    if comp_row:
        company_id = comp_row[0]
        cur.execute(
            """
            UPDATE companies
            SET supervisor_name = %s,
                supervisor_email = %s,
                supervisor_phone = %s,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = %s;
            """,
            (f"{company_name} Admin"[:100], email_id[:150], contact_number[:20], company_id),
        )
        return company_id

    comp_code = f"COMP-{''.join(c for c in company_name.upper() if c.isalnum())}" or "COMP-DEFAULT"
    cur.execute(
        """
        INSERT INTO companies (company_id, company_name, supervisor_name, supervisor_email, supervisor_phone)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id;
        """,
        (comp_code[:20], company_name[:200], f"{company_name} Admin"[:100], email_id[:150], contact_number[:20]),
    )
    return cur.fetchone()[0]


def _extract_payload_seat_limit(license_payload: Dict[str, Any]) -> Optional[int]:
    for key in ("NumberOfLicenses", "number_of_licenses", "Seats", "seats", "MaxDevices", "max_devices"):
        val = license_payload.get(key)
        if val is not None:
            try:
                parsed = int(val)
                if parsed >= 1:
                    return parsed
            except Exception:
                pass
    return None


def check_and_register_device_activation(
    license_payload: Dict[str, Any],
    machine_info: Dict[str, Any],
    license_raw_str: str,
    license_file_path: Optional[str] = None,
    register_device: bool = True,
) -> Dict[str, Any]:
    """
    Check license seat availability in PostgreSQL LMS_schema and register/upsert this host's
    device_name, mac_address, fingerprint, status='ACTIVE', and activation_date=NOW().
    """
    host = _host_identifiers(machine_info)
    sig_str = str(license_payload.get("Signature") or license_payload.get("signature") or "").strip()
    lic_id_str = str(license_payload.get("LicenseId") or license_payload.get("license_id") or "").strip()
    if not lic_id_str and sig_str:
        import hashlib
        lic_id_str = f"PORTABLE-{hashlib.sha256(sig_str.encode('utf-8')).hexdigest()[:12].upper()}"
    elif not lic_id_str:
        lic_id_str = "3D-MV-10001"
    result: Dict[str, Any] = {
        "db_available": False,
        "db_synced": False,
        "found_in_db": False,
        "allowed": True,
        "registered": False,
        "already_registered": False,
        "active_seats": 0,
        "seat_limit": _extract_payload_seat_limit(license_payload) or 1,
        "reason": "",
        "device_name": host["hostname"],
        "mac_address": host["colon_mac"],
        "activation_date": None,
        "company_name": str(license_payload.get("CompanyName") or license_payload.get("Customer") or "CMTI"),
    }

    init_database_tables()
    conn = get_connection()
    if not conn:
        logger.warning("PostgreSQL unavailable - skipping LMS_schema check/registration.")
        return result

    result["db_available"] = True
    try:
        with conn.cursor() as cur:
            today_utc = datetime.now(timezone.utc).date()
            issue_date = _parse_date(license_payload.get("IssuedDate"), today_utc)
            expiry_date = _parse_date(
                license_payload.get("Expiry") or license_payload.get("expiry"),
                issue_date + timedelta(days=3650),
            )
            product = str(
                license_payload.get("Product")
                or license_payload.get("Project")
                or license_payload.get("project")
                or "3D Model Viewer"
            ).strip() or "3D Model Viewer"
            lic_fp = str(
                license_payload.get("Fingerprint")
                or license_payload.get("Sha256Checksum")
                or machine_info.get("Fingerprint", "")
            ).strip().upper()
            lic_target_mac = str(
                license_payload.get("MacAddress")
                or license_payload.get("mac_address")
                or license_payload.get("Mac")
                or host["colon_mac"]
            ).strip()

            cur.execute(
                """
                SELECT l.id, l.company_id, l.number_of_licenses, l.expiry_date, l.is_suspended, l.suspension_reason,
                       COALESCE(c.company_name, 'CMTI')
                FROM licenses l
                LEFT JOIN companies c ON c.id = l.company_id
                WHERE l.license_id = %s OR l.license_key = %s
                ORDER BY l.id DESC
                LIMIT 1;
                """,
                (lic_id_str, license_raw_str),
            )
            lic_row = cur.fetchone()

            payload_seats = _extract_payload_seat_limit(license_payload)

            if lic_row:
                result["found_in_db"] = True
                db_lic_id, company_id, db_seats, db_expiry, is_suspended, susp_reason, db_comp_name = lic_row
                result["company_name"] = db_comp_name or result["company_name"]
                if is_suspended:
                    result["allowed"] = False
                    result["reason"] = f"License {lic_id_str} is suspended" + (f": {susp_reason}" if susp_reason else "")
                    return result

                seat_limit = max(1, int(db_seats or 1), int(payload_seats or 1))
                result["seat_limit"] = seat_limit

                # Update metadata if needed cleanly
                if register_device:
                    cur.execute(
                        """
                        UPDATE licenses
                        SET license_key = COALESCE(NULLIF(license_key, ''), %s),
                            license_id = COALESCE(NULLIF(license_id, ''), %s),
                            product_name = COALESCE(NULLIF(product_name, ''), %s),
                            target_mac = COALESCE(NULLIF(target_mac, ''), %s),
                            fingerprint = COALESCE(NULLIF(fingerprint, ''), %s),
                            updated_at = CURRENT_TIMESTAMP
                        WHERE id = %s;
                        """,
                        (license_raw_str, lic_id_str[:100], product[:100], lic_target_mac[:100], lic_fp[:255], db_lic_id),
                    )
            else:
                if not register_device:
                    # Signed valid key not yet in DB: seat available for activation
                    return result

                company_id = _upsert_company(cur, license_payload)
                seat_limit = max(1, int(payload_seats or 1))
                result["seat_limit"] = seat_limit
                cur.execute(
                    """
                    INSERT INTO licenses (
                        company_id, license_key, number_of_licenses, license_id, product_name,
                        target_mac, fingerprint, issue_date, expiry_date,
                        is_suspended, notes, updated_at
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, FALSE, %s, CURRENT_TIMESTAMP)
                    RETURNING id;
                    """,
                    (
                        company_id,
                        license_raw_str,
                        seat_limit,
                        lic_id_str[:100],
                        product[:100],
                        host["colon_mac"][:100],
                        lic_fp[:255],
                        issue_date,
                        expiry_date,
                        f"Activated by {host['hostname']} ({host['colon_mac']})",
                    ),
                )
                db_lic_id = cur.fetchone()[0]

            # Inspect device activations for this license_id
            cur.execute(
                """
                SELECT id, device_name, mac_address, system_uuid, fingerprint, status, activation_date
                FROM license_activations
                WHERE license_id = %s
                ORDER BY id DESC;
                """,
                (db_lic_id,),
            )
            act_rows = cur.fetchall()

            this_host_active_id = None
            this_host_any_id = None
            this_host_act_date = None
            other_active_keys = set()

            for aid, d_name, d_mac, d_uuid, d_fp, d_status, d_act_dt in act_rows:
                is_this_host = _row_matches_host(d_mac, d_fp, d_name, d_uuid, host)
                status_upper = str(d_status or "").strip().upper()
                if is_this_host:
                    if this_host_any_id is None:
                        this_host_any_id = aid
                    if status_upper == "ACTIVE" and this_host_active_id is None:
                        this_host_active_id = aid
                        this_host_act_date = d_act_dt
                elif status_upper == "ACTIVE":
                    dedupe_key = (
                        str(d_fp or "").strip().upper()
                        or _normalize_raw_mac(d_mac)
                        or str(d_name or "").strip().upper()
                        or str(aid)
                    )
                    other_active_keys.add(dedupe_key)

            other_active_count = len(other_active_keys)

            if this_host_active_id is not None:
                result["already_registered"] = True
                result["registered"] = True
                result["active_seats"] = other_active_count + 1
                result["activation_date"] = this_host_act_date.isoformat() if this_host_act_date else None
                if register_device:
                    cur.execute(
                        """
                        UPDATE license_activations
                        SET device_name = %s,
                            mac_address = %s,
                            system_uuid = %s,
                            motherboard_serial = %s,
                            bios_serial = %s,
                            disk_serial = %s,
                            fingerprint = %s,
                            last_seen = CURRENT_TIMESTAMP,
                            updated_at = CURRENT_TIMESTAMP,
                            license_file_path = COALESCE(%s, license_file_path)
                        WHERE id = %s
                        RETURNING activation_date;
                        """,
                        (
                            host["hostname"],
                            host["colon_mac"],
                            host["system_uuid"][:100],
                            str(machine_info.get("MotherboardSerial", ""))[:255],
                            str(machine_info.get("BiosSerial", ""))[:255],
                            str(machine_info.get("DiskSerial", ""))[:255],
                            host["fingerprint"][:255],
                            (license_file_path or "")[:500] or None,
                            this_host_active_id,
                        ),
                    )
                    row_dt = cur.fetchone()
                    if row_dt and row_dt[0]:
                        result["activation_date"] = row_dt[0].isoformat()
                    conn.commit()
                    result["db_synced"] = True
                return result

            # Not currently active for this host -> check seat limit
            if other_active_count >= seat_limit:
                result["allowed"] = False
                result["active_seats"] = other_active_count
                result["reason"] = (
                    f"Seat limit reached ({other_active_count}/{seat_limit} active devices registered for License {lic_id_str})"
                )
                return result

            if not register_device:
                result["active_seats"] = other_active_count
                return result

            # Seat limit allows -> UPSERT / INSERT this machine as ACTIVE with activation_date = NOW()
            if this_host_any_id is not None:
                cur.execute(
                    """
                    UPDATE license_activations
                    SET device_name = %s,
                        mac_address = %s,
                        system_uuid = %s,
                        motherboard_serial = %s,
                        bios_serial = %s,
                        disk_serial = %s,
                        fingerprint = %s,
                        status = 'ACTIVE',
                        activation_date = NOW(),
                        last_seen = NOW(),
                        deactivated_at = NULL,
                        rejection_reason = NULL,
                        license_file_path = COALESCE(%s, license_file_path),
                        updated_at = NOW()
                    WHERE id = %s
                    RETURNING activation_date;
                    """,
                    (
                        host["hostname"],
                        host["colon_mac"],
                        host["system_uuid"][:100],
                        str(machine_info.get("MotherboardSerial", ""))[:255],
                        str(machine_info.get("BiosSerial", ""))[:255],
                        str(machine_info.get("DiskSerial", ""))[:255],
                        host["fingerprint"][:255],
                        (license_file_path or "")[:500] or None,
                        this_host_any_id,
                    ),
                )
                act_dt = cur.fetchone()[0]
            else:
                cur.execute(
                    """
                    INSERT INTO license_activations (
                        license_id, company_id, device_name, mac_address,
                        system_uuid, motherboard_serial, bios_serial, disk_serial,
                        fingerprint, status, activation_date, last_seen, license_file_path
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'ACTIVE', NOW(), NOW(), %s)
                    RETURNING activation_date;
                    """,
                    (
                        db_lic_id,
                        company_id,
                        host["hostname"],
                        host["colon_mac"],
                        host["system_uuid"][:100],
                        str(machine_info.get("MotherboardSerial", ""))[:255],
                        str(machine_info.get("BiosSerial", ""))[:255],
                        str(machine_info.get("DiskSerial", ""))[:255],
                        host["fingerprint"][:255],
                        (license_file_path or "")[:500] or None,
                    ),
                )
                act_dt = cur.fetchone()[0]

            conn.commit()
            result["registered"] = True
            result["db_synced"] = True
            result["active_seats"] = other_active_count + 1
            result["activation_date"] = act_dt.isoformat() if act_dt else None
            logger.info(f"Registered device {host['hostname']} ({host['colon_mac']}) for license {lic_id_str} in LMS_schema.")
            return result
    except Exception as e:
        logger.error(f"Database check/registration error: {e}")
        try:
            conn.rollback()
        except Exception:
            pass
        result["db_synced"] = False
        return result
    finally:
        conn.close()


def get_active_license_for_host(machine_info: Dict[str, Any]) -> Dict[str, Any]:
    """Query PostgreSQL LMS_schema for an active, non-suspended license registered to this host."""
    host = _host_identifiers(machine_info)
    init_database_tables()
    conn = get_connection()
    if not conn:
        return {"db_available": False, "found": False, "record": None}

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT la.id, la.device_name, la.mac_address, la.system_uuid, la.fingerprint,
                       la.activation_date, l.license_key, l.license_id, l.product_name,
                       l.number_of_licenses, l.issue_date, l.expiry_date,
                       COALESCE(c.company_name, 'CMTI'), c.supervisor_email, c.supervisor_phone
                FROM license_activations la
                INNER JOIN licenses l ON l.id = la.license_id
                LEFT JOIN companies c ON c.id = l.company_id
                WHERE UPPER(la.status) = 'ACTIVE'
                  AND COALESCE(l.is_suspended, FALSE) = FALSE
                ORDER BY la.activation_date DESC NULLS LAST, la.id DESC;
                """
            )
            rows = cur.fetchall()
            matched_row = None
            for row in rows:
                aid, d_name, d_mac, d_uuid, d_fp = row[0], row[1], row[2], row[3], row[4]
                if _row_matches_host(d_mac, d_fp, d_name, d_uuid, host):
                    matched_row = row
                    break

            if not matched_row:
                return {"db_available": True, "found": False, "record": None}

            (
                aid,
                d_name,
                d_mac,
                d_uuid,
                d_fp,
                act_dt,
                lic_key,
                lic_id_str,
                product_name,
                seat_limit,
                issue_dt,
                expiry_dt,
                comp_name,
                comp_email,
                comp_phone,
            ) = matched_row

            # Update last_seen timestamp
            cur.execute("UPDATE license_activations SET last_seen = NOW(), updated_at = NOW() WHERE id = %s;", (aid,))
            conn.commit()

            return {
                "db_available": True,
                "found": True,
                "record": {
                    "activation_id": aid,
                    "device_name": d_name,
                    "mac_address": d_mac,
                    "fingerprint": d_fp,
                    "activation_date": act_dt.isoformat() if act_dt else None,
                    "license_key": lic_key,
                    "license_id": lic_id_str,
                    "product_name": product_name,
                    "seat_limit": int(seat_limit or 1),
                    "issue_date": issue_dt.isoformat() if issue_dt else None,
                    "expiry_date": expiry_dt.isoformat() if expiry_dt else None,
                    "company_name": comp_name,
                    "email_id": comp_email,
                    "contact_number": comp_phone,
                },
            }
    except Exception as e:
        logger.error(f"Error querying active license from PostgreSQL: {e}")
        return {"db_available": True, "found": False, "record": None}
    finally:
        conn.close()


def record_license_activation(
    license_payload: Dict[str, Any],
    machine_info: Dict[str, Any],
    license_raw_str: str,
    license_file_path: Optional[str] = None,
) -> bool:
    """Backward-compatible wrapper storing company, license, and device activation in PostgreSQL LMS_schema."""
    res = check_and_register_device_activation(
        license_payload,
        machine_info,
        license_raw_str,
        license_file_path=license_file_path,
        register_device=True,
    )
    return bool(res.get("allowed") and res.get("db_synced"))


def deactivate_host_licenses(machine_info: Dict[str, Any]) -> bool:
    """Mark active license activations for this host as DEACTIVATED in PostgreSQL LMS_schema."""
    host = _host_identifiers(machine_info)
    conn = get_connection()
    if not conn:
        return False

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, device_name, mac_address, system_uuid, fingerprint
                FROM license_activations
                WHERE UPPER(status) = 'ACTIVE';
                """
            )
            ids_to_deactivate = [
                row[0]
                for row in cur.fetchall()
                if _row_matches_host(row[2], row[4], row[1], row[3], host)
            ]
            if ids_to_deactivate:
                cur.execute(
                    """
                    UPDATE license_activations
                    SET status = 'DEACTIVATED',
                        deactivated_at = NOW(),
                        updated_at = NOW()
                    WHERE id = ANY(%s);
                    """,
                    (ids_to_deactivate,),
                )
            conn.commit()
            return True
    except Exception as e:
        logger.error(f"Error deactivating host licenses: {e}")
        try:
            conn.rollback()
        except Exception:
            pass
        return False
    finally:
        conn.close()

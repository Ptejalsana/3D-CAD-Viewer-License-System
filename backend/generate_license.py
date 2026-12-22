#!/usr/bin/env python3
"""
3D Model Viewer - Ed25519 + SHA-256 Digital License Generator & Admin Utility
Usage:
    python generate_license.py --generate-keys
    python generate_license.py --request machine_request.txt --company "CMTI" --product "3D Model Viewer" --days 365
    python generate_license.py --verify license.lic
"""

import os
import sys
import json
import base64
import argparse
import hashlib
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Tuple

import license_engine
import license_db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def generate_license(
    company_name: str = "CMTI",
    product_name: str = "3D Model Viewer",
    mac_address: str = "",
    fingerprint: str = "",
    system_uuid: str = "",
    motherboard_serial: str = "",
    bios_serial: str = "",
    disk_serial: str = "",
    contact_number: str = "+917259250838",
    email_id: str = "radhachandu2001@gmail.com",
    company_address: str = "Doddabidrekallu nagasandrapost bangalore",
    license_id: str = None,
    days: int = 365,
    out_file: str = None,
    activate: bool = False,
    portable: bool = False,
) -> Tuple[str, dict]:
    """Generate Ed25519 + SHA-256 signed digital license key."""
    product_name = (product_name or "3D Model Viewer").strip() or "3D Model Viewer"
    if not license_id:
        import random
        license_id = f"3D-MV-{random.randint(10000, 99999)}"

    if portable:
        clean_mac = "N/A"
        raw_mac = "PORTABLE"
        fingerprint = "N/A"
    else:
        if not mac_address:
            mac_address = license_engine.get_machine_info().get("MacAddress", "")

        clean_mac = mac_address.replace("-", ":").upper().strip()
        if len(clean_mac) == 12 and ":" not in clean_mac:
            clean_mac = ":".join(clean_mac[i:i+2] for i in range(0, 12, 2))
        raw_mac = clean_mac.replace(":", "") or "000000000000"

        # If fingerprint wasn't provided, compute it from parameters using raw MAC + raw disk algorithm
        if not fingerprint:
            if system_uuid or motherboard_serial or bios_serial or disk_serial:
                clean_disk = (disk_serial or f"DISK_{raw_mac}").strip()
                fingerprint = license_engine.compute_sha256_fingerprint(
                    raw_mac,
                    system_uuid or f"UUID-{raw_mac}",
                    motherboard_serial or f"MB-{raw_mac}",
                    bios_serial or f"BIOS-{raw_mac}",
                    clean_disk
                )
            else:
                fingerprint = hashlib.sha256(raw_mac.encode("utf-8")).hexdigest().upper()

    now_utc = datetime.now(timezone.utc)
    expires_utc = now_utc + timedelta(days=days)
    expiry_str = expires_utc.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    issued_str = now_utc.strftime("%Y-%m-%d %H:%M:%S UTC")

    # Use exact LMS Ed25519 schema (or portable/floating schema when portable=True)
    if portable:
        claims = {
            "LicenseId": license_id,
            "Product": product_name,
            "Expiry": expiry_str,
            "Portable": True,
        }
    else:
        claims = {
            "LicenseId": license_id,
            "Fingerprint": fingerprint,
            "Product": product_name,
            "Expiry": expiry_str,
        }
        if system_uuid and motherboard_serial and bios_serial and disk_serial:
            claims.update({
                "MacAddress": raw_mac,
                "SystemUuid": system_uuid.strip(),
                "MotherboardSerial": motherboard_serial.strip(),
                "BiosSerial": bios_serial.strip(),
                "DiskSerial": disk_serial.strip(),
            })

    data_to_sign = json.dumps(claims, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ed_priv = license_engine.load_ed25519_private_key()
    signature_bytes = ed_priv.sign(data_to_sign)
    signature_b64 = base64.urlsafe_b64encode(signature_bytes).decode("utf-8").rstrip("=")
    alg_label = "Ed25519 + SHA-256 (LMS compatible)"
    payload = {**claims, "Signature": signature_b64}

    db_payload = {
        **payload,
        "MacAddress": claims.get("MacAddress", clean_mac),
        "CompanyName": company_name,
        "ContactNumber": contact_number,
        "EmailId": email_id,
        "CompanyAddress": company_address,
        "IssuedDate": issued_str,
    }

    payload_json = json.dumps(payload, indent=2)
    encrypted_key_str = base64.b64encode(payload_json.encode("utf-8")).decode("utf-8")

    if not out_file:
        out_file = os.path.join(BASE_DIR, f"license_{license_id}.lic")

    with open(out_file, "w", encoding="utf-8") as f:
        f.write(encrypted_key_str)

    if activate:
        active_path = os.path.join(BASE_DIR, "license.lic")
        with open(active_path, "w", encoding="utf-8") as f:
            f.write(encrypted_key_str)
        # Record into database
        machine_info = {
            "MacAddress": clean_mac,
            "SystemUuid": system_uuid,
            "MotherboardSerial": motherboard_serial,
            "BiosSerial": bios_serial,
            "DiskSerial": disk_serial,
            "Fingerprint": fingerprint
        }
        db_ok = license_db.record_license_activation(db_payload, machine_info, encrypted_key_str, license_file_path=active_path)

    print("\n=================================================================")
    print("  GENERATED 3D MODEL VIEWER DIGITAL LICENSE")
    print("=================================================================")
    print(f" License ID:          {license_id}")
    print(f" Customer / Company:  {company_name}")
    print(f" Product / Project:   {product_name}")
    print(f" Contact Number:      {contact_number}")
    print(f" Email ID:            {email_id}")
    print(f" Company Address:     {company_address}")
    print(f" Issued Date:         {issued_str}")
    print(f" Expiration Date:     {expiry_str} ({days} days)")
    print(f" Target Host MAC:     {clean_mac}")
    print(f" SHA-256 Fingerprint: {fingerprint}")
    print(f" Cryptographic Alg:   {alg_label}")
    print("-----------------------------------------------------------------")
    print(" ENCRYPTED LICENSE KEY STRING (Paste into Login Screen):")
    print("")
    print(encrypted_key_str)
    print("")
    print("-----------------------------------------------------------------")
    print(f" Saved License File: {out_file}")
    if activate:
        print(f" Installed as Active License: {os.path.join(BASE_DIR, 'license.lic')}")
        if db_ok:
            print(" [SUCCESS] [OK] License activated in PostgreSQL database and local runtime.")
        else:
            print(" [WARNING] License activated locally; PostgreSQL database unavailable or sync skipped.")
    print("=================================================================\n")

    return encrypted_key_str, payload


def main():
    parser = argparse.ArgumentParser(description="3D Model Viewer Ed25519 + SHA-256 License Generator")
    parser.add_argument("--request", type=str, help="Path to machine_request.txt file from client")
    parser.add_argument("--company", type=str, default="CMTI", help="Company Name")
    parser.add_argument("--product", type=str, default="3D Model Viewer", help="Product Name")
    parser.add_argument("--mac", type=str, help="Target Host MAC Address")
    parser.add_argument("--fingerprint", type=str, help="SHA-256 Hardware Fingerprint")
    parser.add_argument("--contact", type=str, default="+917259250838", help="Contact Number")
    parser.add_argument("--email", type=str, default="radhachandu2001@gmail.com", help="Email ID")
    parser.add_argument("--address", type=str, default="Doddabidrekallu nagasandrapost bangalore", help="Company Address")
    parser.add_argument("--days", type=int, default=365, help="Validity in days (default: 365)")
    parser.add_argument("--id", type=str, help="License ID (e.g. 3D-MV-95210)")
    parser.add_argument("--out", type=str, help="Output file path")
    parser.add_argument("--activate", action="store_true", help="Immediately activate on this machine")
    parser.add_argument("--verify", type=str, help="Verify a license file or string")
    parser.add_argument("--generate-keys", action="store_true", help="Generate Ed25519 key pair")
    parser.add_argument("--portable", action="store_true", help="Generate a portable/floating license valid on any host")

    args = parser.parse_args()

    if args.generate_keys:
        license_engine.ensure_ed25519_keys()
        print("Ed25519 key pair verified in backend directory.")
        return

    if args.verify:
        key_input = args.verify
        if os.path.exists(key_input):
            with open(key_input, "r", encoding="utf-8") as f:
                key_input = f.read().strip()
        is_valid, msg, details = license_engine.verify_license_data(key_input)
        print("\n=================================================================")
        print("  LICENSE VERIFICATION RESULTS")
        print("=================================================================")
        print(f" Status:            {'VALID / ACTIVE [OK]' if is_valid else 'INVALID [FAILED]'}")
        print(f" Message:           {msg}")
        print(f" Company:           {details.get('company_name')}")
        print(f" Product:           {details.get('product')}")
        print(f" Target MAC:        {details.get('target_mac')}")
        print(f" Expiration:        {details.get('expiry')}")
        print(f" Days Remaining:    {details.get('days_remaining')} days")
        print(f" Ed25519 Signature: {'Verified [OK]' if details.get('signature_valid') else 'Invalid [FAILED]'}")
        print(f" Checksum Match:    {'Matched [OK]' if details.get('fingerprint_match') else 'Mismatch [FAILED]'}")
        print("=================================================================\n")
        return

    # Parse from request file if supplied
    req_mac = args.mac
    req_fp = args.fingerprint
    req_uuid = ""
    req_mb = ""
    req_bios = ""
    req_disk = ""

    if args.request:
        if not os.path.exists(args.request):
            print(f"Error: Request file not found: {args.request}")
            sys.exit(1)
        with open(args.request, "r", encoding="utf-8") as f:
            content = f.read()

        # First support pure JSON machine_request.txt (ToolCrib client_license.py --request)
        if content.lstrip().startswith("{"):
            try:
                parsed = json.loads(content)
                req_mac = req_mac or parsed.get("MacAddress")
                req_fp = req_fp or parsed.get("Fingerprint")
                req_uuid = req_uuid or parsed.get("SystemUuid", "")
                req_mb = req_mb or parsed.get("MotherboardSerial", "")
                req_bios = req_bios or parsed.get("BiosSerial", "")
                req_disk = req_disk or parsed.get("DiskSerial", "")
            except Exception:
                pass
        else:
            # Parse key-value lines (e.g. MAC address, System UUID, Motherboard serial, BIOS serial, Disk serial(s))
            for line in content.splitlines():
                line_str = line.strip().lstrip("*").strip()
                if not line_str or ":" not in line_str:
                    continue
                key, val = [part.strip() for part in line_str.split(":", 1)]
                key_lower = key.lower()
                if "mac" in key_lower:
                    req_mac = req_mac or val
                elif "uuid" in key_lower:
                    req_uuid = req_uuid or val
                elif "motherboard" in key_lower:
                    req_mb = req_mb or val
                elif "bios" in key_lower:
                    req_bios = req_bios or val
                elif "disk" in key_lower:
                    req_disk = req_disk or val
                elif "sha-256" in key_lower or "checksum" in key_lower or "fingerprint" in key_lower:
                    req_fp = req_fp or val

        # Fallback to extracting JSON block if present
        if "JSON_PAYLOAD:" in content:
            try:
                json_part = content.split("JSON_PAYLOAD:")[1].strip()
                parsed = json.loads(json_part)
                req_mac = req_mac or parsed.get("MacAddress")
                req_fp = req_fp or parsed.get("Fingerprint")
                req_uuid = req_uuid or parsed.get("SystemUuid", "")
                req_mb = req_mb or parsed.get("MotherboardSerial", "")
                req_bios = req_bios or parsed.get("BiosSerial", "")
                req_disk = req_disk or parsed.get("DiskSerial", "")
            except Exception:
                pass

    # Default to current machine if neither provided
    if not req_mac and not req_fp:
        info = license_engine.get_machine_info()
        req_mac = info["MacAddress"]
        req_fp = info["Fingerprint"]
        req_uuid = info["SystemUuid"]
        req_mb = info["MotherboardSerial"]
        req_bios = info["BiosSerial"]
        req_disk = info["DiskSerial"]

    generate_license(
        company_name=args.company,
        product_name=args.product,
        mac_address=req_mac or license_engine.get_machine_info().get("MacAddress", ""),
        fingerprint=req_fp or "",
        system_uuid=req_uuid,
        motherboard_serial=req_mb,
        bios_serial=req_bios,
        disk_serial=req_disk,
        contact_number=args.contact,
        email_id=args.email,
        company_address=args.address,
        license_id=args.id,
        days=args.days,
        out_file=args.out,
        activate=args.activate,
        portable=args.portable,
    )


if __name__ == "__main__":
    main()

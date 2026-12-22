import os
import sys
import re
import json
import uuid
import hashlib
import platform
import socket
import subprocess
import base64
import logging
import math
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Tuple, Optional, List

from cryptography.hazmat.primitives.asymmetric import ed25519, rsa, padding
from cryptography.hazmat.primitives import serialization, hashes

import license_db

logger = logging.getLogger("LicenseEngine")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ED25519_PRIVATE_KEY_PEM = os.path.join(BASE_DIR, "ed25519_private_key.pem")
ED25519_PUBLIC_KEY_PEM = os.path.join(BASE_DIR, "ed25519_public_key.pem")
RSA_PRIVATE_KEY_PEM = os.path.join(BASE_DIR, "private_key.pem")
RSA_PUBLIC_KEY_PEM = os.path.join(BASE_DIR, "public_key.pem")

def get_persistent_license_dir() -> str:
    """Get persistent user-data directory for storing license and configuration."""
    candidates = []
    if os.environ.get("APPDATA"):
        candidates.append(os.path.join(os.environ["APPDATA"], "3D Model Viewer"))
        candidates.append(os.path.join(os.environ["APPDATA"], "3d-model-viewer"))
    if os.environ.get("LOCALAPPDATA"):
        candidates.append(os.path.join(os.environ["LOCALAPPDATA"], "3D Model Viewer"))
        candidates.append(os.path.join(os.environ["LOCALAPPDATA"], "3d-model-viewer"))
    candidates.append(os.path.join(os.path.expanduser("~"), ".3d-model-viewer"))
    candidates.append(BASE_DIR)

    for target in candidates:
        try:
            os.makedirs(target, exist_ok=True)
            test_file = os.path.join(target, ".write_test")
            with open(test_file, "w") as f:
                f.write("ok")
            if os.path.exists(test_file):
                os.remove(test_file)
            return target
        except Exception:
            continue
    return BASE_DIR


def get_license_save_path() -> str:
    """Return persistent, write-accessible path for saving the user-activated license."""
    return os.path.join(get_persistent_license_dir(), "license.lic")


def get_active_license_path() -> str:
    """Find the path to the active license file across persistent user and application directories."""
    candidates = []
    # 1. Primary: Persistent User Profile (AppData) - persistent across restarts & updates
    user_lic = os.path.join(get_persistent_license_dir(), "license.lic")
    candidates.append(user_lic)

    # 2. AppData explicit variants
    if os.environ.get("APPDATA"):
        candidates.append(os.path.join(os.environ["APPDATA"], "3D Model Viewer", "license.lic"))
        candidates.append(os.path.join(os.environ["APPDATA"], "3d-model-viewer", "license.lic"))

    # 3. Local AppData fallback
    local_appdata = os.environ.get("LOCALAPPDATA")
    if local_appdata:
        candidates.append(os.path.join(local_appdata, "3D Model Viewer", "license.lic"))
        candidates.append(os.path.join(local_appdata, "3d-model-viewer", "license.lic"))

    # 4. Next to script / module (Development environment only)
    if not getattr(sys, 'frozen', False):
        candidates.append(os.path.join(BASE_DIR, "license.lic"))
        candidates.append(os.path.join(os.getcwd(), "license.lic"))
        candidates.append(os.path.join(os.path.dirname(BASE_DIR), "license.lic"))
        candidates.append(os.path.join(os.path.dirname(BASE_DIR), "backend", "license.lic"))

    for p in candidates:
        if p and os.path.exists(p) and os.path.isfile(p):
            return p

    # Default fallback for reading/writing
    return user_lic

ACTIVE_LICENSE_PATH = get_active_license_path()

# Trusted LMS / Prometrix Ed25519 verification public keys (raw Base64URL, 32 bytes)
PROMETRIX_ED25519_PUBLIC_KEY_B64 = "AguuQcx1cSFJ8e6NfxoTNCQE-Ilq2Hcv7l_nnzdjeio"
TOOLCRIB_ED25519_PUBLIC_KEY_B64 = "oF2YMmEpQ0rp72NFxPWtZKxKMwTkl7PeUCl67JS_CS4"
ADMIN_LMS_PUBLIC_KEY_DIRECT_B64 = "xGONfF0pSjr3H4dvHL9Qdi4pSLEh621cXFh8iNQ7Ly4"
EMBEDDED_ED25519_PUBLIC_KEY_B64 = "iAosx8aB4aD37NeUKgs7cPvg92mbMUa47zRwyuQoKsU"

# Embedded LMS / ToolCrib RSA-2048 fallback public key (in addition to backend/public_key.pem)
EMBEDDED_LMS_RSA_PUBLIC_KEY_PEM = """-----BEGIN PUBLIC KEY-----
MIIBojANBgkqhkiG9w0BAQEFAAOCAY8AMIIBigKCAYEAuvdPaReF7QFyERVs8TGd
i5G9tI/0tTzxOAAi5AVyL4cRCzTOFN2qLXXFqKPLmy6gF4FuqH4Ht07JrZtmgHms
3ckPlkNUV1IKOlZ5tMkqmPqL4ZgG4lUuy3JwuoZQ4tuOWC3vZipfis1cq2/5dYED
n16RMRwnlewDubYK61wlN0d5g2j2FrK0M6FHhjuOuk3/qyclOzLkYRLH3aARjHRL
4BqOoZR/gj698jUMhc+QsUXtqTo2TBQgB4lunad+qoOfg9OfOWvNX2KRTrZgDUkY
VfoHk5reYmqY7KKFBzV0ybuFSeHJn7Jfrh6PYMJTtMLzoBH1zmpgFJBpW7xViHB+
Ckre9k6TtoF72egc59WsPzxsnA4ajvspmvyeEFx+NXNMWj1qPB/YRFegZ/zcPC6P
Ti6vMhIoHsOKhmBCv4Kl8T8PQUDmsO7dt4Z/sr6k7mZPhaSaAoj8gJzC+he9iXYo
i06LsihNNJS9SRb3Kg0Q7Isx69++xtU3cdtqe2fCAWIBAgMBAAE=
-----END PUBLIC KEY-----"""


def _run_cmd(cmd: str, timeout: float = 3.0) -> str:
    """Run shell command quietly with strict timeout, hidden window, and closed stdin."""
    try:
        kwargs: Dict[str, Any] = {
            "shell": True,
            "stdin": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
            "timeout": timeout,
        }
        if platform.system() == "Windows" and hasattr(subprocess, "CREATE_NO_WINDOW"):
            kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
        out = subprocess.check_output(cmd, **kwargs)
        return out.decode("utf-8", errors="ignore").strip()
    except Exception:
        return ""


def _get_windows_machine_guid() -> str:
    """Read Windows Cryptography MachineGuid directly from registry (<1ms, never hangs)."""
    if platform.system() != "Windows":
        return ""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography") as key:
            val, _ = winreg.QueryValueEx(key, "MachineGuid")
            if val:
                return str(val).strip().upper()
    except Exception:
        pass
    return ""


def _fetch_windows_hardware_batch() -> Dict[str, str]:
    """Query UUID, BaseBoard, BIOS, and DiskDrive in a single fast PowerShell invocation."""
    if platform.system() != "Windows":
        return {}
    ps_script = (
        "$u = (Get-CimInstance -ClassName Win32_ComputerSystemProduct -ErrorAction SilentlyContinue).UUID; "
        "if (-not $u) { $u = (Get-ItemProperty -Path 'HKLM:\\SOFTWARE\\Microsoft\\Cryptography' -ErrorAction SilentlyContinue).MachineGuid }; "
        "$m = (Get-CimInstance -ClassName Win32_BaseBoard -ErrorAction SilentlyContinue).SerialNumber; "
        "$b = (Get-CimInstance -ClassName Win32_BIOS -ErrorAction SilentlyContinue).SerialNumber; "
        "$d = ((Get-CimInstance -ClassName Win32_DiskDrive -ErrorAction SilentlyContinue).SerialNumber | Where-Object { $_ } | Sort-Object) -join ','; "
        "if (-not $d) { $d = ((Get-PhysicalDisk -ErrorAction SilentlyContinue).SerialNumber | Where-Object { $_ } | Sort-Object) -join ',' }; "
        "[PSCustomObject]@{ UUID = $u; MB = $m; BIOS = $b; DISK = $d } | ConvertTo-Json -Compress"
    )
    encoded = base64.b64encode(ps_script.encode("utf-16le")).decode("ascii")
    raw_out = _run_cmd(f"powershell -NoProfile -NonInteractive -EncodedCommand {encoded}", timeout=12.0)
    if raw_out:
        try:
            parsed = json.loads(raw_out)
            if isinstance(parsed, dict):
                return {k: str(v).strip() for k, v in parsed.items() if v is not None and str(v).strip()}
        except Exception:
            pass
    return {}


def ensure_ed25519_keys() -> Tuple[str, str]:
    """Ensure local Ed25519 private and public PEM keys exist."""
    if os.path.exists(ED25519_PRIVATE_KEY_PEM) and os.path.exists(ED25519_PUBLIC_KEY_PEM):
        with open(ED25519_PRIVATE_KEY_PEM, "r", encoding="utf-8") as f:
            priv_pem = f.read()
        with open(ED25519_PUBLIC_KEY_PEM, "r", encoding="utf-8") as f:
            pub_pem = f.read()
        return priv_pem, pub_pem

    private_key = ed25519.Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    priv_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("utf-8")

    pub_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")

    with open(ED25519_PRIVATE_KEY_PEM, "w", encoding="utf-8") as f:
        f.write(priv_pem)

    with open(ED25519_PUBLIC_KEY_PEM, "w", encoding="utf-8") as f:
        f.write(pub_pem)

    return priv_pem, pub_pem


def _parse_ed25519_public_bytes(raw_bytes: bytes) -> Optional[ed25519.Ed25519PublicKey]:
    """Parse an Ed25519 public key from PEM or raw/urlsafe Base64."""
    try:
        if raw_bytes.lstrip().startswith(b"-----BEGIN"):
            pub = serialization.load_pem_public_key(raw_bytes)
            return pub if isinstance(pub, ed25519.Ed25519PublicKey) else None
        encoded = "".join(raw_bytes.decode("ascii").split()).rstrip("=")
        padded = encoded + ("=" * ((4 - len(encoded) % 4) % 4))
        raw_key = base64.urlsafe_b64decode(padded.encode("ascii"))
        if len(raw_key) == 32:
            return ed25519.Ed25519PublicKey.from_public_bytes(raw_key)
    except Exception:
        pass
    return None


def _is_dev_debug_enabled() -> bool:
    """Enable detailed non-secret verification diagnostics in dev mode or when LICENSE_DEBUG is set."""
    if os.environ.get("LICENSE_DEBUG", "").strip().lower() in ("1", "true", "yes"):
        return True
    if os.environ.get("FLASK_DEBUG", "").strip().lower() in ("1", "true", "yes"):
        return True
    return not getattr(sys, "frozen", False)


def _ed25519_pub_fingerprint(pub: ed25519.Ed25519PublicKey) -> Dict[str, str]:
    """Return raw Base64URL and truncated SHA-256 fingerprint for an Ed25519 public key."""
    raw = pub.public_bytes_raw()
    return {
        "b64": base64.urlsafe_b64encode(raw).decode("ascii").rstrip("="),
        "sha256": hashlib.sha256(raw).hexdigest().upper()[:16],
    }


def _decode_base64_flex(encoded_str: str) -> bytes:
    """Decode Base64 or Base64URL safely, restoring missing '=' padding."""
    compact = "".join(encoded_str.split()).rstrip("=")
    if not compact:
        raise ValueError("Empty Base64 input")
    padded = compact + ("=" * ((4 - len(compact) % 4) % 4))
    if "-" in compact or "_" in compact:
        return base64.urlsafe_b64decode(padded.encode("ascii"))
    try:
        return base64.b64decode(padded.encode("ascii"), validate=True)
    except Exception:
        return base64.urlsafe_b64decode(padded.encode("ascii"))


def load_ed25519_public_keys() -> List[ed25519.Ed25519PublicKey]:
    """Load all trusted Ed25519 public keys from env, bundled/local PEM files, or embedded constants."""
    keys: List[ed25519.Ed25519PublicKey] = []
    seen_raw = set()

    def _add_pub(pub: Optional[ed25519.Ed25519PublicKey]) -> None:
        if pub is not None:
            raw = pub.public_bytes_raw()
            if raw not in seen_raw:
                seen_raw.add(raw)
                keys.append(pub)

    candidate_paths = [
        os.environ.get("PROMETRIX_PUBLIC_KEY_FILE"),
        os.environ.get("LICENSE_PUBLIC_KEY_FILE"),
        os.environ.get("LMS_LICENSE_PUBLIC_KEY_FILE"),
        os.environ.get("TOOLCRIB_LICENSE_PUBLIC_KEY_FILE"),
        ED25519_PUBLIC_KEY_PEM,
    ]
    if getattr(sys, "frozen", False):
        exe_dir = os.path.dirname(sys.executable)
        candidate_paths.append(os.path.join(exe_dir, "ed25519_public_key.pem"))
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            candidate_paths.append(os.path.join(meipass, "ed25519_public_key.pem"))

    for env_path in candidate_paths:
        if env_path and os.path.isfile(env_path):
            try:
                with open(env_path, "rb") as f:
                    _add_pub(_parse_ed25519_public_bytes(f.read()))
            except Exception:
                pass

    for pub_var in (
        "PROMETRIX_PUBLIC_KEY",
        "LICENSE_PUBLIC_KEY",
        "ADMIN_LICENSE_PUBLIC_KEY",
        "LMS_LICENSE_PUBLIC_KEY",
        "TOOLCRIB_LICENSE_PUBLIC_KEY",
    ):
        env_pub = os.environ.get(pub_var)
        if env_pub:
            _add_pub(_parse_ed25519_public_bytes(env_pub.encode("ascii", errors="ignore")))

    for priv_var in (
        "PROMETRIX_PRIVATE_KEY",
        "LICENSE_PRIVATE_KEY",
        "ADMIN_LICENSE_PRIVATE_KEY",
        "LMS_LICENSE_PRIVATE_KEY",
        "TOOLCRIB_LICENSE_PRIVATE_KEY",
    ):
        env_priv = os.environ.get(priv_var)
        if env_priv:
            try:
                seed = _decode_base64_flex(env_priv)
                if len(seed) == 32:
                    _add_pub(ed25519.Ed25519PrivateKey.from_private_bytes(seed).public_key())
            except Exception:
                pass

    if os.path.isfile(ED25519_PRIVATE_KEY_PEM):
        try:
            with open(ED25519_PRIVATE_KEY_PEM, "rb") as f:
                loaded_priv = serialization.load_pem_private_key(f.read(), password=None)
                if isinstance(loaded_priv, ed25519.Ed25519PrivateKey):
                    _add_pub(loaded_priv.public_key())
        except Exception:
            pass

    _add_pub(_parse_ed25519_public_bytes(PROMETRIX_ED25519_PUBLIC_KEY_B64.encode("ascii")))
    _add_pub(_parse_ed25519_public_bytes(TOOLCRIB_ED25519_PUBLIC_KEY_B64.encode("ascii")))
    _add_pub(_parse_ed25519_public_bytes(ADMIN_LMS_PUBLIC_KEY_DIRECT_B64.encode("ascii")))
    _add_pub(_parse_ed25519_public_bytes(EMBEDDED_ED25519_PUBLIC_KEY_B64.encode("ascii")))
    return keys


def load_ed25519_private_key() -> ed25519.Ed25519PrivateKey:
    """Load Ed25519 private key from env seed or local ed25519_private_key.pem."""
    for priv_var in (
        "PROMETRIX_PRIVATE_KEY",
        "LICENSE_PRIVATE_KEY",
        "ADMIN_LICENSE_PRIVATE_KEY",
        "LMS_LICENSE_PRIVATE_KEY",
        "TOOLCRIB_LICENSE_PRIVATE_KEY",
    ):
        env_priv = (os.environ.get(priv_var) or "").strip()
        if env_priv:
            priv_clean = "".join(env_priv.split()).rstrip("=")
            priv_padded = priv_clean + ("=" * ((4 - len(priv_clean) % 4) % 4))
            seed = base64.urlsafe_b64decode(priv_padded.encode("ascii"))
            if len(seed) == 32:
                return ed25519.Ed25519PrivateKey.from_private_bytes(seed)

    ensure_ed25519_keys()
    with open(ED25519_PRIVATE_KEY_PEM, "rb") as f:
        priv = serialization.load_pem_private_key(f.read(), password=None)
    if not isinstance(priv, ed25519.Ed25519PrivateKey):
        raise ValueError("ed25519_private_key.pem does not contain an Ed25519 private key")
    return priv


def _parse_rsa_public_bytes(raw_bytes: bytes) -> Optional[rsa.RSAPublicKey]:
    """Parse an RSA public key (or derive it from a PEM RSA private key)."""
    try:
        stripped = raw_bytes.lstrip()
        if b"PRIVATE KEY" in stripped[:64]:
            priv = serialization.load_pem_private_key(raw_bytes, password=None)
            if isinstance(priv, rsa.RSAPrivateKey):
                return priv.public_key()
            return None
        if stripped.startswith(b"-----BEGIN"):
            pub = serialization.load_pem_public_key(raw_bytes)
            return pub if isinstance(pub, rsa.RSAPublicKey) else None
    except Exception:
        pass
    return None


def load_rsa_public_keys() -> List[rsa.RSAPublicKey]:
    """Load all trusted RSA-2048/3072 public keys from env, files, or embedded fallback."""
    keys: List[rsa.RSAPublicKey] = []
    seen_der = set()

    def _add_rsa(pub: Optional[rsa.RSAPublicKey]) -> None:
        if pub is not None:
            der = pub.public_bytes(
                encoding=serialization.Encoding.DER,
                format=serialization.PublicFormat.SubjectPublicKeyInfo,
            )
            if der not in seen_der:
                seen_der.add(der)
                keys.append(pub)

    for env_path in (
        os.environ.get("TOOLCRIB_LICENSE_PUBLIC_KEY_FILE"),
        os.environ.get("LMS_LICENSE_PUBLIC_KEY_FILE"),
        RSA_PUBLIC_KEY_PEM,
        RSA_PRIVATE_KEY_PEM,
    ):
        if env_path and os.path.isfile(env_path):
            try:
                with open(env_path, "rb") as f:
                    _add_rsa(_parse_rsa_public_bytes(f.read()))
            except Exception:
                pass

    for env_var in (
        "TOOLCRIB_LICENSE_PUBLIC_KEY",
        "LMS_LICENSE_PUBLIC_KEY",
        "ADMIN_LICENSE_PUBLIC_KEY",
        "TOOLCRIB_LICENSE_PRIVATE_KEY",
        "LMS_LICENSE_PRIVATE_KEY",
        "ADMIN_LICENSE_PRIVATE_KEY",
    ):
        val = (os.environ.get(env_var) or "").strip()
        if val and "-----BEGIN" in val:
            _add_rsa(_parse_rsa_public_bytes(val.encode("utf-8", errors="ignore")))

    _add_rsa(_parse_rsa_public_bytes(EMBEDDED_LMS_RSA_PUBLIC_KEY_PEM.encode("utf-8")))
    return keys


def get_mac_address() -> str:
    """Get primary raw 12-hex uppercase MAC address matching client_license.py (first non-zero AF_LINK)."""
    try:
        import psutil
        for interface, addrs in psutil.net_if_addrs().items():
            for addr in addrs:
                if hasattr(psutil, "AF_LINK") and addr.family == psutil.AF_LINK and addr.address:
                    mac = addr.address.replace("-", "").replace(":", "").upper()
                    if mac and mac != "000000000000" and len(mac) == 12:
                        return mac
    except Exception:
        pass

    mac_num = uuid.getnode()
    return f"{mac_num:012X}"


def get_all_mac_addresses() -> Tuple[str, List[str]]:
    """Gather primary MAC (per client_license.py) and all host NIC MAC addresses."""
    mac_list: List[str] = []
    preferred_mac: Optional[str] = None

    try:
        import psutil
        for name, addrs in psutil.net_if_addrs().items():
            for addr in addrs:
                if hasattr(psutil, "AF_LINK") and addr.family == psutil.AF_LINK and addr.address:
                    clean = addr.address.replace("-", "").replace(":", "").upper()
                    if clean and clean != "000000000000" and len(clean) == 12:
                        if preferred_mac is None:
                            preferred_mac = clean
                        formatted = ":".join(clean[i:i + 2] for i in range(0, 12, 2))
                        if formatted not in mac_list:
                            mac_list.append(formatted)
    except Exception:
        pass

    if not preferred_mac:
        preferred_mac = f"{uuid.getnode():012X}"
        formatted = ":".join(preferred_mac[i:i + 2] for i in range(0, 12, 2))
        if formatted not in mac_list:
            mac_list.append(formatted)

    return preferred_mac, mac_list


def _default_raw_mac() -> str:
    """Return 12-char uppercase host MAC identifier matching client_license.py."""
    clean = get_mac_address().replace(":", "").replace("-", "").upper()
    return clean if len(clean) == 12 else "000000000000"


def get_system_uuid(batch: Optional[Dict[str, str]] = None) -> str:
    """Get System UUID from WMI/CIM or WMIC matching client_license.py."""
    if batch and batch.get("UUID"):
        return batch["UUID"].strip()
    if platform.system() == "Windows" and batch is None:
        val = _run_cmd("powershell -NoProfile -NonInteractive -Command \"(Get-CimInstance -ClassName Win32_ComputerSystemProduct).UUID\"")
        if val:
            return val.strip()
        val = _run_cmd("wmic csproduct get uuid")
        lines = [l.strip() for l in val.splitlines() if l.strip() and "UUID" not in l]
        if lines:
            return lines[0]
    return "UNKNOWN_UUID"


def get_motherboard_serial(batch: Optional[Dict[str, str]] = None) -> str:
    """Get Motherboard Serial Number matching client_license.py."""
    if batch and batch.get("MB"):
        return batch["MB"].strip()
    if platform.system() == "Windows" and batch is None:
        val = _run_cmd("powershell -NoProfile -NonInteractive -Command \"(Get-CimInstance -ClassName Win32_BaseBoard).SerialNumber\"")
        if val:
            return val.strip()
        val = _run_cmd("wmic baseboard get serialnumber")
        lines = [l.strip() for l in val.splitlines() if l.strip() and "SerialNumber" not in l]
        if lines:
            return lines[0]
    return "UNKNOWN_MB"


def get_bios_serial(batch: Optional[Dict[str, str]] = None) -> str:
    """Get BIOS Serial Number matching client_license.py."""
    if batch and batch.get("BIOS"):
        return batch["BIOS"].strip()
    if platform.system() == "Windows" and batch is None:
        val = _run_cmd("powershell -NoProfile -NonInteractive -Command \"(Get-CimInstance -ClassName Win32_BIOS).SerialNumber\"")
        if val:
            return val.strip()
        val = _run_cmd("wmic bios get serialnumber")
        lines = [l.strip() for l in val.splitlines() if l.strip() and "SerialNumber" not in l]
        if lines:
            return lines[0]
    return "UNKNOWN_BIOS"


def format_disk_serial_40char(serial: str) -> str:
    """Format NVMe/SCSI disk serial to 40-character 8-block format matching standard admin portals."""
    if not serial:
        return f"0000_0000_0000_0001_DISK_{_default_raw_mac()}."

    parts = [s.strip() for s in serial.split(",") if s.strip()]
    formatted_parts = []
    for part in parts:
        clean = part.strip()
        has_dot = clean.endswith(".")
        body = clean[:-1] if has_dot else clean
        tokens = [t for t in body.split("_") if t]

        if len(tokens) == 4:
            formatted_parts.append(f"0000_0000_0000_0001_{'_'.join(tokens)}.")
        elif len(tokens) == 8:
            formatted_parts.append(f"{'_'.join(tokens)}.")
        else:
            hex_only = "".join(c for c in body if c.isalnum()).upper()
            if len(hex_only) == 16:
                blocks = [hex_only[i:i+4] for i in range(0, 16, 4)]
                formatted_parts.append(f"0000_0000_0000_0001_{'_'.join(blocks)}.")
            elif len(hex_only) == 32:
                blocks = [hex_only[i:i+4] for i in range(0, 32, 4)]
                formatted_parts.append(f"{'_'.join(blocks)}.")
            else:
                formatted_parts.append(clean)

    return ",".join(formatted_parts) if formatted_parts else f"0000_0000_0000_0001_DISK_{_default_raw_mac()}."


def get_disk_serials(batch: Optional[Dict[str, str]] = None) -> str:
    """Get Physical Disk Serials matching client_license.py."""
    raw_serial = ""
    if batch and batch.get("DISK"):
        serials = sorted([s.strip() for s in batch["DISK"].split(",") if s.strip()])
        raw_serial = ",".join(serials)
    elif batch is None and platform.system() == "Windows":
        val = _run_cmd("powershell -NoProfile -NonInteractive -Command \"(Get-CimInstance -ClassName Win32_DiskDrive).SerialNumber\"")
        if val:
            serials = sorted([s.strip() for s in val.splitlines() if s.strip()])
            raw_serial = ",".join(serials)

    return raw_serial or "UNKNOWN_DISK"


def generate_fingerprint(mac: str, uuid_str: str, mb_serial: str, bios_serial: str, disk_serials: str) -> str:
    """Compute 64-char SHA-256 machine fingerprint matching client_license.py / C# Client.cs logic."""
    raw_str = (
        f"{re.sub(r'[^0-9a-fA-F]', '', mac).upper()}|"
        f"{uuid_str.strip().upper()}|"
        f"{mb_serial.strip().upper()}|"
        f"{bios_serial.strip().upper()}|"
        f"{disk_serials.strip().upper()}"
    )
    return hashlib.sha256(raw_str.encode("utf-8")).hexdigest().upper()


def compute_sha256_fingerprint(mac: str, uuid_str: str, mb_serial: str, bios_serial: str, disk_serials: str) -> str:
    """Alias for generate_fingerprint for backward compatibility."""
    return generate_fingerprint(mac, uuid_str, mb_serial, bios_serial, disk_serials)


_CACHED_MACHINE_INFO: Optional[Dict[str, Any]] = None


def get_machine_info(force_refresh: bool = False) -> Dict[str, Any]:
    """Gather complete hardware information and SHA-256 fingerprint matching client_license.py."""
    global _CACHED_MACHINE_INFO
    if _CACHED_MACHINE_INFO is not None and not force_refresh:
        return _CACHED_MACHINE_INFO

    primary_mac, all_macs = get_all_mac_addresses()
    batch = _fetch_windows_hardware_batch()
    sys_uuid = get_system_uuid(batch)
    mb = get_motherboard_serial(batch)
    bios = get_bios_serial(batch)
    disk = get_disk_serials(batch)
    formatted_disk = format_disk_serial_40char(disk) if batch.get("DISK") else "UNKNOWN_DISK"
    fingerprint = generate_fingerprint(primary_mac, sys_uuid, mb, bios, disk)

    info = {
        "MacAddress": primary_mac,
        "RawMac": primary_mac,
        "AllMacs": all_macs,
        "SystemUuid": sys_uuid,
        "MotherboardSerial": mb,
        "BiosSerial": bios,
        "DiskSerial": disk,
        "RawDiskSerial": batch.get("DISK", "") or disk,
        "FormattedDiskSerial": formatted_disk,
        "MachineGuid": _get_windows_machine_guid(),
        "Sha256Checksum": fingerprint,
        "Fingerprint": fingerprint
    }
    # Only cache permanently once real hardware batch succeeded (avoid caching transient boot fallbacks)
    if batch or platform.system() != "Windows":
        _CACHED_MACHINE_INFO = info
    return info


def generate_machine_request_text(info: Dict[str, Any] = None) -> str:
    """Generate machine_request.txt JSON matching client_license.py --request."""
    if not info:
        info = get_machine_info()

    req_payload = {
        "MacAddress": info.get("RawMac") or re.sub(r"[^0-9a-fA-F]", "", str(info.get("MacAddress", ""))).upper(),
        "SystemUuid": info.get("SystemUuid", ""),
        "MotherboardSerial": info.get("MotherboardSerial", ""),
        "BiosSerial": info.get("BiosSerial", ""),
        "DiskSerial": info.get("DiskSerial", ""),
        "Fingerprint": info.get("Fingerprint") or info.get("Sha256Checksum", ""),
    }
    return json.dumps(req_payload, indent=2) + "\n"


PORTABLE_SENTINELS = {"", "N/A", "NA", "NONE", "NULL", "*", "ANY", "PORTABLE", "FLOATING", "UNBOUND"}


def _compute_license_id(license_data: Dict[str, Any], signature_b64: str) -> str:
    """Resolve LicenseId from payload or derive a deterministic portable ID from signature."""
    explicit_id = str(license_data.get("LicenseId") or license_data.get("license_id") or "").strip()
    if explicit_id:
        return explicit_id
    sig_digest = hashlib.sha256(signature_b64.encode("utf-8")).hexdigest()[:12].upper()
    return f"PORTABLE-{sig_digest}"


def _is_truthy(val: Any) -> bool:
    if isinstance(val, bool):
        return val
    if isinstance(val, (int, float)):
        return val != 0
    return str(val or "").strip().lower() in ("1", "true", "yes", "y", "portable", "floating", "unbound")


def _is_portable_license(
    license_data: Dict[str, Any],
    fingerprint: str,
    target_mac: str,
    hw_info: Dict[str, str],
) -> bool:
    """Determine whether a license permits dynamic activation on any host."""
    if _is_truthy(license_data.get("StrictHostBinding") or license_data.get("strict_host_binding")):
        return False

    for flag_key in ("Portable", "portable", "Floating", "floating", "AllowAnyHost", "allow_any_host", "Unbound", "unbound"):
        if _is_truthy(license_data.get(flag_key)):
            return True

    lic_type = str(license_data.get("LicenseType") or license_data.get("license_type") or license_data.get("Type") or "").strip().upper()
    if lic_type in ("PORTABLE", "FLOATING", "UNBOUND", "ANY", "TEAM", "MULTI"):
        return True

    if fingerprint.strip().upper() in PORTABLE_SENTINELS:
        return True

    clean_mac = target_mac.replace("-", ":").replace(" ", "").upper()
    if clean_mac in PORTABLE_SENTINELS and not hw_info:
        return True

    return False


def _parse_utc_expiry(expiry_raw: Any) -> datetime:
    """Parse Expiry ISO-8601 or YYYY-MM-DD value into a timezone-aware UTC datetime."""
    raw = str(expiry_raw).strip()
    if raw.endswith(("Z", "z")):
        dt = datetime.fromisoformat(raw[:-1] + "+00:00")
    elif "T" in raw:
        dt = datetime.fromisoformat(raw)
    else:
        dt = datetime.strptime(raw.split()[0], "%Y-%m-%d")
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _format_colon_mac(mac_val: str) -> str:
    clean_hex = re.sub(r"[^0-9a-fA-F]", "", str(mac_val or "")).upper()
    if len(clean_hex) == 12:
        return ":".join(clean_hex[i:i + 2] for i in range(0, 12, 2))
    return str(mac_val or "").strip().upper() or "00:00:00:00:00:00"


def _save_local_device_registration(license_id: str, machine: Dict[str, Any], details: Dict[str, Any]) -> str:
    """Persist host device fingerprint registration in persistent user directory for offline PCs."""
    act_ts = datetime.now(timezone.utc).isoformat()
    reg_path = os.path.join(get_persistent_license_dir(), "device_registration.json")
    record = {
        "license_id": license_id,
        "device_name": socket.gethostname(),
        "mac_address": _format_colon_mac(machine.get("MacAddress", "")),
        "raw_mac": machine.get("RawMac") or machine.get("MacAddress", ""),
        "fingerprint": machine.get("Fingerprint", ""),
        "system_uuid": machine.get("SystemUuid", ""),
        "portable": bool(details.get("portable", False)),
        "status": "ACTIVE",
        "activation_date": act_ts,
    }
    try:
        os.makedirs(os.path.dirname(reg_path), exist_ok=True)
        with open(reg_path, "w", encoding="utf-8") as rf:
            json.dump(record, rf, indent=2)
    except Exception as e:
        logger.warning(f"Local device registration note: {e}")
    return act_ts


def verify_license_data(
    license_str_or_dict: Any,
    register_in_db: bool = False,
    license_file_path: Optional[str] = None,
) -> Tuple[bool, str, Dict[str, Any]]:
    """
    Verify Ed25519 or RSA-SHA256 license key, validate UTC Expiry, and dynamically
    register/verify this host in PostgreSQL LMS_schema or local portable storage.
    Returns: (is_valid, status_message, verification_details)
    """
    details = {
        "license_id": None,
        "product": "3D Model Viewer",
        "company_name": "CMTI",
        "contact_number": "+917259250838",
        "email_id": "radhachandu2001@gmail.com",
        "company_address": "Doddabidrekallu nagasandrapost bangalore",
        "target_mac": "N/A",
        "issued_date": "N/A",
        "expiry": "N/A",
        "days_remaining": None,
        "fingerprint": "N/A",
        "sha256_checksum": "N/A",
        "signature_valid": False,
        "signature_algorithm": None,
        "target_mac_match": False,
        "fingerprint_match": False,
        "expiration_valid": False,
        "device_registered": False,
        "device_name": None,
        "registered_mac": None,
        "activation_date": None,
        "active_seats": 0,
        "seat_limit": 1,
        "portable": False,
        "is_unlocked": False,
        "db_synced": False,
    }

    try:
        raw_str = license_str_or_dict
        raw_compact_b64 = ""
        if isinstance(raw_str, dict):
            license_data = raw_str
            raw_compact_b64 = base64.b64encode(json.dumps(license_data, indent=2).encode("utf-8")).decode("utf-8")
        elif isinstance(raw_str, str):
            clean_str = raw_str.strip()
            if clean_str.startswith("{"):
                license_data = json.loads(clean_str)
                raw_compact_b64 = base64.b64encode(clean_str.encode("utf-8")).decode("utf-8")
            else:
                raw_compact_b64 = clean_str
                try:
                    decoded_bytes = _decode_base64_flex(clean_str)
                    license_data = json.loads(decoded_bytes.decode("utf-8"))
                except Exception:
                    license_data = json.loads(clean_str)
        else:
            return False, "Invalid license key format", details

        if not isinstance(license_data, dict):
            return False, "Invalid license key format: JSON object expected", details

        signature_b64 = str(license_data.get("Signature") or license_data.get("signature") or "").strip()
        if not signature_b64:
            return False, "Missing cryptographic signature in license key", details

        license_id = _compute_license_id(license_data, signature_b64)
        fingerprint_raw = str(license_data.get("Fingerprint") or license_data.get("Sha256Checksum") or license_data.get("fingerprint") or "").strip().upper()
        fingerprint = fingerprint_raw if fingerprint_raw not in PORTABLE_SENTINELS else ""
        target_mac_raw = str(
            license_data.get("MacAddress")
            or license_data.get("mac_address")
            or license_data.get("Mac")
            or license_data.get("TargetMac")
            or license_data.get("RegisteredHost")
            or license_data.get("Registered Host / MAC")
            or ""
        ).strip().upper()
        target_mac = target_mac_raw if target_mac_raw not in PORTABLE_SENTINELS else ""
        product = str(license_data.get("Product") or license_data.get("Project") or license_data.get("project") or "3D Model Viewer").strip()
        expiry_raw = license_data.get("Expiry") if "Expiry" in license_data else license_data.get("expiry")
        expiry_str = str(expiry_raw).strip() if expiry_raw is not None else ""
        company = license_data.get("CompanyName") or license_data.get("Customer") or license_data.get("company") or "CMTI"
        contact = license_data.get("ContactNumber", "+917259250838")
        email = license_data.get("EmailId", "radhachandu2001@gmail.com")
        address = license_data.get("CompanyAddress", "Doddabidrekallu nagasandrapost bangalore")
        issued_date = license_data.get("IssuedDate", "2026-10-28 00:00:00 UTC")

        details["license_id"] = license_id
        details["company_name"] = company
        details["product"] = product
        details["contact_number"] = contact
        details["email_id"] = email
        details["company_address"] = address
        details["target_mac"] = target_mac or "N/A"
        details["issued_date"] = issued_date
        details["expiry"] = expiry_str or "Perpetual"
        details["fingerprint"] = fingerprint or "N/A"
        details["sha256_checksum"] = fingerprint or "N/A"

        if fingerprint and (len(fingerprint) != 64 or not re.fullmatch(r"[0-9A-F]{64}", fingerprint)):
            return False, "Invalid license format: Fingerprint must be 64 hexadecimal SHA-256 characters", details
        if "Product" in license_data and "Project" in license_data:
            return False, "Invalid license format: Use Product or Project, not both", details

        # Verify internal hardware-field consistency when hardware fields are embedded
        hardware_fields = ("MacAddress", "SystemUuid", "MotherboardSerial", "BiosSerial", "DiskSerial")
        other_hw = ("SystemUuid", "MotherboardSerial", "BiosSerial", "DiskSerial")
        supplied_hw = [f for f in hardware_fields if f in license_data]
        if any(f in license_data for f in other_hw) and len(supplied_hw) != len(hardware_fields):
            missing_fields = [f for f in hardware_fields if f not in license_data]
            return False, f"Invalid license format: Missing hardware fields: {', '.join(missing_fields)}", details
        hw_info: Dict[str, str] = {}
        if len(supplied_hw) == len(hardware_fields):
            hw_vals = [str(license_data[f]).strip() for f in hardware_fields]
            if not all(hw_vals):
                return False, "Invalid license format: Embedded hardware parameters cannot be empty", details
            hw_info = {f: str(license_data[f]).strip() for f in hardware_fields}
            if fingerprint:
                raw_mac_clean = re.sub(r"[^0-9a-fA-F]", "", hw_vals[0]).upper()
                colon_mac = ":".join(raw_mac_clean[i:i+2] for i in range(0, 12, 2)) if len(raw_mac_clean) == 12 else hw_vals[0].upper()
                fp_raw = compute_sha256_fingerprint(raw_mac_clean or hw_vals[0], hw_vals[1], hw_vals[2], hw_vals[3], hw_vals[4])
                fp_colon = compute_sha256_fingerprint(colon_mac, hw_vals[1], hw_vals[2], hw_vals[3], hw_vals[4])
                if fingerprint not in (fp_raw, fp_colon):
                    return False, "License fingerprint does not match its embedded hardware parameters", details

        # 1. Decode and verify cryptographic signature (supports both Ed25519 & RSA-SHA256)
        try:
            signature_bytes = _decode_base64_flex(signature_b64)
        except Exception:
            return False, "Invalid Base64URL signature encoding", details

        signed_claims = {k: v for k, v in license_data.items() if k not in ("Signature", "signature")}
        sig_verified = False

        if len(signature_bytes) == 64:
            # Ed25519 signature: canonical JSON preserving exact values (including whitespace) + fallbacks
            primary_canonical = json.dumps(signed_claims, sort_keys=True, separators=(",", ":")).encode("utf-8")
            ed_candidate_msgs = [
                primary_canonical,
                json.dumps(signed_claims, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"),
                json.dumps(signed_claims, separators=(",", ":"), ensure_ascii=False).encode("utf-8"),
                json.dumps(signed_claims, separators=(",", ":")).encode("utf-8"),
                json.dumps(signed_claims, sort_keys=True).encode("utf-8"),
            ]
            if fingerprint:
                ed_candidate_msgs.append(f"{license_id}|{fingerprint}|{product}|{expiry_str}".encode("utf-8"))

            for proj_key in ("Project", "Product"):
                if proj_key in signed_claims and isinstance(signed_claims[proj_key], str):
                    trimmed = signed_claims[proj_key].strip()
                    if trimmed != signed_claims[proj_key]:
                        trimmed_claims = {**signed_claims, proj_key: trimmed}
                        ed_candidate_msgs.append(json.dumps(trimmed_claims, sort_keys=True, separators=(",", ":")).encode("utf-8"))
                        ed_candidate_msgs.append(json.dumps(trimmed_claims, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))

            core_ed = {
                k: v
                for k, v in license_data.items()
                if k in ("LicenseId", "Fingerprint", "Product", "Project", "Expiry", *hardware_fields)
            }
            if core_ed and core_ed != signed_claims:
                ed_candidate_msgs.append(json.dumps(core_ed, sort_keys=True, separators=(",", ":")).encode("utf-8"))
                ed_candidate_msgs.append(json.dumps(core_ed, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
                if "Project" in core_ed and isinstance(core_ed["Project"], str) and core_ed["Project"] != core_ed["Project"].strip():
                    trimmed_core = {**core_ed, "Project": core_ed["Project"].strip()}
                    ed_candidate_msgs.append(json.dumps(trimmed_core, sort_keys=True, separators=(",", ":")).encode("utf-8"))

            # Deduplicate candidate messages preserving order
            deduped_msgs: List[bytes] = []
            seen_msgs = set()
            for m in ed_candidate_msgs:
                if m not in seen_msgs:
                    seen_msgs.add(m)
                    deduped_msgs.append(m)

            ed_pubs = load_ed25519_public_keys()
            tested_key_fps = [_ed25519_pub_fingerprint(k) for k in ed_pubs]

            for ed_pub in ed_pubs:
                if sig_verified:
                    break
                for msg_bytes in deduped_msgs:
                    try:
                        ed_pub.verify(signature_bytes, msg_bytes)
                        sig_verified = True
                        details["signature_algorithm"] = "Ed25519"
                        break
                    except Exception:
                        pass

            if not sig_verified:
                details["signature_valid"] = False
                if _is_dev_debug_enabled():
                    primary_str = primary_canonical.decode("utf-8", errors="replace")
                    logger.warning(
                        "[LicenseVerify DEBUG] Ed25519 verification failed | canonical_bytes=%r | canonical_sha256=%s | sig_len=%d | tested_keys=%s",
                        primary_canonical,
                        hashlib.sha256(primary_canonical).hexdigest().upper(),
                        len(signature_bytes),
                        tested_key_fps,
                    )
                    details["debug_info"] = {
                        "canonical_payload": primary_str,
                        "canonical_sha256": hashlib.sha256(primary_canonical).hexdigest().upper(),
                        "tested_public_keys": tested_key_fps,
                        "signature_len_bytes": len(signature_bytes),
                    }
                return False, "Ed25519 signature verification failed (license tampered or issuer public key does not match)", details
        elif len(signature_bytes) >= 128:
            # RSA-SHA256 signature (supports LMS hardware JSON format & pipe format)
            rsa_candidate_msgs = [
                json.dumps(signed_claims, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"),
                json.dumps(signed_claims, sort_keys=True, separators=(",", ":")).encode("utf-8"),
            ]
            if fingerprint:
                rsa_candidate_msgs.insert(0, f"{license_id}|{fingerprint}|{product}|{expiry_str}".encode("utf-8"))
                rsa_candidate_msgs.insert(1, f"{license_id}|{fingerprint}|{product}|{expiry_raw}".encode("utf-8"))
            if hw_info:
                core_hw = {
                    "LicenseId": license_id,
                    "Fingerprint": fingerprint,
                    "Product": product,
                    "Expiry": expiry_raw,
                    **hw_info,
                }
                rsa_candidate_msgs.insert(0, json.dumps(core_hw, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
                rsa_candidate_msgs.insert(1, json.dumps(core_hw, sort_keys=True, separators=(",", ":")).encode("utf-8"))

            for rsa_pub in load_rsa_public_keys():
                if sig_verified:
                    break
                for msg_bytes in rsa_candidate_msgs:
                    try:
                        rsa_pub.verify(signature_bytes, msg_bytes, padding.PKCS1v15(), hashes.SHA256())
                        sig_verified = True
                        details["signature_algorithm"] = "RSA-SHA256"
                        break
                    except Exception:
                        pass
            if not sig_verified:
                details["signature_valid"] = False
                return False, "RSA signature verification failed (license tampered or issuer public key does not match)", details
        else:
            details["signature_valid"] = False
            return False, f"Invalid signature length ({len(signature_bytes)} bytes): expected Ed25519 (64B) or RSA-SHA256", details

        details["signature_valid"] = True

        # 2. UTC Expiration Check (Expiry must be strictly in the future in UTC)
        if expiry_str:
            expiry_utc = _parse_utc_expiry(expiry_str)
            now_utc = datetime.now(timezone.utc)
            diff = expiry_utc - now_utc
            if diff.total_seconds() <= 0:
                return False, f"License expired on {expiry_utc.strftime('%Y-%m-%d')}", details

            total_days = int(math.ceil(diff.total_seconds() / 86400.0))
            details["days_remaining"] = max(1, total_days)

        details["expiration_valid"] = True

        # 3. Runtime System Fingerprint & Cross-System Portable / PostgreSQL Registration
        machine = get_machine_info()
        current_fp = machine["Fingerprint"].upper()
        current_mac = machine["MacAddress"]
        current_colon_mac = _format_colon_mac(current_mac)
        all_macs = [m.upper().replace("-", ":") for m in machine.get("AllMacs", [current_colon_mac])]
        all_raw_macs = [m.replace(":", "") for m in all_macs]

        clean_target_mac = target_mac.replace("-", ":").replace(" ", "").upper()
        clean_raw_target = clean_target_mac.replace(":", "")

        known_valid_fps = {current_fp}
        uuids_for_fp = [u for u in [machine.get("SystemUuid", ""), machine.get("MachineGuid", "")] if u]
        disks_for_fp = [d for d in [machine.get("DiskSerial", ""), machine.get("RawDiskSerial", ""), machine.get("FormattedDiskSerial", "")] if d]
        mb_val = machine.get("MotherboardSerial", "")
        bios_val = machine.get("BiosSerial", "")
        for m_cand in all_macs + all_raw_macs:
            for u_cand in uuids_for_fp:
                for d_cand in disks_for_fp:
                    known_valid_fps.add(compute_sha256_fingerprint(m_cand, u_cand, mb_val, bios_val, d_cand))

        direct_fp_match = bool(fingerprint and fingerprint in known_valid_fps)
        direct_mac_match = bool(
            (clean_target_mac and (clean_target_mac in all_macs or clean_raw_target in all_raw_macs))
            or (not clean_target_mac and direct_fp_match)
        )

        is_portable = _is_portable_license(license_data, fingerprint, target_mac, hw_info)
        explicit_hw_lock = bool(
            hw_info
            or (clean_target_mac and clean_target_mac not in PORTABLE_SENTINELS)
            or _is_truthy(license_data.get("StrictHostBinding") or license_data.get("strict_host_binding"))
        )
        details["portable"] = is_portable

        db_res = license_db.check_and_register_device_activation(
            {**license_data, "LicenseId": license_id},
            machine,
            raw_compact_b64,
            license_file_path=license_file_path,
            register_device=register_in_db,
        )
        details["active_seats"] = db_res.get("active_seats", 0)
        details["seat_limit"] = db_res.get("seat_limit", 1)
        details["device_name"] = db_res.get("device_name") or socket.gethostname()
        details["registered_mac"] = db_res.get("mac_address") or current_colon_mac
        details["activation_date"] = db_res.get("activation_date")
        details["db_synced"] = bool(db_res.get("db_synced", False))
        if db_res.get("company_name"):
            details["company_name"] = db_res["company_name"]

        if db_res.get("db_available"):
            if not db_res.get("allowed"):
                return False, db_res.get("reason") or "Device authorization denied by LMS database", details

            if (
                explicit_hw_lock
                and not is_portable
                and not (direct_fp_match or direct_mac_match)
                and not db_res.get("found_in_db")
                and int(details["seat_limit"] or 1) <= 1
            ):
                return False, f"Hardware Mismatch: License hardware binding does not match host MAC {current_colon_mac}", details

            details["device_registered"] = bool(db_res.get("registered") or db_res.get("already_registered") or is_portable or not register_in_db)
            details["fingerprint_match"] = True
            details["target_mac_match"] = True
            details["sha256_checksum"] = current_fp
            details["fingerprint"] = fingerprint or current_fp
            details["target_mac"] = clean_target_mac or db_res.get("mac_address") or current_colon_mac
            details["registered_mac"] = db_res.get("mac_address") or current_colon_mac
        else:
            # Offline / Portable standalone .exe mode (PostgreSQL unreachable)
            if is_portable or not explicit_hw_lock:
                details["target_mac_match"] = True
                details["fingerprint_match"] = True
                details["device_registered"] = True
                details["device_name"] = socket.gethostname()
                details["registered_mac"] = current_colon_mac
                details["target_mac"] = current_colon_mac
                details["sha256_checksum"] = current_fp
                details["fingerprint"] = fingerprint or current_fp
                details["active_seats"] = max(1, int(details.get("active_seats") or 0))
                if register_in_db:
                    details["activation_date"] = _save_local_device_registration(license_id, machine, details)
            else:
                details["target_mac_match"] = direct_mac_match
                details["fingerprint_match"] = direct_fp_match
                if not details["fingerprint_match"]:
                    return (
                        False,
                        f"Hardware Mismatch: Host MAC {current_colon_mac} / fingerprint {current_fp[:12]}... does not match license",
                        details,
                    )
                details["device_registered"] = True
                details["sha256_checksum"] = current_fp
                details["registered_mac"] = current_colon_mac

        details["is_unlocked"] = True
        return True, "License is valid and verified", details

    except Exception as e:
        return False, f"License verification error: {str(e)}", details


def save_and_activate_license(license_key_str: str) -> Tuple[bool, str, Dict[str, Any]]:
    """Validate, register this host in PostgreSQL LMS_schema or local storage, and persist active license."""
    clean_str = license_key_str.strip()
    if clean_str.startswith("{"):
        b64_str = base64.b64encode(clean_str.encode("utf-8")).decode("utf-8")
    else:
        b64_str = clean_str

    lic_path = get_license_save_path()
    is_valid, msg, details = verify_license_data(b64_str, register_in_db=True, license_file_path=lic_path)
    if not is_valid:
        return False, msg, details

    # Persist local offline fallback copy without failing PostgreSQL activation
    try:
        os.makedirs(os.path.dirname(lic_path), exist_ok=True)
        with open(lic_path, "w", encoding="utf-8") as f:
            f.write(b64_str)
        if not getattr(sys, 'frozen', False):
            dev_lic = os.path.join(BASE_DIR, "license.lic")
            with open(dev_lic, "w", encoding="utf-8") as df:
                df.write(b64_str)
    except Exception as e:
        logger.warning(f"Local backup license file note: {e}")

    details["is_unlocked"] = True
    if details.get("db_synced"):
        return True, "License verified and device registered in PostgreSQL LMS_schema!", details
    return True, "License verified and device registered locally on this host!", details


def get_current_license_status() -> Dict[str, Any]:
    """Check active license status from PostgreSQL LMS_schema first (falling back to disk only if DB offline)."""
    machine_info = get_machine_info()

    db_lookup = license_db.get_active_license_for_host(machine_info)
    if db_lookup.get("db_available"):
        if not db_lookup.get("found"):
            return {
                "is_unlocked": False,
                "status": "INACTIVE",
                "message": "No active license registered in PostgreSQL LMS_schema for this device.",
                "machine_info": machine_info,
                "db_synced": True,
                "details": None,
            }

        rec = db_lookup["record"] or {}
        key_str = (rec.get("license_key") or "").strip()
        is_valid, msg, details = verify_license_data(key_str, register_in_db=False)
        if is_valid:
            details["db_synced"] = True
            details["device_registered"] = True
            details["device_name"] = rec.get("device_name") or details.get("device_name")
            details["registered_mac"] = rec.get("mac_address") or details.get("registered_mac")
            details["activation_date"] = rec.get("activation_date") or details.get("activation_date")
            if rec.get("company_name"):
                details["company_name"] = rec["company_name"]
        return {
            "is_unlocked": is_valid,
            "status": "ACTIVE" if is_valid else "INVALID",
            "message": msg,
            "machine_info": machine_info,
            "db_synced": True,
            "details": details if is_valid else None,
            "license_key": key_str if is_valid else "",
        }

    # Offline fallback when PostgreSQL is unreachable
    lic_path = get_active_license_path()
    if not os.path.exists(lic_path):
        return {
            "is_unlocked": False,
            "status": "INACTIVE",
            "message": "No license key installed. Machine authorization required.",
            "machine_info": machine_info,
            "db_synced": False,
            "details": None
        }

    try:
        with open(lic_path, "r", encoding="utf-8") as f:
            key_str = f.read().strip()

        is_valid, msg, details = verify_license_data(key_str, register_in_db=False)
        return {
            "is_unlocked": is_valid,
            "status": "ACTIVE" if is_valid else "INVALID",
            "message": msg,
            "machine_info": machine_info,
            "db_synced": False,
            "details": details if is_valid else None,
            "license_key": key_str if is_valid else ""
        }
    except Exception as e:
        return {
            "is_unlocked": False,
            "status": "ERROR",
            "message": f"Error reading license file: {e}",
            "machine_info": machine_info,
            "db_synced": False,
            "details": None
        }


def deactivate_current_license() -> Tuple[bool, str]:
    """Deactivate active license for this host in PostgreSQL LMS_schema and remove local license files."""
    machine_info = get_machine_info()
    db_deactivated = license_db.deactivate_host_licenses(machine_info)

    removed_paths: List[str] = []
    candidate_files = [
        os.path.join(get_persistent_license_dir(), "license.lic"),
        os.path.join(get_persistent_license_dir(), "device_registration.json"),
    ]
    if os.environ.get("APPDATA"):
        candidate_files.extend([
            os.path.join(os.environ["APPDATA"], "3D Model Viewer", "license.lic"),
            os.path.join(os.environ["APPDATA"], "3D Model Viewer", "device_registration.json"),
            os.path.join(os.environ["APPDATA"], "3d-model-viewer", "license.lic"),
        ])
    if not getattr(sys, "frozen", False):
        candidate_files.append(os.path.join(BASE_DIR, "license.lic"))

    for path in candidate_files:
        try:
            if path and os.path.isfile(path):
                os.remove(path)
                removed_paths.append(path)
        except Exception as e:
            logger.warning(f"Could not remove license file {path}: {e}")

    if db_deactivated or removed_paths:
        return True, "License deactivated for this host."
    return True, "No active license found for this host."

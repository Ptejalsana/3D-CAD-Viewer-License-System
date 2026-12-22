#!/usr/bin/env python3
"""
Generate & self-verify an Ed25519 portable license key for 3D Model Viewer.

By default, signs using the repository's Ed25519 private key from backend/.env
(matching TOOLCRIB_ED25519_PUBLIC_KEY_B64 embedded in license_engine.py), or
generates a brand-new Ed25519 keypair when --new-keypair is passed.

Usage:
    python generate_test_license.py
    python generate_test_license.py --expiry 2027-12-31T23:59:59.000Z
    python generate_test_license.py --new-keypair
"""

import argparse
import base64
import json
import os
import sys
from datetime import datetime, timedelta, timezone

from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives.serialization import Encoding, NoEncryption, PrivateFormat, PublicFormat

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import license_engine


def _b64url_nopad(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Ed25519 test keypair and signed license JSON")
    parser.add_argument("--customer", default="CMTI", help="Customer / Company name")
    parser.add_argument("--project", default="3-D Model Viewer", help="Project / Product name")
    parser.add_argument("--expiry", default="2027-12-31T23:59:59.000Z", help="UTC ISO-8601 Expiry timestamp")
    parser.add_argument("--days", type=int, default=None, help="Alternative: expiry N days from now in UTC")
    parser.add_argument("--new-keypair", action="store_true", help="Generate a brand-new Ed25519 keypair instead of using .env key")
    args = parser.parse_args()

    if args.new_keypair:
        priv = ed25519.Ed25519PrivateKey.generate()
        priv_raw = priv.private_bytes(encoding=Encoding.Raw, format=PrivateFormat.Raw, encryption_algorithm=NoEncryption())
        pub_raw = priv.public_key().public_bytes(encoding=Encoding.Raw, format=PublicFormat.Raw)
        priv_b64 = _b64url_nopad(priv_raw)
        pub_b64 = _b64url_nopad(pub_raw)
        print("NEW_PRIVATE_KEY=" + priv_b64)
        print("NEW_PUBLIC_KEY=" + pub_b64)
        print("Update PROMETRIX_PUBLIC_KEY / license_engine.py with NEW_PUBLIC_KEY before distributing.")
    else:
        priv = license_engine.load_ed25519_private_key()
        pub_raw = priv.public_key().public_bytes(encoding=Encoding.Raw, format=PublicFormat.Raw)
        pub_b64 = _b64url_nopad(pub_raw)
        print("ISSUER_PUBLIC_KEY_B64=" + pub_b64)

    expiry_val = args.expiry
    if args.days is not None:
        expiry_val = (datetime.now(timezone.utc) + timedelta(days=args.days)).strftime("%Y-%m-%dT%H:%M:%S.%fZ")[:-4] + "Z"

    claims = {
        "Customer": args.customer.strip(),
        "Project": args.project.strip(),
        "Expiry": expiry_val.strip(),
    }
    canonical_bytes = json.dumps(claims, sort_keys=True, separators=(",", ":")).encode("utf-8")
    sig_b64 = _b64url_nopad(priv.sign(canonical_bytes))
    license_payload = {**claims, "Signature": sig_b64}
    license_json = json.dumps(license_payload, indent=2)

    print("CANONICAL_BYTES=" + canonical_bytes.decode("utf-8"))
    print("\n--- PASTE THIS LICENSE JSON INTO 3D MODEL VIEWER ---")
    print(license_json)
    print("--- END LICENSE JSON ---\n")

    if not args.new_keypair:
        ok, msg, details = license_engine.verify_license_data(license_json, register_in_db=False)
        print(f"LOCAL_VERIFY: valid={ok} | alg={details.get('signature_algorithm')} | registered_mac={details.get('registered_mac')} | portable={details.get('portable')} | msg={msg}")
        return 0 if ok else 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

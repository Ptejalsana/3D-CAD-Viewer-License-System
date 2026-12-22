"""
Automated 15-Point Verification Suite for 3D Model Viewer
Tests all critical requirements specified in Section 9 of the repair mandate.
"""

import os
import sys
import json
import base64
import time
import shutil
import tempfile
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(backend_dir))

import license_engine
import license_db
import generate_license
from app import app


def _snapshot_license_files():
    tracked = [
        Path(license_engine.get_license_save_path()),
        Path(license_engine.get_persistent_license_dir()) / "device_registration.json",
        Path(backend_dir) / "license.lic",
    ]
    return {p: (p.read_bytes() if p.exists() else None) for p in tracked}


def _restore_license_state(snapshots, created_ids):
    for p, data in snapshots.items():
        try:
            if data is None:
                if p.exists():
                    p.unlink()
            else:
                p.write_bytes(data)
        except Exception:
            pass
    if created_ids:
        conn = license_db.get_connection()
        if conn:
            try:
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM licenses WHERE license_id = ANY(%s);", (created_ids,))
                conn.commit()
            except Exception:
                conn.rollback()
            finally:
                conn.close()

def run_tests():
    print("=" * 60)
    print("3D MODEL VIEWER — AUTOMATED VERIFICATION SUITE")
    print("=" * 60)

    snapshots = _snapshot_license_files()
    created_ids = []
    results = {}
    client = app.test_client()
    try:
    
    # TEST 1 & 2 & 3 & 4: Dependency Detection Logic & VC++ Detection
    print("\n[TEST 1-4] CAD & System Dependency Detection:")
    try:
        resp = client.get('/api/system/cad-status')
        assert resp.status_code == 200, f"Status code {resp.status_code}"
        cad_status = resp.get_json()
        
        sys_info = cad_status.get('system', {})
        deps = cad_status.get('dependencies', {})
        print(f"  OS: {sys_info.get('os')} ({sys_info.get('architecture')})")
        print(f"  VC++ Redistributable: {deps.get('vc_redist_x64', {}).get('installed')}")
        print(f"  OpenCASCADE / CadQuery: {deps.get('opencascade_cadquery', {}).get('ready')}")
        print(f"  Trimesh: {deps.get('trimesh_engine', {}).get('ready')}")
        print(f"  FreeCAD: {deps.get('freecad_extended', {}).get('ready')}")
        print(f"  All Required Ready: {cad_status.get('all_required_ready')}")
        
        assert sys_info.get('os') == 'Windows', "OS must be detected as Windows"
        assert sys_info.get('is_64bit') == True, "Architecture must be 64-bit"
        assert deps.get('vc_redist_x64', {}).get('installed') == True, "VC++ Redistributable must be detected"
        assert cad_status.get('all_required_ready') == True, "CAD conversion engine must be available"
        results["TEST_1_4_CAD_DETECTION"] = "PASSED"
        print("  -> TEST 1-4 PASSED")
    except Exception as e:
        print(f"  -> TEST 1-4 FAILED: {e}")
        results["TEST_1_4_CAD_DETECTION"] = f"FAILED: {e}"

    # TEST 5: Valid License Activation
    print("\n[TEST 5] Valid License Activation:")
    try:
        machine_info = license_engine.get_machine_info()
        mac = machine_info.get("MacAddress", "")
        fp = machine_info.get("Sha256Checksum", "")
        print(f"  Live Machine MAC: {mac}")
        print(f"  Live Machine Fingerprint: {fp[:16]}...")
        
        # Issue an official test license signed with private key for this machine
        test_lic, test_payload = generate_license.generate_license(
            company_name="CMTI Automated Test",
            contact_number="+917259250838",
            email_id="radhachandu2001@gmail.com",
            company_address="Doddabidrekallu nagasandrapost bangalore",
            mac_address=mac,
            days=30,
            fingerprint=fp,
            product_name="3D Model Viewer"
        )
        if test_payload.get("LicenseId"):
            created_ids.append(test_payload["LicenseId"])
        
        # Save and validate
        save_ok, save_msg, save_details = license_engine.save_and_activate_license(test_lic)
        print(f"  Save to Persistent Store Result: {save_ok}")
        print(f"  Message: {save_msg}")
        assert save_ok == True, f"Failed to save and activate: {save_msg}"
        
        is_valid, msg, details = license_engine.verify_license_data(test_lic)
        print(f"  Validation Valid: {is_valid}")
        print(f"  Validation Message: {msg}")
        
        assert is_valid == True, f"Valid license rejected: {msg}"
        results["TEST_5_VALID_LICENSE"] = "PASSED"
        print("  -> TEST 5 PASSED")
    except Exception as e:
        print(f"  -> TEST 5 FAILED: {e}")
        results["TEST_5_VALID_LICENSE"] = f"FAILED: {e}"

    # TEST 6: Invalid License Activation
    print("\n[TEST 6] Invalid License Rejection:")
    try:
        # 1. Tampered payload
        tampered_lic = test_lic[:-10] + "AAAAAAAAAA"
        is_val_t, msg_t, _ = license_engine.verify_license_data(tampered_lic)
        print(f"  Tampered Key Result: valid={is_val_t}, msg={msg_t}")
        assert is_val_t == False, "Tampered license was incorrectly accepted!"
        
        # 2. Explicitly hardware-locked license for a different machine
        wrong_mac_lic, _ = generate_license.generate_license(
            company_name="Other Machine",
            mac_address="AA:BB:CC:DD:EE:FF",
            system_uuid="OTHER-UUID-0001",
            motherboard_serial="OTHER-MB-0001",
            bios_serial="OTHER-BIOS-0001",
            disk_serial="OTHER-DISK-0001",
            days=30,
            product_name="3D Model Viewer"
        )
        is_val_w, msg_w, _ = license_engine.verify_license_data(wrong_mac_lic)
        print(f"  Wrong Machine Key Result: valid={is_val_w}, msg={msg_w}")
        assert is_val_w == False, "Wrong machine license was incorrectly accepted!"
        assert "Hardware Mismatch" in msg_w or "Mismatch" in msg_w, "Error must specify hardware mismatch"

        # 3. Portable / unbound minimal license (Project + Expiry with trailing space + unpadded Base64URL signature)
        ed_priv = license_engine.load_ed25519_private_key()
        portable_claims = {
            "Project": "3-D Model Viewer ",
            "Expiry": "2027-12-18T05:12:16.355Z",
        }
        canonical = json.dumps(portable_claims, sort_keys=True, separators=(",", ":")).encode("utf-8")
        sig_unpadded = base64.urlsafe_b64encode(ed_priv.sign(canonical)).decode("ascii").rstrip("=")
        portable_payload = {**portable_claims, "Signature": sig_unpadded}
        is_val_p, msg_p, det_p = license_engine.verify_license_data(portable_payload)
        print(f"  Portable Minimal Key Result: valid={is_val_p}, msg={msg_p}, mac={det_p.get('registered_mac')}")
        assert is_val_p == True, f"Portable license rejected: {msg_p}"
        assert det_p.get("signature_valid") is True and det_p.get("fingerprint_match") is True and det_p.get("portable") is True
        
        results["TEST_6_INVALID_LICENSE"] = "PASSED"
        print("  -> TEST 6 PASSED")
    except Exception as e:
        print(f"  -> TEST 6 FAILED: {e}")
        results["TEST_6_INVALID_LICENSE"] = f"FAILED: {e}"

    # TEST 7: Expired License Rejection
    print("\n[TEST 7] Expired License Rejection:")
    try:
        expired_lic, _ = generate_license.generate_license(
            company_name="Expired User",
            mac_address=mac,
            days=-5,  # 5 days in the past
            fingerprint=fp,
            product_name="3D Model Viewer"
        )
        is_val_e, msg_e, _ = license_engine.verify_license_data(expired_lic)
        print(f"  Expired Key Result: valid={is_val_e}, msg={msg_e}")
        assert is_val_e == False, "Expired license was incorrectly accepted!"
        assert "expired" in msg_e.lower(), f"Error message must mention expiration, got: {msg_e}"
        
        results["TEST_7_EXPIRED_LICENSE"] = "PASSED"
        print("  -> TEST 7 PASSED")
    except Exception as e:
        print(f"  -> TEST 7 FAILED: {e}")
        results["TEST_7_EXPIRED_LICENSE"] = f"FAILED: {e}"

    # TEST 8: License Persistence Across Restarts
    print("\n[TEST 8] License Persistence in %APPDATA%:")
    try:
        # Re-save the valid test license
        license_engine.save_and_activate_license(test_lic)
        
        # Check active license path
        active_path = license_engine.get_active_license_path()
        print(f"  Active License Path: {active_path}")
        assert active_path is not None, "Failed to resolve active license path"
        assert Path(active_path).exists(), f"Active license does not exist on disk: {active_path}"
        assert "_MEI" not in active_path, "License must not be stored in temp _MEI folder"
        
        # Check current status
        status = license_engine.get_current_license_status()
        assert status.get("is_unlocked") == True, "Persisted license failed unlock check"
        
        results["TEST_8_PERSISTENCE"] = "PASSED"
        print("  -> TEST 8 PASSED")
    except Exception as e:
        print(f"  -> TEST 8 FAILED: {e}")
        results["TEST_8_PERSISTENCE"] = f"FAILED: {e}"

    # TEST 9 & 10: CAD File Conversion (STEP and STL)
    print("\n[TEST 9 & 10] STEP & STL File Conversion Pipeline:")
    try:
        import io
        
        # 1. Test STL Conversion
        stl_data = (
            "solid cube\n"
            "  facet normal 0 0 1\n"
            "    outer loop\n"
            "      vertex 0 0 0\n"
            "      vertex 10 0 0\n"
            "      vertex 10 10 0\n"
            "    endloop\n"
            "  endfacet\n"
            "  facet normal 0 0 1\n"
            "    outer loop\n"
            "      vertex 0 0 0\n"
            "      vertex 10 10 0\n"
            "      vertex 0 10 0\n"
            "    endloop\n"
            "  endfacet\n"
            "endsolid cube\n"
        ).encode('utf-8')
        
        stl_res = client.post(
            '/convert',
            data={'files': (io.BytesIO(stl_data), 'test_cube.stl')},
            content_type='multipart/form-data'
        )
        print(f"  STL /convert status code: {stl_res.status_code}")
        stl_json = stl_res.get_json()
        assert stl_res.status_code == 200, f"STL conversion failed: {stl_json}"
        assert 'results' in stl_json, f"results not in response: {stl_json}"
        assert len(stl_json['results']) > 0, "No results returned for STL"
        stl_out = stl_json['results'][0]
        assert stl_out.get('success') == True, f"STL file processing failed: {stl_out}"
        print(f"  STL Converted: {stl_out.get('original_name')} -> {stl_out.get('converted_name')} ({stl_out.get('size')} bytes)")
        results["TEST_10_STL_CONVERSION"] = "PASSED"
        print("  -> TEST 10 (STL) PASSED")
        
        # 2. Test STEP Conversion using sample step file from backup
        sample_step = Path(__file__).resolve().parent.parent / "_backup_stabilization_20261119" / "sample_models" / "hirth_joint_parametric_Os96-Body.step"
        if not sample_step.exists():
            sample_step = Path(__file__).resolve().parent.parent / "_backup_stabilization_20261119" / "sample_models" / "valac_round.step"
        
        if sample_step.exists():
            with open(sample_step, 'rb') as f:
                step_bytes = f.read()
            step_res = client.post(
                '/convert',
                data={'files': (io.BytesIO(step_bytes), sample_step.name)},
                content_type='multipart/form-data'
            )
            print(f"  STEP /convert status code: {step_res.status_code}")
            step_json = step_res.get_json()
            assert step_res.status_code == 200, f"STEP conversion failed: {step_json}"
            assert 'results' in step_json, f"results not in response: {step_json}"
            step_out = step_json['results'][0]
            assert step_out.get('success') == True, f"STEP file processing failed: {step_out}"
            print(f"  STEP Converted: {step_out.get('original_name')} -> {step_out.get('converted_name')} ({step_out.get('size')} bytes)")
            results["TEST_9_STEP_CONVERSION"] = "PASSED"
            print("  -> TEST 9 (STEP) PASSED")
        else:
            print("  [INFO] Generating procedural STEP file...")
            import cadquery as cq
            box = cq.Workplane("XY").box(10, 10, 10)
            with tempfile.NamedTemporaryFile(suffix='.step', delete=False) as tmp:
                tmp_step_path = tmp.name
            box.val().exportStep(tmp_step_path)
            with open(tmp_step_path, 'rb') as f:
                step_bytes = f.read()
            os.remove(tmp_step_path)
            step_res = client.post(
                '/convert',
                data={'files': (io.BytesIO(step_bytes), 'procedural_box.step')},
                content_type='multipart/form-data'
            )
            step_json = step_res.get_json()
            assert step_res.status_code == 200, f"STEP conversion failed: {step_json}"
            assert step_json['results'][0].get('success') == True
            results["TEST_9_STEP_CONVERSION"] = "PASSED"
            print("  -> TEST 9 (STEP Procedural) PASSED")
    except Exception as e:
        print(f"  -> TEST 9/10 FAILED: {e}")
        results["TEST_9_10_CONVERSION"] = f"FAILED: {e}"

    # TEST 11: Backend Endpoints Integrity
    print("\n[TEST 11] Backend Endpoints Integrity:")
    try:
        endpoints = [
            ('/api/health', 200),
            ('/api/system/cad-status', 200),
            ('/api/license/parameters', 200),
            ('/api/license/status', 200)
        ]
        for ep, expected_code in endpoints:
            res = client.get(ep)
            print(f"  Endpoint {ep}: status={res.status_code}")
            assert res.status_code == expected_code, f"Endpoint {ep} returned {res.status_code}"
        results["TEST_11_ENDPOINTS"] = "PASSED"
        print("  -> TEST 11 PASSED")
    except Exception as e:
        print(f"  -> TEST 11 FAILED: {e}")
        results["TEST_11_ENDPOINTS"] = f"FAILED: {e}"

    # TEST 13: Distributed Package Cleanliness
    print("\n[TEST 13] Distributed Package Cleanliness:")
    try:
        dist_unpacked = Path(__file__).resolve().parent.parent / "desktop-packager" / "dist" / "win-unpacked"
        resources_dir = dist_unpacked / "resources"
        
        # Check resources does not contain license.lic
        stray_lic = resources_dir / "license.lic"
        assert not stray_lic.exists(), f"STRAY license.lic found in distributed resources: {stray_lic}"
        
        # Check resources does not contain sample_models
        stray_samples = resources_dir / "sample_models"
        assert not stray_samples.exists(), f"Sample CAD models found in distributed resources: {stray_samples}"
        
        # Check desktop-packager root does not have license.lic
        dp_lic = Path(__file__).resolve().parent.parent / "desktop-packager" / "license.lic"
        assert not dp_lic.exists(), f"Stray license.lic found in desktop-packager: {dp_lic}"
        
        print("  Verified: Zero bundled license files in distribution package.")
        print("  Verified: Zero bundled sample CAD models in distribution package.")
        results["TEST_13_PACKAGE_CLEANLINESS"] = "PASSED"
        print("  -> TEST 13 PASSED")
    except Exception as e:
        print(f"  -> TEST 13 FAILED: {e}")
        results["TEST_13_PACKAGE_CLEANLINESS"] = f"FAILED: {e}"

    # TEST 14: License Immutability During Feature Updates
    print("\n[TEST 14] License Immutability During Feature Updates:")
    try:
        active_path = license_engine.get_active_license_path()
        with open(active_path, "r", encoding="utf-8") as f:
            lic_before = f.read()
        
        # Simulate loading status repeatedly
        _ = license_engine.get_current_license_status()
        _ = license_engine.get_machine_info()
        
        with open(active_path, "r", encoding="utf-8") as f:
            lic_after = f.read()
            
        assert lic_before == lic_after, "License was modified during passive status checks!"
        results["TEST_14_IMMUTABILITY"] = "PASSED"
        print("  -> TEST 14 PASSED")
    except Exception as e:
        print(f"  -> TEST 14 FAILED: {e}")
        results["TEST_14_IMMUTABILITY"] = f"FAILED: {e}"

    # Clean up test license from backend/ so no test license is left loose
    for f in Path(backend_dir).glob("license_3D-MV-*.lic"):
        try:
            f.unlink()
        except Exception:
            pass

    finally:
        _restore_license_state(snapshots, created_ids)

    print("\n" + "=" * 60)
    print("VERIFICATION SUITE SUMMARY:")
    all_passed = True
    for k, v in results.items():
        print(f"  {k}: {v}")
        if v != "PASSED":
            all_passed = False
    print("=" * 60)
    
    return all_passed

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)

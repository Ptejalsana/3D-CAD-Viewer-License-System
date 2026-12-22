import os

import re

import time

import subprocess

import sys



# Dynamic FreeCAD discovery across standard Windows installations
POTENTIAL_FREECAD_PATHS = [
    os.environ.get("FREECAD_BIN", ""),
    r"C:\Program Files\FreeCAD 1.1\bin",
    r"C:\Program Files\FreeCAD 1.0\bin",
    r"C:\Program Files\FreeCAD 0.21\bin",
    r"C:\Program Files\FreeCAD 0.20\bin",
    r"C:\Program Files (x86)\FreeCAD 1.1\bin",
    r"C:\Program Files (x86)\FreeCAD 1.0\bin",
    r"C:\Program Files (x86)\FreeCAD 0.21\bin",
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "FreeCAD 1.1", "bin"),
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "FreeCAD 1.0", "bin"),
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "FreeCAD 0.21", "bin"),
]

FREECAD_BIN = None
for candidate in POTENTIAL_FREECAD_PATHS:
    if candidate and os.path.isdir(candidate):
        FREECAD_BIN = candidate
        break

if FREECAD_BIN:
    print(f"[FreeCAD] Detected candidate at: {FREECAD_BIN}")
else:
    print("[FreeCAD] FreeCAD bin directory not found on system. Non-STEP converters and core APIs are operational.")



from flask import Flask, request, send_file, jsonify

from flask_cors import CORS

from werkzeug.utils import secure_filename



# Converters are lazily loaded on-demand inside conversion routes to ensure sub-second startup



BASE_DIR = os.path.dirname(os.path.abspath(__file__))



# Persistent storage configuration for standalone desktop and dev environments

if getattr(sys, 'frozen', False):

    app_data = os.environ.get('APPDATA', '')

    if app_data:

        PERSISTENT_DATA_DIR = os.path.join(app_data, '3D Model Viewer', 'backend-data')

    else:

        PERSISTENT_DATA_DIR = os.path.join(os.path.dirname(sys.executable), 'backend-data')

    UPLOAD_FOLDER = os.path.join(PERSISTENT_DATA_DIR, 'input')

    OUTPUT_FOLDER = os.path.join(PERSISTENT_DATA_DIR, 'output')

else:

    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'input')

    OUTPUT_FOLDER = os.path.join(BASE_DIR, 'output')



ALLOWED_EXTENSIONS = {'step', 'stp', 'stl', 'sldprt', 'igs', 'iges', 'dxf', 'obj', 'wrl', '3mf', 'ply', 'fbx', 'dae'}





def find_model_file(model_id):

    """Find model file across potential output directories"""

    search_dirs = [

        OUTPUT_FOLDER,

        os.path.join(os.environ.get('APPDATA', ''), '3D Model Viewer', 'backend-data', 'output'),

        os.path.join(os.environ.get('APPDATA', ''), '3d-model-viewer-desktop', 'backend-data', 'output'),

        os.path.join(BASE_DIR, 'output'),

        os.path.join(os.path.dirname(BASE_DIR), 'output'),

        os.path.join(os.path.dirname(BASE_DIR), 'backend', 'output'),

        os.path.join(os.getcwd(), 'output'),

        os.path.join(os.getcwd(), 'backend', 'output'),

    ]

    if getattr(sys, 'frozen', False):

        exe_dir = os.path.dirname(sys.executable)

        search_dirs.extend([

            os.path.join(exe_dir, 'output'),

            os.path.join(exe_dir, 'backend-data', 'output'),

            os.path.join(exe_dir, '..', 'output'),

        ])

    for d in search_dirs:

        if d and os.path.isdir(d):

            candidate = os.path.join(d, model_id)

            if os.path.isfile(candidate) and os.path.getsize(candidate) > 0:

                return candidate

    return None



app = Flask(__name__)

CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)



os.makedirs(UPLOAD_FOLDER, exist_ok=True)

os.makedirs(OUTPUT_FOLDER, exist_ok=True)





def allowed_file(filename):

    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS





def obj_to_glb_fast(obj_path: str, glb_path: str) -> bool:

    """Convert OBJ to GLB using obj2gltf or trimesh"""

    try:

        result = subprocess.run(

            ['obj2gltf', '-i', obj_path, '-o', glb_path],

            capture_output=True,

            text=True,

            timeout=60

        )



        if result.returncode == 0 and os.path.exists(glb_path):

            return True



    except (FileNotFoundError, subprocess.TimeoutExpired):

        pass



    try:

        import trimesh



        mesh = trimesh.load(obj_path, process=False, maintain_order=True)



        with open(glb_path, 'wb') as f:

            f.write(mesh.export(file_type='glb'))



        if os.path.exists(glb_path):

            return True



    except Exception as e:
        print(f"[OBJ->GLB] Trimesh conversion failed: {e}")

    return False





def process_single_file(file):

    """Process a single file and return result"""

    input_path = None

    step_path = None

    obj_path = None

    conversion_start_time = time.time()



    try:

        orig_filename = file.filename or "model"
        filename = secure_filename(orig_filename) or "model"

        timestamp = str(int(time.time() * 1000))

        unique_filename = f"{timestamp}_{filename}"

        input_path = os.path.join(UPLOAD_FOLDER, unique_filename)



        file.save(input_path)



        if '.' in filename:
            file_ext = filename.rsplit('.', 1)[1].lower()
        elif '.' in orig_filename:
            file_ext = orig_filename.rsplit('.', 1)[1].lower()
        else:
            raise Exception("Uploaded file has no file extension")



        glb_filename = f"{timestamp}_{os.path.splitext(filename)[0]}.glb"

        glb_path = os.path.join(OUTPUT_FOLDER, glb_filename)





        # DXF → GLB direct conversion
        if file_ext == 'dxf':
            from routers.dxf_to_glb_converter import convert_dxf_to_glb
            glb_result = convert_dxf_to_glb(
                input_path,
                OUTPUT_FOLDER,
                mesh_deviation=0.3,
                extrusion_height=50.0
            )

            if not glb_result or not os.path.exists(glb_result):
                raise Exception("DXF conversion failed. File may be empty or corrupted.")

            if glb_result != glb_path:
                import shutil
                shutil.move(glb_result, glb_path)

        # STL → GLB direct conversion
        elif file_ext == 'stl':
            from routers.stl_to_glb_converter import convert_stl_to_glb
            glb_result = convert_stl_to_glb(input_path, OUTPUT_FOLDER)

            if not glb_result or not os.path.exists(glb_result):
                raise Exception("STL conversion failed. File may be empty or corrupted.")

            if glb_result != glb_path:
                import shutil
                shutil.move(glb_result, glb_path)

        # DAE (COLLADA) → GLB direct conversion
        elif file_ext == 'dae':
            from routers.dae_to_glb_converter import convert_dae_to_glb
            glb_result = convert_dae_to_glb(input_path, OUTPUT_FOLDER)

            if not glb_result or not os.path.exists(glb_result):
                raise Exception("DAE conversion failed. File may be empty or corrupted.")

            if glb_result != glb_path:
                import shutil
                shutil.move(glb_result, glb_path)

        # FBX → GLB direct conversion
        elif file_ext == 'fbx':
            from routers.fbx_to_glb_converter import convert_fbx_to_glb
            glb_result = convert_fbx_to_glb(input_path, OUTPUT_FOLDER)

            if not glb_result or not os.path.exists(glb_result):
                raise Exception("FBX conversion failed. File may be empty or corrupted.")

            if glb_result != glb_path:
                import shutil
                shutil.move(glb_result, glb_path)

        # PLY → GLB direct conversion
        elif file_ext == 'ply':
            from routers.ply_to_glb_converter import convert_ply_to_glb
            glb_result = convert_ply_to_glb(input_path, OUTPUT_FOLDER)

            if not glb_result or not os.path.exists(glb_result):
                raise Exception("PLY conversion failed. File may be empty or corrupted.")

            if glb_result != glb_path:
                import shutil
                shutil.move(glb_result, glb_path)

        # OBJ → GLB direct conversion
        elif file_ext == 'obj':
            from routers.obj_to_glb_converter import convert_obj_to_glb
            glb_result = convert_obj_to_glb(input_path, OUTPUT_FOLDER)

            if not glb_result or not os.path.exists(glb_result):
                raise Exception("OBJ conversion failed. File may be empty or corrupted.")

            if glb_result != glb_path:
                import shutil
                shutil.move(glb_result, glb_path)

        # 3 MF → GLB pipeline
        elif file_ext == '3mf':
            from routers.threemf_to_glb_converter import convert_3mf_to_glb
            print(f"[Flask] Processing 3MF file: {filename}")
            print(f"[Flask] Input path: {input_path}")
            print(f"[Flask] Input file size: {os.path.getsize(input_path)} bytes")

            glb_result = convert_3mf_to_glb(input_path, OUTPUT_FOLDER)
            print(f"[Flask] Conversion result: {glb_result}")

            if not glb_result or not os.path.exists(glb_result):
                error_msg = "3MF conversion failed."
                if not glb_result:
                    error_msg += " Converter returned None."
                elif not os.path.exists(glb_result):
                    error_msg += f" Output file not found: {glb_result}"
                print(f"[Flask] ERROR: {error_msg}")
                raise Exception(error_msg)

            if glb_result != glb_path:
                import shutil
                print(f"[Flask] Moving {glb_result} to {glb_path}")
                shutil.move(glb_result, glb_path)

        # WRL →  GLB pipeline
        elif file_ext == 'wrl':
            from routers.wrl_to_glb_converter_blender import convert_wrl_to_glb
            glb_result = convert_wrl_to_glb(input_path, OUTPUT_FOLDER)

            if not glb_result or not os.path.exists(glb_result):
                raise Exception("WRL conversion failed. File may be empty or corrupted.")

            if glb_result != glb_path:
                import shutil
                shutil.move(glb_result, glb_path)

        # IGES → OBJ → GLB pipeline
        elif file_ext in ['igs', 'iges']:
            from routers.igs_to_obj_converter import convert_igs_to_obj
            obj_path = convert_igs_to_obj(input_path, OUTPUT_FOLDER, mesh_deviation=0.3)

            if not obj_path or not os.path.exists(obj_path):
                raise Exception("IGES to OBJ conversion failed")

            if not obj_to_glb_fast(obj_path, glb_path):
                raise Exception("OBJ to GLB conversion failed")

        # SLDPRT → STEP → OBJ → GLB pipeline
        elif file_ext == 'sldprt':
            from routers.sldprt_to_step_converter import convert_sldprt_to_step
            from routers.step_to_obj_converter import convert_step_to_obj

            step_filename = f"{timestamp}_{os.path.splitext(filename)[0]}.step"
            step_path = os.path.join(UPLOAD_FOLDER, step_filename)

            step_path = convert_sldprt_to_step(input_path, step_path)

            if not step_path or not os.path.exists(step_path):
                raise Exception("SLDPRT conversion failed. Please export as STEP instead.")

            obj_path = convert_step_to_obj(step_path, OUTPUT_FOLDER, mesh_deviation=0.3)

            if not obj_path or not os.path.exists(obj_path):
                raise Exception("STEP to OBJ conversion failed")

            if not obj_to_glb_fast(obj_path, glb_path):
                raise Exception("OBJ to GLB conversion failed")

        # STEP/STP → OBJ → GLB pipeline
        else:
            from routers.step_to_obj_converter import convert_step_to_obj
            obj_path = convert_step_to_obj(input_path, OUTPUT_FOLDER, mesh_deviation=0.3)

            if not obj_path or not os.path.exists(obj_path):
                raise Exception(f"{file_ext.upper()} to OBJ conversion failed")

            if not obj_to_glb_fast(obj_path, glb_path):
                raise Exception("OBJ to GLB conversion failed")



        conversion_time = time.time() - conversion_start_time



        # Clean up temporary files

        try:

            if input_path and os.path.exists(input_path):

                os.remove(input_path)

            if step_path and os.path.exists(step_path):

                os.remove(step_path)

            if obj_path and os.path.exists(obj_path):

                os.remove(obj_path)

        except Exception:

            pass



        return {

            "success": True,

            "model_id": glb_filename,

            "filename": filename,

            "conversion_time": f"{conversion_time:.2f}s"

        }



    except Exception as e:

        import traceback

        traceback.print_exc()



        for path in [input_path, step_path, obj_path]:

            if path and os.path.exists(path):

                try:

                    os.remove(path)

                except:

                    pass



        return {

            "success": False,

            "filename": file.filename,

            "error": str(e)

        }





@app.route('/convert', methods=['POST'])

def handle_conversion():

    if 'files' not in request.files and 'file' not in request.files:

        return jsonify({"error": "No file part"}), 400



    files = request.files.getlist('files') if 'files' in request.files else [request.files['file']]



    files = [f for f in files if f.filename != '']



    if not files:

        return jsonify({"error": "No selected files"}), 400



    for file in files:

        if not allowed_file(file.filename):

            return jsonify({"error": f"File type not allowed: {file.filename}"}), 400



    results = []

    overall_start_time = time.time()



    for file in files:

        result = process_single_file(file)

        results.append(result)



    overall_time = time.time() - overall_start_time



    successful = [r for r in results if r.get('success')]

    failed = [r for r in results if not r.get('success')]



    if not successful:

        return jsonify({

            "error": "All conversions failed",

            "results": results

        }), 500



    return jsonify({

        "success": True,

        "message": f"Converted {len(successful)} of {len(files)} file(s)",

        "results": results,

        "total_time": f"{overall_time:.2f}s"

    })





@app.route('/view/<model_id>', methods=['GET'])

def view_model(model_id):

    """Serve GLB file for viewing"""

    try:

        glb_path = find_model_file(model_id)



        if not glb_path:

            return jsonify({"error": "Model not found"}), 404



        return send_file(

            glb_path,

            mimetype='model/gltf-binary',

            as_attachment=False

        )



    except Exception as e:

        return jsonify({"error": str(e)}), 500





@app.route('/download/<model_id>', methods=['GET'])

def download_model(model_id):

    """Download GLB file"""

    try:

        glb_path = find_model_file(model_id)



        if not glb_path:

            return jsonify({"error": "Model not found"}), 404



        original_name = '_'.join(model_id.split('_')[1:])



        return send_file(

            glb_path,

            mimetype='model/gltf-binary',

            as_attachment=True,

            download_name=original_name

        )



    except Exception as e:

        return jsonify({"error": str(e)}), 500





import license_engine

import license_db



# Initialize database tables on server start

try:

    license_db.init_database_tables()

except Exception as _e:

    pass





@app.route('/api/license/parameters', methods=['GET'])
@app.route('/api/licenses/parameters', methods=['GET'])
def get_license_parameters():
    """Fetch live host machine parameters: MAC, UUID, Motherboard, BIOS, Disk, Checksum."""
    try:
        info = license_engine.get_machine_info()
        return jsonify({
            "status": "success",
            "data": info
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/license/download-request', methods=['GET'])
@app.route('/api/licenses/download-request', methods=['GET'])
def download_license_request():
    """Generate and download machine_request.txt for sending to the admin."""
    try:
        info = license_engine.get_machine_info()
        request_text = license_engine.generate_machine_request_text(info)

        from io import BytesIO
        mem_file = BytesIO()
        mem_file.write(request_text.encode('utf-8'))
        mem_file.seek(0)

        filename = f"machine_request_{info['RawMac']}.txt"
        return send_file(
            mem_file,
            mimetype='text/plain',
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/license/status', methods=['GET'])
@app.route('/api/licenses/status', methods=['GET'])
def get_license_status():
    """Get current active license status from PostgreSQL LMS_schema (with offline disk fallback)."""
    try:
        status_info = license_engine.get_current_license_status()
        return jsonify(status_info), 200
    except Exception as e:
        return jsonify({"is_unlocked": False, "status": "ERROR", "message": str(e)}), 500


@app.route('/api/license/validate', methods=['POST'])
def validate_license_key():
    """Validate submitted license key string without mutating DB unless requested."""
    try:
        data = request.get_json(silent=True) or {}
        license_key = data.get("license_key") or data.get("license") or data
        if isinstance(license_key, str):
            license_key = license_key.strip()
        if not license_key:
            return jsonify({
                "valid": False,
                "message": "License key cannot be empty",
                "details": None
            }), 400

        is_valid, msg, details = license_engine.verify_license_data(
            license_key,
            register_in_db=bool(data.get("register", False)) if isinstance(data, dict) else False,
        )
        return jsonify({
            "valid": is_valid,
            "success": is_valid,
            "message": msg,
            "db_synced": bool(details.get("db_synced", False)),
            "details": details
        }), 200
    except Exception as e:
        return jsonify({"valid": False, "success": False, "message": str(e), "details": None}), 500


@app.route('/api/licenses/verify', methods=['POST'])
@app.route('/api/license/activate', methods=['POST'])
@app.route('/api/licenses/activate', methods=['POST'])
def activate_license_key():
    """Verify RSA/Ed25519 signature + Expiry and register/activate this device in PostgreSQL LMS_schema."""
    try:
        data = request.get_json(silent=True) or {}
        license_key = data.get("license_key") or data.get("license") or data
        if isinstance(license_key, str):
            license_key = license_key.strip()
        if not license_key:
            return jsonify({
                "valid": False,
                "success": False,
                "message": "License key cannot be empty",
                "details": None
            }), 400

        success, msg, details = license_engine.save_and_activate_license(license_key)
        return jsonify({
            "valid": success,
            "success": success,
            "message": msg,
            "db_synced": bool(details.get("db_synced", False)),
            "details": details
        }), 200
    except Exception as e:
        return jsonify({"valid": False, "success": False, "message": str(e), "details": None}), 500


@app.route('/api/license/deactivate', methods=['POST'])
@app.route('/api/licenses/deactivate', methods=['POST'])
def deactivate_license_key():
    """Deactivate current host license so the user can return to the License Authentication screen."""
    try:
        success, msg = license_engine.deactivate_current_license()
        return jsonify({"success": success, "message": msg}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500








@app.route('/api/system/cad-status', methods=['GET'])
def get_cad_system_status():
    """Diagnostic endpoint: Inspects OS, VC++ Runtime, CadQuery, OCP, Trimesh, and FreeCAD availability."""
    import platform
    import sys

    # 1. OS & Architecture Check
    os_name = platform.system()
    is_win = (os_name == "Windows")
    is_64bit = sys.maxsize > 2**32

    # 2. Visual C++ 2015-2022 x64 Redistributable Check
    vc_runtime_installed = False
    if is_win:
        sys32_vc = os.path.join(os.environ.get("SystemRoot", "C:\\Windows"), "System32", "vcruntime140.dll")
        if os.path.exists(sys32_vc):
            vc_runtime_installed = True
        else:
            try:
                import winreg
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\VisualStudio\14.0\VC\Runtimes\X64")
                installed, _ = winreg.QueryValueEx(key, "Installed")
                if installed == 1:
                    vc_runtime_installed = True
            except Exception:
                pass
    else:
        vc_runtime_installed = True

    # 3. Core CAD Engine (CadQuery & OpenCASCADE / OCP)
    cadquery_ok = False
    ocp_ok = False
    cq_error = None
    try:
        import OCP
        ocp_ok = True
    except Exception as e:
        cq_error = str(e)
    try:
        import cadquery as cq
        cadquery_ok = True
    except Exception as e:
        if not cq_error:
            cq_error = str(e)

    # 4. Trimesh Engine (STL / OBJ / 3MF)
    trimesh_ok = False
    try:
        import trimesh
        trimesh_ok = True
    except Exception:
        pass

    # 5. FreeCAD Engine (Optional / Extended)
    freecad_ok = bool(FREECAD_BIN and os.path.isdir(FREECAD_BIN))

    # Overall CAD conversion readiness (STEP, IGES, STL native capability)
    core_ready = bool((cadquery_ok or ocp_ok or freecad_ok) and trimesh_ok and vc_runtime_installed)

    return jsonify({
        "status": "success",
        "system": {
            "os": os_name,
            "architecture": platform.machine(),
            "is_64bit": is_64bit,
            "python_version": platform.python_version()
        },
        "dependencies": {
            "vc_redist_x64": {
                "name": "Microsoft Visual C++ 2015-2022 Redistributable (x64)",
                "installed": vc_runtime_installed,
                "required": True,
                "download_url": "https://aka.ms/vs/17/release/vc_redist.x64.exe"
            },
            "opencascade_cadquery": {
                "name": "OpenCASCADE & CadQuery STEP/IGES Engine",
                "ready": bool(cadquery_ok or ocp_ok),
                "required": True,
                "details": "Native high-precision CAD conversion" if (cadquery_ok or ocp_ok) else cq_error
            },
            "trimesh_engine": {
                "name": "Trimesh 3D Mesh Engine (STL/OBJ/PLY/3MF)",
                "ready": trimesh_ok,
                "required": True
            },
            "freecad_extended": {
                "name": "FreeCAD Extended CAD Engine (SLDPRT / Fallback)",
                "ready": freecad_ok,
                "path": FREECAD_BIN or "",
                "required": False,
                "note": "Optional extended engine for proprietary formats"
            }
        },
        "all_required_ready": core_ready
    }), 200


@app.route('/api/freecad/status', methods=['GET'])
def get_freecad_status():
    """Return FreeCAD installation and availability status."""
    is_avail = bool(FREECAD_BIN and os.path.isdir(FREECAD_BIN))
    return jsonify({
        "available": is_avail,
        "path": FREECAD_BIN or "",
        "message": "FreeCAD is ready for CAD conversions" if is_avail else "FreeCAD not detected"
    }), 200

@app.route('/', methods=['GET'])
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "message": "CAD to GLB Converter API is running",
        "supported_formats": list(ALLOWED_EXTENSIONS)
    }), 200







# Pre-warm hardware parameter detection in background daemon thread
import threading
try:
    threading.Thread(target=license_engine.get_machine_info, daemon=True).start()
except Exception:
    pass


if __name__ == '__main__':
    bind_host = (os.environ.get('HOST') or '127.0.0.1').strip() or '127.0.0.1'
    bind_port_raw = (os.environ.get('PORT') or '5000').strip()
    bind_port = int(bind_port_raw) if bind_port_raw.isdigit() else 5000
    app.run(host=bind_host, port=bind_port, debug=False, threaded=True)
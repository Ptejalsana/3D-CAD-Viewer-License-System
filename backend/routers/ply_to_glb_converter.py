import os
import subprocess


def get_unique_output_filename(output_file):
    """Generate a unique output filename if the file already exists"""
    if not os.path.exists(output_file):
        return output_file

    base, ext = os.path.splitext(output_file)
    counter = 1

    while os.path.exists(f"{base}_{counter}{ext}"):
        counter += 1

    return f"{base}_{counter}{ext}"


def convert_ply_to_glb(input_file, output_dir):
    """
    Convert PLY file directly to GLB format using trimesh (with Blender fallback).

    Args:
        input_file (str): Path to the input PLY file.
        output_dir (str): Directory where the output GLB file should be saved.

    Returns:
        str: Path to the generated GLB file if successful, None otherwise.
    """
    if not os.path.exists(input_file):
        print(f"[PLY Converter] Input file not found: {input_file}")
        return None

    input_filename = os.path.basename(input_file)
    input_name_without_ext = os.path.splitext(input_filename)[0]

    output_file = os.path.join(output_dir, input_name_without_ext + ".glb")
    output_file = get_unique_output_filename(output_file)

    os.makedirs(output_dir, exist_ok=True)

    # Method 1: Fast native trimesh conversion (no Blender required)
    try:
        import trimesh
        mesh = trimesh.load(input_file, process=False)
        with open(output_file, 'wb') as f:
            f.write(mesh.export(file_type='glb'))
        if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
            print(f"[PLY Converter] Trimesh successfully converted to: {output_file}")
            return output_file
    except Exception as tri_err:
        print(f"[PLY Converter] Trimesh conversion warning: {tri_err}, trying Blender fallback...")

    # Method 2: Blender fallback
    blender_script = f"""
import bpy
import sys

# Clear default scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# Import PLY file
bpy.ops.wm.ply_import(filepath="{input_file}")

# Export to GLB
bpy.ops.export_scene.gltf(
    filepath="{output_file}",
    export_format='GLB',
    export_materials='EXPORT',
    export_colors=True
)

sys.exit(0)
"""

    script_path = os.path.join(output_dir, f"temp_ply_script_{os.getpid()}.py")

    try:
        with open(script_path, 'w') as f:
            f.write(blender_script)

        result = subprocess.run(
            ['blender', '--background', '--python', script_path],
            capture_output=True,
            text=True,
            timeout=120
        )

        if os.path.exists(script_path):
            os.remove(script_path)

        if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
            print(f"[PLY Converter] Successfully converted to: {output_file}")
            return output_file
        else:
            print(f"[PLY Converter] Conversion failed")
            print(f"[PLY Converter] stdout: {result.stdout}")
            print(f"[PLY Converter] stderr: {result.stderr}")
            return None

    except subprocess.TimeoutExpired:
        print("[PLY Converter] Blender process timed out")
        if os.path.exists(script_path):
            os.remove(script_path)
        if os.path.exists(output_file):
            os.remove(output_file)
        return None

    except Exception as e:
        print(f"[PLY Converter] Error during conversion: {str(e)}")
        if os.path.exists(script_path):
            os.remove(script_path)
        if os.path.exists(output_file):
            os.remove(output_file)
        return None
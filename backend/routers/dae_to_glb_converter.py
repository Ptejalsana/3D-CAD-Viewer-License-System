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


def convert_dae_to_glb(input_file, output_dir):
    """
    Convert DAE (COLLADA) file directly to GLB format using Blender.

    Args:
        input_file (str): Path to the input DAE file.
        output_dir (str): Directory where the output GLB file should be saved.

    Returns:
        str: Path to the generated GLB file if successful, None otherwise.
    """
    if not os.path.exists(input_file):
        print(f"[DAE Converter] Input file not found: {input_file}")
        return None

    input_filename = os.path.basename(input_file)
    input_name_without_ext = os.path.splitext(input_filename)[0]

    output_file = os.path.join(output_dir, input_name_without_ext + ".glb")
    output_file = get_unique_output_filename(output_file)

    os.makedirs(output_dir, exist_ok=True)

    blender_script = f"""
import bpy
import sys

# Clear default scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# Import DAE (COLLADA) file
bpy.ops.wm.collada_import(filepath="{input_file}")

# Export to GLB
bpy.ops.export_scene.gltf(
    filepath="{output_file}",
    export_format='GLB',
    export_materials='EXPORT',
    export_colors=True
)

sys.exit(0)
"""

    script_path = os.path.join(output_dir, f"temp_dae_script_{os.getpid()}.py")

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
            print(f"[DAE Converter] Successfully converted to: {output_file}")
            return output_file
        else:
            print(f"[DAE Converter] Conversion failed")
            print(f"[DAE Converter] stdout: {result.stdout}")
            print(f"[DAE Converter] stderr: {result.stderr}")
            return None

    except subprocess.TimeoutExpired:
        print("[DAE Converter] Blender process timed out")
        if os.path.exists(script_path):
            os.remove(script_path)
        if os.path.exists(output_file):
            os.remove(output_file)
        return None

    except Exception as e:
        print(f"[DAE Converter] Error during conversion: {str(e)}")
        if os.path.exists(script_path):
            os.remove(script_path)
        if os.path.exists(output_file):
            os.remove(output_file)
        return None
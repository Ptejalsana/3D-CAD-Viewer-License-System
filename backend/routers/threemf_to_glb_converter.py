import os
import subprocess
import tempfile


def get_unique_output_filename(output_file):
    """Generate a unique output filename if the file already exists"""
    if not os.path.exists(output_file):
        return output_file

    base, ext = os.path.splitext(output_file)
    counter = 1

    while os.path.exists(f"{base}_{counter}{ext}"):
        counter += 1

    return f"{base}_{counter}{ext}"


def convert_3mf_with_trimesh(input_file, output_file):
    """
    Fallback: Convert 3MF to GLB using trimesh (no color support).

    Returns:
        bool: True if successful, False otherwise.
    """
    print("[3MF Converter] Trying trimesh fallback...")
    try:
        import trimesh

        mesh = trimesh.load(input_file)

        with open(output_file, 'wb') as f:
            f.write(mesh.export(file_type='glb'))

        if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
            print(f"[3MF Converter] Trimesh conversion successful: {output_file}")
            return True

        return False

    except Exception as e:
        print(f"[3MF Converter] Trimesh conversion failed: {e}")
        if os.path.exists(output_file):
            try:
                os.remove(output_file)
            except:
                pass
        return False


def convert_3mf_with_blender(input_file, output_file):
    """
    Convert 3MF to GLB using Blender (preserves colors).

    Returns:
        bool: True if successful, False otherwise.
    """
    print("[3MF Converter] Trying Blender conversion...")

    # Blender Python script
    blender_script = f"""
import bpy
import sys
import os

print("[Blender] Starting conversion...")
print(f"[Blender] Input: {input_file}")
print(f"[Blender] Output: {output_file}")

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

try:
    # Check for 3MF import capability
    if not hasattr(bpy.ops.import_mesh, 'threemf'):
        print("[Blender] ERROR: 3MF import not available")
        sys.exit(1)

    # Import 3MF
    print("[Blender] Importing 3MF...")
    bpy.ops.import_mesh.threemf(filepath="{input_file}")

    if len(bpy.data.objects) == 0:
        print("[Blender] ERROR: No objects imported")
        sys.exit(1)

    print(f"[Blender] Imported {{len(bpy.data.objects)}} objects")

    # Export to GLB
    print("[Blender] Exporting to GLB...")
    bpy.ops.export_scene.gltf(
        filepath="{output_file}",
        export_format='GLB',
        export_materials='EXPORT',
        export_colors=True,
        export_textures=True,
        export_selected=False,
        export_apply=False
    )

    if os.path.exists("{output_file}"):
        print(f"[Blender] Success! Size: {{os.path.getsize('{output_file}')}} bytes")
        sys.exit(0)
    else:
        print("[Blender] ERROR: Output not created")
        sys.exit(1)

except AttributeError as e:
    print(f"[Blender] ERROR: 3MF not supported - {{e}}")
    sys.exit(1)
except Exception as e:
    print(f"[Blender] ERROR: {{e}}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
"""

    script_path = None
    try:
        # Create temp script
        with tempfile.NamedTemporaryFile(
                mode='w',
                suffix='.py',
                delete=False,
                encoding='utf-8',
                dir=tempfile.gettempdir()
        ) as f:
            f.write(blender_script)
            script_path = f.name

        os.chmod(script_path, 0o644)

        # Run Blender
        result = subprocess.run(
            ['blender', '--background', '--python', script_path],
            capture_output=True,
            text=True,
            timeout=180
        )

        print("[3MF Converter] Blender output:")
        print(result.stdout)
        if result.stderr:
            print("[3MF Converter] Blender errors:")
            print(result.stderr)

        # Cleanup script
        if script_path and os.path.exists(script_path):
            try:
                os.remove(script_path)
            except:
                pass

        # Check success
        if result.returncode == 0 and os.path.exists(output_file):
            size = os.path.getsize(output_file)
            if size > 0:
                print(f"[3MF Converter] Blender conversion successful: {size} bytes")
                return True

        # Cleanup failed output
        if os.path.exists(output_file):
            try:
                os.remove(output_file)
            except:
                pass

        return False

    except subprocess.TimeoutExpired:
        print("[3MF Converter] Blender timeout")
        if script_path and os.path.exists(script_path):
            try:
                os.remove(script_path)
            except:
                pass
        if os.path.exists(output_file):
            try:
                os.remove(output_file)
            except:
                pass
        return False

    except FileNotFoundError:
        print("[3MF Converter] Blender not found in PATH")
        return False

    except Exception as e:
        print(f"[3MF Converter] Blender exception: {e}")
        if script_path and os.path.exists(script_path):
            try:
                os.remove(script_path)
            except:
                pass
        if os.path.exists(output_file):
            try:
                os.remove(output_file)
            except:
                pass
        return False


def convert_3mf_to_glb(input_file, output_dir):
    """
    Convert 3MF file to GLB with color preservation.
    Tries Blender first (with colors), falls back to trimesh (without colors).

    Args:
        input_file (str): Path to the input 3MF file.
        output_dir (str): Directory where the output GLB file should be saved.

    Returns:
        str: Path to the generated GLB file if successful, None otherwise.
    """
    print(f"[3MF Converter] Starting conversion: {input_file}")

    # Validate input
    if not os.path.exists(input_file):
        print(f"[3MF Converter] ERROR: Input file not found")
        return None

    file_size = os.path.getsize(input_file)
    if file_size == 0:
        print(f"[3MF Converter] ERROR: Input file is empty")
        return None

    print(f"[3MF Converter] Input file size: {file_size} bytes")

    # Prepare output
    input_filename = os.path.basename(input_file)
    input_name_without_ext = os.path.splitext(input_filename)[0]
    output_file = os.path.join(output_dir, input_name_without_ext + ".glb")
    output_file = get_unique_output_filename(output_file)
    os.makedirs(output_dir, exist_ok=True)

    # Use absolute paths
    input_file = os.path.abspath(input_file)
    output_file = os.path.abspath(output_file)

    print(f"[3MF Converter] Output path: {output_file}")

    # Try Blender first (preserves colors)
    if convert_3mf_with_blender(input_file, output_file):
        print("[3MF Converter] ✓ Success with Blender (colors preserved)")
        return output_file

    print("[3MF Converter] Blender failed, trying trimesh fallback...")

    # Fallback to trimesh (no colors, but more reliable)
    if convert_3mf_with_trimesh(input_file, output_file):
        print("[3MF Converter] ✓ Success with trimesh (colors not preserved)")
        return output_file

    print("[3MF Converter] ✗ All conversion methods failed")
    return None
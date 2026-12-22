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


def convert_wrl_to_glb(input_file, output_dir):
    """
    Convert WRL (VRML) file directly to GLB format using Blender.

    Args:
        input_file (str): Path to the input WRL file.
        output_dir (str): Directory where the output GLB file should be saved.

    Returns:
        str: Path to the generated GLB file if successful, None otherwise.
    """
    if not os.path.exists(input_file):
        print(f"[WRL Converter] Input file not found: {input_file}")
        return None

    input_filename = os.path.basename(input_file)
    input_name_without_ext = os.path.splitext(input_filename)[0]

    output_file = os.path.join(output_dir, input_name_without_ext + ".glb")
    output_file = get_unique_output_filename(output_file)

    os.makedirs(output_dir, exist_ok=True)

    # Fixed Blender script that patches the light import bug at the caller level
    blender_script = f"""
import bpy
import sys

# Patch the X3D importer to fix the PointLight bug
def patch_x3d_importer():
    try:
        import io_scene_x3d.import_x3d as import_x3d

        # Store original functions
        original_importLamp_PointLight = import_x3d.importLamp_PointLight
        original_importLamp = import_x3d.importLamp

        # Create patched version of importLamp_PointLight
        def patched_importLamp_PointLight(node, ancestry):
            try:
                return original_importLamp_PointLight(node, ancestry)
            except AttributeError as e:
                # Skip problematic lights and return None
                print(f"[WRL Converter] Skipping light due to: {{e}}")
                return None, None

        # Create patched version of importLamp (the caller)
        def patched_importLamp(bpycollection, node, spec, ancestry, global_matrix):
            # Try the original import
            try:
                # Get the light import function
                import_func = spec['node']

                # Call the (possibly patched) light import function
                bpylamp, translation, rotation = import_func(node, ancestry)

                # If we got None (from our patch), skip this light entirely
                if bpylamp is None:
                    print("[WRL Converter] Skipping creation of problematic light")
                    return None

                # Continue with original logic if lamp is valid
                bpyob = node.blendData = node.blendObject = bpy.data.objects.new(bpylamp.name, bpylamp)
                bpycollection.objects.link(bpyob)
                bpyob.matrix_world = global_matrix @ mathutils.Matrix.Translation(translation) @ rotation.to_matrix().to_4x4()

                return bpyob

            except Exception as e:
                print(f"[WRL Converter] Error in importLamp: {{e}}")
                return None

        # Replace with patched versions
        import_x3d.importLamp_PointLight = patched_importLamp_PointLight
        import_x3d.importLamp = patched_importLamp
        print("[WRL Converter] X3D importer patched successfully")

    except Exception as e:
        print(f"[WRL Converter] Could not patch importer: {{e}}")

# Apply patch before importing
patch_x3d_importer()

# Clear default scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# Import WRL (VRML) file
try:
    bpy.ops.import_scene.x3d(filepath="{input_file}")
    print("[WRL Converter] WRL file imported successfully")
except Exception as e:
    print(f"[WRL Converter] Error importing WRL: {{e}}")
    # Don't exit here - we may have partial geometry

# Check if any objects were imported
if len(bpy.data.objects) == 0:
    print("[WRL Converter] Error: No objects imported from WRL file")
    sys.exit(1)

print(f"[WRL Converter] Imported {{len(bpy.data.objects)}} objects")

# Export to GLB with all data preserved
try:
    bpy.ops.export_scene.gltf(
        filepath="{output_file}",
        export_format='GLB',
        export_materials='EXPORT',
        export_colors=True,
        export_texcoords=True,
        export_normals=True,
        export_lights=False  # Disable light export to avoid issues
    )
    print("[WRL Converter] GLB export successful")
except Exception as e:
    print(f"[WRL Converter] Error exporting GLB: {{e}}")
    sys.exit(1)

sys.exit(0)
"""

    script_path = os.path.join(output_dir, f"temp_wrl_script_{os.getpid()}.py")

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
            print(f"[WRL Converter] Successfully converted to: {output_file}")
            return output_file
        else:
            print(f"[WRL Converter] Conversion failed")
            print(f"[WRL Converter] stdout: {result.stdout}")
            print(f"[WRL Converter] stderr: {result.stderr}")
            return None

    except subprocess.TimeoutExpired:
        print("[WRL Converter] Blender process timed out")
        if os.path.exists(script_path):
            os.remove(script_path)
        if os.path.exists(output_file):
            os.remove(output_file)
        return None

    except Exception as e:
        print(f"[WRL Converter] Error during conversion: {str(e)}")
        if os.path.exists(script_path):
            os.remove(script_path)
        if os.path.exists(output_file):
            os.remove(output_file)
        return None
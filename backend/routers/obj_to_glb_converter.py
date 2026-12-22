import os
import subprocess
import trimesh


def get_unique_output_filename(output_file):
    """Generate a unique output filename if the file already exists"""
    if not os.path.exists(output_file):
        return output_file

    base, ext = os.path.splitext(output_file)
    counter = 1

    while os.path.exists(f"{base}_{counter}{ext}"):
        counter += 1

    return f"{base}_{counter}{ext}"


def convert_obj_to_glb(input_file, output_dir):
    """
    Convert OBJ file directly to GLB format.
    Tries obj2gltf first (faster), falls back to trimesh.

    Args:
        input_file (str): Path to the input OBJ file.
        output_dir (str): Directory where the output GLB file should be saved.

    Returns:
        str: Path to the generated GLB file if successful, None otherwise.
    """
    if not os.path.exists(input_file):
        return None

    input_filename = os.path.basename(input_file)
    input_name_without_ext = os.path.splitext(input_filename)[0]

    output_file = os.path.join(output_dir, input_name_without_ext + ".glb")
    output_file = get_unique_output_filename(output_file)

    os.makedirs(output_dir, exist_ok=True)

    # Method 1: Try obj2gltf (fastest)
    try:
        result = subprocess.run(
            ['obj2gltf', '-i', input_file, '-o', output_file],
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode == 0 and os.path.exists(output_file) and os.path.getsize(output_file) > 0:
            return output_file

    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    # Method 2: Use trimesh
    try:
        mesh = trimesh.load(input_file, process=False, maintain_order=True)

        with open(output_file, 'wb') as f:
            f.write(mesh.export(file_type='glb'))

        if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
            return output_file
        else:
            return None

    except Exception:
        if os.path.exists(output_file):
            try:
                os.remove(output_file)
            except:
                pass
        return None
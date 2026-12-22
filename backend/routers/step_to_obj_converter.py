import concurrent
import subprocess
import sys
import os
import tempfile

try:
    import cadquery as cq
    CADQUERY_AVAILABLE = True
except Exception:
    cq = None
    CADQUERY_AVAILABLE = False

try:
    import FreeCAD
    import Part
    import Mesh
    FREECAD_AVAILABLE = True
except Exception:
    FreeCAD = None
    Part = None
    Mesh = None
    FREECAD_AVAILABLE = False

import trimesh

def get_unique_output_filename(output_file):
    """
    Generate a unique output filename if the file already exists
    """
    if not os.path.exists(output_file):
        return output_file

    base, ext = os.path.splitext(output_file)
    counter = 1

    while os.path.exists(f"{base}_{counter}{ext}"):
        counter += 1

    return f"{base}_{counter}{ext}"

def convert_step_to_obj(input_file, output_dir, mesh_deviation=0.1):
    """
    Convert a STEP/STP file to OBJ format using CadQuery / OpenCASCADE or FreeCAD.

    Args:
        input_file (str): Path to the input STEP/STP file.
        output_dir (str): Directory where the output OBJ file should be saved.
        mesh_deviation (float, optional): Mesh deviation factor for the conversion quality. Defaults to 0.1.

    Returns:
        str: Path to the generated OBJ file if successful, None otherwise.
    """
    if not os.path.exists(input_file):
        print(f"Error: Input file '{input_file}' does not exist")
        return None

    # Extract the input filename without extension
    input_filename = os.path.basename(input_file)
    input_name_without_ext = os.path.splitext(input_filename)[0]

    # Determine output file path and directory
    if output_dir.lower().endswith(".obj"):
        output_file = output_dir
        real_output_dir = os.path.dirname(output_file) or "."
    else:
        real_output_dir = output_dir
        output_file = os.path.join(real_output_dir, input_name_without_ext + ".obj")
        output_file = get_unique_output_filename(output_file)

    # Ensure the output directory exists
    os.makedirs(real_output_dir, exist_ok=True)

    # 1. Primary High-Performance Engine: CadQuery / OpenCASCADE
    if CADQUERY_AVAILABLE and cq is not None:
        try:
            print(f"[CadQuery] Converting STEP file {input_file} to {output_file}...")
            shape = cq.importers.importStep(input_file)
            temp_dir = tempfile.gettempdir()
            temp_stl = os.path.join(temp_dir, f"temp_step_{os.path.basename(output_file)}.stl")
            
            tol = float(mesh_deviation) if mesh_deviation else 0.1
            cq.exporters.export(shape, temp_stl, cq.exporters.ExportTypes.STL, tolerance=tol, angularTolerance=0.2)
            
            if os.path.exists(temp_stl) and os.path.getsize(temp_stl) > 0:
                mesh = trimesh.load(temp_stl)
                mesh.export(output_file)
                try:
                    os.remove(temp_stl)
                except Exception:
                    pass
                if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                    print(f"[CadQuery] STEP conversion completed successfully: {output_file}")
                    return output_file
        except Exception as cq_err:
            print(f"[CadQuery] STEP conversion warning: {cq_err}, trying FreeCAD fallback...")

    # 2. Fallback Engine: FreeCAD
    if FREECAD_AVAILABLE and Part is not None:
        try:
            print(f"[FreeCAD] Converting {input_file} to {output_file}...")
            shape = Part.Shape()
            shape.read(input_file)
            mesh = Mesh.Mesh()
            mesh.addFacets(shape.tessellate(mesh_deviation))
            mesh.write(output_file)
            if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                print(f"[FreeCAD] STEP conversion completed successfully: {output_file}")
                return output_file
        except Exception as e:
            print(f"[FreeCAD] Error during conversion: {str(e)}")

    print(f"Error: Unable to convert {input_file}. No suitable CAD converter succeeded.")
    if os.path.exists(output_file):
        try:
            os.remove(output_file)
        except OSError:
            pass
    return None

import os
import tempfile

try:
    from OCP.IGESControl import IGESControl_Reader
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.StlAPI import StlAPI_Writer
    OCP_AVAILABLE = True
except Exception:
    OCP_AVAILABLE = False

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


def convert_igs_to_obj(input_file, output_dir, mesh_deviation=0.1):
    """
    Convert an IGES/IGS file to OBJ format using OpenCASCADE (OCP) or FreeCAD.

    Args:
        input_file (str): Path to the input IGES/IGS file.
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

    # 1. Primary Engine: OpenCASCADE (OCP)
    if OCP_AVAILABLE:
        try:
            print(f"[OCP] Converting IGES file {input_file} to {output_file}...")
            reader = IGESControl_Reader()
            status = reader.ReadFile(input_file)
            if status == IFSelect_RetDone:
                reader.TransferRoots()
                shape = reader.OneShape()
                if shape and not shape.IsNull():
                    deflection = float(mesh_deviation) if mesh_deviation else 0.1
                    BRepMesh_IncrementalMesh(shape, deflection)
                    temp_dir = tempfile.gettempdir()
                    temp_stl = os.path.join(temp_dir, f"temp_iges_{os.path.basename(output_file)}.stl")
                    writer = StlAPI_Writer()
                    writer.Write(shape, temp_stl)
                    
                    if os.path.exists(temp_stl) and os.path.getsize(temp_stl) > 0:
                        mesh = trimesh.load(temp_stl)
                        mesh.export(output_file)
                        try:
                            os.remove(temp_stl)
                        except Exception:
                            pass
                        if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                            print(f"[OCP] IGES conversion completed successfully: {output_file}")
                            return output_file
        except Exception as ocp_err:
            print(f"[OCP] IGES conversion warning: {ocp_err}, trying FreeCAD fallback...")

    # 2. Fallback Engine: FreeCAD
    if FREECAD_AVAILABLE and Part is not None:
        try:
            print(f"[FreeCAD] Converting {input_file} to {output_file}...")
            shape = Part.Shape()
            shape.read(input_file)
            if shape and not shape.isNull():
                mesh = Mesh.Mesh()
                mesh.addFacets(shape.tessellate(mesh_deviation))
                if len(mesh.Facets) > 0:
                    mesh.write(output_file)
                    print(f"[FreeCAD] IGES conversion completed successfully: {output_file}")
                    return output_file
        except Exception as e:
            print(f"[FreeCAD] Error during conversion: {str(e)}")

    print(f"Error: Unable to convert {input_file}. No suitable IGES converter succeeded.")
    if os.path.exists(output_file):
        try:
            os.remove(output_file)
        except OSError:
            pass
    return None

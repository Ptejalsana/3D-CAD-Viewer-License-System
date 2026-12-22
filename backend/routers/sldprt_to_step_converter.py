import os
import struct


def is_step_file(filepath):
    """Check if a file is actually a STEP file by reading its header"""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            first_line = f.readline().strip()
            return first_line.startswith('ISO-10303-21') or 'STEP' in first_line.upper()
    except:
        return False


def convert_sldprt_to_step(input_file, output_file=None):
    """
    Attempt to convert a SLDPRT file to STEP format.

    IMPORTANT: SLDPRT is a proprietary SolidWorks format. This function attempts
    multiple methods, but direct conversion without SolidWorks is not possible.

    Args:
        input_file (str): Path to the input SLDPRT file
        output_file (str, optional): Path where the output STEP file should be saved.

    Returns:
        str: Path to the generated STEP file if successful, None otherwise
    """
    if not os.path.exists(input_file):
        print(f"Error: Input file '{input_file}' does not exist")
        return None

    # Generate output filename if not provided
    if output_file is None:
        input_name = os.path.splitext(os.path.basename(input_file))[0]
        output_dir = os.path.dirname(input_file)
        output_file = os.path.join(output_dir, f"{input_name}.step")

    # Ensure output directory exists
    output_dir = os.path.dirname(output_file)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    print(f"Attempting to convert SLDPRT to STEP: {input_file}")

    # Method 1: Check if file is mislabeled (actually a STEP file)
    if is_step_file(input_file):
        print("File is actually a STEP file with .sldprt extension, copying...")
        import shutil
        shutil.copy2(input_file, output_file)
        print(f"Successfully identified as STEP: {output_file}")
        return output_file

    # Method 2: Try FreeCAD Import module
    try:
        import FreeCAD
        import Import

        print("Attempting conversion with FreeCAD...")
        doc = FreeCAD.newDocument("TempDoc")

        # Try to import the SLDPRT file
        Import.insert(input_file, "TempDoc")

        # Get all objects
        objects = doc.Objects

        if not objects or len(objects) == 0:
            print("FreeCAD: No objects found in SLDPRT file")
            FreeCAD.closeDocument("TempDoc")
            raise Exception("No objects found")

        print(f"FreeCAD: Found {len(objects)} objects")

        # Export to STEP
        Import.export(objects, output_file)

        FreeCAD.closeDocument("TempDoc")

        if os.path.exists(output_file) and os.path.getsize(output_file) > 100:
            print(f"FreeCAD conversion successful: {output_file}")
            return output_file
        else:
            print("FreeCAD: Output file not created or is too small")
            raise Exception("Output file invalid")

    except ImportError:
        print("FreeCAD not available")
    except Exception as e:
        print(f"FreeCAD method failed: {str(e)}")

    # Method 3: Try CadQuery (though it can't read SLDPRT directly)
    try:
        import cadquery as cq
        print("Attempting with CadQuery...")

        # CadQuery cannot read SLDPRT, but we try anyway
        shape = cq.importers.importShape(input_file)
        result = cq.Workplane("XY").add(shape)
        cq.exporters.export(result, output_file, exportType='STEP')

        if os.path.exists(output_file) and os.path.getsize(output_file) > 100:
            print(f"CadQuery conversion successful: {output_file}")
            return output_file
    except ImportError:
        print("CadQuery not available")
    except Exception as e:
        print(f"CadQuery method failed: {str(e)}")

    # All methods failed
    print("\n" + "=" * 70)
    print("❌ SLDPRT CONVERSION FAILED")
    print("=" * 70)
    print("SLDPRT is a proprietary SolidWorks format that requires SolidWorks")
    print("or commercial CAD converters to read.")
    print("\n📌 SOLUTION: Export from SolidWorks as STEP format")
    print("   1. Open your file in SolidWorks")
    print("   2. File → Save As")
    print("   3. Save as type: STEP (*.step, *.stp)")
    print("   4. Upload the .step file instead")
    print("=" * 70 + "\n")

    return None


def get_unique_filename(filepath):
    """Generate a unique filename if file already exists"""
    if not os.path.exists(filepath):
        return filepath

    base, ext = os.path.splitext(filepath)
    counter = 1

    while os.path.exists(f"{base}_{counter}{ext}"):
        counter += 1

    return f"{base}_{counter}{ext}"


def get_unique_filename(filepath):
    """Generate a unique filename if file already exists"""
    if not os.path.exists(filepath):
        return filepath

    base, ext = os.path.splitext(filepath)
    counter = 1

    while os.path.exists(f"{base}_{counter}{ext}"):
        counter += 1

    return f"{base}_{counter}{ext}"
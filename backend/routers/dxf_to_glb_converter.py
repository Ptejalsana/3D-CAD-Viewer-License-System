import os
import numpy as np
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


def transform_point(point, offset, rotation, scale_x, scale_y):
    """Transform a single point with translation, rotation, and scaling"""
    x, y = point[0], point[1]

    # Scale
    x *= scale_x
    y *= scale_y

    # Rotate
    if rotation != 0:
        angle_rad = np.radians(rotation)
        cos_a = np.cos(angle_rad)
        sin_a = np.sin(angle_rad)
        x_rot = x * cos_a - y * sin_a
        y_rot = x * sin_a + y * cos_a
        x, y = x_rot, y_rot

    # Translate
    x += offset[0]
    y += offset[1]

    return (x, y)


def transform_points(points, offset, rotation, scale_x, scale_y):
    """Transform multiple points"""
    return [transform_point(p, offset, rotation, scale_x, scale_y) for p in points]


def extrude_polyline(points, height, offset):
    """Extrude a polyline to create a 3D shape"""
    vertices = []
    faces = []

    n = len(points)

    # Bottom vertices
    for p in points:
        vertices.append((p[0], p[1], 0))

    # Top vertices
    for p in points:
        vertices.append((p[0], p[1], height))

    # Bottom face (triangulate)
    for i in range(1, n - 1):
        faces.append([offset, offset + i + 1, offset + i])

    # Top face (triangulate)
    for i in range(1, n - 1):
        faces.append([offset + n, offset + n + i, offset + n + i + 1])

    # Side faces
    for i in range(n):
        next_i = (i + 1) % n
        faces.append([offset + i, offset + next_i, offset + n + i])
        faces.append([offset + next_i, offset + n + next_i, offset + n + i])

    return vertices, faces


def extrude_circle(center, radius, height, offset, segments=32):
    """Extrude a circle to create a cylinder"""
    vertices = []
    faces = []

    for i in range(segments):
        angle = (2 * np.pi * i) / segments
        x = center[0] + radius * np.cos(angle)
        y = center[1] + radius * np.sin(angle)
        vertices.append((x, y, 0))

    for i in range(segments):
        angle = (2 * np.pi * i) / segments
        x = center[0] + radius * np.cos(angle)
        y = center[1] + radius * np.sin(angle)
        vertices.append((x, y, height))

    # Bottom face
    for i in range(1, segments - 1):
        faces.append([offset, offset + i + 1, offset + i])

    # Top face
    for i in range(1, segments - 1):
        faces.append([offset + segments, offset + segments + i, offset + segments + i + 1])

    # Side faces
    for i in range(segments):
        next_i = (i + 1) % segments
        faces.append([offset + i, offset + next_i, offset + segments + i])
        faces.append([offset + next_i, offset + segments + next_i, offset + segments + i])

    return vertices, faces


def extrude_line(start, end, width, height, offset):
    """Extrude a line with given width and height"""
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = np.sqrt(dx * dx + dy * dy)

    if length < 1e-6:
        return [], []

    px = -dy / length * width / 2
    py = dx / length * width / 2

    points = [
        (start[0] + px, start[1] + py),
        (end[0] + px, end[1] + py),
        (end[0] - px, end[1] - py),
        (start[0] - px, start[1] - py),
    ]

    return extrude_polyline(points, height, offset)


def extrude_arc(center, radius, start_angle, end_angle, height, offset, segments=16):
    """Extrude an arc to create a curved shape"""
    if end_angle < start_angle:
        end_angle += 360

    angle_range = end_angle - start_angle
    points = []

    for i in range(segments + 1):
        angle = start_angle + (angle_range * i / segments)
        angle_rad = np.radians(angle)
        x = center[0] + radius * np.cos(angle_rad)
        y = center[1] + radius * np.sin(angle_rad)
        points.append((x, y))

    if len(points) < 3:
        return [], []

    return extrude_polyline(points, height, offset)


def extrude_spline_as_tube(points, width, height, offset):
    """Extrude a spline as a thin tube"""
    if len(points) < 2:
        return [], []

    vertices = []
    faces = []

    for i in range(len(points) - 1):
        p1 = points[i]
        p2 = points[i + 1]

        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        length = np.sqrt(dx * dx + dy * dy)

        if length < 1e-6:
            continue

        px = -dy / length * width / 2
        py = dx / length * width / 2

        v_offset = len(vertices) + offset

        # Bottom rectangle
        vertices.extend([
            (p1[0] + px, p1[1] + py, 0),
            (p2[0] + px, p2[1] + py, 0),
            (p2[0] - px, p2[1] - py, 0),
            (p1[0] - px, p1[1] - py, 0),
        ])

        # Top rectangle
        vertices.extend([
            (p1[0] + px, p1[1] + py, height),
            (p2[0] + px, p2[1] + py, height),
            (p2[0] - px, p2[1] - py, height),
            (p1[0] - px, p1[1] - py, height),
        ])

        # Create faces
        faces.extend([
            [v_offset, v_offset + 2, v_offset + 1],
            [v_offset, v_offset + 3, v_offset + 2],
            [v_offset + 4, v_offset + 5, v_offset + 6],
            [v_offset + 4, v_offset + 6, v_offset + 7],
            [v_offset, v_offset + 1, v_offset + 4],
            [v_offset + 1, v_offset + 5, v_offset + 4],
            [v_offset + 1, v_offset + 2, v_offset + 5],
            [v_offset + 2, v_offset + 6, v_offset + 5],
            [v_offset + 2, v_offset + 3, v_offset + 6],
            [v_offset + 3, v_offset + 7, v_offset + 6],
            [v_offset + 3, v_offset, v_offset + 7],
            [v_offset, v_offset + 4, v_offset + 7],
        ])

    return vertices, faces


def convert_dxf_to_glb(input_file, output_dir, mesh_deviation=0.3, extrusion_height=50.0):
    """
    Convert DXF to GLB using ezdxf with support for blocks, splines, and common entities

    Args:
        input_file: Path to input DXF file
        output_dir: Output directory
        mesh_deviation: Mesh quality parameter (not used for DXF)
        extrusion_height: Height to extrude 2D shapes (mm)

    Returns:
        Path to GLB file or None
    """
    try:
        import ezdxf

        print(f"[DXF Converter] Starting conversion: {input_file}")
        print(f"[DXF Converter] Extrusion height: {extrusion_height}mm")

        # Read DXF file
        try:
            doc = ezdxf.readfile(input_file)
            msp = doc.modelspace()
            print(f"[DXF Converter] DXF file loaded successfully")
            print(f"[DXF Converter] DXF Version: {doc.dxfversion}")
        except Exception as e:
            print(f"[DXF Converter] ERROR: Failed to read DXF file: {e}")
            return None

        # Collect all vertices and faces
        all_vertices = []
        all_faces = []
        vertex_offset = 0
        entity_count = 0

        entities_to_process = []

        # Process INSERT entities (block references)
        for entity in msp:
            if entity.dxftype() == 'INSERT':
                block_name = entity.dxf.name
                insert_point = entity.dxf.insert
                rotation = getattr(entity.dxf, 'rotation', 0)
                scale_x = getattr(entity.dxf, 'xscale', 1.0)
                scale_y = getattr(entity.dxf, 'yscale', 1.0)

                print(f"[DXF Converter] Found INSERT: block '{block_name}' at {insert_point}")

                if block_name in doc.blocks:
                    block = doc.blocks[block_name]
                    block_entities = list(block)
                    print(f"[DXF Converter] Block '{block_name}' contains {len(block_entities)} entities")

                    for block_entity in block_entities:
                        entities_to_process.append((block_entity, insert_point, rotation, scale_x, scale_y))
            else:
                entities_to_process.append((entity, (0, 0, 0), 0, 1.0, 1.0))

        print(f"[DXF Converter] Total entities to process: {len(entities_to_process)}")

        # Process all entities
        for entity_data in entities_to_process:
            entity, offset, rotation, scale_x, scale_y = entity_data
            entity_type = entity.dxftype()

            try:
                if entity_type in ['LWPOLYLINE', 'POLYLINE']:
                    points = list(entity.get_points())
                    if len(points) >= 3:
                        transformed_points = transform_points(points, offset, rotation, scale_x, scale_y)
                        vertices, faces = extrude_polyline(transformed_points, extrusion_height, vertex_offset)
                        all_vertices.extend(vertices)
                        all_faces.extend(faces)
                        vertex_offset += len(vertices)
                        entity_count += 1

                elif entity_type == 'CIRCLE':
                    center = entity.dxf.center
                    radius = entity.dxf.radius
                    transformed_center = transform_point(center, offset, rotation, scale_x, scale_y)
                    transformed_radius = radius * (scale_x + scale_y) / 2
                    vertices, faces = extrude_circle(transformed_center, transformed_radius, extrusion_height,
                                                     vertex_offset)
                    all_vertices.extend(vertices)
                    all_faces.extend(faces)
                    vertex_offset += len(vertices)
                    entity_count += 1

                elif entity_type == 'LINE':
                    start = entity.dxf.start
                    end = entity.dxf.end
                    transformed_start = transform_point(start, offset, rotation, scale_x, scale_y)
                    transformed_end = transform_point(end, offset, rotation, scale_x, scale_y)
                    line_width = 0.5
                    vertices, faces = extrude_line(transformed_start, transformed_end, line_width, extrusion_height,
                                                   vertex_offset)
                    all_vertices.extend(vertices)
                    all_faces.extend(faces)
                    vertex_offset += len(vertices)
                    entity_count += 1

                elif entity_type == 'ARC':
                    center = entity.dxf.center
                    radius = entity.dxf.radius
                    start_angle = entity.dxf.start_angle
                    end_angle = entity.dxf.end_angle
                    transformed_center = transform_point(center, offset, rotation, scale_x, scale_y)
                    transformed_radius = radius * (scale_x + scale_y) / 2
                    vertices, faces = extrude_arc(transformed_center, transformed_radius, start_angle + rotation,
                                                  end_angle + rotation, extrusion_height, vertex_offset)
                    all_vertices.extend(vertices)
                    all_faces.extend(faces)
                    vertex_offset += len(vertices)
                    entity_count += 1

                elif entity_type == 'SPLINE':
                    spline_points = []

                    # Method 1: Try using flattening (most accurate)
                    try:
                        if hasattr(entity, 'flattening'):
                            flat_points = list(entity.flattening(0.1))
                            for point in flat_points:
                                spline_points.append((point[0], point[1]))
                    except:
                        pass

                    # Method 2: Use control points
                    if len(spline_points) == 0:
                        try:
                            if hasattr(entity, 'control_points'):
                                for point in entity.control_points:
                                    spline_points.append((point[0], point[1]))
                            elif hasattr(entity, 'get_control_points'):
                                for point in entity.get_control_points():
                                    spline_points.append((point[0], point[1]))
                        except:
                            pass

                    # Method 3: Use fit points
                    if len(spline_points) == 0:
                        try:
                            if hasattr(entity, 'fit_points'):
                                for point in entity.fit_points:
                                    spline_points.append((point[0], point[1]))
                            elif hasattr(entity, 'get_fit_points'):
                                for point in entity.get_fit_points():
                                    spline_points.append((point[0], point[1]))
                        except:
                            pass

                    if len(spline_points) >= 3:
                        transformed_points = transform_points(spline_points, offset, rotation, scale_x, scale_y)
                        vertices, faces = extrude_spline_as_tube(transformed_points, 0.5, extrusion_height,
                                                                 vertex_offset)
                        all_vertices.extend(vertices)
                        all_faces.extend(faces)
                        vertex_offset += len(vertices)
                        entity_count += 1
                        if entity_count % 10 == 0:
                            print(f"[DXF Converter] Processed {entity_count} entities...")

                elif entity_type == 'ELLIPSE':
                    center = entity.dxf.center
                    major_axis = entity.dxf.major_axis
                    ratio = entity.dxf.ratio
                    radius = np.linalg.norm([major_axis[0], major_axis[1]]) * ratio
                    transformed_center = transform_point(center, offset, rotation, scale_x, scale_y)
                    vertices, faces = extrude_circle(transformed_center, radius, extrusion_height, vertex_offset)
                    all_vertices.extend(vertices)
                    all_faces.extend(faces)
                    vertex_offset += len(vertices)
                    entity_count += 1

            except Exception as e:
                print(f"[DXF Converter] Warning: Failed to process {entity_type}: {e}")
                continue

        print(f"[DXF Converter] Processed {entity_count} entities")

        if not all_vertices:
            print("[DXF Converter] ERROR: No geometry found in DXF file")
            return None

        print(f"[DXF Converter] Total vertices: {len(all_vertices)}, Total faces: {len(all_faces)}")

        # Create mesh using trimesh
        try:
            mesh = trimesh.Trimesh(
                vertices=np.array(all_vertices, dtype=np.float64),
                faces=np.array(all_faces, dtype=np.int32),
                process=True
            )

            # Clean up mesh (using updated API)
            mesh.update_faces(mesh.nondegenerate_faces())
            mesh.update_faces(mesh.unique_faces())
            mesh.remove_infinite_values()
            mesh.fill_holes()

            print(f"[DXF Converter] Mesh created with {len(mesh.vertices)} vertices and {len(mesh.faces)} faces")

        except Exception as e:
            print(f"[DXF Converter] ERROR: Failed to create mesh: {e}")
            return None

        # Generate output path
        input_filename = os.path.basename(input_file)
        input_name_without_ext = os.path.splitext(input_filename)[0]
        glb_path = os.path.join(output_dir, input_name_without_ext + ".glb")
        glb_path = get_unique_output_filename(glb_path)

        # Export as GLB
        try:
            os.makedirs(output_dir, exist_ok=True)

            with open(glb_path, 'wb') as f:
                f.write(mesh.export(file_type='glb'))

            if os.path.exists(glb_path) and os.path.getsize(glb_path) > 0:
                print(f"[DXF Converter] ✓ GLB file created: {glb_path}")
                print(f"[DXF Converter] File size: {os.path.getsize(glb_path)} bytes")
                return glb_path
            else:
                print("[DXF Converter] ERROR: GLB file was not created properly")
                return None

        except Exception as e:
            print(f"[DXF Converter] ERROR: Failed to export GLB: {e}")
            import traceback
            traceback.print_exc()
            return None

    except ImportError as e:
        print(f"[DXF Converter] ERROR: Missing required library: {e}")
        print("[DXF Converter] Please install: pip install ezdxf trimesh numpy")
        return None

    except Exception as e:
        print(f"[DXF Converter] ERROR: Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return None
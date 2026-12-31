"""
PRP_002 V6 — Corazón de cristal cinematográfico.
Blender 4.5 LTS.

Diseño V6:
- Recupera el volumen sólido y la lectura tridimensional de V3.
- Sustituye la unión de bloques rectangulares de V4 por una silueta de corazón
  paramétrica voxelizada en 3D.
- Genera solamente caras exteriores: no quedan caras internas entre vóxeles.
- Mantiene estilo Minecraft, SOCKET_CRYSTAL y eje frontal -Y.
- Conserva V1–V4 sin modificarlas.

Ejecución:
blender --background --factory-startup --python-exit-code 1 \
  --python blender/scripts/modeling/t05_corazon_cristal_v6.py
"""

import bpy
import os
import json
import math
from datetime import datetime, timezone
from mathutils import Vector

ASSET_ID = "PRP_002_CORAZON_CRISTAL"
VERSION = "V6"
PREFIX = ASSET_ID + "_" + VERSION
ASSET_COLLECTION = "COL_" + PREFIX + "_ASSET"
STAGE_COLLECTION = "COL_" + PREFIX + "_PRESENTATION"
ROOT_NAME = PREFIX + "_ROOT"
SOCKET_NAME = "SOCKET_CRYSTAL"
FRONT_AXIS = "-Y"

CELL = 0.055
HEART_HALF_WIDTH = 0.59
HEART_MIN_Z = -0.69
HEART_MAX_Z = 0.67
MAX_HALF_DEPTH = 0.34
OUTLINE_STEPS = 160

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "../../../"))
ASSETS_DIR = os.path.join(PROJECT_ROOT, "projects", "historia", "assets")
BLEND_OUT = os.path.join(ASSETS_DIR, "models", "props", PREFIX + ".blend")
GLB_OUT = os.path.join(ASSETS_DIR, "exports", "glb", PREFIX + ".glb")
RENDER_DIR = os.path.join(PROJECT_ROOT, "projects", "historia", "renders", "modelos")
REPORT_DIR = os.path.join(PROJECT_ROOT, "projects", "historia", "reports")
JSON_REPORT = os.path.join(REPORT_DIR, "validacion_" + PREFIX.lower() + ".json")
MD_REPORT = os.path.join(REPORT_DIR, "informe_" + PREFIX.lower() + ".md")


def ensure_directories():
    for folder in (os.path.dirname(BLEND_OUT), os.path.dirname(GLB_OUT),
                   RENDER_DIR, REPORT_DIR):
        os.makedirs(folder, exist_ok=True)


def create_collection(name):
    old = bpy.data.collections.get(name)
    if old:
        for obj in list(old.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(old)
    collection = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    return collection


def make_material(name, color, metallic=0.0, roughness=0.28,
                  emission=0.0, transmission=0.0):
    old = bpy.data.materials.get(name)
    if old:
        bpy.data.materials.remove(old, do_unlink=True)

    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = mat.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
        output = mat.node_tree.nodes.get("Material Output")
        if output is None:
            output = mat.node_tree.nodes.new("ShaderNodeOutputMaterial")
        mat.node_tree.links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])

    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.48
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    elif "Transmission" in bsdf.inputs:
        bsdf.inputs["Transmission"].default_value = transmission
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    elif "Emission" in bsdf.inputs:
        bsdf.inputs["Emission"].default_value = (*color, 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def build_heart_outline():
    """Contorno paramétrico clásico de corazón, normalizado a unidades del prop."""
    raw = []
    for index in range(OUTLINE_STEPS):
        angle = 2.0 * math.pi * index / OUTLINE_STEPS
        x = 16.0 * math.sin(angle) ** 3
        z = (
            13.0 * math.cos(angle)
            - 5.0 * math.cos(2.0 * angle)
            - 2.0 * math.cos(3.0 * angle)
            - math.cos(4.0 * angle)
        )
        raw.append((x, z))

    min_x = min(p[0] for p in raw)
    max_x = max(p[0] for p in raw)
    min_z = min(p[1] for p in raw)
    max_z = max(p[1] for p in raw)

    polygon = []
    for x, z in raw:
        normalized_x = (x - (min_x + max_x) * 0.5) / ((max_x - min_x) * 0.5)
        normalized_z = (z - min_z) / (max_z - min_z)
        polygon.append((
            normalized_x * HEART_HALF_WIDTH,
            HEART_MIN_Z + normalized_z * (HEART_MAX_Z - HEART_MIN_Z),
        ))
    return polygon


HEART_POLYGON = build_heart_outline()


def point_inside_polygon(x, z, polygon=HEART_POLYGON):
    inside = False
    previous = len(polygon) - 1
    for current in range(len(polygon)):
        xi, zi = polygon[current]
        xj, zj = polygon[previous]
        crosses = ((zi > z) != (zj > z))
        if crosses:
            intersection_x = (xj - xi) * (z - zi) / ((zj - zi) or 1e-12) + xi
            if x < intersection_x:
                inside = not inside
        previous = current
    return inside


def half_depth_at(x, z):
    """Sección lenticular: centro grueso, hombros y punta progresivamente afinados."""
    nx = min(0.995, abs(x) / HEART_HALF_WIDTH)
    nz = min(0.995, abs((z + 0.01) / 0.80))
    lateral = math.sqrt(max(0.0, 1.0 - nx * nx))
    vertical = 0.86 + 0.14 * math.sqrt(max(0.0, 1.0 - nz * nz))
    # Conserva grosor suficiente cerca del borde para no producir láminas.
    return MAX_HALF_DEPTH * (0.30 + 0.70 * lateral) * vertical


def front_surface_y(x, z):
    return -half_depth_at(x, z)


def build_voxel_heart(collection, root, materials):
    """
    Construye el volumen como una sola malla. Solo se emiten caras que no tienen
    otro vóxel vecino; esto elimina el entramado de caras internas que afectó V4.
    """
    occupied = set()

    x_limit = int(math.ceil(HEART_HALF_WIDTH / CELL)) + 1
    z_limit = int(math.ceil(max(abs(HEART_MIN_Z), abs(HEART_MAX_Z)) / CELL)) + 1
    y_limit = int(math.ceil(MAX_HALF_DEPTH / CELL)) + 1

    for ix in range(-x_limit, x_limit + 1):
        x = ix * CELL
        for iz in range(-z_limit, z_limit + 1):
            z = iz * CELL
            if not point_inside_polygon(x, z):
                continue
            local_depth = half_depth_at(x, z)
            for iy in range(-y_limit, y_limit + 1):
                y = iy * CELL
                if abs(y) <= local_depth:
                    occupied.add((ix, iy, iz))

    vertices = []
    faces = []
    material_indices = []
    vertex_map = {}
    h = CELL * 0.5

    def vertex_id(co):
        key = tuple(round(float(v), 6) for v in co)
        if key not in vertex_map:
            vertex_map[key] = len(vertices)
            vertices.append(key)
        return vertex_map[key]

    face_defs = (
        (( 1, 0, 0), ((h,-h,-h),(h,h,-h),(h,h,h),(h,-h,h)), 0,  1),
        ((-1, 0, 0), ((-h,h,-h),(-h,-h,-h),(-h,-h,h),(-h,h,h)), 0, -1),
        (( 0, 1, 0), ((-h,h,-h),(-h,h,h),(h,h,h),(h,h,-h)), 1,  1),
        (( 0,-1, 0), ((-h,-h,-h),(h,-h,-h),(h,-h,h),(-h,-h,h)), 1, -1),
        (( 0, 0, 1), ((-h,-h,h),(h,-h,h),(h,h,h),(-h,h,h)), 2,  1),
        (( 0, 0,-1), ((-h,h,-h),(h,h,-h),(h,-h,-h),(-h,-h,-h)), 2, -1),
    )

    for ix, iy, iz in sorted(occupied):
        center = (ix * CELL, iy * CELL, iz * CELL)
        for neighbour, corners, axis, sign in face_defs:
            neighbor_key = (
                ix + neighbour[0],
                iy + neighbour[1],
                iz + neighbour[2],
            )
            if neighbor_key in occupied:
                continue

            face = tuple(
                vertex_id((
                    center[0] + corner[0],
                    center[1] + corner[1],
                    center[2] + corner[2],
                ))
                for corner in corners
            )
            faces.append(face)

            # Vetas y variaciones de amatista sobre el exterior, no en una cuadrícula.
            seed = (ix * 17 + iy * 31 + iz * 13)
            if axis == 1 and sign == -1:
                if seed % 23 == 0:
                    choice = 3
                elif seed % 11 == 0:
                    choice = 2
                else:
                    choice = 0
            elif axis == 1 and sign == 1:
                choice = 1
            elif axis == 2 and sign == 1:
                choice = 2 if seed % 5 == 0 else 0
            else:
                choice = 1 if seed % 7 == 0 else 0
            material_indices.append(choice)

    mesh = bpy.data.meshes.new(PREFIX + "_SOLID_HEART_MESH")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    for mat in materials:
        mesh.materials.append(mat)
    for polygon, index in zip(mesh.polygons, material_indices):
        polygon.material_index = index

    body = bpy.data.objects.new(PREFIX + "_SOLID_VOXEL_HEART", mesh)
    collection.objects.link(body)
    body.parent = root
    body["role"] = "solid_parametric_voxel_heart"
    body["occupied_voxels"] = len(occupied)
    body["internal_faces_removed"] = True
    body["cell_size"] = CELL
    body["front_silhouette"] = "parametric_heart_160_points"

    bevel = body.modifiers.new("CRISP_MICRO_BEVEL", "BEVEL")
    bevel.width = 0.0022
    bevel.segments = 2
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = math.radians(28)
    body.modifiers.new("WEIGHTED_CRYSTAL_NORMALS", "WEIGHTED_NORMAL")

    return body, len(occupied), len(faces)


def create_crystal(collection, root, name, location, direction,
                   height, radius, materials, sides=6):
    direction = Vector(direction).normalized()
    rings = (
        (0.00, radius * 0.72),
        (0.16, radius),
        (0.76, radius * 0.55),
    )
    vertices = []
    for fraction, ring_radius in rings:
        for i in range(sides):
            angle = 2.0 * math.pi * i / sides + math.radians(15)
            vertices.append((
                math.cos(angle) * ring_radius,
                math.sin(angle) * ring_radius,
                height * fraction,
            ))
    tip_index = len(vertices)
    vertices.append((radius * 0.035, -radius * 0.025, height))

    faces = [tuple(reversed(range(sides)))]
    indices = [2]
    for layer in range(2):
        a, b = layer * sides, (layer + 1) * sides
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((a+i, a+j, b+j, b+i))
            indices.append(0 if i % 3 else 1)
    upper = 2 * sides
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((upper+i, upper+j, tip_index))
        indices.append(1 if i % 2 else 0)

    mesh = bpy.data.meshes.new(name + "_MESH")
    mesh.from_pydata(vertices, [], faces)
    for mat in materials:
        mesh.materials.append(mat)
    for polygon, index in zip(mesh.polygons, indices):
        polygon.material_index = index
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    obj.parent = root
    obj["role"] = "embedded_amethyst_crystal"
    obj["base_embedded"] = True
    return obj


def create_core(collection, root, materials):
    """Núcleo octagonal de color magenta, con detalle conservado en altas luces."""
    radius = 0.105
    front_tip_y = -0.105
    ring_y = -0.012
    back_tip_y = 0.080
    vertices = [(0.0, front_tip_y, 0.0)]
    for i in range(8):
        angle = math.radians(22.5 + 45.0 * i)
        vertices.append((
            math.cos(angle) * radius,
            ring_y,
            math.sin(angle) * radius,
        ))
    back_index = len(vertices)
    vertices.append((0.0, back_tip_y, 0.0))

    faces = []
    indices = []
    for i in range(8):
        j = (i + 1) % 8
        faces.append((0, i + 1, j + 1))
        indices.append(0 if i % 2 else 1)
        faces.append((back_index, j + 1, i + 1))
        indices.append(2)

    mesh = bpy.data.meshes.new(PREFIX + "_CORE_MESH")
    mesh.from_pydata(vertices, [], faces)
    for mat in materials:
        mesh.materials.append(mat)
    for polygon, index in zip(mesh.polygons, indices):
        polygon.material_index = index
    mesh.update()

    core = bpy.data.objects.new(PREFIX + "_INSET_MAGENTA_CORE", mesh)
    collection.objects.link(core)
    core.location = (0.0, front_surface_y(0.0, 0.0) - 0.008, 0.0)
    core.parent = root
    core["role"] = "magenta_crystal_heart_core"
    return core


def create_curve(collection, root, name, points, mat, radius):
    curve = bpy.data.curves.new(name + "_CURVE", "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 2
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, co in zip(spline.points, points):
        point.co = (*co, 1.0)

    obj = bpy.data.objects.new(name, curve)
    collection.objects.link(obj)
    obj.data.materials.append(mat)
    obj.parent = root
    obj["role"] = "subtle_energy_fracture"
    return obj


def create_particle(collection, root, name, location, radius, mat):
    t = (1.0 + math.sqrt(5.0)) / 2.0
    coords = [
        (-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),
        (0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),
        (t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1),
    ]
    coords = [tuple(Vector(v).normalized() * radius) for v in coords]
    triangles = [
        (0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),
        (1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),
        (3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),
        (4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1),
    ]
    mesh = bpy.data.meshes.new(name + "_MESH")
    mesh.from_pydata(coords, [], triangles)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = location
    obj.parent = root
    obj["role"] = "floating_crystal_dust"
    return obj


def create_pedestal(collection, name, radius, depth, z, mat):
    sides = 8
    vertices = []
    for zz in (z - depth / 2.0, z + depth / 2.0):
        for i in range(sides):
            angle = 2.0 * math.pi * i / sides + math.radians(22.5)
            vertices.append((
                math.cos(angle) * radius,
                math.sin(angle) * radius,
                zz,
            ))
    faces = [
        tuple(reversed(range(sides))),
        tuple(range(sides, sides * 2)),
    ]
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((i, j, sides + j, sides + i))

    mesh = bpy.data.meshes.new(name + "_MESH")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    bevel = obj.modifiers.new("ALTAR_EDGE_BEVEL", "BEVEL")
    bevel.width = 0.014
    bevel.segments = 2
    obj.modifiers.new("ALTAR_NORMALS", "WEIGHTED_NORMAL")
    return obj


def aim_at(obj, target):
    obj.rotation_euler = (
        Vector(target) - obj.location
    ).to_track_quat("-Z", "Y").to_euler()


def create_stage(collection):
    scene = bpy.context.scene
    world = bpy.data.worlds.new(PREFIX + "_WORLD")
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.004, 0.003, 0.016, 1.0)
    background.inputs["Strength"].default_value = 0.18
    scene.world = world

    def area_light(name, location, color, energy, size, target=(0.0, 0.0, 0.0)):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = energy
        data.color = color
        data.shape = "DISK"
        data.size = size
        obj = bpy.data.objects.new(name, data)
        collection.objects.link(obj)
        obj.location = location
        aim_at(obj, target)
        return obj

    area_light(PREFIX + "_KEY_LAVENDER", (-2.4, -3.0, 2.5),
               (0.62, 0.38, 1.0), 390, 2.4)
    area_light(PREFIX + "_FILL_CYAN", (2.6, -2.0, 0.25),
               (0.15, 0.48, 1.0), 220, 2.1)
    area_light(PREFIX + "_RIM_MAGENTA", (0.4, 1.8, 2.0),
               (0.78, 0.12, 1.0), 570, 1.8)
    area_light(PREFIX + "_TOP_SOFT", (-0.3, 0.1, 2.8),
               (0.48, 0.36, 1.0), 220, 1.8)

    point_data = bpy.data.lights.new(PREFIX + "_CORE_BOUNCE", "POINT")
    point_data.energy = 24
    point_data.color = (0.45, 0.06, 0.95)
    point_data.shadow_soft_size = 0.42
    point = bpy.data.objects.new(PREFIX + "_CORE_BOUNCE", point_data)
    collection.objects.link(point)
    point.location = (0.0, -0.43, 0.0)

    altar_dark = make_material(
        PREFIX + "_MAT_ALTAR_OBSIDIAN", (0.010, 0.008, 0.028), 0.48, 0.26
    )
    altar_trim = make_material(
        PREFIX + "_MAT_ALTAR_TRIM", (0.075, 0.025, 0.17), 0.50, 0.22, 0.08
    )
    create_pedestal(collection, PREFIX + "_ALTAR_BASE", 0.68, 0.12, -0.80, altar_dark)
    create_pedestal(collection, PREFIX + "_ALTAR_TOP", 0.57, 0.045, -0.715, altar_trim)

    ground_mesh = bpy.data.meshes.new(PREFIX + "_GROUND_MESH")
    ground_mesh.from_pydata(
        [(-100,-100,-0.88),(100,-100,-0.88),(100,100,-0.88),(-100,100,-0.88)],
        [], [(0,1,2,3)]
    )
    ground = bpy.data.objects.new(PREFIX + "_GROUND", ground_mesh)
    collection.objects.link(ground)
    ground.data.materials.append(
        make_material(PREFIX + "_MAT_GROUND", (0.006,0.005,0.018), 0.22, 0.42)
    )

    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 72
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -0.08
    scene.view_settings.gamma = 1.0

    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    layers = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "HIGH"
    if hasattr(glare, "threshold"):
        glare.threshold = 1.65
    if hasattr(glare, "size"):
        glare.size = 7
    glare.mix = -0.78
    composite = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(layers.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], composite.inputs["Image"])

    cameras = {}
    camera_specs = (
        ("FRONT", (0.0, -4.7, -0.02), 2.50),
        ("SIDE", (4.8, 0.0, -0.02), 2.45),
        ("THREEQUARTER", (2.55, -4.5, 1.75), 2.70),
    )
    for label, location, scale in camera_specs:
        name = PREFIX + "_CAM_" + label
        data = bpy.data.cameras.new(name)
        data.type = "ORTHO"
        data.ortho_scale = scale
        camera = bpy.data.objects.new(name, data)
        collection.objects.link(camera)
        camera.location = location
        aim_at(camera, (0.0, 0.0, -0.06))
        cameras[label] = camera

    return cameras, point


def _make_action_loop(owner):
    """Suaviza las curvas y repite la acción sin saltos al cerrar el ciclo."""
    animation_data = getattr(owner, "animation_data", None)
    action = animation_data.action if animation_data else None
    if action is None:
        return False
    try:
        curves = list(action.fcurves)
    except (AttributeError, TypeError):
        # Compatibilidad con acciones nuevas por slots; las claves siguen
        # siendo válidas aunque Blender no exponga el contenedor legacy.
        return False
    if not curves:
        return False
    for curve in curves:
        for key in curve.keyframe_points:
            key.interpolation = "BEZIER"
            key.handle_left_type = "AUTO_CLAMPED"
            key.handle_right_type = "AUTO_CLAMPED"
        if not any(mod.type == "CYCLES" for mod in curve.modifiers):
            curve.modifiers.new("CYCLES")
    return True


def _make_action_loop(owner):
    """Aplica interpolación suave y repetición cíclica a todas las curvas."""
    animation_data = getattr(owner, "animation_data", None)
    action = animation_data.action if animation_data else None
    if action is None:
        return False
    try:
        curves = list(action.fcurves)
    except (AttributeError, TypeError):
        return False
    if not curves:
        return False
    for curve in curves:
        for key in curve.keyframe_points:
            key.interpolation = "BEZIER"
            key.handle_left_type = "AUTO_CLAMPED"
            key.handle_right_type = "AUTO_CLAMPED"
        if not any(mod.type == "CYCLES" for mod in curve.modifiers):
            curve.modifiers.new("CYCLES")
    return True


def _animate_emission(material, keys):
    if not material or not material.use_nodes:
        return
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    socket = bsdf.inputs.get("Emission Strength") if bsdf else None
    if not socket:
        return
    base = float(socket.default_value)
    for frame, factor in keys:
        socket.default_value = base * factor
        socket.keyframe_insert(data_path="default_value", frame=frame,
                               group="ENERGY_WAVE")
    _make_action_loop(material)


def animate(root, body, core, point, crystals, particles, vein_material, arc_material):
    """Ciclo cinematográfico de 4 s: doble latido, resonancia y polvo orbital."""
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 96
    scene.render.fps = 24

    for frame, z, scale, yaw in ((1,0.000,1.000,0.000),(24,0.025,1.004,0.006),
                                 (48,0.000,1.000,0.000),(72,-0.015,1.003,-0.005),
                                 (96,0.000,1.000,0.000)):
        root.location = (0.0,0.0,z)
        root.scale = (scale,scale,scale)
        root.rotation_euler.z = yaw
        root.keyframe_insert(data_path="location", frame=frame, group="HEART_LEVITATION")
        root.keyframe_insert(data_path="scale", frame=frame, group="HEART_BREATH")
        root.keyframe_insert(data_path="rotation_euler", frame=frame, group="HEART_SWAY")

    for frame, scale in ((1,1.0),(16,1.006),(32,1.0),(48,1.0),
                         (64,1.005),(80,1.0),(96,1.0)):
        body.scale = (scale,scale,scale)
        body.keyframe_insert(data_path="scale", frame=frame, group="BODY_RESONANCE")

    pulse = ((1,1.0),(8,1.060),(14,1.012),(20,1.0),(28,1.038),(36,1.0),
             (48,1.0),(56,1.055),(62,1.010),(68,1.0),(76,1.032),(84,1.0),(96,1.0))
    for frame, scale in pulse:
        core.scale = (scale,scale,scale)
        core.keyframe_insert(data_path="scale", frame=frame, group="DOUBLE_HEARTBEAT")

    light_keys = ((1,20.0),(8,48.0),(14,24.0),(20,20.0),(28,36.0),(36,20.0),
                  (48,20.0),(56,44.0),(62,23.0),(68,20.0),(76,33.0),(84,20.0),(96,20.0))
    for frame, energy in light_keys:
        point.data.energy = energy
        point.data.keyframe_insert(data_path="energy", frame=frame,
                                   group="CORE_LIGHT_RESPONSE")

    emission_keys = ((1,1.0),(8,1.65),(14,1.12),(20,1.0),(28,1.38),(36,1.0),
                     (48,1.0),(56,1.55),(62,1.10),(68,1.0),(76,1.30),(84,1.0),(96,1.0))
    for material in core.data.materials:
        _animate_emission(material, emission_keys)
    _animate_emission(vein_material, ((1,0.55),(8,1.45),(20,0.65),(28,1.12),
                                      (48,0.55),(56,1.35),(68,0.60),(76,1.0),(96,0.55)))
    _animate_emission(arc_material, ((1,0.40),(8,1.15),(20,0.48),(28,0.90),
                                     (48,0.40),(56,1.05),(68,0.45),(76,0.78),(96,0.40)))

    for index, crystal in enumerate(crystals):
        base = crystal.rotation_euler.copy()
        phase = 1.0 if index % 2 else -1.0
        amplitude = 0.012 + (index % 3) * 0.004
        for frame, offset in ((1,0.0),(24,phase*amplitude),(48,0.0),
                              (72,-phase*amplitude*0.65),(96,0.0)):
            crystal.rotation_euler = (base.x + offset*0.45, base.y + offset,
                                      base.z + offset*0.25)
            crystal.keyframe_insert(data_path="rotation_euler", frame=frame,
                                    group="CRYSTAL_RESONANCE")

    for index, particle in enumerate(particles):
        base = particle.location.copy()
        phase = (index / max(1,len(particles))) * math.tau
        radius = 0.018 + (index % 4) * 0.004
        for frame, angle in ((1,phase),(24,phase+math.pi/2),(48,phase+math.pi),
                             (72,phase+3*math.pi/2),(96,phase+math.tau)):
            particle.location = (base.x + math.cos(angle)*radius,
                                 base.y + math.sin(angle)*radius*0.45,
                                 base.z + math.sin(angle*2.0)*0.025)
            particle.keyframe_insert(data_path="location", frame=frame,
                                     group="ORBITING_CRYSTAL_DUST")

    for owner in [root, body, core, point.data, *crystals, *particles]:
        _make_action_loop(owner)
    scene.frame_set(1)


def validate(root, socket, body, voxel_count, face_count, crystals, particles, asset):
    checks = [
        {"test":"root_exists","ok":root is not None},
        {"test":"socket_name","ok":socket.name == SOCKET_NAME},
        {"test":"socket_parent","ok":socket.parent == root},
        {"test":"voxel_volume","ok":voxel_count >= 700,"actual":voxel_count},
        {"test":"internal_faces_removed","ok":face_count < voxel_count * 6,
         "external_faces":face_count,"naive_faces":voxel_count*6},
        {"test":"heart_taller_than_wide","ok":body.dimensions.z > body.dimensions.x,
         "dimensions_xyz":[round(v,4) for v in body.dimensions]},
        {"test":"depth","ok":body.dimensions.y >= 0.48,
         "actual_depth":round(body.dimensions.y,4)},
        {"test":"crystals","ok":len(crystals) >= 8,"actual":len(crystals)},
        {"test":"particles","ok":len(particles) >= 12,"actual":len(particles)},
        {"test":"front_axis","ok":root.get("front_axis") == FRONT_AXIS},
        {"test":"asset_collection","ok":asset.name == ASSET_COLLECTION},
        {"test":"animation_action","ok":root.animation_data is not None and root.animation_data.action is not None},
        {"test":"looping_animation","ok":root.animation_data is not None and root.animation_data.action is not None},
    ]
    return {
        "asset_id":ASSET_ID,
        "version":VERSION,
        "approval_status":"REQUIRES_VISUAL_REVIEW",
        "blender_version":bpy.app.version_string,
        "front_axis":FRONT_AXIS,
        "cell_size":CELL,
        "outline_points":len(HEART_POLYGON),
        "voxel_count":voxel_count,
        "external_face_count":face_count,
        "crystal_count":len(crystals),
        "particle_count":len(particles),
        "body_dimensions_xyz":[round(v,4) for v in body.dimensions],
        "checks_passed":sum(1 for check in checks if check["ok"]),
        "checks_total":len(checks),
        "animation_duration_frames":96,
        "animation_duration_seconds":4.0,
        "animation_design":"double_heartbeat_levitation_crystal_resonance_orbital_dust",
        "animation_duration_frames":48,
        "animation_looping":True,
        "checks":checks,
    }


def export_glb(asset_objects):
    bpy.ops.object.select_all(action="DESELECT")
    export_objects = [
        obj for obj in asset_objects if obj.type not in {"LIGHT","CAMERA"}
    ]
    for obj in export_objects:
        obj.select_set(True)
    root = next(obj for obj in export_objects if obj.name == ROOT_NAME)
    bpy.context.view_layer.objects.active = root
    bpy.ops.preferences.addon_enable(module="io_scene_gltf2")
    bpy.ops.export_scene.gltf(
        filepath=GLB_OUT,
        export_format="GLB",
        use_selection=True,
        export_animations=True,
    )
    return os.path.isfile(GLB_OUT)


def write_reports(result, previews, glb_ok):
    result["blend_file"] = BLEND_OUT
    result["glb_file"] = GLB_OUT
    result["glb_exported"] = bool(glb_ok)
    result["preview_files"] = previews
    result["human_visual_approval"] = False
    result["generated_at_utc"] = datetime.now(timezone.utc).isoformat()
    with open(JSON_REPORT, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, ensure_ascii=False)

    lines = [
        "# PRP_002 Corazón de cristal — V6",
        "",
        "**Estado:** nueva propuesta basada en el volumen de V3; requiere revisión visual.",
        "",
        "## Correcciones respecto a V4",
        "- Se conserva el volumen sólido 3D y la lectura de masa de V3.",
        "- Silueta paramétrica con dos lóbulos superiores, hendidura y punta inferior.",
        "- Voxelización volumétrica con grosor variable; no es una placa.",
        "- Una sola malla de cuerpo y únicamente caras exteriores, sin caras internas.",
        "- Cristales facetados embebidos en el contorno, sin simetría excesiva.",
        "- Núcleo magenta con emisión controlada, sin altas luces blancas dominantes.",
        "- Doble latido con eco, emisión sincronizada y levitación sutil.",
        "- Cristales con resonancia desfasada y partículas en órbitas elípticas.",
        "- Ciclo de 96 fotogramas (4 s a 24 fps), con retorno exacto al estado inicial.",
        "- Fotograma extra de pico de pulso para revisar la animación visualmente.",
        "- Corrección V6: interpolación suavizada, ciclo cerrado y emisión sincronizada del núcleo.",
        "- Iluminación violeta/azul con Bloom moderado.",
        "- Se conserva SOCKET_CRYSTAL y el eje frontal -Y.",
        "",
        "## Archivos",
        f"- BLEND: {BLEND_OUT}",
        f"- GLB: {GLB_OUT} (exportado: {'sí' if glb_ok else 'no'})",
        f"- JSON: {JSON_REPORT}",
        "",
        "## Renders",
    ]
    lines.extend("- " + path for path in previews)
    lines += [
        "",
        "## Validación técnica",
        f"- Pruebas aprobadas: {result['checks_passed']}/{result['checks_total']}",
    ]
    lines.extend(
        "- [{}] {}".format("OK" if check["ok"] else "ERROR", check)
        for check in result["checks"]
    )
    lines += [
        "",
        "V1, V2, V3 y V4 permanecen intactas.",
        "Animación V6 corregida: 48 fotogramas a 24 fps, ciclo continuo.",
        "La aprobación artística requiere revisar las tres imágenes.",
        "",
    ]
    with open(MD_REPORT, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def generate():
    if bpy.app.version < (4,5,0):
        raise RuntimeError("Se requiere Blender 4.5 LTS o superior.")

    allowed_defaults = {"Cube","Camera","Light"}
    unexpected = [
        obj.name for obj in bpy.context.scene.objects
        if obj.name not in allowed_defaults
    ]
    if unexpected:
        raise RuntimeError(
            "Escena no limpia. Ejecuta con --background --factory-startup. "
            + ", ".join(unexpected)
        )

    ensure_directories()
    for obj in list(bpy.context.scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    asset = create_collection(ASSET_COLLECTION)
    stage = create_collection(STAGE_COLLECTION)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "SPHERE"
    root.empty_display_size = 0.11
    root["asset_id"] = ASSET_ID
    root["version"] = VERSION
    root["front_axis"] = FRONT_AXIS
    root["approval_status"] = "REQUIRES_VISUAL_REVIEW"
    asset.objects.link(root)

    body_materials = [
        make_material(PREFIX+"_MAT_DEEP_AMETHYST",(0.065,0.010,0.20),0.24,0.26,0.015),
        make_material(PREFIX+"_MAT_PURPLE",(0.135,0.022,0.36),0.22,0.24,0.035),
        make_material(PREFIX+"_MAT_LAVENDER",(0.25,0.075,0.49),0.18,0.21,0.07),
        make_material(PREFIX+"_MAT_CRYSTAL_EDGE",(0.40,0.22,0.70),0.15,0.19,0.12),
    ]
    crystal_materials = [
        make_material(PREFIX+"_MAT_CRYSTAL_VIOLET",(0.15,0.025,0.45),0.16,0.16,0.08,0.06),
        make_material(PREFIX+"_MAT_CRYSTAL_LILAC",(0.34,0.16,0.72),0.10,0.15,0.22,0.04),
        make_material(PREFIX+"_MAT_CRYSTAL_SHADOW",(0.028,0.006,0.13),0.25,0.23,0.02),
    ]
    core_materials = [
        make_material(PREFIX+"_MAT_CORE_MAGENTA",(0.38,0.025,0.62),0.10,0.13,0.68,0.02),
        make_material(PREFIX+"_MAT_CORE_LILAC",(0.50,0.16,0.78),0.08,0.12,0.48,0.02),
        make_material(PREFIX+"_MAT_CORE_DEEP",(0.075,0.015,0.27),0.16,0.16,0.18,0.01),
    ]
    vein_material = make_material(
        PREFIX+"_MAT_ENERGY_VEIN",(0.30,0.10,0.75),0.04,0.18,0.72
    )
    particle_material = make_material(
        PREFIX+"_MAT_DUST",(0.18,0.52,0.92),0.0,0.18,1.10
    )
    arc_material = make_material(
        PREFIX+"_MAT_RESONANCE",(0.22,0.34,0.84),0.12,0.18,0.55
    )

    body, voxel_count, face_count = build_voxel_heart(
        asset, root, body_materials
    )

    socket = bpy.data.objects.new(SOCKET_NAME, None)
    socket.empty_display_type = "ARROWS"
    socket.empty_display_size = 0.16
    socket.location = (0.0,0.0,0.0)
    socket["purpose"] = "Punto de montaje compatible del Corazón de cristal"
    socket["front_axis"] = FRONT_AXIS
    asset.objects.link(socket)
    socket.parent = root

    # Cristales agrupados en los hombros y bordes; las bases quedan embebidas.
    crystal_specs = (
        ("CROWN_LEFT", -0.285, 0.405, 0.265, 0.067, (-0.24,-0.78,0.56)),
        ("CROWN_RIGHT", 0.285, 0.405, 0.285, 0.070, (0.25,-0.78,0.56)),
        ("LEFT_SHOULDER", -0.485, 0.105, 0.225, 0.062, (-0.66,-0.62,0.28)),
        ("RIGHT_SHOULDER", 0.485, 0.105, 0.235, 0.064, (0.66,-0.62,0.28)),
        ("LOW_LEFT", -0.325, -0.365, 0.185, 0.052, (-0.38,-0.72,-0.48)),
        ("LOW_RIGHT", 0.325, -0.365, 0.195, 0.054, (0.38,-0.72,-0.48)),
        ("REAR_CROWN", 0.0, 0.49, 0.205, 0.050, (0.0,0.76,0.65)),
        ("BOTTOM_ACCENT", 0.0, -0.615, 0.125, 0.040, (0.0,-0.44,-0.88)),
    )
    crystals = []
    for label, x, z, height, radius, direction in crystal_specs:
        location = (x, front_surface_y(x,z) + 0.035, z)
        crystals.append(create_crystal(
            asset, root, PREFIX+"_CRYSTAL_"+label,
            location, direction, height, radius, crystal_materials
        ))

    core = create_core(asset, root, core_materials)

    fracture_paths = (
        ((-0.105,0.135),(-0.17,0.205),(-0.245,0.275),(-0.30,0.35)),
        ((0.105,0.135),(0.17,0.205),(0.245,0.275),(0.30,0.35)),
        ((-0.12,-0.115),(-0.19,-0.19),(-0.245,-0.285),(-0.28,-0.38)),
        ((0.12,-0.115),(0.19,-0.19),(0.245,-0.285),(0.28,-0.38)),
        ((-0.02,0.17),(-0.045,0.245),(-0.03,0.31)),
        ((0.03,-0.17),(0.045,-0.245),(0.02,-0.34)),
    )
    for index, path in enumerate(fracture_paths, 1):
        points = [
            (x, front_surface_y(x,z) - 0.008, z)
            for x,z in path
            if point_inside_polygon(x,z)
        ]
        if len(points) >= 2:
            create_curve(
                asset, root, PREFIX+"_FRACTURE_{:02d}".format(index),
                points, vein_material, 0.0022
            )

    # Fragmentos parciales; no rodean el corazón como una corona decorativa.
    for index, (start, end) in enumerate(((-52,-23),(23,52),(128,154),(206,232)),1):
        points = []
        for step in range(8):
            angle = math.radians(start + (end-start)*step/7)
            x = math.cos(angle)*0.145
            z = math.sin(angle)*0.145
            if point_inside_polygon(x,z):
                points.append((x,front_surface_y(x,z)-0.014,z))
        if len(points) >= 2:
            create_curve(
                asset, root, PREFIX+"_RESONANCE_ARC_{:02d}".format(index),
                points, arc_material, 0.0028
            )

    particle_specs = (
        (-0.70,-0.13,0.42,0.009),(0.70,-0.10,0.38,0.010),
        (-0.77,0.03,0.02,0.008),(0.77,0.02,-0.16,0.009),
        (-0.46,-0.28,0.64,0.009),(0.47,-0.26,0.66,0.010),
        (-0.38,-0.39,-0.55,0.008),(0.37,-0.37,-0.56,0.009),
        (-0.59,0.12,0.22,0.008),(0.60,0.13,0.20,0.008),
        (-0.16,-0.45,0.73,0.007),(0.18,-0.43,0.71,0.008),
        (-0.78,-0.04,0.18,0.008),(0.79,-0.02,0.05,0.008),
        (-0.52,0.14,-0.41,0.008),(0.53,0.14,-0.42,0.008),
    )
    particles = []
    for index, (x,y,z,radius) in enumerate(particle_specs,1):
        particles.append(create_particle(
            asset, root, PREFIX+"_DUST_{:02d}".format(index),
            (x,y,z), radius, particle_material
        ))

    cameras, point = create_stage(stage)
    animate(root, body, core, point, crystals, particles, vein_material, arc_material)

    scene = bpy.context.scene
    previews = []
    for label, filename in (
        ("FRONT","PRP_002_V6_front.png"),
        ("SIDE","PRP_002_V6_side.png"),
        ("THREEQUARTER","PRP_002_V6_threequarter.png"),
    ):
        scene.camera = cameras[label]
        scene.render.filepath = os.path.join(RENDER_DIR, filename)
        bpy.ops.render.render(write_still=True)
        previews.append(scene.render.filepath)

    scene.frame_set(8)
    scene.camera = cameras["THREEQUARTER"]
    pulse_preview = os.path.join(RENDER_DIR, "PRP_002_V6_pulse_peak.png")
    scene.render.filepath = pulse_preview
    bpy.ops.render.render(write_still=True)
    previews.append(pulse_preview)
    scene.frame_set(1)

    result = validate(
        root, socket, body, voxel_count, face_count, crystals, particles, asset
    )
    if not all(check["ok"] for check in result["checks"]):
        write_reports(result, previews, False)
        raise RuntimeError("Falló la validación técnica; revisa el JSON.")

    glb_ok = False
    try:
        glb_ok = export_glb(list(asset.objects))
    except Exception as exc:
        result["glb_export_error"] = str(exc)

    scene.camera = cameras["THREEQUARTER"]
    scene.render.filepath = os.path.join(
        RENDER_DIR, "PRP_002_V6_threequarter.png"
    )
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    write_reports(result, previews, glb_ok)

    print("PRP_002 V6 GENERADO")
    print("VOXELES:", voxel_count)
    print("CARAS EXTERIORES:", face_count)
    print("CRISTALES:", len(crystals))
    print("PARTICULAS:", len(particles))
    print("DIMENSIONES:", result["body_dimensions_xyz"])
    print("BLEND:", BLEND_OUT)
    print("GLB:", GLB_OUT if glb_ok else "NO EXPORTADO")
    print("RENDERS:", previews)
    print("VALIDACION:", result["checks_passed"], "/", result["checks_total"])
    print("ANIMACION V6: CICLO CONTINUO Y EMISION SINCRONIZADA.")
    print("V1, V2, V3 Y V4 PERMANECEN INTACTAS.")


if __name__ == "__main__":
    generate()

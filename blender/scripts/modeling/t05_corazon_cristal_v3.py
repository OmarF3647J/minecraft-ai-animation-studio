"""
PRP_002 V3 — Corazón de cristal de volumen completo.
Blender 4.5 LTS.

Ejecutar desde la raíz del repositorio:
blender --background --factory-startup --python-exit-code 1 \
  --python blender/scripts/modeling/t05_corazon_cristal_v3.py

V3 genera archivos independientes. No modifica V1 ni V2.
Mantiene SOCKET_CRYSTAL y el eje frontal -Y para integración.
"""

import bpy
import os
import json
import math
from datetime import datetime, timezone
from mathutils import Vector

ASSET_ID = "PRP_002_CORAZON_CRISTAL"
VERSION = "V3"
PREFIX = ASSET_ID + "_" + VERSION
ASSET_COLLECTION = "COL_" + PREFIX + "_ASSET"
STAGE_COLLECTION = "COL_" + PREFIX + "_PRESENTATION"
ROOT_NAME = PREFIX + "_ROOT"
SOCKET_NAME = "SOCKET_CRYSTAL"
CELL = 0.075
FRONT_AXIS = "-Y"

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "../../../"))
ASSETS_DIR = os.path.join(PROJECT_ROOT, "projects", "historia", "assets")
BLEND_OUT = os.path.join(ASSETS_DIR, "models", "props", PREFIX + ".blend")
GLB_OUT = os.path.join(ASSETS_DIR, "exports", "glb", PREFIX + ".glb")
RENDER_DIR = os.path.join(PROJECT_ROOT, "projects", "historia", "renders", "modelos")
REPORT_DIR = os.path.join(PROJECT_ROOT, "projects", "historia", "reports")
JSON_REPORT = os.path.join(REPORT_DIR, "validacion_" + PREFIX.lower() + ".json")
MD_REPORT = os.path.join(REPORT_DIR, "informe_" + PREFIX.lower() + ".md")

# Unión de dos lóbulos superiores, un volumen central y una punta inferior.
# Cada tupla: centro X/Y/Z, radios X/Y/Z.
ELLIPSOIDS = (
    (-0.225, 0.0, 0.175, 0.305, 0.315, 0.285),
    ( 0.225, 0.0, 0.175, 0.305, 0.315, 0.285),
    ( 0.000, 0.0,-0.045, 0.430, 0.355, 0.365),
    ( 0.000, 0.0,-0.295, 0.245, 0.255, 0.315),
)

CRYSTAL_SPECS = (
    ("CROWN_LEFT",   -0.285,  0.270, 0.36, 0.082, (-0.28, -0.82, 0.50)),
    ("CROWN_RIGHT",   0.285,  0.265, 0.40, 0.088, ( 0.30, -0.80, 0.52)),
    ("LEFT_SHOULDER",-0.440,  0.015, 0.29, 0.074, (-0.66, -0.68, 0.20)),
    ("RIGHT_SHOULDER",0.440,  0.005, 0.32, 0.078, ( 0.67, -0.67, 0.18)),
    ("LOW_LEFT",    -0.255, -0.345, 0.24, 0.062, (-0.38, -0.82,-0.43)),
    ("LOW_RIGHT",    0.255, -0.345, 0.26, 0.064, ( 0.40, -0.80,-0.44)),
    ("TOP_SHARD",    0.000,  0.425, 0.23, 0.055, ( 0.02, -0.62, 0.78)),
    ("SIDE_LEFT",   -0.505, -0.170, 0.21, 0.058, (-0.82, -0.48,-0.10)),
    ("SIDE_RIGHT",   0.505, -0.170, 0.22, 0.060, ( 0.82, -0.48,-0.08)),
    ("REAR_CROWN",   0.035,  0.245, 0.25, 0.060, ( 0.12,  0.80, 0.55)),
)


def ensure_directories():
    for folder in (os.path.dirname(BLEND_OUT), os.path.dirname(GLB_OUT),
                   RENDER_DIR, REPORT_DIR):
        os.makedirs(folder, exist_ok=True)


def clean_generated_collection(name):
    old = bpy.data.collections.get(name)
    if old is None:
        return
    for obj in list(old.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(old)


def create_collection(name):
    clean_generated_collection(name)
    collection = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    return collection


def make_material(name, color, metallic=0.0, roughness=0.3,
                  emission=0.0, transmission=0.0):
    old = bpy.data.materials.get(name)
    if old:
        bpy.data.materials.remove(old, do_unlink=True)
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        output = nodes.get("Material Output") or nodes.new("ShaderNodeOutputMaterial")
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


def in_heart(x, y, z):
    for cx, cy, cz, rx, ry, rz in ELLIPSOIDS:
        q = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2
        if q <= 1.0:
            return True
    return False


def front_surface_y(x, z):
    """Frente (-Y) del volumen en una coordenada X/Z."""
    half_depth = 0.0
    for cx, cy, cz, rx, ry, rz in ELLIPSOIDS:
        q = ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2
        if q <= 1.0:
            half_depth = max(half_depth, ry * math.sqrt(max(0.0, 1.0 - q)))
    return -half_depth


def build_voxel_volume(collection, root, materials):
    # Ocupación 3D real: no es una placa extruida desde una silueta 2D.
    occupied = set()
    for ix in range(-9, 10):
        x = ix * CELL
        for iy in range(-5, 6):
            y = iy * CELL
            for iz in range(-9, 10):
                z = iz * CELL
                if in_heart(x, y, z):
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

    # (vecino, cuatro esquinas en orden exterior, eje y signo)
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
            key = (ix + neighbour[0], iy + neighbour[1], iz + neighbour[2])
            if key in occupied:
                continue
            face = tuple(vertex_id((center[0] + p[0],
                                    center[1] + p[1],
                                    center[2] + p[2])) for p in corners)
            faces.append(face)

            # El frente y los planos superiores reciben los tonos más claros.
            if axis == 1 and sign == -1:
                choice = 0 if (ix + iz) % 7 else 2
            elif axis == 2 and sign == 1:
                choice = 2 if (ix - iy) % 5 else 3
            elif axis == 0 and sign == 1 and (iz % 4 == 0):
                choice = 2
            else:
                choice = 1 if (ix * 3 + iy * 5 + iz * 7) % 9 == 0 else 0
            material_indices.append(choice)

    mesh = bpy.data.meshes.new(PREFIX + "_FULL_VOLUME_MESH")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    for mat in materials:
        mesh.materials.append(mat)
    for polygon, index in zip(mesh.polygons, material_indices):
        polygon.material_index = index

    body = bpy.data.objects.new(PREFIX + "_FULL_VOXEL_VOLUME", mesh)
    collection.objects.link(body)
    body.parent = root
    body["role"] = "three_dimensional_voxel_heart"
    body["occupied_voxels"] = len(occupied)
    body["cell_size"] = CELL

    bevel = body.modifiers.new("MICRO_BEVEL_CRYSTAL_EDGES", "BEVEL")
    bevel.width = 0.0035
    bevel.segments = 2
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = math.radians(28)
    body.modifiers.new("WEIGHTED_CRYSTAL_NORMALS", "WEIGHTED_NORMAL")
    return body, len(occupied)


def create_crystal(collection, root, name, location, direction,
                   height, radius, mats, sides=6):
    direction = Vector(direction).normalized()
    # El cristal crece desde una base parcialmente embebida hasta una punta.
    rings = ((0.00, radius * 0.72),
             (0.13, radius),
             (0.72, radius * 0.57))
    verts = []
    for z_fraction, ring_radius in rings:
        for i in range(sides):
            angle = 2.0 * math.pi * i / sides + math.radians(15)
            verts.append((math.cos(angle) * ring_radius,
                          math.sin(angle) * ring_radius,
                          height * z_fraction))
    tip_index = len(verts)
    verts.append((radius * 0.06, -radius * 0.04, height))
    faces = [tuple(reversed(range(sides)))]
    indices = [2]
    for layer in range(2):
        start_a = layer * sides
        start_b = (layer + 1) * sides
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((start_a + i, start_a + j,
                          start_b + j, start_b + i))
            indices.append(0 if i % 3 else 1)
    upper = 2 * sides
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((upper + i, upper + j, tip_index))
        indices.append(1 if i % 2 else 0)

    mesh = bpy.data.meshes.new(name + "_MESH")
    mesh.from_pydata(verts, [], faces)
    for mat in mats:
        mesh.materials.append(mat)
    for polygon, index in zip(mesh.polygons, indices):
        polygon.material_index = index
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    obj.parent = root
    obj["role"] = "embedded_amethyst_crystal_cluster"
    obj["base_embedded"] = True
    return obj


def create_core_gem(collection, root, location, mats):
    # Piedra octagonal pequeña, con la punta orientada hacia la cámara (-Y).
    radius = 0.125
    front_tip_y = -0.115
    ring_y = -0.015
    back_tip_y = 0.085
    verts = [(0.0, front_tip_y, 0.0)]
    for i in range(8):
        angle = math.radians(22.5 + 45.0 * i)
        verts.append((math.cos(angle) * radius, ring_y,
                      math.sin(angle) * radius))
    back_index = len(verts)
    verts.append((0.0, back_tip_y, 0.0))
    faces, indices = [], []
    for i in range(8):
        j = (i + 1) % 8
        faces.append((0, i + 1, j + 1))
        indices.append(0 if i % 2 else 1)
        faces.append((back_index, j + 1, i + 1))
        indices.append(2)

    mesh = bpy.data.meshes.new(PREFIX + "_CORE_GEM_MESH")
    mesh.from_pydata(verts, [], faces)
    for mat in mats:
        mesh.materials.append(mat)
    for polygon, index in zip(mesh.polygons, indices):
        polygon.material_index = index
    mesh.update()

    core = bpy.data.objects.new(PREFIX + "_HEART_CORE_GEM", mesh)
    collection.objects.link(core)
    core.location = location
    core.parent = root
    core["role"] = "inset_energy_crystal"
    return core


def create_curve(collection, root, name, points, mat, radius):
    curve = bpy.data.curves.new(name + "_CURVE", "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 2
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, coordinate in zip(spline.points, points):
        point.co = (*coordinate, 1.0)
    obj = bpy.data.objects.new(name, curve)
    collection.objects.link(obj)
    obj.data.materials.append(mat)
    obj.parent = root
    obj["role"] = "embedded_energy_fracture"
    return obj


def create_ico_particle(collection, root, name, location, radius, mat):
    mesh = bpy.data.meshes.new(name + "_MESH")
    # Icosaedro compacto creado manualmente para evitar operadores de contexto.
    t = (1.0 + math.sqrt(5.0)) / 2.0
    raw = [
        (-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),
        (0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),
        (t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)
    ]
    raw = [Vector(v).normalized() * radius for v in raw]
    triangles = [
        (0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),
        (1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),
        (3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),
        (4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)
    ]
    mesh.from_pydata([tuple(v) for v in raw], [], triangles)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = location
    obj.parent = root
    obj["role"] = "floating_crystal_dust"
    return obj


def create_pedestal(collection, name, radius, depth, z, vertices, mat):
    verts = []
    for zz in (z - depth * 0.5, z + depth * 0.5):
        for i in range(vertices):
            angle = 2.0 * math.pi * i / vertices + math.radians(22.5)
            verts.append((math.cos(angle) * radius,
                          math.sin(angle) * radius, zz))
    faces = [tuple(reversed(range(vertices))),
             tuple(range(vertices, vertices * 2))]
    for i in range(vertices):
        j = (i + 1) % vertices
        faces.append((i, j, vertices + j, vertices + i))
    mesh = bpy.data.meshes.new(name + "_MESH")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.data.materials.append(mat)
    bevel = obj.modifiers.new("PEDESTAL_EDGE_BEVEL", "BEVEL")
    bevel.width = 0.018
    bevel.segments = 2
    obj.modifiers.new("PEDESTAL_NORMALS", "WEIGHTED_NORMAL")
    return obj


def aim_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat(
        "-Z", "Y"
    ).to_euler()


def create_volume_atmosphere(collection):
    mesh = bpy.data.meshes.new(PREFIX + "_ATMOSPHERE_MESH")
    # Caja de volumen que envuelve corazón, altar y haces de luz.
    s = 2.35
    verts = [(-s,-s,-s),(s,-s,-s),(s,s,-s),(-s,s,-s),
             (-s,-s,s),(s,-s,s),(s,s,s),(-s,s,s)]
    faces = [(0,3,2,1),(4,5,6,7),(0,1,5,4),
             (1,2,6,5),(2,3,7,6),(3,0,4,7)]
    mesh.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new(PREFIX + "_VOLUMETRIC_ATMOSPHERE", mesh)
    collection.objects.link(obj)
    obj.display_type = "WIRE"
    mat = bpy.data.materials.new(PREFIX + "_MAT_VOLUMETRIC_HAZE")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    volume = nodes.new("ShaderNodeVolumePrincipled")
    volume.inputs["Color"].default_value = (0.19, 0.10, 0.42, 1.0)
    volume.inputs["Density"].default_value = 0.012
    volume.inputs["Anisotropy"].default_value = 0.35
    mat.node_tree.links.new(volume.outputs["Volume"], output.inputs["Volume"])
    mesh.materials.append(mat)
    obj["role"] = "render_only_volumetric_atmosphere"
    return obj


def create_presentation(collection):
    scene = bpy.context.scene
    world = bpy.data.worlds.new(PREFIX + "_WORLD")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.004, 0.003, 0.014, 1.0)
    bg.inputs["Strength"].default_value = 0.16
    scene.world = world

    def area_light(name, location, color, energy, size, target=(0,0,0)):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = energy
        data.shape = "DISK"
        data.size = size
        data.color = color
        obj = bpy.data.objects.new(name, data)
        collection.objects.link(obj)
        obj.location = location
        aim_at(obj, target)
        return obj

    key = area_light(PREFIX + "_KEY_LAVENDER", (-2.5,-3.1,2.6),
                     (0.56,0.34,1.0), 520, 2.6)
    fill = area_light(PREFIX + "_FILL_CYAN", (2.6,-2.1,0.4),
                      (0.16,0.58,1.0), 330, 2.2)
    rim = area_light(PREFIX + "_RIM_MAGENTA", (0.5,1.8,2.1),
                     (0.82,0.12,1.0), 760, 1.8)
    top = area_light(PREFIX + "_TOP_SOFT", (-0.3,0.1,3.0),
                     (0.48,0.48,1.0), 300, 1.9)

    point_data = bpy.data.lights.new(PREFIX + "_CORE_BOUNCE", "POINT")
    point_data.energy = 42
    point_data.color = (0.48,0.08,1.0)
    point_data.shadow_soft_size = 0.42
    point = bpy.data.objects.new(PREFIX + "_CORE_BOUNCE", point_data)
    collection.objects.link(point)
    point.location = (0.0,-0.42,0.0)

    # Dos haces suaves para que el volumen atmosférico sea visible.
    for name, location, color, energy in (
        (PREFIX + "_GODRAY_LEFT", (-1.3,0.8,1.8), (0.56,0.28,1.0), 520),
        (PREFIX + "_GODRAY_RIGHT", (1.5,0.5,1.5), (0.16,0.38,1.0), 420),
    ):
        data = bpy.data.lights.new(name, "SPOT")
        data.energy = energy
        data.color = color
        data.spot_size = math.radians(48)
        data.spot_blend = 0.72
        data.shadow_soft_size = 0.35
        obj = bpy.data.objects.new(name, data)
        collection.objects.link(obj)
        obj.location = location
        aim_at(obj, (0,0,-0.05))

    # Plinto de exhibición: pertenece a la presentación, no al GLB del prop.
    pedestal_dark = make_material(PREFIX + "_MAT_ALTAR_OBSIDIAN",
                                  (0.012,0.010,0.035), 0.48, 0.27)
    pedestal_edge = make_material(PREFIX + "_MAT_ALTAR_EDGE",
                                  (0.075,0.025,0.16), 0.55, 0.22, 0.12)
    create_pedestal(collection, PREFIX + "_ALTAR_BASE",
                    0.68, 0.12, -0.79, 8, pedestal_dark)
    create_pedestal(collection, PREFIX + "_ALTAR_CROWN",
                    0.57, 0.045, -0.705, 8, pedestal_edge)

    ground_mesh = bpy.data.meshes.new(PREFIX + "_GROUND_MESH")
    ground_mesh.from_pydata([(-200,-200,-0.87),(200,-200,-0.87),
                             (200,200,-0.87),(-200,200,-0.87)],
                            [], [(0,1,2,3)])
    ground = bpy.data.objects.new(PREFIX + "_GROUND", ground_mesh)
    collection.objects.link(ground)
    ground_mat = make_material(PREFIX + "_MAT_GROUND",
                               (0.008,0.006,0.022), 0.25, 0.4)
    ground.data.materials.append(ground_mat)

    create_volume_atmosphere(collection)

    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 64
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -0.15
    scene.view_settings.gamma = 1.0

    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    layers = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "HIGH"
    if hasattr(glare, "threshold"):
        glare.threshold = 1.5
    if hasattr(glare, "size"):
        glare.size = 8
    glare.mix = -0.72
    composite = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(layers.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], composite.inputs["Image"])

    cameras = {}
    specs = (
        ("FRONT", (0.0,-4.7,0.02), 2.55),
        ("SIDE", (4.8,0.0,0.02), 2.55),
        ("THREEQUARTER", (2.65,-4.6,2.05), 2.72),
    )
    for label, location, scale in specs:
        name = PREFIX + "_CAM_" + label
        data = bpy.data.cameras.new(name)
        data.type = "ORTHO"
        data.ortho_scale = scale
        data.lens = 55
        obj = bpy.data.objects.new(name, data)
        collection.objects.link(obj)
        obj.location = location
        aim_at(obj, (0.0,0.0,-0.05))
        cameras[label] = obj
    return cameras, point


def animate_core(core, point_light, crystals, particles, core_material):
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 48
    scene.render.fps = 24

    for frame, scale in ((1,1.0),(12,1.035),(24,1.0),(36,1.028),(48,1.0)):
        core.scale = (scale,scale,scale)
        core.keyframe_insert(data_path="scale", frame=frame, group="CORE_PULSE")

    for frame, energy in ((1,34.0),(12,52.0),(24,34.0),(36,47.0),(48,34.0)):
        point_light.data.energy = energy
        point_light.data.keyframe_insert(data_path="energy", frame=frame,
                                         group="CORE_LIGHT_PULSE")

    for index, obj in enumerate(crystals):
        base = obj.rotation_euler.copy()
        delta = 0.012 if index % 2 else -0.012
        for frame, offset in ((1,0.0),(24,delta),(48,0.0)):
            obj.rotation_euler = (base.x,base.y+offset,base.z)
            obj.keyframe_insert(data_path="rotation_euler", frame=frame,
                                group="CRYSTAL_RESONANCE")

    for index, obj in enumerate(particles):
        base_z = obj.location.z
        for frame, z in ((1,base_z-0.025),(24,base_z+0.025),
                         (48,base_z-0.025)):
            obj.location.z = z
            obj.keyframe_insert(data_path="location", frame=frame,
                                group="FLOATING_DUST")

    bsdf = core_material.node_tree.nodes.get("Principled BSDF")
    if bsdf and "Emission Strength" in bsdf.inputs:
        socket = bsdf.inputs["Emission Strength"]
        for frame, strength in ((1,1.65),(12,2.25),(24,1.65),
                                (36,2.05),(48,1.65)):
            socket.default_value = strength
            socket.keyframe_insert(data_path="default_value", frame=frame,
                                   group="CORE_EMISSION_PULSE")


def validate(root, socket, body, voxels, crystals, particles, asset_collection):
    checks = [
        {"test":"root_exists","ok":root is not None},
        {"test":"socket_name","ok":socket.name == SOCKET_NAME},
        {"test":"socket_parent","ok":socket.parent == root},
        {"test":"full_3d_voxel_body","ok":body.type == "MESH" and voxels >= 400,
         "actual_voxels":voxels,"minimum":400},
        {"test":"crystal_clusters","ok":len(crystals) >= 8,
         "actual":len(crystals)},
        {"test":"floating_particles","ok":len(particles) >= 16,
         "actual":len(particles)},
        {"test":"front_axis","ok":root.get("front_axis") == FRONT_AXIS},
        {"test":"asset_collection","ok":asset_collection.name == ASSET_COLLECTION},
        {"test":"body_depth","ok":body.dimensions.y > 0.45,
         "actual_depth":round(body.dimensions.y,4),"minimum":0.45},
    ]
    return {
        "asset_id":ASSET_ID,
        "version":VERSION,
        "approval_status":"REQUIRES_VISUAL_REVIEW",
        "blender_version":bpy.app.version_string,
        "front_axis":FRONT_AXIS,
        "voxel_cell_size":CELL,
        "occupied_voxels":voxels,
        "crystal_clusters":len(crystals),
        "floating_particles":len(particles),
        "body_dimensions_xyz":[round(v,4) for v in body.dimensions],
        "checks_passed":sum(1 for item in checks if item["ok"]),
        "checks_total":len(checks),
        "checks":checks,
    }


def export_glb(asset_objects):
    bpy.ops.object.select_all(action="DESELECT")
    export_objects = [obj for obj in asset_objects
                      if obj.type not in {"LIGHT","CAMERA"}]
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

    with open(JSON_REPORT,"w",encoding="utf-8") as handle:
        json.dump(result,handle,indent=2,ensure_ascii=False)

    lines = [
        "# PRP_002 Corazón de cristal — V3",
        "",
        "**Estado:** propuesta tridimensional; requiere revisión visual.",
        "",
        "## Cambios principales",
        "- Volumen voxel 3D generado por unión de lóbulos y punta inferior.",
        "- Profundidad real variable; ya no es una placa extruida.",
        "- Cristales facetados parcialmente embebidos en el cuerpo.",
        "- Núcleo octagonal reducido e incrustado en el frente.",
        "- Fracturas energéticas finas y fragmentadas alrededor del núcleo.",
        "- Polvo cristalino animado y pulso de energía.",
        "- Altar de exhibición y atmósfera volumétrica solo para render.",
        "- Iluminación de contorno violeta y relleno azul.",
        "- Socket SOCKET_CRYSTAL y eje frontal -Y conservados.",
        "",
        "## Archivos",
        f"- BLEND: {BLEND_OUT}",
        f"- GLB: {GLB_OUT} (exportado: {'sí' if glb_ok else 'no'})",
        f"- Validación: {JSON_REPORT}",
        "",
        "## Vistas",
    ]
    lines.extend("- " + path for path in previews)
    lines += ["","## Validación automática",
              f"- Pruebas aprobadas: {result['checks_passed']}/{result['checks_total']}"]
    lines.extend("- [{}] {}".format("OK" if item["ok"] else "ERROR",item)
                 for item in result["checks"])
    lines += ["","V1 y V2 permanecen intactas.",
              "La validación técnica no sustituye la aprobación artística.",""]
    with open(MD_REPORT,"w",encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def generate():
    if bpy.app.version < (4,5,0):
        raise RuntimeError("Se requiere Blender 4.5 LTS o superior.")
    allowed_defaults = {"Cube","Camera","Light"}
    unexpected = [obj.name for obj in bpy.context.scene.objects
                  if obj.name not in allowed_defaults]
    if unexpected:
        raise RuntimeError(
            "Escena no limpia. Usa --background --factory-startup. "
            "Objetos: " + ", ".join(unexpected)
        )

    ensure_directories()
    for obj in list(bpy.context.scene.objects):
        bpy.data.objects.remove(obj,do_unlink=True)

    asset = create_collection(ASSET_COLLECTION)
    stage = create_collection(STAGE_COLLECTION)

    root = bpy.data.objects.new(ROOT_NAME,None)
    root.empty_display_type = "SPHERE"
    root.empty_display_size = 0.11
    root["asset_id"] = ASSET_ID
    root["version"] = VERSION
    root["front_axis"] = FRONT_AXIS
    root["approval_status"] = "REQUIRES_VISUAL_REVIEW"
    asset.objects.link(root)

    body_materials = [
        make_material(PREFIX+"_MAT_DEEP_AMETHYST",(0.075,0.012,0.24),0.25,0.25,0.05),
        make_material(PREFIX+"_MAT_INDIGO_SHADOW",(0.018,0.012,0.085),0.34,0.31),
        make_material(PREFIX+"_MAT_LAVENDER_FACET",(0.24,0.075,0.48),0.20,0.22,0.12),
        make_material(PREFIX+"_MAT_CRYSTAL_EDGE",(0.42,0.25,0.72),0.16,0.19,0.20),
    ]
    crystal_mats = [
        make_material(PREFIX+"_MAT_AMETHYST",(0.18,0.035,0.52),0.18,0.17,0.12,0.12),
        make_material(PREFIX+"_MAT_AMETHYST_LIGHT",(0.38,0.20,0.78),0.10,0.15,0.30,0.08),
        make_material(PREFIX+"_MAT_AMETHYST_DARK",(0.035,0.008,0.16),0.26,0.23,0.04),
    ]
    core_materials = [
        make_material(PREFIX+"_MAT_CORE_MAGENTA",(0.48,0.055,0.82),0.12,0.12,1.75,0.08),
        make_material(PREFIX+"_MAT_CORE_LILAC",(0.62,0.36,0.95),0.08,0.12,1.25,0.05),
        make_material(PREFIX+"_MAT_CORE_BLUE",(0.10,0.28,0.78),0.16,0.14,0.65,0.05),
    ]
    energy_mat = make_material(PREFIX+"_MAT_ENERGY_VEIN",(0.34,0.10,0.90),
                                0.08,0.18,1.15)
    particle_mat = make_material(PREFIX+"_MAT_CRYSTAL_DUST",(0.24,0.64,1.0),
                                 0.02,0.16,1.7)
    arc_mat = make_material(PREFIX+"_MAT_RESONANCE_ARC",(0.22,0.42,1.0),
                            0.22,0.18,1.0)

    body, voxel_count = build_voxel_volume(asset,root,body_materials)

    socket = bpy.data.objects.new(SOCKET_NAME,None)
    socket.empty_display_type = "ARROWS"
    socket.empty_display_size = 0.16
    socket.location = (0.0,0.0,0.0)
    socket["purpose"] = "Punto de montaje compatible del Corazón de cristal"
    socket["front_axis"] = FRONT_AXIS
    asset.objects.link(socket)
    socket.parent = root

    crystals = []
    for label,x,z,height,radius,direction in CRYSTAL_SPECS:
        surface_y = front_surface_y(x,z)
        location = (x,surface_y+0.018,z)
        crystals.append(create_crystal(
            asset,root,PREFIX+"_CRYSTAL_"+label,location,direction,
            height,radius,crystal_mats
        ))

    # Dos pequeños prismas secundarios en los laterales crean continuidad de silueta.
    for label,x,z,direction in (
        ("LOW_LEFT_SHARD",-0.36,-0.38,(-0.65,-0.45,-0.45)),
        ("LOW_RIGHT_SHARD",0.36,-0.38,(0.65,-0.45,-0.45)),
    ):
        crystals.append(create_crystal(
            asset,root,PREFIX+"_CRYSTAL_"+label,
            (x,front_surface_y(x,z)+0.02,z),direction,
            0.15,0.043,crystal_mats,sides=5
        ))

    core_location = (0.0,front_surface_y(0.0,0.0)+0.018,0.015)
    core = create_core_gem(asset,root,core_location,core_materials)

    # Fracturas ramificadas que nacen junto al núcleo y siguen la superficie.
    fracture_paths = (
        ((-0.115,0.16),(-0.20,0.24),(-0.29,0.29),(-0.36,0.39)),
        (( 0.115,0.16),( 0.21,0.23),( 0.30,0.29),( 0.37,0.38)),
        ((-0.12,-0.12),(-0.20,-0.19),(-0.25,-0.29),(-0.31,-0.39)),
        (( 0.12,-0.12),( 0.20,-0.19),( 0.25,-0.29),( 0.31,-0.39)),
        ((-0.04,0.20),( 0.00,0.28),( 0.02,0.35)),
        (( 0.04,-0.18),( 0.02,-0.28),( 0.00,-0.39)),
    )
    for index,path in enumerate(fracture_paths,1):
        points = [(x,front_surface_y(x,z)-0.009,z) for x,z in path]
        create_curve(asset,root,PREFIX+"_ENERGY_FRACTURE_{:02d}".format(index),
                     points,energy_mat,0.0028)

    # Fragmentos de un arco incompleto: el núcleo domina, no el aro.
    arc_specs = ((-65,-12),(12,72),(112,160),(198,245))
    for index,(start,end) in enumerate(arc_specs,1):
        points=[]
        for step in range(13):
            angle=math.radians(start+(end-start)*step/12)
            x=math.cos(angle)*0.205
            z=0.015+math.sin(angle)*0.205
            points.append((x,front_surface_y(x,z)-0.022,z))
        create_curve(asset,root,PREFIX+"_BROKEN_RESONANCE_ARC_{:02d}".format(index),
                     points,arc_mat,0.004)

    particle_specs = (
        (-0.67,-0.16,0.42,0.012),(0.68,-0.12,0.38,0.014),
        (-0.72,0.06,0.02,0.010),(0.73,0.04,-0.16,0.012),
        (-0.48,-0.31,0.61,0.010),(0.47,-0.28,0.65,0.012),
        (-0.36,-0.42,-0.55,0.011),(0.35,-0.40,-0.57,0.010),
        (-0.60,0.12,0.24,0.010),(0.61,0.14,0.20,0.011),
        (-0.18,-0.47,0.70,0.009),(0.18,-0.44,0.68,0.010),
        (-0.80,-0.03,0.16,0.009),(0.81,-0.02,0.04,0.010),
        (-0.52,0.15,-0.40,0.011),(0.54,0.16,-0.42,0.010),
        (0.00,-0.52,0.63,0.009),(0.00,0.20,-0.67,0.010),
        (-0.75,-0.20,-0.30,0.009),(0.76,-0.18,-0.33,0.010),
    )
    particles=[]
    for index,(x,y,z,radius) in enumerate(particle_specs,1):
        particles.append(create_ico_particle(
            asset,root,PREFIX+"_DUST_{:02d}".format(index),
            (x,y,z),radius,particle_mat
        ))

    cameras,core_light=create_presentation(stage)
    animate_core(core,core_light,crystals,particles,core_materials[0])

    scene=bpy.context.scene
    previews=[]
    for label,filename in (
        ("FRONT","PRP_002_V3_front.png"),
        ("SIDE","PRP_002_V3_side.png"),
        ("THREEQUARTER","PRP_002_V3_threequarter.png"),
    ):
        scene.camera=cameras[label]
        scene.render.filepath=os.path.join(RENDER_DIR,filename)
        bpy.ops.render.render(write_still=True)
        previews.append(scene.render.filepath)

    result=validate(root,socket,body,voxel_count,crystals,particles,asset)
    if not all(item["ok"] for item in result["checks"]):
        write_reports(result,previews,False)
        raise RuntimeError("Falló la validación. Revisa el JSON generado.")

    glb_ok=False
    try:
        glb_ok=export_glb(list(asset.objects))
    except Exception as exc:
        result["glb_export_error"]=str(exc)

    scene.camera=cameras["THREEQUARTER"]
    scene.render.filepath=os.path.join(RENDER_DIR,"PRP_002_V3_threequarter.png")
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    write_reports(result,previews,glb_ok)

    print("PRP_002 V3 GENERADO")
    print("VOXELES:",voxel_count)
    print("CRISTALES:",len(crystals))
    print("PARTICULAS:",len(particles))
    print("BLEND:",BLEND_OUT)
    print("GLB:",GLB_OUT if glb_ok else "NO EXPORTADO")
    print("RENDERS:",previews)
    print("VALIDACION:",result["checks_passed"],"/",result["checks_total"])
    print("V1 Y V2 PERMANECEN INTACTAS.")


if __name__=="__main__":
    generate()

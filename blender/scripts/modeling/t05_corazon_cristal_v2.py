"""
PRP_002 V2 — Corazón de cristal cinematográfico.
Blender 4.5 LTS.

Ejecutar desde la raíz del repositorio:
blender --background --factory-startup --python blender/scripts/modeling/t05_corazon_cristal_v2.py

Genera archivos V2 independientes. No sobrescribe PRP_002 V1.
Conserva el identificador de socket SOCKET_CRYSTAL para compatibilidad.
"""

import bpy
import os
import json
import math
from datetime import datetime, timezone
from mathutils import Vector

ASSET_ID = "PRP_002_CORAZON_CRISTAL"
VERSION = "V2"
PREFIX = ASSET_ID + "_" + VERSION
ASSET_COLLECTION = "COL_" + PREFIX + "_ASSET"
STAGE_COLLECTION = "COL_" + PREFIX + "_STAGE"
ROOT_NAME = PREFIX + "_ROOT"
SOCKET_NAME = "SOCKET_CRYSTAL"

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "../../../"))
ASSETS_DIR = os.path.join(PROJECT_ROOT, "projects", "historia", "assets")
BLEND_OUT = os.path.join(ASSETS_DIR, "models", "props", PREFIX + ".blend")
GLB_OUT = os.path.join(ASSETS_DIR, "exports", "glb", PREFIX + ".glb")
RENDER_DIR = os.path.join(PROJECT_ROOT, "projects", "historia", "renders", "modelos")
REPORT_DIR = os.path.join(PROJECT_ROOT, "projects", "historia", "reports")
JSON_REPORT = os.path.join(REPORT_DIR, "validacion_" + PREFIX.lower() + ".json")
MD_REPORT = os.path.join(REPORT_DIR, "informe_" + PREFIX.lower() + ".md")

# Silueta de mayor resolución: dos lóbulos, hendidura superior y punta inferior.
HEART_MASK = (
    "001111000011110",
    "011111100111111",
    "111111111111111",
    "111111111111111",
    "111111111111111",
    "011111111111110",
    "001111111111100",
    "000111111111000",
    "000011111110000",
    "000001111100000",
    "000000111000000",
    "000000010000000",
)
CELL = 0.085
BODY_DEPTH = 0.30
EXPECTED_CELLS = sum(row.count("1") for row in HEART_MASK)


def ensure_directories():
    for folder in (os.path.dirname(BLEND_OUT), os.path.dirname(GLB_OUT),
                   RENDER_DIR, REPORT_DIR):
        os.makedirs(folder, exist_ok=True)


def new_collection(name):
    old = bpy.data.collections.get(name)
    if old:
        for obj in list(old.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(old)
    collection = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    return collection


def set_principled(mat, color, metallic=0.0, roughness=0.3,
                   emission=0.0, transmission=0.0):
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
        bsdf.inputs["IOR"].default_value = 1.46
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


def material(name, color, metallic=0.0, roughness=0.3,
             emission=0.0, transmission=0.0):
    old = bpy.data.materials.get(name)
    if old:
        bpy.data.materials.remove(old, do_unlink=True)
    mat = bpy.data.materials.new(name)
    return set_principled(mat, color, metallic, roughness, emission, transmission)


def build_voxel_body(collection, root, mats):
    rows = len(HEART_MASK)
    cols = len(HEART_MASK[0])
    occupied = {(r, c) for r, line in enumerate(HEART_MASK)
                for c, bit in enumerate(line) if bit == "1"}
    x_left = -(cols * CELL) / 2.0
    z_bottom = -(rows * CELL) / 2.0
    y_front = -BODY_DEPTH / 2.0
    y_back = BODY_DEPTH / 2.0

    vertices = []
    faces = []
    face_materials = []
    vertex_map = {}

    def vertex_id(co):
        key = tuple(round(float(v), 6) for v in co)
        if key not in vertex_map:
            vertex_map[key] = len(vertices)
            vertices.append(key)
        return vertex_map[key]

    def add_face(coords, mat_index):
        faces.append(tuple(vertex_id(p) for p in coords))
        face_materials.append(mat_index)

    for r, c in sorted(occupied):
        x0 = x_left + c * CELL
        x1 = x0 + CELL
        z1 = z_bottom + (rows - r) * CELL
        z0 = z1 - CELL

        # Variación sobria de tonos para que el cuerpo no sea un bloque plano.
        front_mat = 0
        if (r + c * 3) % 11 == 0:
            front_mat = 1
        elif (r * 2 + c) % 13 == 0:
            front_mat = 2
        elif r in (0, 1, 10, 11):
            front_mat = 3

        # Frente y dorso.
        add_face(((x0, y_front, z0), (x1, y_front, z0),
                  (x1, y_front, z1), (x0, y_front, z1)), front_mat)
        add_face(((x1, y_back, z0), (x0, y_back, z0),
                  (x0, y_back, z1), (x1, y_back, z1)), 4)

        if (r, c - 1) not in occupied:
            add_face(((x0, y_back, z0), (x0, y_front, z0),
                      (x0, y_front, z1), (x0, y_back, z1)), 4)
        if (r, c + 1) not in occupied:
            add_face(((x1, y_front, z0), (x1, y_back, z0),
                      (x1, y_back, z1), (x1, y_front, z1)), 2)
        if (r - 1, c) not in occupied:
            add_face(((x0, y_front, z1), (x1, y_front, z1),
                      (x1, y_back, z1), (x0, y_back, z1)), 2)
        if (r + 1, c) not in occupied:
            add_face(((x0, y_back, z0), (x1, y_back, z0),
                      (x1, y_front, z0), (x0, y_front, z0)), 4)

    mesh = bpy.data.meshes.new(PREFIX + "_BODY_MESH")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    for mat in mats:
        mesh.materials.append(mat)
    for poly, index in zip(mesh.polygons, face_materials):
        poly.material_index = index

    body = bpy.data.objects.new(PREFIX + "_VOXEL_HEART_BODY", mesh)
    collection.objects.link(body)
    body.parent = root
    body["role"] = "main_voxel_heart_body"
    body["voxel_cells"] = len(occupied)

    bevel = body.modifiers.new("BEVEL_MICRO_EDGES", "BEVEL")
    bevel.width = 0.004
    bevel.segments = 2
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = math.radians(25)
    bevel.profile = 0.5
    body.modifiers.new("WEIGHTED_HIGHLIGHTS", "WEIGHTED_NORMAL")
    return body


def create_crystal(collection, root, name, location, height, radius,
                   mat_primary, mat_light, mat_dark, tilt=(0.0, 0.0, 0.0),
                   sides=6):
    verts = []
    faces = []
    indices = []
    phase = math.radians(30)
    rings = ((0.0, radius * 0.62),
             (height * 0.18, radius),
             (height * 0.72, radius * 0.66))
    for z, ring_radius in rings:
        for i in range(sides):
            angle = phase + (2.0 * math.pi * i / sides)
            verts.append((math.cos(angle) * ring_radius,
                          math.sin(angle) * ring_radius, z))
    tip_index = len(verts)
    verts.append((radius * 0.08, -radius * 0.04, height))

    # Base, dos anillos facetados y punta.
    faces.append(tuple(reversed(range(sides))))
    indices.append(2)
    for layer in range(2):
        a0 = layer * sides
        b0 = (layer + 1) * sides
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((a0 + i, a0 + j, b0 + j, b0 + i))
            indices.append(0 if i % 3 else 1)
    top_start = 2 * sides
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((top_start + i, top_start + j, tip_index))
        indices.append(1 if i % 2 else 0)

    mesh = bpy.data.meshes.new(name + "_MESH")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat_primary)
    mesh.materials.append(mat_light)
    mesh.materials.append(mat_dark)
    for poly, index in zip(mesh.polygons, indices):
        poly.material_index = index
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = tilt
    obj.parent = root
    obj["role"] = "faceted_amethyst_crystal"
    return obj


def create_core_gem(collection, root, mats):
    # Gem octagonal tallado mirando hacia -Y.
    radius = 0.205
    front_y = -BODY_DEPTH / 2.0 - 0.105
    ring_y = -BODY_DEPTH / 2.0 - 0.035
    back_y = -BODY_DEPTH / 2.0 + 0.055
    verts = [(0.0, front_y, 0.0)]
    for i in range(8):
        a = math.radians(22.5 + i * 45.0)
        verts.append((math.cos(a) * radius, ring_y,
                      math.sin(a) * radius))
    back_index = len(verts)
    verts.append((0.0, back_y, 0.0))
    faces = []
    indices = []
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
    for poly, index in zip(mesh.polygons, indices):
        poly.material_index = index
    mesh.update()
    obj = bpy.data.objects.new(PREFIX + "_LUMINOUS_CORE", mesh)
    collection.objects.link(obj)
    obj.parent = root
    obj["role"] = "central_energy_gem"
    return obj


def create_energy_line(collection, root, name, points, mat, radius=0.005):
    curve = bpy.data.curves.new(name + "_CURVE", "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 2
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, co in zip(spline.points, points):
        point.co = (co[0], co[1], co[2], 1.0)
    obj = bpy.data.objects.new(name, curve)
    collection.objects.link(obj)
    obj.data.materials.append(mat)
    obj.parent = root
    obj["role"] = "energy_vein"
    return obj


def add_ico(collection, root, name, location, radius, mat, subdivisions=1):
    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions=subdivisions, radius=radius, location=location
    )
    obj = bpy.context.object
    obj.name = name
    for old_collection in list(obj.users_collection):
        old_collection.objects.unlink(obj)
    collection.objects.link(obj)
    obj.parent = root
    obj.data.materials.append(mat)
    return obj


def create_stage(collection):
    world = bpy.data.worlds.new(PREFIX + "_WORLD")
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.006, 0.004, 0.018, 1.0)
    background.inputs["Strength"].default_value = 0.22
    bpy.context.scene.world = world

    def area_light(name, location, color, power, size, target=(0, 0, 0)):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = power
        data.shape = "DISK"
        data.size = size
        data.color = color
        obj = bpy.data.objects.new(name, data)
        collection.objects.link(obj)
        obj.location = location
        obj.rotation_euler = (Vector(target) - obj.location).to_track_quat(
            "-Z", "Y"
        ).to_euler()
        return obj

    area_light(PREFIX + "_KEY_SOFTBOX", (-2.5, -3.2, 2.8),
               (0.60, 0.38, 1.0), 420, 2.4)
    area_light(PREFIX + "_FILL_CYAN", (2.8, -2.0, 0.2),
               (0.18, 0.62, 1.0), 250, 2.0)
    area_light(PREFIX + "_RIM_MAGENTA", (0.3, 2.0, 2.0),
               (0.75, 0.12, 1.0), 620, 1.7)
    area_light(PREFIX + "_TOP", (-0.2, 0.2, 3.0),
               (0.42, 0.30, 1.0), 300, 1.6)

    # Luz puntual del propio núcleo: la emisión también viaja al compositor.
    point_data = bpy.data.lights.new(PREFIX + "_CORE_SPILL", "POINT")
    point_data.energy = 36
    point_data.color = (0.42, 0.08, 1.0)
    point_data.shadow_soft_size = 0.45
    point_obj = bpy.data.objects.new(PREFIX + "_CORE_SPILL", point_data)
    collection.objects.link(point_obj)
    point_obj.location = (0.0, -0.48, 0.0)

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 96
    scene.render.resolution_x = 1400
    scene.render.resolution_y = 1400
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    # Bloom mediante compositor, sin depender de plugins externos.
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    render_layers = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "HIGH"
    if hasattr(glare, "threshold"):
        glare.threshold = 1.35
    if hasattr(glare, "size"):
        glare.size = 8
    glare.mix = -0.88
    composite = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(render_layers.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], composite.inputs["Image"])

    cameras = {}
    specs = (
        ("FRONT", (0.0, -4.4, 0.0), 2.05),
        ("SIDE", (4.5, 0.0, 0.0), 2.05),
        ("THREEQUARTER", (2.5, -4.3, 1.9), 2.15),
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
        obj.rotation_euler = (Vector((0, 0, 0)) - obj.location).to_track_quat(
            "-Z", "Y"
        ).to_euler()
        cameras[label] = obj
    return cameras


def configure_animation(core, crystals, particles):
    # Pulso corto reutilizable en planos cercanos.
    core.scale = (1.0, 1.0, 1.0)
    for frame, scale in ((1, 1.0), (12, 1.055), (24, 1.0),
                         (36, 1.045), (48, 1.0)):
        core.scale = (scale, scale, scale)
        core.keyframe_insert(data_path="scale", frame=frame, group="CORE_PULSE")

    for index, obj in enumerate(crystals):
        base = obj.rotation_euler.copy()
        for frame, offset in ((1, 0.0), (24, 0.018 if index % 2 else -0.018),
                              (48, 0.0)):
            obj.rotation_euler = (base.x, base.y + offset, base.z)
            obj.keyframe_insert(data_path="rotation_euler", frame=frame,
                                group="CRYSTAL_RESONANCE")

    for index, obj in enumerate(particles):
        base = obj.location.copy()
        obj.location.z = base.z - 0.025
        obj.keyframe_insert(data_path="location", frame=1, group="FLOATING_DUST")
        obj.location.z = base.z + 0.035 + (index % 4) * 0.008
        obj.keyframe_insert(data_path="location", frame=48, group="FLOATING_DUST")

    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 48
    scene.render.fps = 24


def validate(root, socket, body, core, crystals, particles, collection):
    tests = [
        {"test": "root_exists", "ok": root is not None},
        {"test": "socket_name", "ok": socket.name == SOCKET_NAME},
        {"test": "body_mesh", "ok": body.type == "MESH"},
        {"test": "heart_voxel_resolution", "ok": body.get("voxel_cells") == EXPECTED_CELLS,
         "actual": body.get("voxel_cells"), "expected": EXPECTED_CELLS},
        {"test": "central_core", "ok": core.type == "MESH"},
        {"test": "crystal_clusters", "ok": len(crystals) >= 6,
         "actual": len(crystals)},
        {"test": "floating_particles", "ok": len(particles) >= 12,
         "actual": len(particles)},
        {"test": "asset_collection", "ok": collection.name == ASSET_COLLECTION},
        {"test": "socket_parented", "ok": socket.parent == root},
    ]
    return {
        "asset_id": ASSET_ID,
        "version": VERSION,
        "approval_status": "REQUIRES_VISUAL_REVIEW",
        "blender_version": bpy.app.version_string,
        "heart_mask": list(HEART_MASK),
        "voxel_cells": EXPECTED_CELLS,
        "crystal_count": len(crystals),
        "particle_count": len(particles),
        "checks_passed": sum(1 for test in tests if test["ok"]),
        "checks_total": len(tests),
        "checks": tests,
    }


def export_glb(asset_objects):
    bpy.ops.object.select_all(action="DESELECT")
    selectable = [obj for obj in asset_objects if obj.type not in {"LIGHT", "CAMERA"}]
    for obj in selectable:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = next(
        (obj for obj in selectable if obj.name == ROOT_NAME), selectable[0]
    )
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
        "# PRP_002 Corazón de cristal — V2",
        "",
        "**Estado:** segunda propuesta; requiere aprobación visual.",
        "",
        "## Mejoras incorporadas",
        "- Silueta de corazón voxel de mayor resolución (15 x 12).",
        "- Cuerpo volumétrico con microbisel en aristas.",
        "- Cristales facetados de amatista con tamaños y orientaciones variadas.",
        "- Núcleo octagonal luminoso orientado al frente -Y.",
        "- Vetas de energía, anillo frontal y partículas flotantes.",
        "- Iluminación de estudio cinematográfica y bloom por compositor.",
        "- Animación de pulso del núcleo y resonancia sutil de cristales.",
        "- Socket SOCKET_CRYSTAL preservado.",
        "",
        "## Archivos",
        f"- BLEND: {BLEND_OUT}",
        f"- GLB: {GLB_OUT} (exportado: {'sí' if glb_ok else 'no'})",
        f"- Validación: {JSON_REPORT}",
        "",
        "## Vistas",
    ]
    lines.extend("- " + path for path in previews)
    lines += ["", "## Validación automática",
              f"- Pruebas aprobadas: {result['checks_passed']}/{result['checks_total']}"]
    lines.extend("- [{}] {}".format("OK" if item["ok"] else "ERROR", item)
                 for item in result["checks"])
    lines += ["", "La validación técnica no sustituye la aprobación artística.",
              "El modelo V1 no se modifica.", ""]
    with open(MD_REPORT, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def generate():
    if bpy.app.version < (4, 5, 0):
        raise RuntimeError("Se requiere Blender 4.5 LTS o superior.")

    # Evita borrar objetos de una escena de trabajo abierta por accidente.
    allowed = {"Cube", "Camera", "Light"}
    unexpected = [obj.name for obj in bpy.context.scene.objects
                  if obj.name not in allowed]
    if unexpected:
        raise RuntimeError(
            "Escena no limpia. Ejecuta con --background --factory-startup. "
            "Objetos inesperados: " + ", ".join(unexpected)
        )

    ensure_directories()
    for obj in list(bpy.context.scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    asset = new_collection(ASSET_COLLECTION)
    stage = new_collection(STAGE_COLLECTION)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "SPHERE"
    root.empty_display_size = 0.12
    root["asset_id"] = ASSET_ID
    root["version"] = VERSION
    root["front_axis"] = "-Y"
    root["approval_status"] = "REQUIRES_VISUAL_REVIEW"
    asset.objects.link(root)

    body_mats = [
        material(PREFIX + "_MAT_AMETHYST", (0.105, 0.018, 0.30), 0.28, 0.24),
        material(PREFIX + "_MAT_LAVENDER", (0.31, 0.105, 0.62), 0.24, 0.22, 0.12),
        material(PREFIX + "_MAT_EDGE", (0.20, 0.045, 0.48), 0.38, 0.20),
        material(PREFIX + "_MAT_HIGHLIGHT", (0.52, 0.30, 0.82), 0.20, 0.18, 0.25),
        material(PREFIX + "_MAT_SHADOW", (0.025, 0.008, 0.085), 0.32, 0.32),
    ]
    crystal_main = material(PREFIX + "_MAT_CRYSTAL_PURPLE",
                            (0.24, 0.055, 0.68), 0.18, 0.18, 0.22, 0.12)
    crystal_light = material(PREFIX + "_MAT_CRYSTAL_LILAC",
                             (0.58, 0.34, 0.95), 0.12, 0.16, 0.48, 0.08)
    crystal_dark = material(PREFIX + "_MAT_CRYSTAL_DEEP",
                            (0.055, 0.012, 0.22), 0.28, 0.24, 0.08)
    core_main = material(PREFIX + "_MAT_CORE_MAGENTA",
                         (0.72, 0.10, 1.0), 0.08, 0.12, 5.0)
    core_light = material(PREFIX + "_MAT_CORE_LILAC",
                          (0.52, 0.62, 1.0), 0.05, 0.10, 3.2)
    core_dark = material(PREFIX + "_MAT_CORE_BLUE",
                         (0.08, 0.22, 0.82), 0.16, 0.16, 1.1)
    vein_mat = material(PREFIX + "_MAT_ENERGY_VEINS",
                        (0.42, 0.12, 1.0), 0.08, 0.18, 3.0)
    particle_mat = material(PREFIX + "_MAT_PARTICLE",
                            (0.30, 0.72, 1.0), 0.0, 0.2, 2.4)
    ring_mat = material(PREFIX + "_MAT_RESONANCE_RING",
                        (0.28, 0.48, 1.0), 0.35, 0.18, 1.8)

    body = build_voxel_body(asset, root, body_mats)

    socket = bpy.data.objects.new(SOCKET_NAME, None)
    socket.empty_display_type = "ARROWS"
    socket.empty_display_size = 0.16
    socket.location = (0.0, 0.0, 0.0)
    socket["purpose"] = "Punto de montaje compatible de PRP_002"
    socket["front_axis"] = "-Y"
    asset.objects.link(socket)
    socket.parent = root

    rows = len(HEART_MASK)
    width = len(HEART_MASK[0]) * CELL
    height = rows * CELL
    y_surface = -BODY_DEPTH / 2.0 - 0.015

    crystals = []
    crystal_specs = (
        ("CROWN_LEFT", (-0.38, y_surface, 0.28), 0.48, 0.105, (0.12, -0.30, 0.0)),
        ("CROWN_RIGHT", (0.39, y_surface, 0.29), 0.56, 0.115, (-0.10, 0.26, 0.0)),
        ("LEFT_SHOULDER", (-0.53, y_surface + 0.015, 0.03), 0.34, 0.085, (0.18, -0.58, 0.0)),
        ("RIGHT_SHOULDER", (0.54, y_surface + 0.01, 0.00), 0.39, 0.09, (-0.16, 0.52, 0.0)),
        ("LOW_LEFT", (-0.22, y_surface + 0.03, -0.34), 0.28, 0.072, (0.12, -0.26, 0.0)),
        ("LOW_RIGHT", (0.25, y_surface + 0.025, -0.34), 0.30, 0.075, (-0.15, 0.30, 0.0)),
        ("TOP_CROWN", (0.02, y_surface - 0.015, 0.48), 0.31, 0.075, (0.0, 0.08, 0.0)),
        ("SIDE_REAR", (0.0, BODY_DEPTH / 2.0 + 0.015, 0.12), 0.34, 0.08, (0.22, 0.0, 0.18)),
    )
    for label, location, h, radius, tilt in crystal_specs:
        crystals.append(create_crystal(
            asset, root, PREFIX + "_CRYSTAL_" + label,
            location, h, radius, crystal_main, crystal_light,
            crystal_dark, tilt
        ))

    core = create_core_gem(asset, root, [core_main, core_light, core_dark])

    # Anillo de resonancia frente al núcleo.
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.285, minor_radius=0.010, major_segments=64,
        minor_segments=8,
        location=(0.0, -BODY_DEPTH / 2.0 - 0.065, 0.0),
        rotation=(math.radians(90), 0.0, 0.0)
    )
    ring = bpy.context.object
    ring.name = PREFIX + "_RESONANCE_RING"
    for old_collection in list(ring.users_collection):
        old_collection.objects.unlink(ring)
    asset.objects.link(ring)
    ring.parent = root
    ring.data.materials.append(ring_mat)

    # Vetas ramificadas visibles en la superficie frontal.
    y_vein = -BODY_DEPTH / 2.0 - 0.022
    vein_paths = (
        [(-0.42, y_vein, 0.27), (-0.31, y_vein, 0.18),
         (-0.22, y_vein, 0.08), (-0.12, y_vein, 0.02)],
        [(0.42, y_vein, 0.27), (0.31, y_vein, 0.17),
         (0.22, y_vein, 0.08), (0.12, y_vein, 0.02)],
        [(-0.31, y_vein, -0.25), (-0.22, y_vein, -0.16),
         (-0.12, y_vein, -0.09), (-0.08, y_vein, -0.04)],
        [(0.31, y_vein, -0.25), (0.22, y_vein, -0.16),
         (0.12, y_vein, -0.09), (0.08, y_vein, -0.04)],
    )
    for index, path in enumerate(vein_paths, start=1):
        create_energy_line(asset, root, PREFIX + "_ENERGY_VEIN_{:02d}".format(index),
                           path, vein_mat, 0.0045)

    particles = []
    particle_specs = (
        (-0.69, -0.12, 0.38, 0.018), (0.68, -0.10, 0.42, 0.022),
        (-0.72, 0.02, -0.05, 0.014), (0.73, 0.03, -0.18, 0.018),
        (-0.48, -0.28, 0.62, 0.014), (0.48, -0.25, 0.66, 0.018),
        (-0.34, -0.34, -0.52, 0.016), (0.34, -0.30, -0.54, 0.014),
        (-0.62, 0.12, 0.24, 0.012), (0.61, 0.14, 0.22, 0.013),
        (-0.18, -0.42, 0.60, 0.012), (0.18, -0.40, 0.64, 0.015),
        (-0.78, -0.04, 0.16, 0.012), (0.79, -0.03, 0.04, 0.012),
        (-0.52, 0.12, -0.38, 0.014), (0.54, 0.16, -0.40, 0.014),
        (0.00, -0.50, 0.57, 0.012), (0.00, 0.18, -0.62, 0.014),
    )
    for index, (x, y, z, radius) in enumerate(particle_specs, start=1):
        particles.append(add_ico(
            asset, root, PREFIX + "_DUST_{:02d}".format(index),
            (x, y, z), radius, particle_mat, 1
        ))

    cameras = create_stage(stage)
    configure_animation(core, crystals, particles)

    scene = bpy.context.scene
    scene.camera = cameras["THREEQUARTER"]
    preview_specs = (
        ("FRONT", "PRP_002_V2_front.png"),
        ("SIDE", "PRP_002_V2_side.png"),
        ("THREEQUARTER", "PRP_002_V2_threequarter.png"),
    )
    preview_paths = []
    for camera_label, filename in preview_specs:
        scene.camera = cameras[camera_label]
        scene.render.filepath = os.path.join(RENDER_DIR, filename)
        bpy.ops.render.render(write_still=True)
        preview_paths.append(scene.render.filepath)

    result = validate(root, socket, body, core, crystals, particles, asset)
    if not all(test["ok"] for test in result["checks"]):
        write_reports(result, preview_paths, False)
        raise RuntimeError("Falló la validación; consulta el JSON.")

    # Exportar únicamente el contenido del asset, nunca cámaras ni luces.
    asset_objects = list(asset.objects)
    glb_ok = False
    try:
        glb_ok = export_glb(asset_objects)
    except Exception as exc:
        result["glb_export_error"] = str(exc)

    scene.camera = cameras["THREEQUARTER"]
    scene.render.filepath = os.path.join(RENDER_DIR, "PRP_002_V2_threequarter.png")
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    write_reports(result, preview_paths, glb_ok)

    print("PRP_002 V2 generado.")
    print("BLEND:", BLEND_OUT)
    print("GLB:", GLB_OUT if glb_ok else "NO EXPORTADO")
    print("Vistas:", preview_paths)
    print("Validación:", result["checks_passed"], "/", result["checks_total"])
    print("V1 permanece intacto.")


if __name__ == "__main__":
    generate()

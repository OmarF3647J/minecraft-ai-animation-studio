"""
Generador PRP_002 — Corazón de cristal.
Blender 4.5 LTS, ejecutar desde la raíz del repositorio:
blender --background --factory-startup --python blender/scripts/modeling/t05_corazon_cristal.py

La silueta y las dimensiones son una PROPUESTA PROVISIONAL: el guion no las fija.
El script no importa ni modifica la skin de Steve ni otros modelos.
"""
import bpy
import os
import json
from datetime import datetime, timezone
from mathutils import Vector

ASSET_ID = "PRP_002_CORAZON_CRISTAL"
COLLECTION_NAME = "COL_" + ASSET_ID
PREVIEW_COLLECTION_NAME = "COL_" + ASSET_ID + "_PREVIEW"
ROOT_NAME = ASSET_ID + "_ROOT"
SOCKET_NAME = "SOCKET_CRYSTAL"

# Propuesta inicial: corazón voxel de 7 x 6 celdas.
CELL = 0.08
DEPTH = 0.24
PIXEL_MASK = (
    "0110110",
    "1111111",
    "1111111",
    "0111110",
    "0011100",
    "0001000",
)
EXPECTED_VOXELS = sum(row.count("1") for row in PIXEL_MASK)
FRONT_AXIS = "-Y"

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "../../../"))
ASSETS_DIR = os.path.join(PROJECT_ROOT, "projects", "historia", "assets")
BLEND_OUT = os.path.join(ASSETS_DIR, "models", "props", ASSET_ID + ".blend")
GLB_OUT = os.path.join(ASSETS_DIR, "exports", "glb", ASSET_ID + ".glb")
RENDER_DIR = os.path.join(PROJECT_ROOT, "projects", "historia", "renders", "modelos")
REPORT_DIR = os.path.join(PROJECT_ROOT, "projects", "historia", "reports")
JSON_REPORT = os.path.join(REPORT_DIR, "validacion_prp_002_corazon.json")
MD_REPORT = os.path.join(REPORT_DIR, "informe_prp_002_corazon.md")


def prepare_directories():
    for folder in (os.path.dirname(BLEND_OUT), os.path.dirname(GLB_OUT),
                   RENDER_DIR, REPORT_DIR):
        os.makedirs(folder, exist_ok=True)


def remove_previous_generated_collections():
    # Solo elimina colecciones creadas por este generador.
    for name in (COLLECTION_NAME, PREVIEW_COLLECTION_NAME):
        collection = bpy.data.collections.get(name)
        if collection is None:
            continue
        for obj in list(collection.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(collection)


def make_material(name, color, metallic, roughness, emission_strength):
    old = bpy.data.materials.get(name)
    if old is not None:
        bpy.data.materials.remove(old, do_unlink=True)
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        emission_color = bsdf.inputs.get("Emission Color")
        if emission_color:
            emission_color.default_value = (*color, 1.0)
        emission = bsdf.inputs.get("Emission Strength")
        if emission:
            emission.default_value = emission_strength
    return mat


def make_voxel(name, x0, z0, y_front, materials, row, col):
    # Frente orientado a -Y. Cuatro triángulos crean facetas geométricas.
    verts = [
        (0, 0, 0), (CELL, 0, 0), (CELL, 0, CELL), (0, 0, CELL),
        (0, DEPTH, 0), (CELL, DEPTH, 0),
        (CELL, DEPTH, CELL), (0, DEPTH, CELL),
        (CELL * 0.5, 0, CELL * 0.5),
    ]
    faces = [
        (0, 1, 8), (1, 2, 8), (2, 3, 8), (3, 0, 8),
        (4, 7, 6, 5),
        (0, 4, 5, 1), (1, 5, 6, 2),
        (2, 6, 7, 3), (3, 7, 4, 0),
    ]
    mesh = bpy.data.meshes.new(name + "_MESH")
    mesh.from_pydata(verts, [], faces)
    for mat in materials:
        mesh.materials.append(mat)

    for index, polygon in enumerate(mesh.polygons):
        if index < 4:
            if row <= 1 and index in (0, 2):
                polygon.material_index = 3
            elif (row + col + index) % 4 == 0:
                polygon.material_index = 2
            elif (row * 2 + col + index) % 5 == 0:
                polygon.material_index = 1
            else:
                polygon.material_index = 0
        else:
            polygon.material_index = 1 if (row + col) % 4 == 0 else 0

    obj = bpy.data.objects.new(name, mesh)
    obj.location = (x0, y_front, z0)
    obj["asset_id"] = ASSET_ID
    obj["voxel_row"] = row
    obj["voxel_col"] = col
    return obj


def create_asset(collection):
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.16
    root["asset_id"] = ASSET_ID
    root["approval_status"] = "PROVISIONAL_REQUIRES_ART_DIRECTION"
    root["front_axis"] = FRONT_AXIS
    root["nominal_dimensions"] = [len(PIXEL_MASK[0]) * CELL, DEPTH,
                                  len(PIXEL_MASK) * CELL]
    collection.objects.link(root)

    materials = [
        make_material("MAT_PRP002_VIOLETA_BASE", (0.20, 0.035, 0.48), 0.18, 0.24, 0.22),
        make_material("MAT_PRP002_VIOLETA_SOMBRA", (0.055, 0.012, 0.16), 0.12, 0.28, 0.08),
        make_material("MAT_PRP002_VIOLETA_FACETA", (0.38, 0.13, 0.72), 0.22, 0.20, 0.35),
        make_material("MAT_PRP002_BRILLO", (0.72, 0.48, 1.0), 0.12, 0.16, 0.75),
    ]

    rows = len(PIXEL_MASK)
    cols = len(PIXEL_MASK[0])
    x_left = -(cols * CELL) / 2.0
    z_bottom = -(rows * CELL) / 2.0
    y_front = -DEPTH / 2.0
    voxel_objects = []

    for row, mask_row in enumerate(PIXEL_MASK):
        for col, occupied in enumerate(mask_row):
            if occupied != "1":
                continue
            name = f"{ASSET_ID}_VOXEL_R{row + 1:02d}_C{col + 1:02d}"
            obj = make_voxel(
                name, x_left + col * CELL,
                z_bottom + (rows - row - 1) * CELL,
                y_front, materials, row, col
            )
            collection.objects.link(obj)
            obj.parent = root
            voxel_objects.append(obj)

    socket = bpy.data.objects.new(SOCKET_NAME, None)
    socket.empty_display_type = "ARROWS"
    socket.empty_display_size = 0.12
    socket["purpose"] = "Origen y orientación de referencia de PRP_002"
    socket["front_axis"] = FRONT_AXIS
    collection.objects.link(socket)
    socket.parent = root

    return root, socket, voxel_objects


def aim_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def create_preview_setup(scene, collection):
    world = bpy.data.worlds.new("WORLD_PRP002_PREVIEW")
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    if background:
        background.inputs["Color"].default_value = (0.012, 0.008, 0.03, 1.0)
        background.inputs["Strength"].default_value = 0.35
    scene.world = world

    lights = (
        ("LIGHT_PRP002_KEY", (-2.0, -3.0, 2.5), 260.0, 2.5),
        ("LIGHT_PRP002_FILL", (2.5, -1.5, 0.8), 150.0, 2.0),
        ("LIGHT_PRP002_RIM", (0.0, 2.0, 1.8), 320.0, 2.0),
    )
    for name, location, energy, size in lights:
        data = bpy.data.lights.new(name, type="AREA")
        data.energy = energy
        data.shape = "DISK"
        data.size = size
        obj = bpy.data.objects.new(name, data)
        collection.objects.link(obj)
        obj.location = location
        aim_at(obj, (0, 0, 0))

    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"

    camera_specs = (
        ("CAM_PRP002_FRONT", (0.0, -2.8, 0.0)),
        ("CAM_PRP002_SIDE", (2.8, 0.0, 0.0)),
        ("CAM_PRP002_3Q", (2.0, -2.8, 1.45)),
    )
    cameras = {}
    for name, location in camera_specs:
        data = bpy.data.cameras.new(name)
        data.type = "ORTHO"
        data.ortho_scale = 1.18
        obj = bpy.data.objects.new(name, data)
        collection.objects.link(obj)
        obj.location = location
        aim_at(obj, (0, 0, 0))
        cameras[name] = obj
    return cameras


def validate_model(root, socket, voxels, collection):
    bpy.context.view_layer.update()
    bounds = []
    for obj in voxels:
        for corner in obj.bound_box:
            bounds.append(obj.matrix_world @ Vector(corner))
    mins = [min(v[i] for v in bounds) for i in range(3)]
    maxs = [max(v[i] for v in bounds) for i in range(3)]
    dimensions = [round(maxs[i] - mins[i], 4) for i in range(3)]
    expected = [round(len(PIXEL_MASK[0]) * CELL, 4),
                round(DEPTH, 4), round(len(PIXEL_MASK) * CELL, 4)]

    checks = [
        {"test": "asset_root", "ok": root is not None},
        {"test": "crystal_socket", "ok": socket is not None and socket.name == SOCKET_NAME},
        {"test": "voxel_count", "ok": len(voxels) == EXPECTED_VOXELS,
         "actual": len(voxels), "expected": EXPECTED_VOXELS},
        {"test": "dimensions", "ok": dimensions == expected,
         "actual": dimensions, "expected": expected},
        {"test": "materials", "ok": all(len(obj.data.materials) == 4 for obj in voxels)},
        {"test": "asset_collection", "ok": collection.name == COLLECTION_NAME},
    ]
    return {
        "asset_id": ASSET_ID,
        "approval_status": "PROVISIONAL_REQUIRES_ART_DIRECTION",
        "blender_version": bpy.app.version_string,
        "front_axis": FRONT_AXIS,
        "dimensions_blocks_xyz": dimensions,
        "voxel_count": len(voxels),
        "checks_passed": sum(1 for item in checks if item["ok"]),
        "checks_total": len(checks),
        "checks": checks,
    }


def export_glb(root, socket, voxels):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in [root, socket] + voxels:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = root
    try:
        bpy.ops.preferences.addon_enable(module="io_scene_gltf2")
    except Exception:
        pass
    bpy.ops.export_scene.gltf(
        filepath=GLB_OUT,
        export_format="GLB",
        use_selection=True,
    )
    return os.path.isfile(GLB_OUT)


def write_reports(result, glb_ok, previews):
    result["glb_exported"] = bool(glb_ok)
    result["preview_files"] = previews
    result["blend_file"] = BLEND_OUT
    result["glb_file"] = GLB_OUT
    result["human_visual_approval"] = False
    result["generated_at_utc"] = datetime.now(timezone.utc).isoformat()

    with open(JSON_REPORT, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, ensure_ascii=False)

    lines = [
        "# Informe de modelado — PRP_002 Corazón de cristal",
        "",
        "**Estado:** modelo provisional; requiere revisión visual y aprobación de dirección.",
        "",
        "## Especificación",
        f"- Identificador: {ASSET_ID}",
        f"- Blender: {bpy.app.version_string}",
        f"- Dimensiones X/Y/Z: {result['dimensions_blocks_xyz']} unidades",
        f"- Voxeles: {result['voxel_count']}",
        f"- Frente: {FRONT_AXIS}",
        "- Silueta de corazón voxel 7 x 6; propuesta no aprobada.",
        "- Materiales violetas facetados; no requiere skin ni textura externa.",
        "- Socket de referencia: SOCKET_CRYSTAL.",
        "",
        "## Archivos",
        f"- BLEND: {BLEND_OUT}",
        f"- GLB: {GLB_OUT} (exportado: {'sí' if glb_ok else 'no'})",
        f"- Validación JSON: {JSON_REPORT}",
        "",
        "## Vistas de revisión",
    ]
    for preview in previews:
        lines.append(f"- {preview}")
    lines += [
        "",
        "## Validación automática",
        f"- Pruebas aprobadas: {result['checks_passed']}/{result['checks_total']}",
    ]
    for check in result["checks"]:
        lines.append(f"- [{'OK' if check['ok'] else 'ERROR'}] {check}")
    lines += [
        "",
        "## Pendiente",
        "- Aprobar silueta, facetas, dimensiones y orientación.",
        "- Probar el encaje en mochila, pecho del Custodio y altar.",
        "- Reimportar GLB en una escena limpia y comprobar jerarquía y materiales.",
        "- La validación automática no sustituye la revisión humana.",
        "",
    ]
    with open(MD_REPORT, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def generate():
    if bpy.app.version < (4, 5, 0):
        raise RuntimeError("Se requiere Blender 4.5 LTS o superior.")
    prepare_directories()

    # No destruir una escena de trabajo por accidente.
    scene = bpy.context.scene
    allowed_default = {"Cube", "Camera", "Light"}
    unexpected = [obj.name for obj in scene.objects if obj.name not in allowed_default]
    if unexpected:
        raise RuntimeError(
            "Escena no vacía. Ejecuta en proceso aislado con --factory-startup. "
            "Objetos detectados: " + ", ".join(unexpected)
        )
    for obj in list(scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    remove_previous_generated_collections()
    asset_collection = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(asset_collection)
    preview_collection = bpy.data.collections.new(PREVIEW_COLLECTION_NAME)
    scene.collection.children.link(preview_collection)

    root, socket, voxels = create_asset(asset_collection)
    cameras = create_preview_setup(scene, preview_collection)

    preview_files = []
    views = (
        ("CAM_PRP002_FRONT", "PRP_002_front.png"),
        ("CAM_PRP002_SIDE", "PRP_002_side.png"),
        ("CAM_PRP002_3Q", "PRP_002_threequarter.png"),
    )
    for camera_name, filename in views:
        scene.camera = cameras[camera_name]
        output_path = os.path.join(RENDER_DIR, filename)
        scene.render.filepath = output_path
        bpy.ops.render.render(write_still=True)
        preview_files.append(output_path)

    result = validate_model(root, socket, voxels, asset_collection)
    if not all(item["ok"] for item in result["checks"]):
        write_reports(result, False, preview_files)
        raise RuntimeError("Falló una validación. Revisa el informe JSON.")

    glb_ok = False
    try:
        glb_ok = export_glb(root, socket, voxels)
    except Exception as exc:
        result["glb_export_error"] = str(exc)

    scene.camera = cameras["CAM_PRP002_3Q"]
    scene.render.filepath = os.path.join(RENDER_DIR, "PRP_002_threequarter.png")
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    write_reports(result, glb_ok, preview_files)

    print("PRP_002 generado.")
    print("BLEND:", BLEND_OUT)
    print("GLB:", GLB_OUT if glb_ok else "NO EXPORTADO; revisar informe")
    print("Vistas:", preview_files)
    print("Validación:", result["checks_passed"], "/", result["checks_total"])
    print("ESTADO: PROPUESTA PROVISIONAL; requiere aprobación humana.")


if __name__ == "__main__":
    generate()

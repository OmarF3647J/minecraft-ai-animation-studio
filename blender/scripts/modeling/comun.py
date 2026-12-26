
import bpy
import os
from mathutils import Vector

# ==========================================
# CONFIGURACIÓN GENERAL DEL PROYECTO
# ==========================================

BLENDER_VERSION = (4, 5, 0)

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../../")
)

ASSETS_DIR = os.path.join(
    PROJECT_ROOT, "projects", "historia", "assets"
)

BLEND_DIR = os.path.join(ASSETS_DIR, "blender")
TEXTURES_DIR = os.path.join(ASSETS_DIR, "textures")
EXPORTS_DIR = os.path.join(ASSETS_DIR, "exports")
RENDERS_DIR = os.path.join(
    PROJECT_ROOT, "projects", "historia", "renders"
)

REPORTS_DIR = os.path.join(
    PROJECT_ROOT, "projects", "historia", "reports"
)

BLOCK_SIZE = 1.0
PIXELS_PER_BLOCK = 16

# ==========================================
# PREPARAR DIRECTORIOS
# ==========================================

def preparar_directorios():
    directorios = [
        BLEND_DIR,
        TEXTURES_DIR,
        EXPORTS_DIR,
        RENDERS_DIR,
        REPORTS_DIR
    ]

    for directorio in directorios:
        os.makedirs(directorio, exist_ok=True)


# ==========================================
# LIMPIAR ESCENA
# ==========================================

def limpiar_escena():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    for datablocks in (
        bpy.data.meshes,
        bpy.data.curves,
        bpy.data.materials,
        bpy.data.cameras,
        bpy.data.lights
    ):
        for datablock in list(datablocks):
            if datablock.users == 0:
                datablocks.remove(datablock)


# ==========================================
# CREAR MATERIAL
# ==========================================

def crear_material(nombre, color):
    material = bpy.data.materials.get(nombre)

    if material is None:
        material = bpy.data.materials.new(nombre)

    material.diffuse_color = (
        color[0],
        color[1],
        color[2],
        1.0
    )

    material.use_nodes = True

    bsdf = material.node_tree.nodes.get("Principled BSDF")

    if bsdf:
        bsdf.inputs["Base Color"].default_value = (
            color[0],
            color[1],
            color[2],
            1.0
        )

        bsdf.inputs["Roughness"].default_value = 1.0

    return material


# ==========================================
# CREAR BLOQUE CÚBICO
# ==========================================

def crear_bloque(nombre, ubicacion=(0, 0, 0),
                 material=None, tamano=1.0):

    bpy.ops.mesh.primitive_cube_add(
        size=tamano,
        location=ubicacion
    )

    objeto = bpy.context.object
    objeto.name = nombre

    if material:
        objeto.data.materials.append(material)

    return objeto


# ==========================================
# CREAR COLECCIÓN
# ==========================================

def crear_coleccion(nombre):
    coleccion = bpy.data.collections.get(nombre)

    if coleccion is None:
        coleccion = bpy.data.collections.new(nombre)
        bpy.context.scene.collection.children.link(coleccion)

    return coleccion


# ==========================================
# MOVER OBJETO A COLECCIÓN
# ==========================================

def mover_a_coleccion(objeto, coleccion):
    for coleccion_actual in list(objeto.users_collection):
        coleccion_actual.objects.unlink(objeto)

    coleccion.objects.link(objeto)


# ==========================================
# CONFIGURACIÓN DE RENDER
# ==========================================

def configurar_render(resolucion_x=1280, resolucion_y=720):
    escena = bpy.context.scene

    escena.render.engine = 'BLENDER_EEVEE_NEXT'

    escena.render.resolution_x = resolucion_x
    escena.render.resolution_y = resolucion_y
    escena.render.resolution_percentage = 100

    escena.render.image_settings.file_format = 'PNG'

    escena.render.film_transparent = False

    escena.render.resolution_percentage = 100


# ==========================================
# GUARDAR ARCHIVO BLENDER
# ==========================================

def guardar_blend(ruta):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)

    bpy.ops.wm.save_as_mainfile(filepath=ruta)


# ==========================================
# INFORMACIÓN DEL SISTEMA
# ==========================================

def mostrar_informacion():
    print("====================================")
    print("SISTEMA DE MODELADO MINECRAFT")
    print("====================================")
    print("Blender:", bpy.app.version_string)
    print("Bloque:", BLOCK_SIZE)
    print("Píxeles por bloque:", PIXELS_PER_BLOCK)
    print("Proyecto:", PROJECT_ROOT)
    print("====================================")

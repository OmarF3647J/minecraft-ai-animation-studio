
import bpy
import os
from mathutils import Vector

from blender.scripts.modeling import comun


def crear_camara():
    bpy.ops.object.camera_add(location=(4, -6, 4))
    camara = bpy.context.object
    camara.name = "CAMARA_PRUEBA"

    objetivo = Vector((0, 0, 0.5))
    direccion = objetivo - camara.location
    camara.rotation_euler = direccion.to_track_quat("-Z", "Y").to_euler()
    camara.data.type = "ORTHO"
    camara.data.ortho_scale = 3.8
    camara.data.lens = 50

    bpy.context.scene.camera = camara
    return camara


def crear_iluminacion():
    bpy.ops.object.light_add(
        type="AREA",
        location=(-3, -4, 6)
    )

    luz = bpy.context.object
    luz.name = "LUZ_PRUEBA"
    luz.data.energy = 500
    luz.data.shape = "DISK"
    luz.data.size = 5

    objetivo = Vector((0, 0, 0))
    direccion = objetivo - luz.location
    luz.rotation_euler = direccion.to_track_quat("-Z", "Y").to_euler()

    return luz


def crear_suelo():
    bpy.ops.mesh.primitive_plane_add(
        size=6,
        location=(0, 0, -0.05)
    )

    suelo = bpy.context.object
    suelo.name = "SUELO_PRUEBA"

    material = comun.crear_material(
        "MAT_SUELO",
        (0.18, 0.24, 0.16)
    )

    suelo.data.materials.append(material)
    return suelo


def configurar_mundo():
    escena = bpy.context.scene

    if escena.world is None:
        escena.world = bpy.data.worlds.new("MUNDO_PRUEBA")

    escena.world.use_nodes = True

    fondo = escena.world.node_tree.nodes.get("Background")
    if fondo:
        fondo.inputs["Color"].default_value = (
            0.12, 0.12, 0.12, 1
        )
        fondo.inputs["Strength"].default_value = 0.5


def generar():
    print("\nGENERANDO ESCENA DE PRUEBA 00")

    comun.preparar_directorios()
    comun.limpiar_escena()

    # Crear bloque principal
    material = comun.crear_material(
        "MAT_BLOQUE_PRUEBA",
        (0.12, 0.55, 0.20)
    )

    bloque = comun.crear_bloque(
        "BLOQUE_PRUEBA",
        ubicacion=(0, 0, 0.5),
        material=material,
        tamano=1.0
    )

    # Crear elementos de escena
    crear_suelo()
    crear_camara()
    crear_iluminacion()
    configurar_mundo()

    # Configurar render
    comun.configurar_render(1280, 720)

    escena = bpy.context.scene
    escena.render.image_settings.color_mode = "RGBA"
    escena.render.image_settings.file_format = "PNG"
    escena.render.filepath = os.path.join(
        comun.RENDERS_DIR,
        "prueba_00.png"
    )

    escena.render.film_transparent = False

    # Configurar calidad visual
    escena.render.engine = "BLENDER_EEVEE_NEXT"
    escena.render.image_settings.color_depth = "8"
    escena.view_settings.view_transform = "AgX"

    # Guardar archivo Blender
    ruta_blend = os.path.join(
        comun.BLEND_DIR,
        "pruebas",
        "prueba_minecraft.blend"
    )

    comun.guardar_blend(ruta_blend)

    print("Archivo Blender guardado:", ruta_blend)

    # Renderizar imagen
    print("Iniciando render PNG...")
    bpy.ops.render.render(write_still=True)

    print("Imagen renderizada:", escena.render.filepath)

    # Guardar nuevamente la escena
    comun.guardar_blend(ruta_blend)

    print("\n====================================")
    print("GENERACION COMPLETADA")
    print("====================================")
    print("Bloque:", bloque.name)
    print("Dimensiones:", tuple(bloque.dimensions))
    print("Archivo:", ruta_blend)
    print("Render:", escena.render.filepath)


if __name__ == "__main__":
    generar()

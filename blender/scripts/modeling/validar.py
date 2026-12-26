
import bpy
import os
import sys
import json

from blender.scripts.modeling import comun


def validar_version():
    version = bpy.app.version
    correcta = version >= (4, 5, 0)
    return {
        "prueba": "Version de Blender",
        "correcto": correcta,
        "detalle": bpy.app.version_string
    }


def validar_escena():
    cubos = [
        obj for obj in bpy.context.scene.objects
        if obj.type == "MESH"
    ]

    return {
        "prueba": "Escena con geometria",
        "correcto": len(cubos) > 0,
        "detalle": "Objetos encontrados: {}".format(len(cubos))
    }


def validar_bloque():
    bpy.ops.object.select_all(action="DESELECT")

    bloque = bpy.data.objects.get("BLOQUE_PRUEBA")

    if bloque is None:
        return {
            "prueba": "Bloque de prueba",
            "correcto": False,
            "detalle": "No existe BLOQUE_PRUEBA"
        }

    dimensiones = tuple(round(v, 3) for v in bloque.dimensions)
    correcto = dimensiones == (1.0, 1.0, 1.0)

    return {
        "prueba": "Bloque de prueba",
        "correcto": correcto,
        "detalle": "Dimensiones: {}".format(dimensiones)
    }


def validar_directorios():
    directorios = [
        comun.BLEND_DIR,
        comun.TEXTURES_DIR,
        comun.EXPORTS_DIR,
        comun.RENDERS_DIR,
        comun.REPORTS_DIR
    ]

    faltantes = [
        ruta for ruta in directorios
        if not os.path.isdir(ruta)
    ]

    return {
        "prueba": "Directorios del proyecto",
        "correcto": len(faltantes) == 0,
        "detalle": "Faltantes: {}".format(faltantes)
    }



def ejecutar_validacion():
    comun.preparar_directorios()

    ruta_prueba = os.path.join(
        comun.BLEND_DIR,
        "pruebas",
        "prueba_minecraft.blend"
    )

    if not os.path.isfile(ruta_prueba):
        print("[ERROR] No existe el archivo:", ruta_prueba)
        return False

    print("Abriendo archivo de prueba:")
    print(ruta_prueba)

    bpy.ops.wm.open_mainfile(filepath=ruta_prueba)

    resultados = [
        validar_version(),
        validar_escena(),
        validar_bloque(),
        validar_directorios()
    ]

    print("\n====================================")
    print("VALIDACION DEL MODELADO MINECRAFT")
    print("====================================")

    for resultado in resultados:
        estado = "OK" if resultado["correcto"] else "ERROR"

        print("[{}] {}".format(
            estado,
            resultado["prueba"]
        ))

        print("     {}".format(resultado["detalle"]))

    aprobadas = sum(
        1 for resultado in resultados
        if resultado["correcto"]
    )

    total = len(resultados)

    print("------------------------------------")
    print("RESULTADO: {}/{} pruebas aprobadas".format(
        aprobadas,
        total
    ))

    informe = {
        "blender": bpy.app.version_string,
        "aprobadas": aprobadas,
        "total": total,
        "resultados": resultados
    }

    ruta_informe = os.path.join(
        comun.REPORTS_DIR,
        "validacion_00.json"
    )

    with open(ruta_informe, "w", encoding="utf-8") as archivo:
        json.dump(informe, archivo, indent=4, ensure_ascii=False)

    print("Informe guardado en:", ruta_informe)

    return aprobadas == total


if __name__ == "__main__":
    exito = ejecutar_validacion()
    sys.exit(0 if exito else 1)

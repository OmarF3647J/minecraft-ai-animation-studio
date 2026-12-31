# Informe de modelado — PRP_002 Corazón de cristal

**Estado:** modelo provisional; requiere revisión visual y aprobación de dirección.

## Especificación
- Identificador: PRP_002_CORAZON_CRISTAL
- Blender: 4.5.17 LTS
- Dimensiones X/Y/Z: [0.56, 0.24, 0.48] unidades
- Voxeles: 27
- Frente: -Y
- Silueta de corazón voxel 7 x 6; propuesta no aprobada.
- Materiales violetas facetados; no requiere skin ni textura externa.
- Socket de referencia: SOCKET_CRYSTAL.

## Archivos
- BLEND: /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/assets/models/props/PRP_002_CORAZON_CRISTAL.blend
- GLB: /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/assets/exports/glb/PRP_002_CORAZON_CRISTAL.glb (exportado: sí)
- Validación JSON: /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/reports/validacion_prp_002_corazon.json

## Vistas de revisión
- /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/renders/modelos/PRP_002_front.png
- /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/renders/modelos/PRP_002_side.png
- /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/renders/modelos/PRP_002_threequarter.png

## Validación automática
- Pruebas aprobadas: 6/6
- [OK] {'test': 'asset_root', 'ok': True}
- [OK] {'test': 'crystal_socket', 'ok': True}
- [OK] {'test': 'voxel_count', 'ok': True, 'actual': 27, 'expected': 27}
- [OK] {'test': 'dimensions', 'ok': True, 'actual': [0.56, 0.24, 0.48], 'expected': [0.56, 0.24, 0.48]}
- [OK] {'test': 'materials', 'ok': True}
- [OK] {'test': 'asset_collection', 'ok': True}

## Pendiente
- Aprobar silueta, facetas, dimensiones y orientación.
- Probar el encaje en mochila, pecho del Custodio y altar.
- Reimportar GLB en una escena limpia y comprobar jerarquía y materiales.
- La validación automática no sustituye la revisión humana.

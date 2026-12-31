# PRP_002 Corazón de cristal — V5

**Estado:** nueva propuesta basada en el volumen de V3; requiere revisión visual.

## Correcciones respecto a V4
- Se conserva el volumen sólido 3D y la lectura de masa de V3.
- Silueta paramétrica con dos lóbulos superiores, hendidura y punta inferior.
- Voxelización volumétrica con grosor variable; no es una placa.
- Una sola malla de cuerpo y únicamente caras exteriores, sin caras internas.
- Cristales facetados embebidos en el contorno, sin simetría excesiva.
- Núcleo magenta con emisión controlada, sin altas luces blancas dominantes.
- Vetas finas, partículas discretas y animación de pulso.
- Iluminación violeta/azul con Bloom moderado.
- Se conserva SOCKET_CRYSTAL y el eje frontal -Y.

## Archivos
- BLEND: /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/assets/models/props/PRP_002_CORAZON_CRISTAL_V5.blend
- GLB: /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/assets/exports/glb/PRP_002_CORAZON_CRISTAL_V5.glb (exportado: sí)
- JSON: /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/reports/validacion_prp_002_corazon_cristal_v5.json

## Renders
- /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/renders/modelos/PRP_002_V5_front.png
- /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/renders/modelos/PRP_002_V5_side.png
- /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/renders/modelos/PRP_002_V5_threequarter.png

## Validación técnica
- Pruebas aprobadas: 11/11
- [OK] {'test': 'root_exists', 'ok': True}
- [OK] {'test': 'socket_name', 'ok': True}
- [OK] {'test': 'socket_parent', 'ok': True}
- [OK] {'test': 'voxel_volume', 'ok': True, 'actual': 3561}
- [OK] {'test': 'internal_faces_removed', 'ok': True, 'external_faces': 1866, 'naive_faces': 21366}
- [OK] {'test': 'heart_taller_than_wide', 'ok': True, 'dimensions_xyz': [1.155, 0.715, 1.375]}
- [OK] {'test': 'depth', 'ok': True, 'actual_depth': 0.715}
- [OK] {'test': 'crystals', 'ok': True, 'actual': 8}
- [OK] {'test': 'particles', 'ok': True, 'actual': 16}
- [OK] {'test': 'front_axis', 'ok': True}
- [OK] {'test': 'asset_collection', 'ok': True}

V1, V2, V3 y V4 permanecen intactas.
La aprobación artística requiere revisar las tres imágenes.

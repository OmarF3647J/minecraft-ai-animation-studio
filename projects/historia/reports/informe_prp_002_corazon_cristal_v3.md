# PRP_002 Corazón de cristal — V3

**Estado:** propuesta tridimensional; requiere revisión visual.

## Cambios principales
- Volumen voxel 3D generado por unión de lóbulos y punta inferior.
- Profundidad real variable; ya no es una placa extruida.
- Cristales facetados parcialmente embebidos en el cuerpo.
- Núcleo octagonal reducido e incrustado en el frente.
- Fracturas energéticas finas y fragmentadas alrededor del núcleo.
- Polvo cristalino animado y pulso de energía.
- Altar de exhibición y atmósfera volumétrica solo para render.
- Iluminación de contorno violeta y relleno azul.
- Socket SOCKET_CRYSTAL y eje frontal -Y conservados.

## Archivos
- BLEND: /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/assets/models/props/PRP_002_CORAZON_CRISTAL_V3.blend
- GLB: /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/assets/exports/glb/PRP_002_CORAZON_CRISTAL_V3.glb (exportado: sí)
- Validación: /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/reports/validacion_prp_002_corazon_cristal_v3.json

## Vistas
- /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/renders/modelos/PRP_002_V3_front.png
- /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/renders/modelos/PRP_002_V3_side.png
- /home/omar/Repositorios/minecraft-ai-animation-studio/projects/historia/renders/modelos/PRP_002_V3_threequarter.png

## Validación automática
- Pruebas aprobadas: 9/9
- [OK] {'test': 'root_exists', 'ok': True}
- [OK] {'test': 'socket_name', 'ok': True}
- [OK] {'test': 'socket_parent', 'ok': True}
- [OK] {'test': 'full_3d_voxel_body', 'ok': True, 'actual_voxels': 893, 'minimum': 400}
- [OK] {'test': 'crystal_clusters', 'ok': True, 'actual': 12}
- [OK] {'test': 'floating_particles', 'ok': True, 'actual': 20}
- [OK] {'test': 'front_axis', 'ok': True}
- [OK] {'test': 'asset_collection', 'ok': True}
- [OK] {'test': 'body_depth', 'ok': True, 'actual_depth': 0.675, 'minimum': 0.45}

V1 y V2 permanecen intactas.
La validación técnica no sustituye la aprobación artística.

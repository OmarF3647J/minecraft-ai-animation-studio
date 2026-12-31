# Arquitectura del Minecraft AI Animation Studio

## Propósito
Estudio personal y local para convertir historias en producciones 3D de Minecraft
mediante Python, agentes especializados y Blender. No es una aplicación web
multiusuario y no necesita registro, login ni autenticación propia.

## Componentes
| Componente | Responsabilidad |
| --- | --- |
| studio.py | Valida perfiles, dependencias e historia; genera production_plan.json. |
| agents/*/README.md | Define rol, restricciones, entradas y entregables. |
| prepare_agents.py | Genera prompts e incorpora la biblia y entregables previos disponibles. |
| projects/<proyecto>/tasks/ | Prompts preparados para ejecutar con la herramienta de IA elegida. |
| projects/<proyecto>/deliverables/ | Documentos y datos producidos por los agentes. |
| blender/scripts/ | Automatización reproducible de Blender con Python API. |
| projects/<proyecto>/assets/ | Modelos, skins, texturas, audio y otros recursos. |
| projects/<proyecto>/renders/ | Previews, secuencias, videos y registros de render. |
| projects/<proyecto>/reports/ | Validaciones técnicas y control de calidad. |

## Flujo actual
1. Se proporciona una historia Markdown.
2. studio.py valida los diez perfiles y que sus dependencias no tengan ciclos ni
   identificadores desconocidos.
3. Se crea un plan numerado con un destino explícito para cada entregable.
4. prepare_agents.py genera un prompt por agente.
5. Cada prompt incluye historia, continuidad.md si existe y los entregables de
   dependencias que ya estén disponibles.
6. El usuario ejecuta cada agente con la herramienta de IA elegida y guarda el
   resultado en la ruta indicada.
7. Los scripts de Blender consumen los entregables estructurados.
8. Render y calidad verifican resultados antes de avanzar.

La coordinación actual es un traspaso explícito de archivos; no se simula una
ejecución autónoma de IA. Cada ejecución se registra solo cuando realmente ocurre.

## Flujo de datos cinematográfico
- Storyboard: shotlist.json, con IDs estables, tiempos, acciones y continuidad.
- Fotografía: camera_plan.json, referenciado por los mismos IDs de plano.
- Animación: acciones y rangos de fotogramas vinculados al storyboard.
- VFX y audio: cues asociados a escena/plano y timecode.
- Render: manifiesto de fotogramas y configuración reproducible.
- Calidad: matriz de pruebas por plano, secuencia y película.

Los formatos estructurados permiten automatizar cámaras, previsualización, render
por rangos y comprobaciones de continuidad sin perder los documentos Markdown.

## Seguridad local
- No guardar API keys, tokens o contraseñas en código ni entregables.
- Los secretos de futuras integraciones se suministrarán por variables de entorno
  o gestor local y nunca se confirmarán en Git.
- Las integraciones externas serán opcionales; el flujo base no dependerá de
  servicios de pago.

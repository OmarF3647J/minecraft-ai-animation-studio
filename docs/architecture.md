# Arquitectura del Minecraft AI Animation Studio

## Propósito
Estudio personal y local para convertir ideas e historias en producciones 3D de Minecraft mediante agentes especializados, Python, Blender y herramientas audiovisuales. No es una aplicación web multiusuario y no necesita registro, login ni autenticación propia.

La arquitectura objetivo de producción autónoma está descrita en [docs/autonomous_pipeline.md](autonomous_pipeline.md). La hoja de ruta prioriza implementar el orquestador y su runtime antes de ampliar capacidades aisladas de assets.

## Componentes actuales
| Componente | Responsabilidad |
| --- | --- |
| studio.py | Valida perfiles, dependencias e historia; genera production_plan.json. |
| agents/*/README.md | Define rol, restricciones, entradas y entregables de cada especialista. |
| prepare_agents.py | Genera prompts e incorpora la biblia y entregables previos disponibles. |
| projects/<proyecto>/tasks/ | Prompts preparados para ejecutar con la herramienta de IA elegida. |
| projects/<proyecto>/deliverables/ | Documentos y datos producidos por los agentes. |
| blender/scripts/ | Automatización reproducible de Blender con Python API. |
| projects/<proyecto>/assets/ | Modelos, skins, texturas, audio y otros recursos. |
| projects/<proyecto>/renders/ | Previews, secuencias, videos y registros de render. |
| projects/<proyecto>/reports/ | Validaciones técnicas y control de calidad. |

## Flujo actual verificado
1. Se proporciona una historia Markdown.
2. studio.py valida los diez perfiles y que sus dependencias no tengan ciclos ni identificadores desconocidos.
3. Se crea un plan numerado con un destino explícito para cada entregable.
4. prepare_agents.py genera un prompt por agente.
5. Cada prompt incluye historia, continuidad.md si existe y los entregables de dependencias que ya estén disponibles.
6. El usuario ejecuta cada agente con la herramienta de IA elegida y guarda el resultado en la ruta indicada.
7. Los scripts de Blender consumen los entregables estructurados.
8. Render y calidad verifican resultados antes de avanzar.

**Limitación actual:** la coordinación es un traspaso explícito de archivos; no hay todavía un runtime que invoque agentes de IA, ejecute automáticamente las herramientas, persista el estado de cada tarea y gestione un bucle de crítica/corrección. No se debe describir el pipeline actual como autónomo.

## Flujo de datos cinematográfico
- Storyboard: shotlist.json, con IDs estables, tiempos, acciones y continuidad.
- Fotografía: camera_plan.json, referenciado por los mismos IDs de plano.
- Animación: acciones y rangos de fotogramas vinculados al storyboard.
- VFX y audio: cues asociados a escena/plano y timecode.
- Render: manifiesto de fotogramas y configuración reproducible.
- Calidad: matriz de pruebas por plano, secuencia y película.

Los formatos estructurados permiten automatizar cámaras, previsualización, render por rangos y comprobaciones de continuidad sin perder los documentos Markdown. Todos los departamentos deben compartir IDs estables de escena y plano.

## Arquitectura objetivo
El orquestador controlará el grafo de tareas, los adaptadores de IA, las herramientas ejecutables, el estado persistente, los checkpoints y las revisiones. Los especialistas seguirán siendo responsables de sus dominios; el orquestador no reemplazará su criterio.

El flujo objetivo incluye:
- Generación narrativa y planificación de producción.
- Modelado y animación guiados por el storyboard.
- Cámara, luz, VFX y audio sincronizados.
- Ejecución reproducible de Blender y FFmpeg.
- Inspección técnica y visual de previews.
- Corrección iterativa de defectos y reanudación parcial.
- Render final con manifiestos y entregables verificables.

La arquitectura detallada, máquina de estados, contratos, ciclo de corrección y criterios de éxito se mantienen en [docs/autonomous_pipeline.md](autonomous_pipeline.md).

## Seguridad local
- No guardar API keys, tokens o contraseñas en código ni entregables.
- Los secretos de futuras integraciones se suministrarán por variables de entorno o gestor local y nunca se confirmarán en Git.
- Las integraciones externas serán opcionales; las validaciones y herramientas locales deben poder funcionar sin servicios de pago.
- Los comandos de herramientas deben estar permitidos explícitamente, tener límites de recursos, registrar logs y proteger archivos aprobados.

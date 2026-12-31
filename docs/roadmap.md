# Hoja de ruta del producto

La meta principal es un **estudio autónomo de producción cinematográfica**, no una colección de generadores de assets. Los modelos, rigs, escenarios y efectos se crean o reutilizan cuando una historia y sus planos los necesitan.

La arquitectura objetivo y sus contratos están definidos en [autonomous_pipeline.md](autonomous_pipeline.md). Esta hoja de ruta distingue la capacidad ya disponible de lo que aún debe implementarse.

## Estado actual

- Existen diez perfiles de agentes especializados.
- `studio.py` genera un plan y valida el grafo de dependencias.
- `prepare_agents.py` prepara prompts con continuidad y contexto previo.
- Existen scripts de Blender, shotlists, assets y reportes de validación.
- El traspaso entre agentes sigue siendo manual: todavía no hay un runtime que invoque modelos, ejecute tareas, persista estados y cierre el bucle de corrección por sí solo.

## Hito 1 — Runtime autónomo y orquestador

- Crear adaptadores intercambiables para proveedores de IA, con configuración por variables de entorno.
- Ejecutar perfiles especializados con entradas y salidas estructuradas.
- Persistir `run_id`, estado por tarea, dependencias, checkpoints, logs y hashes de entregables.
- Reanudar ejecuciones, reintentar errores recuperables y evitar repetir etapas aprobadas.
- Ejecutar solo herramientas permitidas mediante contratos explícitos: Python, Blender, FFmpeg y validadores.
- Probar el motor con proveedores simulados, sin claves ni llamadas de red.

**Salida:** el sistema puede ejecutar una tarea de agente de principio a fin, validar su salida y registrar/reanudar la ejecución sin intervención manual.

## Hito 2 — Creación narrativa autónoma

- Aceptar una idea, brief o historia como entrada.
- Generar premisa, sinopsis, personajes, motivaciones, estructura dramática y guion.
- Mantener una biblia de continuidad versionada.
- Validar duración, personajes, tono y contradicciones.
- Permitir aprobación humana de hitos narrativos sin exigir aprobación de cada tarea.

**Salida:** una idea puede convertirse en una historia y guion de producción coherentes.

## Hito 3 — Storyboard y planificación ejecutables

- Generar `shotlist.json` con IDs estables, timecodes, FPS y rangos de frames.
- Validar duración total, huecos, solapes, cobertura de acciones y continuidad.
- Generar animatic y hojas de plano automáticamente.
- Compartir los mismos IDs y cronología entre animación, cámara, VFX y audio.

**Salida:** la historia se puede recorrer como animatic y el plan sirve como contrato ejecutable.

## Hito 4 — Producción visual y actuación

- Inventariar y reutilizar assets antes de crear otros.
- Generar personajes, utilería y escenarios faltantes con rigs y pivotes útiles.
- Construir acciones reutilizables y animación por plano.
- Resolver anticipación, acción, reacción, peso, contactos, miradas, locomoción y lipsync.
- Generar cámaras, iluminación y VFX motivados por la historia.
- Integrar todo en escenas Blender reproducibles.

**Salida:** cada plano tiene staging, actuación, cámara, luz y efectos coherentes.

## Hito 5 — Crítico visual y corrección iterativa

- Renderizar previews de cada plano y secuencia.
- Revisar evidencia visual y temporal con validadores y un crítico multimodal cuando esté configurado.
- Registrar defectos concretos con severidad, plano, fotograma, evidencia y agente responsable.
- Reasignar correcciones y regenerar solo tareas afectadas y dependencias posteriores.
- Limitar iteraciones y escalar decisiones ambiguas o de continuidad a una persona.

**Salida:** el sistema puede detectar y corregir defectos antes del render final, sin reiniciar la producción completa.

## Hito 6 — Sonido, montaje y render final

- Sincronizar diálogos, música, ambientes y efectos con los planos.
- Generar montaje y mezcla de revisión.
- Renderizar por rangos, reanudar fotogramas faltantes y comprobar integridad.
- Crear manifiestos, logs y archivos de entrega reproducibles.

**Salida:** película completa con imagen y sonido sincronizados, fuentes editables y registros verificables.

## Hito 7 — Calidad cinematográfica de extremo a extremo

- Evaluar narrativa, actuación, staging, cinematografía, VFX, sonido y montaje.
- Probar continuidad por asset, plano, secuencia y película.
- Detectar defectos bloqueantes y mantener matriz de revisión.
- No aprobar archivos que no hayan sido inspeccionados.
- Medir calidad por legibilidad, emoción, continuidad y acabado, no por cantidad de geometría o efectos.

**Salida:** una película aprobada o un informe preciso de defectos pendientes.

## Fuera de alcance por ahora

- Login, registro y base de datos multiusuario.
- Panel web y despliegue como SaaS.
- Dependencia obligatoria de servicios de IA de pago.

## Criterio global de éxito

Una persona proporciona una idea o una historia. El estudio planifica, produce, renderiza, inspecciona y corrige una película completa sin que esa persona tenga que ejecutar manualmente cada agente o cada script. La persona conserva el control sobre la intención creativa y las aprobaciones de hitos relevantes.

# Arquitectura objetivo: producción cinematográfica autónoma

Estado: arquitectura objetivo con una primera implementación parcial del runtime; no implica que el estudio autónomo completo ya esté implementado.

Rama de desarrollo: \`improve/cinematic-workflow\`.

## 1. Objetivo del producto

Minecraft AI Animation Studio debe transformar una idea, una premisa o una historia en una producción audiovisual completa, con la menor intervención manual posible:

1. Concebir y desarrollar una historia original.
2. Definir personajes, motivaciones, tono, duración y continuidad.
3. Escribir el guion y convertirlo en escenas, secuencias y planos temporizados.
4. Diseñar o reutilizar personajes, escenarios, utilería, rigs y materiales.
5. Crear actuaciones, locomoción, gestos, interacciones y animación de cámara.
6. Construir iluminación, VFX, música, ambientes, diálogos y efectos sonoros.
7. Ejecutar Blender, generar previews, montar la película y renderizar.
8. Inspeccionar resultados, encontrar defectos, corregirlos y repetir.
9. Entregar película, fuentes editables, manifiestos e informes verificables.

El objetivo no es producir assets aislados. Los modelos, como PRP_002, son recursos que existen para servir a una historia y a planos concretos.

## 2. Estado actual confirmado

El repositorio ya contiene diez perfiles especializados:

- Director creativo.
- Guionista.
- Storyboard.
- Modelador 3D.
- Animador 3D.
- Director de fotografía.
- Especialista VFX.
- Especialista de audio.
- Renderizador.
- Control de calidad.

También existen \`studio.py\`, \`prepare_agents.py\`, documentos de continuidad, planes de producción, shotlists, scripts de Blender y pruebas.

**Estado actual del runtime:** studio.py valida los diez perfiles y produce production_plan.json. prepare_agents.py prepara archivos de tarea para el flujo manual heredado. El nuevo módulo runtime/ ejecuta secuencialmente el siguiente agente disponible, consulta un proveedor (Ollama local u OpenAI Responses), escribe un entregable, registra su hash y lo deja en revisión. Una aprobación explícita desbloquea la siguiente etapa.

**Limitación actual:** el runtime todavía no invoca herramientas de Blender o FFmpeg, no inspecciona imágenes, no corrige planos por sí solo y no ejecuta agentes en paralelo. Por tanto, ya existe un primer orquestador ejecutable, pero todavía no el estudio autónomo completo.

## 3. Arquitectura lógica objetivo

\`\`\`text
Idea / Historia / Brief
        |
        v
Production Orchestrator
        |
        +--> Memoria del proyecto y biblia de continuidad
        |
        +--> Director creativo <--> Guionista
        |             |
        |             v
        |        Storyboard / Shotlist
        |             |
        |             v
        +------> Planificador de producción
                      |
          +-----------+------------------+
          |           |                  |
          v           v                  v
       Modelado     Animación        Fotografía
          |           |                  |
          +-----------+------------------+
                      |
                 VFX + Audio
                      |
                      v
              Blender / FFmpeg
                      |
                      v
             Preview / Animatic
                      |
                      v
            Crítico visual y narrativo
                      |
             defectos y correcciones
                      |
                 bucle iterativo
                      |
                      v
             Render final y entrega
\`\`\`

El diagrama representa la arquitectura objetivo. La implementación actual solo cubre el control secuencial de agentes, proveedor de texto, checkpoints y aprobación humana; la ejecución visual y el ciclo de crítica aún están pendientes.

## 4. Responsabilidades del orquestador

El orquestador es el controlador del proyecto; no sustituye a los especialistas.

Debe:

- Crear un identificador único para cada producción y cada ejecución.
- Leer la historia, configuración, continuidad y recursos existentes.
- Construir un grafo de tareas con dependencias explícitas.
- Ejecutar tareas independientes en paralelo cuando sea seguro.
- Invocar al agente especializado mediante un proveedor de IA intercambiable.
- Entregar a cada agente únicamente el contexto necesario y las salidas de sus dependencias.
- Validar las respuestas estructuradas antes de aceptar un entregable.
- Ejecutar herramientas locales autorizadas, como scripts Python, Blender y FFmpeg.
- Registrar entradas, salidas, modelos/proveedores, tiempos, logs y versiones.
- Reanudar desde el último checkpoint sin repetir trabajo aprobado.
- Enviar defectos al agente responsable con evidencia y criterios de corrección.
- Detenerse ante bloqueos, contradicciones de continuidad, errores irreversibles o límites de iteración.

## 5. Máquina de estados

Cada tarea usa uno de estos estados:

| Estado | Significado |
| --- | --- |
| \`blocked\` | Falta una dependencia, archivo, recurso o decisión. |
| \`ready\` | Cumple dependencias y puede ejecutarse. |
| \`running\` | El agente o herramienta está trabajando. |
| \`review\` | El entregable existe y espera validación. |
| \`needs_revision\` | Calidad encontró defectos reproducibles. |
| \`passed\` | Validación completada con evidencia. |
| \`failed\` | Error técnico o de ejecución que requiere diagnóstico. |
| \`skipped\` | Tarea no necesaria, con justificación registrada. |

No se permite marcar \`passed\` por la mera existencia de un archivo. Toda aprobación requiere pruebas, rutas y resultado registrado.

El estado de proyecto se deriva de sus tareas y puertas de aprobación. Los estados y transiciones deben persistirse en un manifiesto de ejecución versionado.

## 6. Contratos de datos

Todos los agentes reciben un sobre común:

- \`run_id\`, \`project_id\`, \`task_id\`, \`agent_id\`.
- Objetivo y criterios de aceptación.
- Historia, biblia y restricciones relevantes.
- IDs estables de escena y plano.
- Entradas y entregables previos con rutas y hashes.
- Configuración de FPS, resolución, escala, estilo y recursos.
- Presupuesto de tiempo, memoria, iteraciones y calidad.

Cada agente devuelve:

- Resumen de decisiones.
- Archivos creados o modificados.
- Datos estructurados validados.
- Supuestos y dudas.
- Validaciones ejecutadas y resultados.
- Defectos conocidos.
- Estado propuesto: \`review\`, \`blocked\` o \`failed\`.

El contrato del storyboard es la fuente temporal común. Animación, cámara, VFX y audio deben referenciar los mismos \`shot_id\`, \`scene_id\`, rangos de frames y timecodes. No se deben duplicar cronologías independientes.

## 7. Ciclo de crítica y corrección

La autonomía requiere un bucle de producción, no una sola pasada de generación:

1. Generar una versión de escena o plano.
2. Ejecutar Blender en modo headless y producir previews de baja resolución.
3. Validar datos y geometría automáticamente: objetos, rigs, cámaras, rangos, contactos básicos, materiales y archivos.
4. Inspeccionar imágenes o secuencias con un crítico visual multimodal cuando esté configurado.
5. Comparar el resultado con el shotlist, la continuidad y los criterios artísticos.
6. Crear defectos con severidad, plano, fotograma, evidencia y agente responsable.
7. Reasignar cada defecto al agente correspondiente.
8. Volver a ejecutar solamente las tareas afectadas y sus dependencias posteriores.
9. Repetir hasta aprobar, alcanzar el límite de iteraciones o requerir una decisión humana.

Los defectos deben ser concretos y reproducibles: por ejemplo, "la mano no toca la mochila en el frame 128", no "la animación se ve mal".

El sistema debe diferenciar una métrica técnica de una evaluación artística. Un render sin errores no implica una buena actuación o una historia comprensible.

## 8. Herramientas ejecutables

El orquestador debe usar adaptadores explícitos para:

- Blender: construir, importar, animar, configurar cámaras/luces y renderizar.
- FFmpeg: inspeccionar secuencias, unir imagen y audio y generar entregables.
- Sistema de archivos: buscar assets, comprobar hashes, crear backups y materializar salidas.
- Validadores: JSON Schema, continuidad temporal, referencias de assets y manifiestos.
- Inspección visual: generar contact sheets, extraer frames y enviar evidencia al crítico.

Las herramientas deben tener esquemas de entrada/salida, límites de recursos, timeout, logs y política de escritura. No se debe permitir que un texto generado por IA ejecute comandos arbitrarios. Las acciones destructivas requieren backup y una política explícita.

## 9. Calidad cinematográfica

Las puertas de calidad deben operar en cuatro escalas:

- **Asset:** silueta, proporciones, materiales, rig, pivotes y exportación.
- **Shot:** actuación, staging, contactos, encuadre, luz, movimiento y legibilidad.
- **Sequence:** continuidad espacial, ritmo, progresión emocional, montaje y sonido.
- **Film:** claridad de historia, arcos de personajes, ritmo global, mezcla, consistencia visual y entrega.

Criterios de animación: anticipación, acción, reacción, recuperación, asentamiento, peso, timing, spacing, arcos, solapamiento, seguimiento secundario, mirada, contactos y lipsync cuando aplique.

Criterios cinematográficos: puesta en escena, silueta, composición, escala de plano, lente, movimiento motivado, continuidad de eje, iluminación motivada, color y profundidad.

La calidad final debe priorizar la lectura emocional y narrativa, no efectos decorativos ni complejidad geométrica innecesaria.

## 10. Autonomía con puntos de control

La ejecución puede ser autónoma por defecto, pero debe detenerse y solicitar decisión humana cuando:

- Se contradice la biblia de continuidad.
- La historia o un personaje cambia de manera sustancial.
- Un plano clave no puede comunicar la acción.
- Se requiere reemplazar un asset aprobado.
- Se agota el presupuesto de recursos o de iteraciones.
- El crítico no puede decidir entre alternativas de intención artística.

Las aprobaciones de hitos importantes se registran para que el sistema no vuelva a cuestionar decisiones ya aceptadas.

## 11. Proveedores e infraestructura

- Los proveedores de modelos de IA son adaptadores intercambiables; el pipeline no debe quedar atado a un único proveedor.
- Permitir modelos locales cuando estén disponibles y proveedores remotos opcionales.
- No guardar API keys, tokens ni contraseñas en Git.
- No exigir servicios de pago para ejecutar validaciones, Blender o FFmpeg.
- Consultar capacidad de CPU, RAM, GPU y disco antes de elegir perfiles de generación o render.
- Mantener una ruta funcional en CPU y permitir degradación de calidad controlada para preview.

## 12. Hitos técnicos propuestos

### Hito A — Runtime de orquestación
- Adaptador de proveedor IA.
- Ejecución de una tarea especializada con entradas/salidas estructuradas.
- Persistencia de run y estado por tarea.
- Reintentos, logs, checkpoints y reanudación.
- Pruebas sin llamar a un proveedor real mediante adaptadores simulados.

### Hito B — Producción narrativa autónoma
- Idea a sinopsis, guion, biblia, escenas y shotlist.
- Validación de duración, FPS, timecodes, IDs y continuidad.
- Revisión de guion/storyboard antes de generar assets costosos.

### Hito C — Producción visual ejecutable
- Inventario y reutilización de assets.
- Modelado/rigging solo cuando falten recursos.
- Animación por shot_id y acciones reutilizables.
- Cámara, iluminación y VFX sincronizados con el storyboard.
- Animatic automático.

### Hito D — Crítico y revisión iterativa
- Previews con evidencia por plano.
- Defectos clasificados y asignados a agentes.
- Regeneración parcial, no reinicio completo.
- Criterios de salida y límite de iteraciones.

### Hito E — Película final
- Audio sincronizado.
- Render reanudable por bloques.
- Montaje y exportación.
- Informe de calidad, fuentes editables y manifiesto final.

## 13. Criterio de éxito del producto

Una persona proporciona una idea o una historia. El sistema puede planificar, producir y revisar una película completa sin que esa persona tenga que ejecutar manualmente cada agente, escribir cada script o corregir cada plano.

La intervención humana se concentra en la intención creativa, las aprobaciones de hitos y los casos donde la evaluación automática no es fiable.

La evidencia de éxito será una producción completa y reproducible con historia comprensible, personajes consistentes, actuaciones legibles, cámaras intencionales, sonido sincronizado, renders verificados y defectos críticos resueltos.


## 14. Estado de implementación del runtime

Actualización: 30 de diciembre de 2026. Rama: `improve/cinematic-workflow`.

Se incorporó una primera implementación ejecutable en `runtime/`:

- `runtime/providers.py`: contrato de proveedor, adaptador Mock para pruebas y adaptador OpenAI Responses configurable por variables de entorno.
- `runtime/orchestrator.py`: ejecuta el siguiente agente en orden de dependencias, genera un entregable, calcula SHA-256 y persiste estado/eventos en `.studio/runs/<run_id>/run.json`.
- Los entregables quedan en `review`; la aprobación humana los cambia a `passed` y desbloquea el siguiente agente.
- El runtime no ejecuta código ni comandos escritos por el modelo y no sobrescribe entregables existentes.
- `tests/test_orchestrator.py` cubre checkpoints, aprobación, reanudación, hash y protección de archivos.

**Este es un primer runtime secuencial con revisión humana, no todavía el estudio autónomo completo.** Siguen pendientes el crítico multimodal, la corrección automática, los adaptadores tipados para Blender/FFmpeg, el control de recursos y la ejecución paralela segura. El hito A está en progreso; los hitos B–E siguen pendientes.

# Runtime de producción

Este runtime ejecuta el siguiente agente disponible en el plan, persiste un checkpoint
por ejecución y deja cada resultado en revisión antes de habilitar al siguiente agente.

## Requisitos

- Python 3.11 o superior.
- Para generación real: una API key y un modelo habilitado.
- El modo \`mock\` es únicamente para probar el runtime; no genera contenido creativo.

## Preparar el plan

Desde la raíz del repositorio:

\`\`\`bash
python studio.py "projects/historia/guion_definitivo.md" --output-dir projects/historia/runtime_production
\`\`\`

El directorio indicado debe contener o recibir su propio \`continuidad.md\` para que
los agentes conserven el canon del proyecto. Para usar la producción histórica,
también se puede ejecutar sobre su plan existente:

\`\`\`bash
python -m runtime.orchestrator run --plan projects/historia/production_plan.json --provider mock
\`\`\`

## Generación local con Ollama (sin API key)

1. Instala Ollama y descarga un modelo compatible con tu memoria disponible.
2. Inicia el servidor con \`ollama serve\` si todavía no está activo.
3. Comprueba el nombre exacto con \`ollama list\`.
4. Desde la raíz del repositorio:

\`\`\`bash
export OLLAMA_MODEL="nombre-exacto-del-modelo"
python -m runtime.orchestrator run --plan projects/historia/production_plan.json --provider ollama
\`\`\`

El adaptador usa el endpoint local compatible con Responses en
\`http://localhost:11434/v1/responses\`; no necesita API key local.
Puedes sobrescribir el servidor con \`OLLAMA_BASE_URL\` y el tiempo máximo con
\`--timeout\`.

## Generación remota con OpenAI

Configura las variables en la terminal; no escribas secretos en el repositorio:

\`\`\`bash
export OPENAI_API_KEY="..."
export OPENAI_MODEL="..."
python -m runtime.orchestrator run --plan projects/historia/production_plan.json --provider openai
\`\`\`

El adaptador usa la API Responses. El modelo queda configurable mediante
\`OPENAI_MODEL\`; la disponibilidad depende de la cuenta y el proyecto API.

## Pruebas sin generar material de producción

Ejecuta la suite automatizada:

\`\`\`bash
python -m unittest discover -s tests -v
\`\`\`

No ejecutes \`--provider mock\` sobre el plan real: genera deliberadamente un
entregable de prueba marcado como MOCK.

## Aprobar y continuar

Cada agente genera un entregable con estado \`review\`. Inspecciónalo antes de aprobarlo.
El identificador de ejecución aparece en la salida:

\`\`\`bash
python -m runtime.orchestrator status --plan projects/historia/production_plan.json --run-id RUN_ID
python -m runtime.orchestrator approve --plan projects/historia/production_plan.json --run-id RUN_ID --agent director --note "Visión aprobada"
python -m runtime.orchestrator run --plan projects/historia/production_plan.json --run-id RUN_ID --provider openai
\`\`\`

El segundo agente solo queda desbloqueado cuando sus dependencias estén en \`passed\`.
Los estados y eventos viven en \`<proyecto>/.studio/runs/<run_id>/run.json\`; se excluyen de Git.

## Alcance de esta versión

Implementado:
- Adaptador de proveedor separado del orquestador.
- Adaptador OpenAI Responses mediante HTTP de la biblioteca estándar.
- Proveedor mock para pruebas deterministas.
- DAG ordenado por dependencias.
- Estado persistente, hash SHA-256, eventos y reanudación.
- Revisión y aprobación humana antes de continuar.
- Protección contra sobrescribir entregables existentes.

Todavía no implementado:
- Ejecución paralela de agentes.
- Herramientas Blender/FFmpeg invocadas por el runtime.
- Crítico multimodal automático y bucle de reparación autónomo.
- Aprobación automática basada en criterios objetivos.
- Adaptadores de otros proveedores.

El texto devuelto por un modelo se guarda como entregable y nunca se ejecuta como código.
La siguiente fase conectará herramientas tipadas y sandboxed para Blender/FFmpeg y
validadores de calidad por shot_id.

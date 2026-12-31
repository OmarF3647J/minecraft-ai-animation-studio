# Runtime de producción

El runtime ejecuta el siguiente agente disponible, respeta las dependencias del plan,
guarda un checkpoint por ejecución y deja cada entregable en revisión antes de
desbloquear al siguiente especialista.

## Requisitos

- Python 3.11 o superior.
- Un plan creado por `studio.py` (`production_plan.json`).
- Para generación local: Ollama y un modelo instalado.
- Para generación remota: una API key y un modelo habilitado en OpenAI.

## Usar la producción existente

Desde la raíz del repositorio:

```bash
python -m unittest discover -s tests -v
```

El plan narrativo de la película está en
`projects/historia/production_plan.json`; la biblia de continuidad
se carga desde `projects/historia/continuidad.md`.

## Generación local con Ollama (sin API key)

1. Instala Ollama.
2. Descarga un modelo adecuado para la memoria disponible en el equipo.
3. Inicia el servidor con `ollama serve` si no está activo.
4. Comprueba el nombre exacto con `ollama list`.
5. Ejecuta el primer agente:

```bash
export OLLAMA_MODEL="nombre-exacto-del-modelo"
python -m runtime.orchestrator run \
  --plan projects/historia/production_plan.json \
  --provider ollama
```

El adaptador usa `http://localhost:11434/v1/responses` y no necesita
API key para el servidor local. Puedes cambiar la dirección con
`OLLAMA_BASE_URL` y el timeout con `--timeout`.

## Generación remota con OpenAI

Configura las variables en la terminal; no guardes secretos en Git:

```bash
export OPENAI_API_KEY="..."
export OPENAI_MODEL="..."
python -m runtime.orchestrator run \
  --plan projects/historia/production_plan.json \
  --provider openai
```

El adaptador usa la API Responses. La disponibilidad del modelo depende de la cuenta
y del proyecto API.

## Revisión, aprobación y reanudación

Cada agente genera un entregable con estado `review`. El comando
`run` imprime un `run_id` que identifica el checkpoint:

```bash
python -m runtime.orchestrator status \
  --plan projects/historia/production_plan.json \
  --run-id RUN_ID

python -m runtime.orchestrator approve \
  --plan projects/historia/production_plan.json \
  --run-id RUN_ID \
  --agent director \
  --note "Visión aprobada"

python -m runtime.orchestrator run \
  --plan projects/historia/production_plan.json \
  --run-id RUN_ID \
  --provider ollama
```

La aprobación verifica el SHA-256 del archivo. El siguiente agente solo se desbloquea
cuando todas sus dependencias están en `passed`. Los checkpoints se
guardan en `projects/historia/.studio/runs/<run_id>/run.json` y se
excluyen de Git.

## Proveedores y pruebas

- `ollama`: generación local sin API key.
- `openai`: generación mediante OpenAI Responses.
- `mock`: únicamente para pruebas en planes temporales; genera un
  entregable ficticio que nunca debe aprobarse ni mezclarse con producción real.

No ejecutes `--provider mock` sobre el plan de la película. Para probar
el código usa `python -m unittest discover -s tests -v`.

## Alcance de esta versión

Implementado:
- Adaptadores de proveedor independientes.
- OpenAI Responses y Ollama local mediante HTTP de la biblioteca estándar.
- Proveedor mock para pruebas deterministas.
- Ejecución secuencial respetando el DAG de agentes.
- Estado persistente, eventos, hash SHA-256 y reanudación.
- Revisión y aprobación humana antes de continuar.
- Protección contra sobrescribir entregables existentes.
- Validación de rutas para impedir escribir fuera de la carpeta del proyecto.

Pendiente:
- Ejecución paralela de agentes.
- Herramientas tipadas para Blender y FFmpeg.
- Evaluador visual multimodal y bucle automático de corrección.
- Validación estructurada de shotlists, cámara, animación, audio y render.
- Aprobación automática con evidencia.

El texto generado por un modelo se guarda como entregable y nunca se ejecuta como
código. El runtime actual es el primer núcleo de orquestación, no todavía el estudio
cinematográfico autónomo completo.

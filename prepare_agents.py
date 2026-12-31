#!/usr/bin/env python3
"""Prepara prompts locales y pasa a cada agente los entregables previos disponibles."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def safe_path(base, relative_path, label):
    candidate = (base / relative_path).resolve()
    try:
        candidate.relative_to(base.resolve())
    except ValueError as error:
        raise ValueError(f"Ruta no permitida para {label}: {relative_path}") from error
    return candidate


def load_plan(plan_path):
    path = Path(plan_path).expanduser()
    if not path.is_absolute():
        path = ROOT / path
    path = path.resolve()
    if not path.is_file():
        raise FileNotFoundError(f"No se encuentra el plan: {path}")
    plan = json.loads(path.read_text(encoding="utf-8"))
    stages = plan.get("production_stages")
    if not isinstance(stages, list) or not stages:
        raise ValueError("El plan no contiene production_stages válidas.")
    seen = set()
    for stage in stages:
        agent_id = stage.get("agent_id")
        if not agent_id or agent_id in seen:
            raise ValueError(f"Identificador de agente ausente o duplicado: {agent_id}")
        for dependency in stage.get("depends_on", []):
            if dependency not in {item.get("agent_id") for item in stages}:
                raise ValueError(f"{agent_id} depende de un agente inexistente: {dependency}")
            if dependency not in seen:
                raise ValueError(f"El plan no está en orden de dependencias: {agent_id} aparece antes de {dependency}.")
        seen.add(agent_id)
    return plan, path


def deliverable_path(stage, project_dir):
    fallback = f"deliverables/{int(stage['stage']):02d}_{stage['agent_id']}.md"
    return safe_path(project_dir, stage.get("deliverable_file", fallback), "entregable")


def build_prompt(stage, plan, instructions, dependency_context, canon_context, output_path):
    dependencies = stage.get("depends_on", [])
    dependency_names = ", ".join(dependencies) if dependencies else "Ninguna"
    if dependency_context:
        previous = "\n\n".join(dependency_context)
    elif dependencies:
        previous = "Los entregables de las dependencias todavía no existen. No inventes sus decisiones; enumera qué información falta."
    else:
        previous = "Esta es la primera etapa; no hay entregables previos."
    canon = canon_context or "No se encontró un archivo continuidad.md en la carpeta del proyecto."
    return f"""# TAREA DEL AGENTE: {stage['agent_name']}

## Proyecto
{plan.get('project', {}).get('name', 'Proyecto sin nombre')}

## Especialidad
{stage['agent_name']}

## Historia original
{plan.get('story', '')}

## Objetivo
{stage.get('task', '')}

## Dependencias
{dependency_names}

## Biblia y continuidad del proyecto
{canon}

## Entregables previos disponibles
{previous}

## Instrucciones de tu especialidad
{instructions}

## Entregable obligatorio
Guarda tu resultado principal en esta ruta, relativa a la carpeta del proyecto:
{output_path}

Si tu especialidad requiere archivos adicionales (por ejemplo, JSON de planos,
scripts Python, imágenes o escenas Blender), enuméralos en el Markdown e indica
sus rutas exactas. No afirmes que un archivo existe hasta haberlo creado.

## Reglas de trabajo
1. Trabaja dentro de tu especialidad y respeta la continuidad aprobada.
2. No contradigas la historia ni la biblia del proyecto.
3. Usa los entregables previos disponibles; no inventes resultados ausentes.
4. Distingue decisiones aprobadas, propuestas y dudas pendientes.
5. No afirmes que ejecutaste Blender, renderizaste o validaste algo si no ocurrió.
6. No sobrescribas archivos aprobados sin autorización.
7. Si falta información técnica, declara el supuesto y solicita revisión.

## Formato de entrega
- Objetivo
- Desarrollo
- Decisiones aprobadas
- Propuestas pendientes de aprobación
- Archivos generados y rutas
- Resultado para el siguiente agente
- Validaciones realizadas
- Dudas o bloqueos
"""


def main():
    parser = argparse.ArgumentParser(description="Genera las tareas Markdown de los agentes.")
    parser.add_argument("plan", nargs="?", default="projects/historia/production_plan.json", help="Ruta del production_plan.json")
    parser.add_argument("--force", action="store_true", help="Regenera tareas existentes.")
    parser.add_argument("--no-context", action="store_true", help="No incorpora entregables previos al prompt.")
    args = parser.parse_args()
    plan, plan_path = load_plan(args.plan)
    project_dir = plan_path.parent
    tasks_dir = project_dir / "tasks"
    canon_path = project_dir / "continuidad.md"
    canon_context = canon_path.read_text(encoding="utf-8") if canon_path.is_file() else ""
    stages_by_id = {stage["agent_id"]: stage for stage in plan["production_stages"]}
    pending_writes = []

    for stage in plan["production_stages"]:
        instruction_path = safe_path(ROOT, stage["instruction_file"], "archivo de instrucciones")
        if not instruction_path.is_file():
            raise FileNotFoundError(f"No existe el perfil del agente: {instruction_path}")
        instructions = instruction_path.read_text(encoding="utf-8").strip()
        if not instructions:
            raise ValueError(f"El perfil del agente está vacío: {instruction_path}")
        output_relative = stage.get("deliverable_file", f"deliverables/{int(stage['stage']):02d}_{stage['agent_id']}.md")
        deliverable_path(stage, project_dir)
        dependency_context = []
        if not args.no_context:
            for dependency in stage.get("depends_on", []):
                dependency_stage = stages_by_id[dependency]
                dependency_file = deliverable_path(dependency_stage, project_dir)
                if dependency_file.is_file():
                    content = dependency_file.read_text(encoding="utf-8").strip()
                    dependency_context.append(
                        f"### {dependency_stage['agent_name']} ({dependency_stage.get('deliverable_file', dependency_file.name)})\n{content}"
                    )
        prompt = build_prompt(stage, plan, instructions, dependency_context, canon_context, output_relative)
        task_name = f"{int(stage['stage']):02d}_{stage['agent_id']}.md"
        task_path = tasks_dir / task_name
        if task_path.exists() and not args.force:
            raise FileExistsError(f"La tarea ya existe: {task_path}. Usa --force para regenerarla.")
        pending_writes.append((task_path, prompt))

    tasks_dir.mkdir(parents=True, exist_ok=True)
    for task_path, prompt in pending_writes:
        if task_path.exists():
            timestamp = __import__("datetime").datetime.now(
                __import__("datetime").timezone.utc
            ).strftime("%Y%m%dT%H%M%S%fZ")
            backup_path = task_path.with_name(task_path.name + f".{timestamp}.bak")
            import shutil
            shutil.copy2(task_path, backup_path)
            print(f"Copia de seguridad: {backup_path.relative_to(ROOT)}")
        temporary_path = task_path.with_name(task_path.name + ".tmp")
        temporary_path.write_text(prompt, encoding="utf-8")
        temporary_path.replace(task_path)
        print(f"OK: {task_path.relative_to(ROOT)}")
    print("\n===================================")
    print("TAREAS PREPARADAS")
    print(f"Total: {len(pending_writes)}")
    print(f"Carpeta: {tasks_dir.relative_to(ROOT)}")
    print("Los entregables de cada agente se guardan en deliverables/.")
    print("===================================")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)

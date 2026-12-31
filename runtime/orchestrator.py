"""Orquestador local con estado persistente para Minecraft AI Animation Studio.

Primera versión del runtime:
- Ejecuta un especialista por vez respetando dependencias.
- Persiste checkpoints y logs fuera de Git.
- Nunca ejecuta código ni comandos devueltos por el modelo.
- Deja cada entregable en revisión hasta recibir aprobación explícita.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from runtime.providers import (
    MockProvider,
    OllamaResponsesProvider,
    OpenAIResponsesProvider,
    ProviderError,
    TextProvider,
)

ROOT = Path(__file__).resolve().parents[1]
RUNTIME_SCHEMA_VERSION = 1
VALID_STATES = {
    "blocked", "ready", "running", "review", "needs_revision",
    "passed", "failed", "skipped",
}


class OrchestrationError(RuntimeError):
    """Error de estructura o estado del pipeline."""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    atomic_write(path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def safe_path(base: Path, relative: str, label: str) -> Path:
    candidate = Path(relative)
    if candidate.is_absolute():
        raise OrchestrationError(f"La ruta de {label} debe ser relativa: {relative}")
    resolved_base = base.resolve()
    resolved = (resolved_base / candidate).resolve()
    try:
        resolved.relative_to(resolved_base)
    except ValueError as exc:
        raise OrchestrationError(
            f"La ruta de {label} sale de la carpeta permitida: {relative}"
        ) from exc
    return resolved


def load_plan(plan_path: str | Path) -> tuple[dict[str, Any], Path]:
    path = Path(plan_path).expanduser()
    if not path.is_absolute():
        path = ROOT / path
    path = path.resolve()
    if not path.is_file():
        raise FileNotFoundError(f"No se encuentra el plan: {path}")
    try:
        plan = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise OrchestrationError(f"El plan JSON no es válido: {exc}") from exc

    stages = plan.get("production_stages")
    if not isinstance(stages, list) or not stages:
        raise OrchestrationError("El plan no contiene production_stages válidas.")

    seen: set[str] = set()
    all_ids = {
        stage.get("agent_id")
        for stage in stages
        if isinstance(stage, dict) and stage.get("agent_id")
    }
    if len(all_ids) != len(stages):
        raise OrchestrationError("Hay agentes ausentes o identificadores duplicados.")

    for stage in stages:
        agent_id = stage["agent_id"]
        dependencies = stage.get("depends_on", [])
        if not isinstance(dependencies, list):
            raise OrchestrationError(f"depends_on debe ser una lista en {agent_id}.")
        for dependency in dependencies:
            if dependency not in all_ids:
                raise OrchestrationError(
                    f"{agent_id} depende de un agente inexistente: {dependency}"
                )
            if dependency not in seen:
                raise OrchestrationError(
                    f"El plan no está ordenado por dependencias: "
                    f"{agent_id} aparece antes de {dependency}."
                )
        if not stage.get("instruction_file") or not stage.get("deliverable_file"):
            raise OrchestrationError(
                f"Faltan instruction_file o deliverable_file en {agent_id}."
            )
        seen.add(agent_id)

    return plan, path


def make_run_id() -> str:
    return uuid.uuid4().hex[:12]


def run_directory(project_dir: Path, run_id: str) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9_-]{6,64}", run_id):
        raise OrchestrationError("run_id contiene caracteres no permitidos.")
    return safe_path(project_dir, f".studio/runs/{run_id}", "run_id")


def manifest_path(project_dir: Path, run_id: str) -> Path:
    return run_directory(project_dir, run_id) / "run.json"


def create_manifest(plan: dict[str, Any], run_id: str) -> dict[str, Any]:
    tasks: dict[str, dict[str, Any]] = {}
    for stage in plan["production_stages"]:
        tasks[stage["agent_id"]] = {
            "stage": stage["stage"],
            "status": "ready" if not stage.get("depends_on") else "blocked",
            "depends_on": list(stage.get("depends_on", [])),
            "deliverable_file": stage["deliverable_file"],
            "attempts": 0,
            "output_sha256": None,
            "started_at": None,
            "finished_at": None,
            "approval": None,
            "error": None,
        }
    return {
        "schema_version": RUNTIME_SCHEMA_VERSION,
        "project_id": str(plan.get("project", {}).get("name", "project")),
        "run_id": run_id,
        "created_at": utc_now(),
        "updated_at": utc_now(),
        "status": "planned",
        "plan_file": None,
        "provider": None,
        "tasks": tasks,
        "events": [],
    }


def save_manifest(project_dir: Path, manifest: dict[str, Any]) -> None:
    manifest["updated_at"] = utc_now()
    atomic_write_json(
        manifest_path(project_dir, manifest["run_id"]),
        manifest,
    )


def add_event(manifest: dict[str, Any], event: str, **details: Any) -> None:
    manifest.setdefault("events", []).append({
        "timestamp": utc_now(),
        "event": event,
        **details,
    })


def load_or_create_manifest(
    plan: dict[str, Any], plan_path: Path, run_id: str | None
) -> tuple[dict[str, Any], Path]:
    project_dir = plan_path.parent
    chosen_id = run_id or make_run_id()
    path = manifest_path(project_dir, chosen_id)
    if path.exists():
        manifest = json.loads(path.read_text(encoding="utf-8"))
        if manifest.get("schema_version") != RUNTIME_SCHEMA_VERSION:
            raise OrchestrationError("La versión del manifiesto no es compatible.")
        if set(manifest.get("tasks", {})) != {
            stage["agent_id"] for stage in plan["production_stages"]
        }:
            raise OrchestrationError("El manifiesto y el plan tienen agentes diferentes.")
    else:
        if run_id:
            raise FileNotFoundError(f"No existe la ejecución {run_id}: {path}")
        manifest = create_manifest(plan, chosen_id)
        manifest["plan_file"] = str(plan_path.relative_to(ROOT)) if plan_path.is_relative_to(ROOT) else str(plan_path)
        add_event(manifest, "run_created", plan_file=manifest["plan_file"])
        save_manifest(project_dir, manifest)
    return manifest, project_dir


def build_agent_prompt(
    *,
    stage: dict[str, Any],
    plan: dict[str, Any],
    project_dir: Path,
    manifest: dict[str, Any],
) -> tuple[str, str]:
    instruction_path = safe_path(ROOT, stage["instruction_file"], "instrucciones")
    if not instruction_path.is_file():
        raise FileNotFoundError(f"No existe el perfil del agente: {instruction_path}")
    instructions = instruction_path.read_text(encoding="utf-8").strip()
    if not instructions:
        raise OrchestrationError(f"El perfil de {stage['agent_id']} está vacío.")

    canon_path = project_dir / "continuidad.md"
    canon = (
        canon_path.read_text(encoding="utf-8").strip()
        if canon_path.is_file()
        else "No existe continuidad.md; declara las dudas y no inventes decisiones aprobadas."
    )

    dependency_blocks: list[str] = []
    for dependency in stage.get("depends_on", []):
        task_state = manifest["tasks"][dependency]
        if task_state["status"] != "passed":
            raise OrchestrationError(
                f"No se puede ejecutar {stage['agent_id']}: "
                f"{dependency} todavía no está aprobado."
            )
        output_path = safe_path(
            project_dir, task_state["deliverable_file"], "entregable previo"
        )
        if not output_path.is_file():
            raise OrchestrationError(
                f"Falta el entregable aprobado de {dependency}: {output_path}"
            )
        dependency_blocks.append(
            f"## Entregable aprobado: {dependency}\n"
            + output_path.read_text(encoding="utf-8")
        )

    dependencies_text = "\n\n".join(dependency_blocks) or "Sin dependencias."
    prompt = f"""# TAREA DEL AGENTE: {stage.get('agent_name', stage['agent_id'])}

## Identificadores
- project_id: {manifest['project_id']}
- run_id: {manifest['run_id']}
- task_id: {stage['agent_id']}
- agent_id: {stage['agent_id']}

## Proyecto
{plan.get('project', {}).get('name', 'Producción sin nombre')}

## Historia original
{plan.get('story', '')}

## Objetivo de esta etapa
{stage.get('task', '')}

## Dependencias aprobadas
{dependencies_text}

## Biblia de continuidad
{canon}

## Criterios obligatorios
- Mantén los identificadores scene_id y shot_id cuando ya existan.
- Respeta la continuidad y diferencia decisiones aprobadas de propuestas.
- No afirmes que creaste archivos, abriste Blender o renderizaste si no lo hiciste.
- No ejecutes ni solicites ejecutar comandos arbitrarios.
- No sobrescribas recursos existentes ni cambies la historia aprobada sin señalarlo.
- Entrega contenido utilizable por la siguiente especialidad.

## Archivo de salida requerido
{stage['deliverable_file']}

Devuelve el contenido completo del entregable en Markdown. Incluye objetivo,
desarrollo, decisiones, propuestas pendientes, archivos requeridos, validaciones,
riesgos y resultado para el siguiente agente.
"""
    return instructions, prompt


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_pipeline(
    *,
    plan: dict[str, Any],
    plan_path: Path,
    provider: TextProvider,
    run_id: str | None = None,
) -> dict[str, Any]:
    manifest, project_dir = load_or_create_manifest(plan, plan_path, run_id)
    manifest["provider"] = provider.name
    completed_this_call = 0

    for stage in plan["production_stages"]:
        agent_id = stage["agent_id"]
        state = manifest["tasks"][agent_id]

        if state["status"] in ("passed", "skipped"):
            continue
        if state["status"] == "review":
            break
        if state["status"] == "failed":
            manifest["status"] = "failed"
            save_manifest(project_dir, manifest)
            break

        dependencies = state["depends_on"]
        if any(manifest["tasks"][dep]["status"] != "passed" for dep in dependencies):
            state["status"] = "blocked"
            save_manifest(project_dir, manifest)
            break

        output_path = safe_path(project_dir, state["deliverable_file"], "salida")
        if output_path.exists():
            state["status"] = "failed"
            state["error"] = (
                "El archivo de salida ya existe y el runtime no lo sobrescribe. "
                "Archívalo manualmente o crea una nueva ruta para esta ejecución."
            )
            state["finished_at"] = utc_now()
            add_event(manifest, "task_failed", agent_id=agent_id, error=state["error"])
            manifest["status"] = "failed"
            save_manifest(project_dir, manifest)
            break

        try:
            instructions, prompt = build_agent_prompt(
                stage=stage, plan=plan, project_dir=project_dir, manifest=manifest
            )
            state["status"] = "ready"
            state["error"] = None
            state["started_at"] = utc_now()
            state["attempts"] += 1
            state["status"] = "running"
            add_event(manifest, "task_started", agent_id=agent_id, provider=provider.name)
            save_manifest(project_dir, manifest)

            generated = provider.generate(instructions=instructions, prompt=prompt)
            if not isinstance(generated, str) or len(generated.strip()) < 40:
                raise ProviderError("El agente devolvió un entregable vacío o demasiado corto.")

            atomic_write(output_path, generated.strip() + "\n")
            state["status"] = "review"
            state["finished_at"] = utc_now()
            state["output_sha256"] = sha256_file(output_path)
            state["error"] = None
            add_event(
                manifest, "deliverable_created", agent_id=agent_id,
                path=str(output_path.relative_to(project_dir)),
                sha256=state["output_sha256"],
            )
            manifest["status"] = "awaiting_review"
            save_manifest(project_dir, manifest)
            completed_this_call += 1

            # No se ejecuta el siguiente agente hasta que este entregable pase revisión.
            break
        except Exception as exc:
            state["status"] = "failed"
            state["finished_at"] = utc_now()
            state["error"] = f"{type(exc).__name__}: {exc}"
            add_event(manifest, "task_failed", agent_id=agent_id, error=state["error"])
            manifest["status"] = "failed"
            save_manifest(project_dir, manifest)
            break

    statuses = {task["status"] for task in manifest["tasks"].values()}
    if all(value in ("passed", "skipped") for value in statuses):
        manifest["status"] = "completed"
    elif "review" in statuses:
        manifest["status"] = "awaiting_review"
    elif "failed" in statuses:
        manifest["status"] = "failed"
    else:
        manifest["status"] = "blocked"
    add_event(manifest, "run_checkpoint", generated_in_call=completed_this_call)
    save_manifest(project_dir, manifest)
    return manifest


def approve_task(
    *,
    plan: dict[str, Any],
    plan_path: Path,
    run_id: str,
    agent_id: str,
    note: str,
) -> dict[str, Any]:
    manifest_path_value = manifest_path(plan_path.parent, run_id)
    if not manifest_path_value.is_file():
        raise FileNotFoundError(f"No existe el manifiesto de ejecución: {manifest_path_value}")
    manifest = json.loads(manifest_path_value.read_text(encoding="utf-8"))
    if agent_id not in manifest.get("tasks", {}):
        raise OrchestrationError(f"Agente desconocido: {agent_id}")

    state = manifest["tasks"][agent_id]
    if state["status"] != "review":
        raise OrchestrationError(
            f"{agent_id} no está en review; estado actual: {state['status']}"
        )
    output_path = safe_path(plan_path.parent, state["deliverable_file"], "entregable")
    if not output_path.is_file():
        raise OrchestrationError("No existe el archivo que se pretende aprobar.")
    current_hash = sha256_file(output_path)
    if current_hash != state.get("output_sha256"):
        raise OrchestrationError(
            "El entregable cambió desde su generación. Debe revisarse otra vez."
        )

    state["status"] = "passed"
    state["approval"] = {
        "kind": "human",
        "note": note.strip() or "Aprobación manual sin nota.",
        "approved_at": utc_now(),
        "sha256": current_hash,
    }
    add_event(manifest, "task_approved", agent_id=agent_id, approval="human")
    remaining = [item["status"] for item in manifest["tasks"].values()]
    manifest["status"] = (
        "completed" if all(s in ("passed", "skipped") for s in remaining)
        else "ready_for_next_task"
    )
    save_manifest(plan_path.parent, manifest)
    return manifest


def print_status(manifest: dict[str, Any]) -> None:
    print(f"Run: {manifest['run_id']} | Proyecto: {manifest['project_id']}")
    print(f"Estado general: {manifest['status']}")
    for agent_id, task in manifest["tasks"].items():
        print(f"  {task['status']:<14} {agent_id} -> {task['deliverable_file']}")
        if task.get("error"):
            print(f"    Error: {task['error']}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Runtime de producción por agentes del Minecraft AI Animation Studio."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="Ejecuta la siguiente tarea lista.")
    run.add_argument("--plan", required=True, help="Ruta del production_plan.json.")
    run.add_argument("--run-id", help="Reanuda una ejecución existente.")
    run.add_argument("--provider", choices=("openai", "ollama", "mock"), default="ollama")
    run.add_argument("--model", help="Sobrescribe el modelo del proveedor seleccionado.")
    run.add_argument("--timeout", type=int, default=600)

    status = sub.add_parser("status", help="Muestra el estado persistido.")
    status.add_argument("--plan", required=True)
    status.add_argument("--run-id", required=True)

    approve = sub.add_parser("approve", help="Aprueba manualmente un entregable en review.")
    approve.add_argument("--plan", required=True)
    approve.add_argument("--run-id", required=True)
    approve.add_argument("--agent", required=True)
    approve.add_argument("--note", default="")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        plan, plan_path = load_plan(args.plan)
        project_dir = plan_path.parent

        if args.command == "run":
            if args.provider == "mock":
                provider: TextProvider = MockProvider()
                print("ADVERTENCIA: MockProvider solo prueba el runtime; no crea contenido real.")
            elif args.provider == "ollama":
                if args.model:
                    os.environ["OLLAMA_MODEL"] = args.model
                provider = OllamaResponsesProvider(timeout=args.timeout)
            else:
                if args.model:
                    os.environ["OPENAI_MODEL"] = args.model
                provider = OpenAIResponsesProvider(timeout=args.timeout)

            manifest = run_pipeline(
                plan=plan, plan_path=plan_path, provider=provider, run_id=args.run_id
            )
            print_status(manifest)
            print("Usa status para consultar el checkpoint y approve para aceptar el entregable.")
            return 0 if manifest["status"] != "failed" else 1

        path = manifest_path(project_dir, args.run_id)
        if not path.is_file():
            raise FileNotFoundError(f"No existe la ejecución: {path}")
        if args.command == "status":
            print_status(json.loads(path.read_text(encoding="utf-8")))
            return 0

        manifest = approve_task(
            plan=plan,
            plan_path=plan_path,
            run_id=args.run_id,
            agent_id=args.agent,
            note=args.note,
        )
        print_status(manifest)
        print("Entregable aprobado. Ejecuta run con el mismo --run-id para continuar.")
        return 0

    except (OrchestrationError, ProviderError, FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

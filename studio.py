#!/usr/bin/env python3
"""Cerebro local del Minecraft AI Animation Studio.

Genera un plan de producción y prepara el traspaso entre agentes.
No ejecuta servicios web ni requiere autenticación de usuarios.
"""

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# El orden también define la numeración visible de las tareas.
AGENTS = {
    "director": {"name": "Director Creativo", "task": "Definir la visión narrativa, emocional y visual de la producción.", "depends_on": []},
    "writer": {"name": "Guionista", "task": "Convertir la visión aprobada en un guion realizable, con escenas, diálogos y acciones.", "depends_on": ["director"]},
    "storyboard": {"name": "Storyboard", "task": "Convertir el guion en un desglose temporizado de planos y acciones visuales.", "depends_on": ["writer"]},
    "modeler": {"name": "Modelador 3D", "task": "Preparar personajes, objetos y escenarios aprobados para Blender.", "depends_on": ["storyboard"]},
    "animator": {"name": "Animador 3D", "task": "Crear actuaciones, acciones, expresiones y transiciones de personajes.", "depends_on": ["modeler", "storyboard"]},
    "cinematographer": {"name": "Director de Fotografía", "task": "Diseñar encuadres, lentes, movimientos de cámara, iluminación y continuidad visual.", "depends_on": ["storyboard"]},
    "vfx": {"name": "Especialista VFX", "task": "Diseñar y preparar efectos visuales sincronizados con la acción y la fotografía.", "depends_on": ["animator", "cinematographer"]},
    "render": {"name": "Renderizador", "task": "Preparar, ejecutar y verificar renders recuperables y organizados.", "depends_on": ["animator", "cinematographer", "vfx"]},
    "audio": {"name": "Especialista de Audio", "task": "Preparar diálogos, música, ambientes y efectos sincronizados con el montaje.", "depends_on": ["writer", "storyboard"]},
    "quality": {"name": "Control de Calidad", "task": "Verificar continuidad, entregables, imagen, animación, audio y render final.", "depends_on": ["render", "audio"]},
}


def topological_agent_order(agents=None):
    """Devuelve los agentes en orden topológico o informa dependencias inválidas."""
    agents = AGENTS if agents is None else agents
    ordered, temporary, permanent = [], set(), set()

    def visit(agent_id):
        if agent_id not in agents:
            raise ValueError(f"Dependencia desconocida: {agent_id}")
        if agent_id in permanent:
            return
        if agent_id in temporary:
            raise ValueError(f"Dependencia circular detectada en: {agent_id}")
        temporary.add(agent_id)
        for dependency in agents[agent_id].get("depends_on", []):
            visit(dependency)
        temporary.remove(agent_id)
        permanent.add(agent_id)
        ordered.append(agent_id)

    for agent_id in agents:
        visit(agent_id)
    return ordered


def load_story(story_path):
    path = Path(story_path).expanduser()
    if not path.is_absolute():
        path = ROOT / path
    path = path.resolve()
    if not path.is_file():
        raise FileNotFoundError(f"No existe la historia: {path}")
    story = path.read_text(encoding="utf-8").strip()
    if not story:
        raise ValueError("El archivo de historia está vacío.")
    return story, path


def validate_agents():
    missing, empty = [], []
    for agent_id in topological_agent_order():
        readme = ROOT / "agents" / agent_id / "README.md"
        if not readme.is_file():
            missing.append(agent_id)
        elif not readme.read_text(encoding="utf-8").strip():
            empty.append(agent_id)
    if missing or empty:
        problems = []
        if missing:
            problems.append("faltan: " + ", ".join(missing))
        if empty:
            problems.append("están vacíos: " + ", ".join(empty))
        raise FileNotFoundError("Perfiles de agentes inválidos (" + "; ".join(problems) + ").")


def display_path(path):
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path.resolve())


def default_output_dir(story_path):
    """Usa la carpeta del proyecto de la historia, evitando colisiones por nombre."""
    try:
        relative = story_path.resolve().relative_to(ROOT)
    except ValueError:
        relative = None
    if relative and relative.parts and relative.parts[0] == "projects":
        return story_path.resolve().parent
    return ROOT / "projects" / story_path.stem


def create_plan(story, story_path):
    stages = []
    for number, agent_id in enumerate(topological_agent_order(), start=1):
        info = AGENTS[agent_id]
        stages.append({
            "stage": number,
            "agent_id": agent_id,
            "agent_name": info["name"],
            "instruction_file": f"agents/{agent_id}/README.md",
            "task": info["task"],
            "depends_on": list(info["depends_on"]),
            "deliverable_file": f"deliverables/{number:02d}_{agent_id}.md",
            "status": "pending",
        })
    return {
        "schema_version": 2,
        "project": {
            "name": story_path.stem,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "story_file": display_path(story_path),
            "status": "planned",
        },
        "story": story,
        "production_stages": stages,
    }


def write_plan(output_file, plan, force=False):
    output_file.parent.mkdir(parents=True, exist_ok=True)
    if output_file.exists():
        if not force:
            raise FileExistsError(
                f"El plan ya existe: {display_path(output_file)}. "
                "Usa --force para reemplazarlo; se conservará una copia .bak."
            )
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        backup = output_file.with_name(output_file.name + f".{timestamp}.bak")
        shutil.copy2(output_file, backup)
        print(f"Copia de seguridad: {display_path(backup)}")
    temporary = output_file.with_name(output_file.name + ".tmp")
    temporary.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(output_file)


def main():
    parser = argparse.ArgumentParser(description="Cerebro local del estudio de animación Minecraft")
    parser.add_argument("story", nargs="?", default="projects/ejemplo/historia.md", help="Ruta del archivo Markdown con la historia")
    parser.add_argument("--output-dir", help="Carpeta de salida. Por defecto se usa la carpeta de la historia.")
    parser.add_argument("--force", action="store_true", help="Permite reemplazar un plan existente después de crear una copia .bak.")
    args = parser.parse_args()
    try:
        validate_agents()
        story, story_path = load_story(args.story)
        if args.output_dir:
            output_dir = Path(args.output_dir).expanduser()
            if not output_dir.is_absolute():
                output_dir = ROOT / output_dir
            output_dir = output_dir.resolve()
        else:
            output_dir = default_output_dir(story_path)
        try:
            output_dir.relative_to(ROOT)
        except ValueError as error:
            raise ValueError("La carpeta de salida debe estar dentro del repositorio.") from error
        plan = create_plan(story, story_path)
        output_file = output_dir / "production_plan.json"
        write_plan(output_file, plan, force=args.force)
        print("\n======================================")
        print(" MINECRAFT AI ANIMATION STUDIO")
        print("======================================")
        print(f"Historia: {display_path(story_path)}")
        print(f"Agentes validados: {len(AGENTS)}")
        print(f"Etapas: {len(plan['production_stages'])}")
        print(f"Plan: {display_path(output_file)}")
        print("\nOrden de producción:")
        for stage in plan["production_stages"]:
            print(f"{stage['stage']:02d}. {stage['agent_name']}")
        print("\nSiguiente paso:")
        print(f"python prepare_agents.py {display_path(output_file)} --force")
    except Exception as error:
        print(f"\nERROR: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()

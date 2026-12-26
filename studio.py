#!/usr/bin/env python3

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent

AGENTS = {
    "director": {
        "name": "Director Creativo",
        "task": "Analizar la historia y definir la visión general de la animación.",
        "depends_on": []
    },
    "writer": {
        "name": "Guionista",
        "task": "Convertir la historia en un guion con escenas, diálogos y acciones.",
        "depends_on": ["director"]
    },
    "storyboard": {
        "name": "Storyboard",
        "task": "Desglosar el guion en planos y secuencias visuales.",
        "depends_on": ["writer"]
    },
    "modeler": {
        "name": "Modelador 3D",
        "task": "Preparar personajes, objetos y escenarios Minecraft.",
        "depends_on": ["storyboard"]
    },
    "animator": {
        "name": "Animador 3D",
        "task": "Definir movimientos, expresiones y acciones de los personajes.",
        "depends_on": ["modeler", "storyboard"]
    },
    "cinematographer": {
        "name": "Director de Fotografía",
        "task": "Definir cámaras, encuadres, movimientos y composición.",
        "depends_on": ["storyboard"]
    },
    "vfx": {
        "name": "Especialista VFX",
        "task": "Planificar efectos visuales, partículas, iluminación y efectos especiales.",
        "depends_on": ["animator", "cinematographer"]
    },
    "audio": {
        "name": "Especialista de Audio",
        "task": "Planificar diálogos, música, ambientes y efectos sonoros.",
        "depends_on": ["writer", "storyboard"]
    },
    "render": {
        "name": "Renderizador",
        "task": "Preparar la configuración y ejecución del render.",
        "depends_on": ["animator", "cinematographer", "vfx"]
    },
    "quality": {
        "name": "Control de Calidad",
        "task": "Revisar continuidad, calidad visual, audio y resultado final.",
        "depends_on": ["render", "audio"]
    }
}


def load_story(story_path):
    path = Path(story_path)

    if not path.is_absolute():
        path = ROOT / path

    if not path.exists():
        raise FileNotFoundError(f"No existe la historia: {path}")

    story = path.read_text(encoding="utf-8").strip()

    if not story:
        raise ValueError("El archivo de historia está vacío.")

    return story, path


def validate_agents():
    missing = []

    for agent in AGENTS:
        readme = ROOT / "agents" / agent / "README.md"

        if not readme.exists():
            missing.append(agent)

    if missing:
        raise FileNotFoundError(
            "Faltan los archivos de estos agentes: " + ", ".join(missing)
        )


def create_plan(story, story_path):
    stages = []

    for number, (agent_id, info) in enumerate(AGENTS.items(), start=1):
        stages.append({
            "stage": number,
            "agent_id": agent_id,
            "agent_name": info["name"],
            "instruction_file": f"agents/{agent_id}/README.md",
            "task": info["task"],
            "depends_on": info["depends_on"],
            "status": "pending"
        })

    return {
        "project": {
            "name": story_path.stem,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "story_file": str(story_path.relative_to(ROOT)),
            "status": "planned"
        },
        "story": story,
        "production_stages": stages
    }


def main():
    parser = argparse.ArgumentParser(
        description="Cerebro central del estudio de animación Minecraft"
    )

    parser.add_argument(
        "story",
        nargs="?",
        default="projects/ejemplo/historia.md",
        help="Ruta del archivo con la historia"
    )

    args = parser.parse_args()

    try:
        validate_agents()

        story, story_path = load_story(args.story)
        plan = create_plan(story, story_path)

        output_dir = ROOT / "projects" / story_path.stem
        output_dir.mkdir(parents=True, exist_ok=True)

        output_file = output_dir / "production_plan.json"

        output_file.write_text(
            json.dumps(plan, ensure_ascii=False, indent=4),
            encoding="utf-8"
        )

        print("\n======================================")
        print(" ESTUDIO DE ANIMACION MINECRAFT")
        print("======================================")
        print(f"Historia: {story_path.name}")
        print(f"Agentes coordinados: {len(AGENTS)}")
        print(f"Etapas creadas: {len(plan['production_stages'])}")
        print(f"\nPlan generado correctamente:")
        print(output_file.relative_to(ROOT))
        print("\nOrden de produccion:")

        for stage in stages_for_display(plan):
            print(
                f"{stage['stage']}. {stage['agent_name']} "
                f"- {stage['status']}"
            )

        print("\nEl estudio esta listo para la siguiente etapa.")

    except Exception as error:
        print(f"\nERROR: {error}")
        raise SystemExit(1)


def stages_for_display(plan):
    return plan["production_stages"]


if __name__ == "__main__":
    main()

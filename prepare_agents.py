#!/usr/bin/env python3

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def main():
    plan_path = Path(
        sys.argv[1] if len(sys.argv) > 1
        else "projects/historia/production_plan.json"
    )

    if not plan_path.is_absolute():
        plan_path = ROOT / plan_path

    if not plan_path.exists():
        raise FileNotFoundError(
            f"No se encuentra el plan: {plan_path}"
        )

    plan = json.loads(plan_path.read_text(encoding="utf-8"))

    output_dir = plan_path.parent / "tasks"
    output_dir.mkdir(parents=True, exist_ok=True)

    for stage in plan["production_stages"]:
        agent_id = stage["agent_id"]
        instruction_file = ROOT / stage["instruction_file"]

        if not instruction_file.exists():
            raise FileNotFoundError(
                f"No existe el agente: {instruction_file}"
            )

        instructions = instruction_file.read_text(
            encoding="utf-8"
        )

        prompt = f"""# TAREA DEL AGENTE: {stage['agent_name']}

## Proyecto
{plan['project']['name']}

## Tu especialidad
{stage['agent_name']}

## Historia original
{plan['story']}

## Objetivo de esta tarea
{stage['task']}

## Dependencias
{', '.join(stage['depends_on']) if stage['depends_on'] else 'Ninguna'}

## Instrucciones de tu especialidad
{instructions}

## Reglas de trabajo
1. Trabaja exclusivamente en tu especialidad.
2. Respeta la historia original.
3. No inventes información que contradiga el proyecto.
4. Entrega un resultado claro y organizado.
5. Si falta información, indica qué necesitas.
6. No afirmes que ejecutaste Blender ni que generaste archivos
   que realmente no hayas creado.

## Formato de entrega
Entrega tu resultado en Markdown con estas secciones:

- Objetivo
- Desarrollo
- Decisiones tomadas
- Recursos necesarios
- Resultado para el siguiente agente
- Dudas o problemas pendientes
"""

        filename = output_dir / f"{stage['stage']:02d}_{agent_id}.md"
        filename.write_text(prompt, encoding="utf-8")

        print(f"OK: {filename.name}")

    print("\n===================================")
    print("TAREAS PREPARADAS CORRECTAMENTE")
    print(f"Total de tareas: {len(plan['production_stages'])}")
    print(f"Carpeta: {output_dir.relative_to(ROOT)}")
    print("===================================")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"ERROR: {error}")
        sys.exit(1)

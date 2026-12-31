import json
import tempfile
import unittest
from pathlib import Path

from runtime.orchestrator import (
    OrchestrationError,
    approve_task,
    load_plan,
    manifest_path,
    run_pipeline,
)
from runtime.providers import MockProvider, OpenAIResponsesProvider


def make_plan_file(folder: Path, *, two_agents: bool = False) -> Path:
    stages = [{
        "stage": 1,
        "agent_id": "director",
        "agent_name": "Director creativo",
        "instruction_file": "agents/director/README.md",
        "task": "Definir la visión de la película.",
        "depends_on": [],
        "deliverable_file": "deliverables/01_director.md",
    }]
    if two_agents:
        stages.append({
            "stage": 2,
            "agent_id": "writer",
            "agent_name": "Guionista",
            "instruction_file": "agents/writer/README.md",
            "task": "Escribir el guion a partir de la visión aprobada.",
            "depends_on": ["director"],
            "deliverable_file": "deliverables/02_writer.md",
        })
    payload = {
        "project": {"name": "test-film"},
        "story": "Una aventura de prueba con un guardián de cristal.",
        "production_stages": stages,
    }
    folder.mkdir(parents=True, exist_ok=True)
    plan_path = folder / "production_plan.json"
    plan_path.write_text(json.dumps(payload), encoding="utf-8")
    return plan_path


class RuntimeTests(unittest.TestCase):
    def test_first_agent_stops_for_review_and_persists_checkpoint(self):
        with tempfile.TemporaryDirectory() as temp:
            plan_path = make_plan_file(Path(temp))
            plan, plan_path = load_plan(plan_path)

            manifest = run_pipeline(
                plan=plan, plan_path=plan_path, provider=MockProvider()
            )

            run_id = manifest["run_id"]
            self.assertEqual(manifest["tasks"]["director"]["status"], "review")
            self.assertEqual(manifest["status"], "awaiting_review")
            self.assertTrue(
                manifest_path(plan_path.parent, run_id).is_file()
            )
            output = plan_path.parent / "deliverables/01_director.md"
            self.assertIn("MockProvider", output.read_text(encoding="utf-8"))

    def test_manual_approval_unlocks_next_agent_on_resume(self):
        with tempfile.TemporaryDirectory() as temp:
            plan_path = make_plan_file(Path(temp), two_agents=True)
            plan, plan_path = load_plan(plan_path)

            first = run_pipeline(
                plan=plan, plan_path=plan_path, provider=MockProvider()
            )
            run_id = first["run_id"]

            approved = approve_task(
                plan=plan, plan_path=plan_path, run_id=run_id,
                agent_id="director", note="Revisión de prueba."
            )
            self.assertEqual(approved["tasks"]["director"]["status"], "passed")

            resumed = run_pipeline(
                plan=plan, plan_path=plan_path, provider=MockProvider(),
                run_id=run_id,
            )
            self.assertEqual(resumed["tasks"]["writer"]["status"], "review")
            self.assertEqual(resumed["tasks"]["director"]["status"], "passed")

    def test_changed_deliverable_cannot_be_approved(self):
        with tempfile.TemporaryDirectory() as temp:
            plan_path = make_plan_file(Path(temp))
            plan, plan_path = load_plan(plan_path)
            manifest = run_pipeline(
                plan=plan, plan_path=plan_path, provider=MockProvider()
            )
            output = plan_path.parent / "deliverables/01_director.md"
            output.write_text("Contenido cambiado externamente.", encoding="utf-8")

            with self.assertRaisesRegex(OrchestrationError, "cambió"):
                approve_task(
                    plan=plan, plan_path=plan_path, run_id=manifest["run_id"],
                    agent_id="director", note="No debe aprobarse."
                )

    def test_existing_deliverable_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            plan_path = make_plan_file(Path(temp))
            plan, plan_path = load_plan(plan_path)
            output = plan_path.parent / "deliverables/01_director.md"
            output.parent.mkdir(parents=True)
            output.write_text("Aprobado anteriormente.", encoding="utf-8")

            manifest = run_pipeline(
                plan=plan, plan_path=plan_path, provider=MockProvider()
            )
            self.assertEqual(manifest["tasks"]["director"]["status"], "failed")
            self.assertEqual(output.read_text(encoding="utf-8"), "Aprobado anteriormente.")

    def test_path_traversal_dependency_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            plan_path = make_plan_file(Path(temp))
            payload = json.loads(plan_path.read_text(encoding="utf-8"))
            payload["production_stages"][0]["deliverable_file"] = "../../outside.md"
            plan_path.write_text(json.dumps(payload), encoding="utf-8")
            plan, path = load_plan(plan_path)

            with self.assertRaisesRegex(OrchestrationError, "sale"):
                run_pipeline(
                    plan=plan, plan_path=path, provider=MockProvider()
                )

    def test_openai_responses_text_extraction(self):
        payload = {
            "output": [{
                "type": "message",
                "content": [
                    {"type": "output_text", "text": "Primera parte"},
                    {"type": "output_text", "text": "Segunda parte"},
                ],
            }]
        }
        self.assertEqual(
            OpenAIResponsesProvider.extract_text(payload),
            "Primera parte\nSegunda parte",
        )


if __name__ == "__main__":
    unittest.main()

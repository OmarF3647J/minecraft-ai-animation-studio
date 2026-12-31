import json
import tempfile
import unittest
from pathlib import Path

import studio


class PipelineTests(unittest.TestCase):
    def test_agent_graph_is_acyclic_and_complete(self):
        order = studio.topological_agent_order()
        self.assertEqual(len(order), 10)
        self.assertEqual(len(set(order)), 10)

    def test_unknown_dependency_is_rejected(self):
        agents = {"director": {"depends_on": ["ghost"]}}
        with self.assertRaisesRegex(ValueError, "Dependencia desconocida"):
            studio.topological_agent_order(agents)

    def test_cycle_is_rejected(self):
        agents = {
            "alpha": {"depends_on": ["beta"]},
            "beta": {"depends_on": ["alpha"]},
        }
        with self.assertRaisesRegex(ValueError, "circular"):
            studio.topological_agent_order(agents)

    def test_render_and_audio_precede_quality(self):
        order = studio.topological_agent_order()
        self.assertLess(order.index("render"), order.index("quality"))
        self.assertLess(order.index("audio"), order.index("quality"))
        self.assertEqual(order[-1], "quality")

    def test_default_output_uses_story_parent(self):
        story = Path(studio.ROOT / "projects" / "ejemplo" / "historia.md")
        self.assertEqual(
            studio.default_output_dir(story),
            studio.ROOT / "projects" / "ejemplo",
        )

    def test_plan_declares_deliverable_for_each_agent(self):
        story_path = Path(studio.ROOT / "projects" / "ejemplo" / "historia.md")
        plan = studio.create_plan("# Historia", story_path)
        self.assertEqual(len(plan["production_stages"]), 10)
        self.assertTrue(all(
            stage["deliverable_file"].startswith("deliverables/")
            for stage in plan["production_stages"]
        ))

    def test_existing_plan_is_protected_and_backed_up(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "production_plan.json"
            original = '{"old": true}'
            output.write_text(original, encoding="utf-8")

            with self.assertRaises(FileExistsError):
                studio.write_plan(output, {"new": True})
            self.assertEqual(output.read_text(encoding="utf-8"), original)

            studio.write_plan(output, {"new": True}, force=True)
            backups = list(Path(temp_dir).glob("production_plan.json.*.bak"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), {"new": True})
            self.assertEqual(backups[0].read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()

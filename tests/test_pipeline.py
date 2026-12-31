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


if __name__ == "__main__":
    unittest.main()

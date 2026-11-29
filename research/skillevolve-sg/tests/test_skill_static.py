"""Static regression guards for the two track-1 skill fixes (2026-11-27).

These are plain file assertions — no model, no network. They are the
deterministic counterpart to the fresh-context subagent checks.
"""

import re
import unittest
from pathlib import Path

SKILLS = Path("/home/sam/.agents/skills")
DEMOS = Path("/home/sam/薦家/布球")


class QbitGateStaticTest(unittest.TestCase):
    def test_stale_rule_is_gone(self):
        text = (SKILLS / "qbit-gate/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("qbit-gate-viz/app.py", text)
        self.assertRegex(text, r"3D.{0,160}qbit-gate-viz/app\.py", re.S | re.I)
        self.assertIn("retired", text.lower())
        self.assertIn("Logic check: 2026-11-27", text)
        self.assertIn("demo paths", text)

    def test_integrated_app_really_has_3d_backend(self):
        app = (DEMOS / "qbit-gate-viz/app.py").read_text(encoding="utf-8")
        self.assertIn("import pyvista as pv", app)
        self.assertIn("import panel as pn", app)
        self.assertIn("st.iframe", app)

    def test_retired_demo_documented_as_retired(self):
        readme = (DEMOS / "bloch-evolution-viz/README.md").read_text(encoding="utf-8")
        self.assertIn("RETIRED", readme)


class RevSkillStaticTest(unittest.TestCase):
    def test_stale_two_demos_entry_is_corrected(self):
        text = (SKILLS / "rev-skill/SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(
            text, r"single integrated.{0,120}qbit-gate-viz/app\.py", re.S | re.I
        )
        self.assertIn("retired standalone demo", text)
        self.assertIn("Logic check: 2026-11-27", text)
        self.assertIn("Seventh pass", text)
        self.assertIn("stale \"two demos\"", text)


if __name__ == "__main__":
    unittest.main()

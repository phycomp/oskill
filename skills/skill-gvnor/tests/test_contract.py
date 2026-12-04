"""契約測試：skill-gvnor 技能結構 + skill-crud R/U hook 化。

這些測試是 RED baseline：在建立/修改之前必須全部失敗。
故障形式 = 產出形狀不對 → 用正向 contract（writing-skills 的 form matching）。
"""

import unittest
from pathlib import Path

SKILLS = Path("/home/sam/.agents/skills")
GVNOR = SKILLS / "skill-gvnor"
SKILL = GVNOR / "SKILL.md"
CRUD = SKILLS / "skill-crud" / "SKILL.md"

HOOK_TARGETS = [
    "writing-skills",
    "writing-plans",
    "audit-skill",
    "inspec-skill",
    "rev-skill",
    "chain-skill",
    "skill-crud",
    "using-superpowers",
]


class SkillGvnorContract(unittest.TestCase):
    def test_skill_md_exists(self):
        self.assertTrue(SKILL.is_file(), f"缺少 {SKILL}")

    def test_frontmatter_name(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("name: skill-gvnor", text)

    def test_description_is_use_when(self):
        text = SKILL.read_text(encoding="utf-8")
        desc = [l for l in text.splitlines() if l.startswith("description:")]
        self.assertTrue(desc, "缺少 description")
        self.assertTrue(
            desc[0].startswith("description: Use when"),
            "description 必須以 Use when 開頭（discovery 原則）",
        )

    def test_routing_table_covers_all_hook_targets(self):
        text = SKILL.read_text(encoding="utf-8")
        for target in HOOK_TARGETS:
            self.assertIn(target, text, f"路由表缺少 hook 目標 {target}")

    def test_four_capabilities_documented(self):
        text = SKILL.read_text(encoding="utf-8")
        for cap in ["audit", "inspect", "revised", "CRUD"]:
            self.assertIn(cap, text, f"缺少能力 {cap}")

    def test_evidence_bundle_section(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("Evidence Bundle", text)
        self.assertIn("consent", text.lower())
        self.assertIn("drift", text.lower())

    def test_references_exist(self):
        self.assertTrue((GVNOR / "references" / "routing.md").is_file())
        self.assertTrue((GVNOR / "references" / "evidence-bundle.md").is_file())

    def test_script_exists_and_parses(self):
        script = GVNOR / "scripts" / "assemble_evidence.py"
        self.assertTrue(script.is_file(), f"缺少 {script}")
        compile(script.read_text(encoding="utf-8"), str(script), "exec")

    def test_alias_map_documented(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("inspect-skill", text)
        self.assertIn("inspec-skill", text)
        self.assertIn("chain-skill", text)


class SkillCrudHookContract(unittest.TestCase):
    def test_ru_sections_hook_to_gvnor(self):
        text = CRUD.read_text(encoding="utf-8")
        self.assertIn("skill-gvnor", text, "R/U 章節必須 hook skill-gvnor")

    def test_gate_fulltext_removed(self):
        text = CRUD.read_text(encoding="utf-8")
        self.assertNotIn("**0 Consent**", text, "Gate 0–5 全文表格應移除，改為 hook")

    def test_logic_check_fulltext_removed(self):
        text = CRUD.read_text(encoding="utf-8")
        self.assertNotIn(
            "| L1 |", text, "Logic Consistency Check L1–L8 全文應移除，改為 hook"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)

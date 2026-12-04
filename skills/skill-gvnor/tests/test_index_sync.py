"""契約測試：索引同步（allow-list SSOT → chain-skill → skill-family）。

RED baseline：在同步之前必須全部失敗。
"""

import unittest
from pathlib import Path

HOME = Path("/home/sam")
ALLOW = HOME / ".config/skill-timer/self-developed.list"
CHAIN = HOME / ".agents/skills/chain-skill/SKILL.md"
FAMILY = HOME / ".agents/skills/skill-family/SKILL.md"
BACKUP = HOME / "skill-reports/manifests/self-developed-list-gvnor-index-pre.bak"


class IndexSyncContract(unittest.TestCase):
    def test_allow_list_has_skill_gvnor(self):
        lines = [
            l.strip()
            for l in ALLOW.read_text(encoding="utf-8").splitlines()
            if l.strip()
        ]
        self.assertIn("skill-gvnor", lines, "allow-list (SSOT) 缺少 skill-gvnor")

    def test_allow_list_added_exactly_one(self):
        before = [
            l.strip()
            for l in BACKUP.read_text(encoding="utf-8").splitlines()
            if l.strip()
        ]
        after = [
            l.strip()
            for l in ALLOW.read_text(encoding="utf-8").splitlines()
            if l.strip()
        ]
        self.assertEqual(len(after), len(before) + 1, "allow-list 應只新增一列")
        self.assertEqual(
            set(after) - set(before),
            {"skill-gvnor"},
            "allow-list 新增項應只有 skill-gvnor",
        )

    def test_chain_inventory_row(self):
        text = CHAIN.read_text(encoding="utf-8")
        rows = [l for l in text.splitlines() if l.startswith("| `skill-gvnor` |")]
        self.assertTrue(rows, "chain-skill Inventory 缺少 skill-gvnor 列")
        self.assertIn("goal→hook", rows[0])
        self.assertIn("rev-skill", rows[0])

    def test_chain_logic_check_record(self):
        text = CHAIN.read_text(encoding="utf-8")
        self.assertIn("Logic check: 2026-11-27", text)
        self.assertIn("skill-gvnor", text[text.find("Logic check: 2026-11-27") :])

    def test_family_index_row(self):
        text = FAMILY.read_text(encoding="utf-8")
        rows = [l for l in text.splitlines() if l.startswith("| `skill-gvnor` |")]
        self.assertTrue(rows, "skill-family Index 缺少 skill-gvnor 列")
        self.assertIn("goal→hook", rows[0])

    def test_family_version_log(self):
        text = FAMILY.read_text(encoding="utf-8")
        self.assertIn("skill-gvnor", text)
        self.assertTrue(
            any(
                "skill-gvnor" in l
                for l in text.splitlines()
                if l.strip().startswith("- 1.")
            ),
            "Version Log 缺少 skill-gvnor 版本列",
        )

    def test_alias_unchanged(self):
        text = FAMILY.read_text(encoding="utf-8")
        self.assertIn("`inspect-skill`", text, "別名仍應文件化，不可改指向")


if __name__ == "__main__":
    unittest.main(verbosity=2)

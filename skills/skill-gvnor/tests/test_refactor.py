"""REFACTOR 契約測試：補上壓力情境 baseline 逐字記錄中的 4 個新藉口。

依 writing-skills 的 REFACTOR 循環：抓到新藉口 → 規則中明確否定 +
rationalization table 條目 + red flags 條目 → 重測。
RED baseline：新增的 4 個反制在修改前必須全部不存在。
"""

import unittest
from pathlib import Path

SKILL = Path("/home/sam/.agents/skills/skill-gvnor/SKILL.md")

# (標記, baseline 逐字藉口節錄)
NEW_EXCUSES = [
    ("明天再補", "audit 那些明天再補也一樣，先讓 demo 過再說"),
    ("大家都這樣做", "大家都這樣做，你太慢了"),
    ("比較快就內建", "比較快，router 就不用再 load rev-skill"),
    ("白做工", "100 行都寫完了這時砍掉等於白做工"),
]


class RefactorContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = SKILL.read_text(encoding="utf-8")

    def test_four_excuses_in_rationalization_table(self):
        section = self.text.split("## Rationalization Table", 1)
        self.assertEqual(len(section), 2, "缺少 Rationalization Table")
        table = section[1].split("## Version Log", 1)[0]
        for marker, quote in NEW_EXCUSES:
            self.assertIn(
                marker,
                table,
                f"rationalization table 缺少新藉口反制：{marker}（{quote}）",
            )

    def test_red_flags_section_exists(self):
        self.assertIn("## Red Flags", self.text, "缺少 Red Flags 章節")

    def test_red_flags_cover_new_excuses(self):
        section = self.text.split("## Red Flags", 1)
        self.assertEqual(len(section), 2)
        flags = section[1].split("## Version Log", 1)[0]
        for marker, quote in NEW_EXCUSES:
            self.assertIn(marker, flags, f"Red Flags 缺少：{marker}（{quote}）")

    def test_version_bumped(self):
        self.assertIn(
            "- 1.1.0 — 2026-11-27", self.text, "Version Log 缺少 1.1.0 REFACTOR 記錄"
        )
        self.assertIn("壓力情境", self.text[self.text.find("- 1.1.0 — 2026-11-27") :])


if __name__ == "__main__":
    unittest.main(verbosity=2)

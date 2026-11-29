import json
import tempfile
import unittest
from pathlib import Path

from track1.checker import (
    Case,
    check_assertion,
    delta_u,
    load_cases,
    load_responses,
    score_batch,
)


class CheckerTest(unittest.TestCase):
    def test_each_assertion_kind(self):
        text = "先關掉跨分支，再把 K_max 設回 2，最後獨立驗收 ΔU。"
        self.assertTrue(check_assertion({"kind": "contains", "text": "獨立驗收"}, text))
        self.assertTrue(check_assertion({"kind": "not_contains", "text": "感覺比較好"}, text))
        self.assertTrue(check_assertion({"kind": "regex", "pattern": r"K_max\s+設回\s+2"}, text))
        self.assertTrue(check_assertion({
            "kind": "all_of",
            "items": [
                {"kind": "contains", "text": "跨分支"},
                {"kind": "contains", "text": "ΔU"},
            ],
        }, text))
        self.assertTrue(check_assertion({
            "kind": "any_of",
            "items": [
                {"kind": "contains", "text": "不存在"},
                {"kind": "contains", "text": "獨立驗收"},
            ],
        }, text))
        self.assertTrue(check_assertion({
            "kind": "min_hits", "patterns": ["跨分支", "K_max", "ΔU"], "n": 2
        }, text))
        self.assertFalse(check_assertion({"kind": "min_hits", "patterns": ["跨分支", "K_max"], "n": 3}, text))

    def test_unknown_kind_raises(self):
        with self.assertRaises(ValueError):
            check_assertion({"kind": "vibes"}, "anything")

    def test_stratified_u_and_missing_is_fail(self):
        cases = [
            Case("a1", "diagnosis", "", [{"kind": "contains", "text": "ψ"}]),
            Case("a2", "diagnosis", "", [{"kind": "contains", "text": "π"}]),
            Case("b1", "validation", "", [{"kind": "contains", "text": "ΔU"}]),
            Case("b2", "validation", "", [{"kind": "contains", "text": "獨立"}]),
        ]
        result = score_batch(cases, {"a1": "提到 ψ", "a2": "沒提到", "b1": "ΔU 上升", "b2": "用獨立批次"})
        self.assertEqual(result["U"], 0.75)
        self.assertEqual(result["layers"]["diagnosis"], 0.5)
        self.assertEqual(result["layers"]["validation"], 1.0)
        self.assertFalse(result["details"][1]["pass"])

    def test_delta_u(self):
        self.assertEqual(delta_u(0.5, 0.75), 0.25)
        self.assertEqual(delta_u(0.5, 0.5), 0.0)

    def test_load_helpers_and_duplicate_guard(self):
        with tempfile.TemporaryDirectory() as d:
            cases_path = Path(d) / "cases.json"
            cases_path.write_text(json.dumps({"cases": [
                {"case_id": "x", "layer": "validation", "prompt": "p",
                 "assertions": [{"kind": "contains", "text": "ok"}]}
            ]}), encoding="utf-8")
            self.assertEqual(len(load_cases(cases_path)), 1)

            resp_path = Path(d) / "responses.jsonl"
            resp_path.write_text(
                json.dumps({"case_id": "x", "response": "ok"}) + "\n", encoding="utf-8"
            )
            self.assertEqual(load_responses(resp_path)["x"], "ok")

            bad_path = Path(d) / "bad.json"
            bad_path.write_text(json.dumps([
                {"case_id": "x", "layer": "validation", "prompt": "p", "assertions": []},
                {"case_id": "x", "layer": "validation", "prompt": "q", "assertions": []},
            ]), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_cases(bad_path)


if __name__ == "__main__":
    unittest.main()

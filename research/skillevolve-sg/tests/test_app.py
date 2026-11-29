"""Streamlit 展示頁的標準庫回歸測試 — 不需要 pytest。"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from streamlit.testing.v1 import AppTest

from app import load_showcase_data

GRAPH_OUT = Path(__file__).resolve().parents[1] / "graphify-out"
APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


class TestShowcaseData(unittest.TestCase):
    def test_metrics_match_graph_json(self):
        d = load_showcase_data(GRAPH_OUT)
        raw = json.loads((GRAPH_OUT / "graph.json").read_text(encoding="utf-8"))
        self.assertEqual(d["nodes"], len(raw["nodes"]))
        self.assertEqual(d["edges"], len(raw["links"]))
        self.assertEqual(d["hyperedges"], len(raw["hyperedges"]))

    def test_community_count_uses_analysis_source(self):
        d = load_showcase_data(GRAPH_OUT)
        analysis = json.loads(
            (GRAPH_OUT / ".graphify_analysis.json").read_text(encoding="utf-8"))
        self.assertEqual(d["communities"], len(analysis["communities"]))
        self.assertEqual(d["community_source"], ".graphify_analysis.json")

    def test_formula_index_has_all_seven_in_order(self):
        d = load_showcase_data(GRAPH_OUT)
        self.assertEqual([n for n, _ in d["formulas"]], list(range(17, 24)))
        self.assertTrue(all("公式 (" in label for _, label in d["formulas"]))
        self.assertTrue(all("本研究擴充" not in label for _, label in d["formulas"]))

    def test_missing_html_is_nonfatal(self):
        with tempfile.TemporaryDirectory() as td:
            d = load_showcase_data(Path(td))
            self.assertEqual(d["html"], "")
            self.assertEqual(d["formulas"], [])


class TestShowcaseApp(unittest.TestCase):
    def test_metric_values_match_graph_json(self):
        at = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.metric), 4)
        raw = json.loads((GRAPH_OUT / "graph.json").read_text(encoding="utf-8"))
        analysis = json.loads(
            (GRAPH_OUT / ".graphify_analysis.json").read_text(encoding="utf-8"))
        expected = [str(len(raw["nodes"])), str(len(raw["links"])),
                    str(len(raw["hyperedges"])), str(len(analysis["communities"]))]
        self.assertEqual(list(at.metric.values), expected)

    def test_honesty_copy_present(self):
        at = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
        self.assertFalse(at.exception)
        texts = list(at.markdown.values) + list(at.caption.values)
        self.assertTrue(any("本研究擴充" in t for t in texts))
        self.assertTrue(any("不能宣稱 O-HME 優於 AHME" in t for t in texts))
        self.assertTrue(any("公式 (17)" in t for t in texts))


if __name__ == "__main__":
    unittest.main()

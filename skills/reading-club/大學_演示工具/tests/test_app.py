"""大學演示工具驗收：9 個 sidebar 選項、逐項切換渲染、SSOT 規則靜態檢查。

執行：/home/sam/.venvs/toolkit-viz/bin/python -m unittest discover -s tests -v
"""

from pathlib import Path
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from streamlit.testing.v1 import AppTest  # noqa: E402

from src.data import load_docs  # noqa: E402

APP = ROOT / "app.py"


class DaXueAppTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs, cls.errors = load_docs()

    def test_a01_source_has_nine_docs(self):
        self.assertEqual([], self.errors)
        self.assertEqual(13, len(self.docs))

    def test_a02_app_loads_without_exception(self):
        at = AppTest.from_file(str(APP), default_timeout=30).run()
        self.assertEqual([], at.exception)

    def test_a03_sidebar_radio_has_nine_options(self):
        at = AppTest.from_file(str(APP), default_timeout=30).run()
        self.assertEqual(1, len(at.sidebar.radio))
        self.assertEqual(13, len(at.sidebar.radio[0].options))

    def test_a04_radio_starts_at_overview(self):
        at = AppTest.from_file(str(APP), default_timeout=30).run()
        self.assertEqual(0, at.sidebar.radio[0].index)

    def test_a05_switch_to_each_docs_renders_its_title(self):
        at = AppTest.from_file(str(APP), default_timeout=30).run()
        for index, doc in enumerate(self.docs):
            with self.subTest(doc=doc.path.name):
                at.sidebar.radio[0].set_value(doc)
                at = at.run()
                self.assertEqual([], at.exception)
                self.assertEqual(index, at.sidebar.radio[0].index)
                titles = [item.value for item in at.title]
                self.assertIn(doc.title, titles)

    def test_a06_overview_shows_version_note(self):
        at = AppTest.from_file(str(APP), default_timeout=30).run()
        info = "\n".join(item.value for item in at.info)
        self.assertIn("新民", info)
        self.assertIn("親民", info)
        self.assertIn("親親", info)

    def test_a07_missing_source_degrades_without_exception(self):
        with mock.patch("src.data.DATA_DIR", ROOT / "不存在"):
            at = AppTest.from_file(str(APP), default_timeout=30).run()
        self.assertEqual([], at.exception)
        self.assertTrue(at.error)
        self.assertTrue(at.warning)

    def test_a08_no_selectbox_and_no_container_width(self):
        # 用 AST 只看實際呼叫，不誤命中文件字串中的規則說明。
        import ast

        for path in [APP, *sorted((ROOT / "src").rglob("*.py"))]:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                func = node.func.attr if isinstance(node.func, ast.Attribute) else ""
                self.assertNotIn(func, ("selectbox", "navigation"), (path, node.lineno))
                keywords = [kw.arg for kw in node.keywords]
                self.assertNotIn("use_container_width", keywords, (path, node.lineno))

    def test_a09_single_page_config_and_no_pages_dir(self):
        text = APP.read_text(encoding="utf-8")
        self.assertEqual(1, text.count("st.set_page_config("))
        self.assertFalse((ROOT / "pages").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)

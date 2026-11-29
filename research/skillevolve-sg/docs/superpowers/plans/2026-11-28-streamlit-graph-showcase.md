# Streamlit 沉澱成果展示頁 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 建立本機 Streamlit 頁，讀取 Graphify 產物並展示沉澱成果，核心為全寬嵌入 `graph.html`。

**Architecture:** `app.py` 提供純函式 `load_showcase_data()`（讀 `graph.json` 取得指標與公式索引、讀 `graph.html` 取得嵌入字串）與 `main()`（所有 Streamlit 渲染）。指標一律讀檔，不硬編碼；`tests/test_app.py` 用 `unittest` 與 `AppTest` 驗證。

**Tech Stack:** Python 3.14、Streamlit 1.67.0（本機已裝）、標準庫 `unittest`、`streamlit.testing.v1.AppTest`

**Spec:** `docs/superpowers/specs/2026-11-28-streamlit-graph-showcase-design.md`

## Global Constraints

- 工作目錄 `/home/sam/metaskill-evolve-impl` **非 git repo**：所有「Commit」步驟改為「確認本機檔案已更新」，不 commit、不 push。
- `pytest` 缺席：一律用 `python3 -m unittest discover -s tests`。
- 不新增依賴：`pyproject.toml` 的 `dependencies` 保持空；Streamlit 只是本機可選展示層。
- 不部署到 Streamlit Cloud / Hugging Face；只在本機 `streamlit run app.py`。
- 不修改 `graph.json`、`GRAPH_REPORT.md`、`graph.html` 的內容；不建立 `static/` 後備（`st.iframe` 可直接嵌入本機 HTML）。
- 目前 `graph.json` 為 148 nodes / 233 links / 9 hyperedges；`.graphify_analysis.json` 為 13 communities。頁面必須讀檔取得，**不得硬編碼**。
- 公式 (17)–(23) 必須標示「本研究擴充，非論文推導」；負結果「目前不能宣稱 O-HME 優於 AHME」必須保留。
- 嵌入的 `graph.html` 從 unpkg CDN 載 `vis-network`；離線時圖空白但頁面其餘區塊仍可用。

## Review Focus

| 輸入／條件 | 預期行為 | 測試歸屬 |
|---|---|---|
| `graph.json` 社群數與 `.graphify_analysis.json` 不一致 | 以 analysis 的 `communities` 鍵數為準，並在頁面標註來源 | Task 1 `test_community_count_uses_analysis_source` |
| 公式 (17)–(23) 任一缺失或順序錯 | 索引仍按編號排序，缺一即測試失敗 | Task 1 `test_formula_index_has_all_seven_in_order` |
| `graph.html` 不存在或為空 | 回傳空字串、不拋錯，頁面其餘章節照常渲染 | Task 1 `test_missing_html_is_nonfatal` |
| 指標被硬編碼而與 `graph.json` 不符 | AppTest 讀出的 metric 值必須等於檔案長度 | Task 2 `test_metric_values_match_graph_json` |
| 負結果或「本研究擴充」宣告消失 | AppTest 檢查字串出現在渲染結果中 | Task 2 `test_honesty_copy_present` |

---

### Task 1: 資料讀取純函式

**Files:**
- Create: `app.py`（先只放 `load_showcase_data()`、空的 `main()`、`if __name__ == "__main__": main()`）
- Create: `tests/test_app.py`

**Interfaces:**
- Consumes: `graphify-out/graph.json`（鍵 `nodes`、`links`、`hyperedges`、`nodes[].label`）、`graphify-out/.graphify_analysis.json`（鍵 `communities`）、`graphify-out/graph.html`（原始 HTML 字串）
- Produces: `load_showcase_data(graph_out: Path) -> dict`，回傳鍵 `nodes`、`edges`、`hyperedges`、`communities`、`formulas: list[tuple[int, str]]`、`html: str`、`community_source: str`；`main() -> None`

- [ ] **Step 1: 寫失敗測試**

`tests/test_app.py` 照既有模式 `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))` 後 `from app import load_showcase_data`。以 `/home/sam/metaskill-evolve-impl/graphify-out` 為真實資料，另用 `tempfile.TemporaryDirectory()` 測缺檔。三個測試：

```python
def test_metrics_match_graph_json(self):
    d = load_showcase_data(GRAPH_OUT)
    raw = json.loads((GRAPH_OUT / "graph.json").read_text(encoding="utf-8"))
    assert d["nodes"] == len(raw["nodes"])
    assert d["edges"] == len(raw["links"])
    assert d["hyperedges"] == len(raw["hyperedges"])

def test_community_count_uses_analysis_source(self):
    d = load_showcase_data(GRAPH_OUT)
    assert d["communities"] == len(json.loads(
        (GRAPH_OUT / ".graphify_analysis.json").read_text(encoding="utf-8"))["communities"])
    assert d["community_source"] == ".graphify_analysis.json"

def test_formula_index_has_all_seven_in_order(self):
    d = load_showcase_data(GRAPH_OUT)
    assert [n for n, _ in d["formulas"]] == list(range(17, 24))
    assert all("本研究擴充" not in label for _, label in d["formulas"])

def test_missing_html_is_nonfatal(self):
    with tempfile.TemporaryDirectory() as td:
        d = load_showcase_data(Path(td))
        assert d["html"] == ""
        assert d["formulas"] == []
```

- [ ] **Step 2: 確認測試失敗**

Run: `python3 -m unittest discover -s tests -p test_app.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'app'`

- [ ] **Step 3: 實作 `load_showcase_data`**

在 `app.py` 定義簽名如上。做法：直接用 `json.loads` 讀兩個 JSON；`formulas` 由 `nodes[].label` 以 `公式 (N)` 開頭且 `17 <= N <= 23` 者组成 `(N, label)`，按 N 排序；`html` 用 `read_text` 讀取，`FileNotFoundError` 時回 `""`。`main()` 先留 `pass`，`__main__` 守衛 calling `main()`。

- [ ] **Step 4: 確認測試通過**

Run: `python3 -m unittest discover -s tests -p test_app.py -v`
Expected: PASS（4 tests）

- [ ] **Step 5: 確認本機檔案已更新（非 git repo，不 commit）**

Run: `ls -l app.py tests/test_app.py`

---

### Task 2: Streamlit 頁面渲染與 README

**Files:**
- Modify: `app.py`（填入 `main()`）
- Modify: `README.md`（加「展示頁」一節）
- Modify: `tests/test_app.py`（加兩個 AppTest 測試）

**Interfaces:**
- Consumes: `load_showcase_data()` 回傳的 dict（Task 1）、`graphify-out/GRAPH_REPORT.md`
- Produces: 可執行的 `streamlit run app.py` 頁面；README 的跑法說明

- [ ] **Step 1: 寫失敗測試**

在 `tests/test_app.py` 加：

```python
class TestShowcaseApp(unittest.TestCase):
    def test_metric_values_match_graph_json(self):
        at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),
                               default_timeout=30).run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.metric), 4)
        raw = json.loads((GRAPH_OUT / "graph.json").read_text(encoding="utf-8"))
        analysis = json.loads((GRAPH_OUT / ".graphify_analysis.json").read_text(encoding="utf-8"))
        expected = [str(len(raw["nodes"])), str(len(raw["links"])),
                    str(len(raw["hyperedges"])), str(len(analysis["communities"]))]
        self.assertEqual(list(at.metric.values), expected)

    def test_honesty_copy_present(self):
        at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),
                               default_timeout=30).run()
        self.assertFalse(at.exception)
        texts = list(at.markdown.values) + list(at.caption.values)
        self.assertTrue(any("本研究擴充" in t for t in texts))
        self.assertTrue(any("不能宣稱 O-HME 優於 AHME" in t for t in texts))
        self.assertTrue(any("公式 (17)" in t for t in texts))
```

- [ ] **Step 2: 確認測試失敗**

Run: `python3 -m unittest discover -s tests -p test_app.py -v`
Expected: FAIL（`at.metric` 為空，因 `main()` 仍為 `pass`）

- [ ] **Step 3: 實作 `main()`**

按下列順序渲染，全部使用 Task 1 的資料 dict：
1. `st.title("MetaSkill-Evolve · 沉澱成果")`
2. `st.caption` 說明 self-built / local qwen2.5:3b CPU / 非公開 benchmark / 不可與論文 31B Table 1 比較
3. 四等分 `st.columns` 內四個 `st.metric`（label：_nodes / edges / hyperedges / communities_；值：dict 四個數字轉字串；communities 值用 dict 值，來源註記用 `community_source`）
4. `st.subheader("O-HME 新增公式 (17)–(23)")`；七條 `st.markdown("- ...")`；接一段含「本研究擴充，非論文推導」的 `st.caption`
5. `st.subheader("如實紀錄的負結果")` + `st.markdown` 含「目前不能宣稱 O-HME 優於 AHME」
6. `st.expander("稽核報告 GRAPH_REPORT.md")` 內 `st.markdown` 放報告全文（含公式索引）
7. `st.subheader("互動知識圖譜")` + `st.iframe(d["html"], height=900)`；若 `d["html"]` 為空則 `st.info("graph.html 不存在，僅顯示文字章節。")`。註：`st.components.v1.html` 已弃用（remove after 2026-06-01），改用 `st.iframe`；它接受本機 HTML 字串／Path，無需 `static/` 後備。
8. `README.md` 加：`streamlit run app.py`，註明需 Streamlit（可選展示層，不是核心依賴）

- [ ] **Step 4: 確認測試通過**

Run: `python3 -m unittest discover -s tests -v`
Expected: PASS（原有 20 + 新增測試全數 OK）

- [ ] **Step 5: 實際啟動煙測**

Run: `cd /home/sam/metaskill-evolve-impl && timeout 15s python3 -m streamlit run app.py --server.headless true --server.port 8599`
Expected: 輸出含 `You can now view your Streamlit app`，15 秒後自動結束（exit 124 視為正常）

- [ ] **Step 6: 確認本機檔案已更新（非 git repo，不 commit）**

Run: `ls -l app.py README.md tests/test_app.py`

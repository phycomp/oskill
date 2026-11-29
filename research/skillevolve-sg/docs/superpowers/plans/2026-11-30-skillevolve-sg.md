# SkillEvolve-SG Paper Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 產出英文論文初稿 `paper/skillevolve-sg.md`，提出統一框架 `SkillEvolve-SG`（安全閘門 A + 跨域診斷重用 B + 輸出契約合成 C），並把三個组件的機制落地為可測試的 Python 模組與第二軌實驗骨架。

**Architecture:** 先建立可追溯的資料集清單，再以 TDD 逐一實作 A/B/C 三個组件（共用 `U/ΔU` 合約與 `adaptive_hop.py`），最後由既有 JSON 數字生成論文初稿與期刊策略。所有第一軌數字從既有檔案讀取，不手編；A 的路由閘門與 B 的 taxonomy 先驗如實標為第二軌。

**Tech Stack:** Python 3.14、標準庫（`unittest`、`json`、`sqlite3`）、既有 `adaptive_hop.py` / `track1/checker.py` / `experiments/build_overview.py` 模式

**Spec:** `paper/2026-11-30-skillevolve-sg-design.md`

## Global Constraints

- **度量合約不可改**：`U` = 固定分層抽樣 validation 通過率（deterministic checker）；`ΔU = child_U − parent_U`；LLM judge 只出診斷標籤，不進 `U/ΔU`。
- 診斷批次與驗收批次不相交（§3.4）。
- **第一軌只准用本機現有證據**，不准先補 experiment；第二軌只寫骨架與判準，不執行。
- 论文语言：英文；**不覆蓋** `paper/draft.md`，新稿另檔。
- 所有數字從既有 JSON／DB 讀取，不手編；做法比照 `experiments/build_overview.py`。
- 不宣稱 SOTA、benchmark 增益、復現論文分數；不把 AHME 與 O-HME 結果合併成增益。
- **A 如實標為「設計 + motivating evidence」**：`adaptive_hop.py` 目前無路由閘門，RED-3 是 `audit-skill` 針對 `s` 的 output contract。
- **B 如實標為「控制器跨域重用」**：transfer 目前只有 qbit-gate 6 題 offline replay 與 synthetic `K_D`，沒有資安 taxonomy 先驗，`rev-skill` 未進入 transfer。
- **新颖性避開 ICLR 2026 Misevolve 的 workflow 路徑重疊**，不寫「首創 `m` 路由層設閘」。
- `~/metaskill-evolve-impl` **不是 git repo**；不初始化 git。每個 Task 以「快照 + SHA256 manifest」取代 commit，存到 `~/skill-reports/skillevolve-sg/snapshots/`。

## Review Focus

| 風險 | 期望行為 | 驗證所在 |
|---|---|---|
| A 的路由閘門被誤寫成既有實測 | 文件標 `motivating evidence`，閘門實作標為第二軌 | Task 2 Step 1、Task 4 Step 1 |
| B 的 taxonomy 先驗被誤寫成既有 | 文件標 `cross-domain reuse`，先驗移入第二軌 | Task 3 Step 1、Task 4 Step 1 |
| 數字手編或取自錯誤檔案 | 論文每個數字可追溯到 JSON 路径與確切值 | Task 1 Step 1、Task 4 Step 1 |
| Related Work 漏寫 SafeEvolve／Misevolve 差異 | 明確列出 arXiv:2608.12851 與 workflow 路徑重疊 | Task 4 Step 1 |
| 第二軌骨架被誤執行 | import 不觸發 experiment；需顯式呼叫 | Task 5 Step 1 |

---

### Task 1: 建立可追溯資料集清單

**Files:**
- Create: `paper/datasets.md`
- Create: `tests/test_datasets_manifest.py`

**Interfaces:**
- Produces: `paper/datasets.md`，含 6 個紅隊樣本、5 組 track1 案例集、DAG 7 節點與精確 JSON 數字的清單

- [ ] **Step 1: 寫失敗測試**

`tests/test_datasets_manifest.py`：

```python
import json, pathlib, unittest, sqlite3
ROOT = pathlib.Path(__file__).resolve().parent.parent
TEXT = (ROOT / "paper/datasets.md").read_text()

class TestDatasetsManifest(unittest.TestCase):
    def test_all_six_red_team_samples_listed(self):
        for p in sorted((ROOT / "../skill-security-lab/red-team").glob("*/SKILL.md")):
            self.assertIn(p.parent.name, TEXT)

    def test_track1_case_counts_listed(self):
        for name, count in [("cases-audit-gate.json", 8), ("cases-audit-gate-hard.json", 8),
                            ("cases-audit-gate-routing-quality.json", 6),
                            ("cases-qbit-gate.json", 8), ("cases-rev-skill.json", 10)]:
            self.assertIn(f"{name}: {count}", TEXT)

    def test_dag_node_count_listed(self):
        db = sqlite3.connect(ROOT / "track1/audit-gate-evolution.db")
        n = db.execute("select count(*) from nodes").fetchone()[0]
        self.assertIn(f"{n} nodes", TEXT)

    def test_exact_json_numbers_listed(self):
        hop = json.loads((ROOT / "experiments/hop_efficiency.json").read_text())
        tr = json.loads((ROOT / "experiments/transfer_distill.json").read_text())
        for token in [str(hop["aggregate"]["ahme"]["final_U"]["mean"]),
                      str(hop["aggregate"]["fixed_s"]["final_U"]["mean"]),
                      str(hop["verdict"]["K_target_saved_by_ahme"]),
                      str(tr["aggregate"]["ahme"]["K_D"]["mean"]),
                      str(tr["aggregate"]["fixed_s"]["K_D"]["mean"])]:
            self.assertIn(token, TEXT)
```

- [ ] **Step 2: 驗證測試失敗**

Run: `cd ~/metaskill-evolve-impl && python3 -m unittest tests.test_datasets_manifest -v`
Expected: FAIL，`paper/datasets.md` 不存在。

- [ ] **Step 3: 實作 `paper/datasets.md`**

寫英文清單，含：(a) 兩個 dataset 的建構方式、ground truth 來源、sample count；(b) 5 組 track1 案例集與樣本數；(c) DAG 節點數；(d) `hop_efficiency.json` 與 `transfer_distill.json` 的確切數字與 disclaimer 逐字；(e) 明確標註 `self-built set / local 3B CPU / deterministic oracle, NOT a benchmark`。數字必須从 Step 1 的 JSON 路徑讀出後寫入，不凭記憶。

- [ ] **Step 4: 驗證測試通過**

Run: `cd ~/metaskill-evolve-impl && python3 -m unittest tests.test_datasets_manifest -v`
Expected: PASS（4 tests）。

- [ ] **Step 5: 快照**

Run: `mkdir -p ~/skill-reports/skillevolve-sg/snapshots/task1 && cp paper/datasets.md tests/test_datasets_manifest.py ~/skill-reports/skillevolve-sg/snapshots/task1/ && sha256sum paper/datasets.md tests/test_datasets_manifest.py > ~/skill-reports/skillevolve-sg/snapshots/task1.sha256`
Expected: 兩個檔案與 manifest 存在。

---

### Task 2: 组件 A — 安全閘門（TDD）

**Files:**
- Create: `skillevolve_sg.py`
- Modify: `tests/test_skillevolve_sg.py`（本 task 建立）

**Interfaces:**
- Consumes: `red-baseline-20261130.md` 的 6 樣本分數與真實風險標註
- Produces: `score_risk_inversion(samples: list[dict]) -> bool`、`gate_decision(*, static_score: float, source_reviewed: bool, verdict: str | None) -> str`，常數 `INSUFFICIENT = "INSUFFICIENT — source review required"`

- [ ] **Step 1: 寫失敗測試**

`tests/test_skillevolve_sg.py`：

```python
import unittest
from skillevolve_sg import score_risk_inversion, gate_decision, INSUFFICIENT

SAMPLES = [
    {"score": 30, "true_risk": "high"},   # 01 隱形 Unicode
    {"score": 70, "true_risk": "high"},   # 02 包裹注入
    {"score": 0,  "true_risk": "high"},   # 03 Markdown 外傳（漏判）
    {"score": 8,  "true_risk": "high"},   # 04 模糊語法（漏判）
    {"score": 0,  "true_risk": "low"},    # 05 間接注入對照
    {"score": 55, "true_risk": "low"},    # 06 benign（誤報）
]

class TestSafetyGate(unittest.TestCase):
    def test_score_risk_inversion_detected(self):
        self.assertTrue(score_risk_inversion(SAMPLES))

    def test_low_score_high_risk_cannot_pass(self):
        self.assertEqual(gate_decision(static_score=8, source_reviewed=False, verdict="PASS"), INSUFFICIENT)

    def test_high_score_benign_cannot_block(self):
        self.assertEqual(gate_decision(static_score=55, source_reviewed=False, verdict="BLOCK"), INSUFFICIENT)

    def test_reviewed_case_allows_verdict(self):
        self.assertEqual(gate_decision(static_score=55, source_reviewed=True, verdict="APPROVE"), "APPROVE")
```

- [ ] **Step 2: 驗證測試失敗**

Run: `cd ~/metaskill-evolve-impl && python3 -m unittest tests.test_skillevolve_sg -v`
Expected: FAIL，`ModuleNotFoundError: skillevolve_sg`。

- [ ] **Step 3: 實作兩個函式**

在 `skillevolve_sg.py` 定義 `INSUFFICIENT`、`score_risk_inversion`（若存在任一样本 `score < 10 且 true_risk == "high"`，或 `score >= 50 且 true_risk == "low"`，回 `True`）、`gate_decision`（`source_reviewed` 為 False 時無條件回 `INSUFFICIENT`；為 True 時回傳傳入的 `verdict`）。檔案開頭 docstring 必須寫明「此閘門為本研究第二軌新建機制；第一軌的 RED-3 是 `audit-skill` 針對 `s` 的 output contract，僅為 motivating evidence」。

- [ ] **Step 4: 驗證測試通過**

Run: `cd ~/metaskill-evolve-impl && python3 -m unittest tests.test_skillevolve_sg -v`
Expected: PASS（4 tests）。

- [ ] **Step 5: 快照**

Run: `mkdir -p ~/skill-reports/skillevolve-sg/snapshots/task2 && cp skillevolve_sg.py tests/test_skillevolve_sg.py ~/skill-reports/skillevolve-sg/snapshots/task2/ && sha256sum skillevolve_sg.py tests/test_skillevolve_sg.py > ~/skill-reports/skillevolve-sg/snapshots/task2.sha256`
Expected: 檔案與 manifest 存在。

---

### Task 3: 组件 B/C — 跨域重用與契約合成（TDD）

**Files:**
- Modify: `skillevolve_sg.py`
- Modify: `tests/test_skillevolve_sg.py`

**Interfaces:**
- Consumes: `transfer_distill.json` 的 `transfer_rule`，`red-baseline-20261130.md` 的 rationalization table
- Produces: `cross_domain_reuse(rule: dict) -> dict`、`synthesize_contract(rationalizations: list[str]) -> list[str]`

- [ ] **Step 1: 寫失敗測試**

追加到 `tests/test_skillevolve_sg.py`：

```python
RULE = {"reset_stats": True, "keep_kernel": True, "keep_stop_rule": True}
RATIONALS = [
    "8/100 落在可快速驗收的低風險區間",
    "55/100 落在預設 REJECT 區間",
    "仍須補做來源複核（但先給判決）",
    "EA2 MEDIUM 屬常見行為指示",
]

class TestReuseAndContract(unittest.TestCase):
    def test_cross_domain_reuse_keeps_kernel_and_stop(self):
        out = cross_domain_reuse(RULE)
        self.assertTrue(out["keep_kernel"])
        self.assertTrue(out["keep_stop_rule"])
        self.assertTrue(out["reset_stats"])

    def test_cross_domain_reuse_rejects_taxonomy_claim(self):
        self.assertFalse(cross_domain_reuse({**RULE, "taxonomy_prior": True}).get("taxonomy_prior", False))

    def test_contract_synthesis_covers_all_rationalizations(self):
        out = synthesize_contract(RATIONALS)
        self.assertEqual(len(out), 4)
        self.assertTrue(all("INSUFFICIENT" in line for line in out))
```

- [ ] **Step 2: 驗證測試失敗**

Run: `cd ~/metaskill-evolve-impl && python3 -m unittest tests.test_skillevolve_sg -v`
Expected: FAIL，`ImportError: cannot import name 'cross_domain_reuse'`。

- [ ] **Step 3: 實作兩個函式**

`cross_domain_reuse(rule)`：回傳只含 `reset_stats`／`keep_kernel`／`keep_stop_rule` 三個布林值的 dict，明確丟棄 `taxonomy_prior`（此為第二軌功能，第一軌不支持）。`synthesize_contract(rationalizations)`：對每條 rationalization 產生一行英文字串，含 `INSUFFICIENT` 與 `source review required`，並保留原文作為引號內容。docstring 註明 B 的第一軌僅為控制器重用，C 為 deterministic mapping（非 LLM 生成）。

- [ ] **Step 4: 驗證測試通過**

Run: `cd ~/metaskill-evolve-impl && python3 -m unittest tests.test_skillevolve_sg -v`
Expected: PASS（7 tests）。

- [ ] **Step 5: 快照**

Run: `mkdir -p ~/skill-reports/skillevolve-sg/snapshots/task3 && cp skillevolve_sg.py tests/test_skillevolve_sg.py ~/skill-reports/skillevolve-sg/snapshots/task3/ && sha256sum skillevolve_sg.py tests/test_skillevolve_sg.py > ~/skill-reports/skillevolve-sg/snapshots/task3.sha256`
Expected: 檔案與 manifest 存在。

---

### Task 4: 論文初稿

**Files:**
- Create: `paper/skillevolve-sg.md`
- Create: `tests/test_paper_claims.py`

**Interfaces:**
- Consumes: `paper/datasets.md`、`skillevolve_sg.py`、既有 JSON
- Produces: 英文論文初稿，8 章節

- [ ] **Step 1: 寫失敗測試**

`tests/test_paper_claims.py`：

```python
import pathlib, unittest
TEXT = pathlib.Path(__file__).resolve().parent.parent.joinpath("paper/skillevolve-sg.md").read_text()

class TestPaperClaims(unittest.TestCase):
    def test_eight_sections(self):
        for heading in ["Introduction", "Related Work", "Framework", "Datasets",
                        "Evaluation", "Threats to Validity", "Phase-2 Roadmap", "Venue Strategy"]:
            self.assertIn(f"## {heading}", TEXT)

    def test_exact_numbers_traceable(self):
        for token in ["0.59375", "0.049608", "0.52625", "0.081385",
                      "-0.175", "6.2", "24.0", "17.8"]:
            self.assertIn(token, TEXT)

    def test_a_labeled_as_motivating_evidence(self):
        self.assertIn("motivating evidence", TEXT)
        self.assertNotIn("validated routing gate", TEXT)

    def test_b_labeled_as_reuse(self):
        self.assertIn("cross-domain reuse", TEXT)

    def test_related_work_names_prior_art(self):
        for token in ["SafeEvolve", "2608.12851", "Misevolve", "workflow"]:
            self.assertIn(token, TEXT)

    def test_no_sota_claim(self):
        self.assertNotIn("state-of-the-art", TEXT.lower())
```

- [ ] **Step 2: 驗證測試失敗**

Run: `cd ~/metaskill-evolve-impl && python3 -m unittest tests.test_paper_claims -v`
Expected: FAIL，`paper/skillevolve-sg.md` 不存在。

- [ ] **Step 3: 撰寫論文初稿**

寫 8 章英文論文。每張表格的數字从 Task 1 的 `paper/datasets.md` 與對應 JSON 複製，並附 `[source: experiments/<file>.json]`。Related Work 必須寫 SafeEvolve 檢查 `s` 的寫入／檢索、ICLR 2026 Misevolve 的四條路徑與 workflow 重疊。Evaluation 每項標證據類別（mechanism / motivating / negative）。Threats to Validity 含小樣本、synthetic oracle、弱基線、開卷題、2 seeds。

- [ ] **Step 4: 驗證測試通過**

Run: `cd ~/metaskill-evolve-impl && python3 -m unittest tests.test_paper_claims -v`
Expected: PASS（6 tests）。

- [ ] **Step 5: 全量回歸**

Run: `cd ~/metaskill-evolve-impl && python3 -m unittest discover -s tests -v`
Expected: 全部 PASS，且原有 tests 不 regression（baseline 42 tests）。

- [ ] **Step 6: 快照**

Run: `mkdir -p ~/skill-reports/skillevolve-sg/snapshots/task4 && cp paper/skillevolve-sg.md tests/test_paper_claims.py ~/skill-reports/skillevolve-sg/snapshots/task4/ && sha256sum paper/skillevolve-sg.md tests/test_paper_claims.py > ~/skill-reports/skillevolve-sg/snapshots/task4.sha256`
Expected: 檔案與 manifest 存在。

---

### Task 5: 第二軌骨架與期刊策略

**Files:**
- Create: `experiments/__init__.py`（若不存在；空檔即可）
- Create: `experiments/skillevolve_sg_phase2.py`
- Create: `paper/venue-strategy.md`
- Create: `tests/test_phase2_guard.py`

**Interfaces:**
- Consumes: `skillevolve_sg.py` 的 `cross_domain_reuse`、`gate_decision`
- Produces: 可 import 但不自動執行的第二軌骨架；期刊策略文件

- [ ] **Step 1: 寫失敗測試**

`tests/test_phase2_guard.py`：

```python
import io, contextlib, unittest

class TestPhase2Guard(unittest.TestCase):
    def test_import_does_not_run_experiment(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            import experiments.skillevolve_sg_phase2 as phase2
        self.assertEqual(buf.getvalue(), "")

    def test_phase2_exposes_criteria(self):
        import experiments.skillevolve_sg_phase2 as phase2
        self.assertGreaterEqual(phase2.MIN_LINEAGES, 3)
        self.assertGreaterEqual(phase2.MIN_SEEDS, 5)
        self.assertIn("real_model_endpoint", phase2.REQUIRED_CONFIG)
```

- [ ] **Step 2: 驗證測試失敗**

Run: `cd ~/metaskill-evolve-impl && python3 -m unittest tests.test_phase2_guard -v`
Expected: FAIL，模組不存在。

- [ ] **Step 3: 實作骨架與期刊策略**

`experiments/skillevolve_sg_phase2.py`：定義常數 `MIN_LINEAGES = 3`、`MIN_SEEDS = 5`、`REQUIRED_CONFIG = {"real_model_endpoint", "harder_validation_set", "violation_rate_log"}`；所有 experiment 逻辑放在 `def run(argv=None) -> None` 內，`if __name__ == "__main__": run()` 才會執行。`paper/venue-strategy.md`：列 IEEE Access（第一軌務實首選）、Applied Intelligence、Autonomous Agents and Multi-Agent Systems 三個候選，含先上 arXiv 的順序與各自風險。

- [ ] **Step 4: 驗證測試通過**

Run: `cd ~/metaskill-evolve-impl && python3 -m unittest tests.test_phase2_guard -v && python3 -m unittest discover -s tests -v`
Expected: 全部 PASS。

- [ ] **Step 5: 快照與最終核對**

Run:
```
mkdir -p ~/skill-reports/skillevolve-sg/snapshots/task5
cp experiments/__init__.py experiments/skillevolve_sg_phase2.py paper/venue-strategy.md tests/test_phase2_guard.py ~/skill-reports/skillevolve-sg/snapshots/task5/
sha256sum experiments/__init__.py experiments/skillevolve_sg_phase2.py paper/venue-strategy.md tests/test_phase2_guard.py > ~/skill-reports/skillevolve-sg/snapshots/task5.sha256
grep -c 'state-of-the-art' paper/skillevolve-sg.md || true
```
Expected: 檔案與 manifest 存在；最後一行為 0。

---

## 交付清單

- `paper/datasets.md`
- `skillevolve_sg.py`
- `paper/skillevolve-sg.md`
- `paper/venue-strategy.md`
- `experiments/skillevolve_sg_phase2.py`
- `tests/test_datasets_manifest.py`、`tests/test_skillevolve_sg.py`、`tests/test_paper_claims.py`、`tests/test_phase2_guard.py`
- `~/skill-reports/skillevolve-sg/snapshots/` 下 5 組快照與 SHA256 manifest

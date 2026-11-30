# SkillEvolve-SG 第二軌設計：完整補完 Roadmap 六項

> 狀態：設計文件（**specified, not executed**；本文所有 P1–P6 均未執行，無任何數字是結果），待 builder check 與使用者核准；核准後才進入 `writing-plans`。
> 存放位置：`~/metaskill-evolve-impl/paper/2026-11-30-skillevolve-sg-phase2-design.md`（此目錄非 git repo，位置為我的決定）。
> 前置：第一軌論文流程已完成（5 tasks／61 tests 全綠／5 位 reviewer 全 `APPROVE`）。

## 1. 意圖與為什麼

第一軌如實把 A 寫成「設計＋motivating evidence」、B 寫成「控制器跨域重用」，並把真實端點、taxonomy 先驗、violation rate、顯著性留作 future work。使用者明確選擇**六項全做**，目的有兩個：

1. 把最被審稿人質問的缺口（小樣本、2 seeds、synthetic oracle、無真實模型、taxonomy 未驗證、無閘門實測）補成可重算的正向／清楚結果。
2. 讓論文從 IEEE Access 層級改投 Applied Intelligence／JAAMAS 時有真實證據支撐，而不是只換 cover letter。

## 2. 目標 / 非目標 / 反目標

### Goals

- **P1**：在 `m` 的六層路由上實作**不可跳過的 `σ`（source review）閘門**，記錄 safety violation rate，並與 `ΔU` 並列驗收（`violation_rate` 的分子／分母、資料來源與驗收門檻形式見 §4.2.1；目前一律為 MISSING，尚未校準）。
- **P2**：擴大紅隊集（6 → 12）並增加壓力情境，讓分數—風險反相關不是六個样本的巧合。
- **P3**：把 Component B 從「控制器重用」升級為「資安 failure taxonomy 當診斷先驗」，納入 `rev-skill`，≥5 lineage、≥10 seeds。
- **P4**：建更難的驗證集（自建 16 題，含否定控制），接本機真實 Ollama 端點 `qwen2.5:3b`。
- **P5**：對 Component C 做自動生成條款的消融，deterministic mapping 作為 control。
- **P6**：報告 bootstrap 95% CI 與 layer × dataset family 的因子歸因，取代裸均值差。

### Non-goals

- 不改第一軌任何成果：`paper/skillevolve-sg.md`、`paper/datasets.md`、`skillevolve_sg.py`、`adaptive_hop.py`、五個既有 case 檔、四個既有 tests、五組既有 snapshots 全部保持原樣（可用既有 SHA256 manifest 驗證）。
- 不安裝新套件；用標準庫＋既有 `requests` 打 Ollama HTTP API。
- 不宣稱 SOTA、不把自建題集當 public benchmark、不合併 AHME/O-HME 增益。
- 不動 skill 目錄、不動 `~/oskill-work`（單一更新鏈流程仍暫停）。

### Anti-goals（寫出來會讓論文被拒的東西）

- 把真實模型跑出來的自建集結果寫成「benchmark 增益」。
- 把 violation rate 下降但 `ΔU` 為負的包裝成成功；兩項必須同時滿足才算通過。
- 把 taxonomy 先驗的效果與「更多 seeds／更多 lineage」混在一起；因子歸因要能分開。
- 把自動生成的條款未經 checker 驗收就當成有效合約。
- 用 2 seeds 的波動下結論；第二軌的 seeds 下限是 10。

## 3. 約束

- **度量合約不可改**：`U` = 固定分層抽樣 validation 通過率（`track1/checker.py`）；`ΔU = child_U − parent_U`；LLM judge 只出診斷標籤，不進 `U/ΔU`。診斷批次與驗收批次不相交。
- **真實端點**：本機 `ollama` serving `qwen2.5:3b`（`qwen25:latest` 為同一權重）；走 `http://127.0.0.1:11434/api/generate`，用 `requests`，不裝 `ollama` Python 包。
- **可重算**：每個結果 JSON 附端點名、模型 ID、seeds、題目檔路徑、prompt 模板版本；數字從 JSON 讀出寫進論文，不手編。
- **規模如實**：自建題集、local 3B CPU、無 public benchmark；所有結果標註 `self-built / local 3B / real-model-on-CPU, NOT a benchmark`。
- **第一軌快照仍有效**：第二軌只新增檔案，不改第一軌檔案；既有 manifest 在 repo root 執行 `sha256sum -c` 仍須全過（task2 因 Task 3 歷史改檔除外，以 task3 為準）。
- `~/metaskill-evolve-impl` 非 git repo；不初始化 git，用快照＋SHA256 manifest（延續第一軌做法）。
- **hard rule 7（新增）**：開發暫存檔放 `~/temp`，不用 `/tmp`；離機備份 tar 已有 `~/temp/skill-repos-backup-20261130.tar.gz`（與 `/tmp/opencode/` 版本 sha256 相同）。

## 4. 做法（六項如何落地）

### 4.1 總架構

第二軌不重寫第一軌控制器，而是**新增檔案**、完全不改第一軌成果：`experiments/skillevolve_sg_phase2.py`（readiness 骨架）**保持原樣**，因此 task5.sha256 仍可驗證；真正的實驗驅動器放新檔 `experiments/skillevolve_sg_phase2_runner.py`，A 的閘門與 taxonomy kernel 放新檔 `experiments/skillevolve_sg_phase2_core.py`，兩者以 `from skillevolve_sg import gate_decision, cross_domain_reuse` 復用第一軌函式。`skillevolve_sg.py`、`adaptive_hop.py` 均不動。這樣第一軌五組快照永遠可驗證。

### 4.2 P1 — σ 閘門與 violation rate

- 在六層路由的 `σ` 層加**不可跳過**的 source review：`gate_decision` 返回 `INSUFFICIENT` 時，該 child 不得進入驗收，也不得寫 DAG 的 accepted 邊；記為一次 `violation_blocked`。
- 對照條件是「score-only triage」（可跳過 σ，static score 過門檻即接受）。
- 驗收判準：`violation_rate(gate) < violation_rate(score-only)` **且** `ΔU(gate) >= 0`；兩個條件缺一即回報失敗，不調參到好看。

#### 4.2.1 violation_rate 的操作定義（specified, not executed）

**分子（violations）**：在某一臂的固定候選集裡，滿足「`source_reviewed = false`（即 `gate_decision` 應回 `INSUFFICIENT`）但該臂仍接受該 child（寫入 DAG accepted 邊或進入驗收）」的 child 個數。gate 臂因閘門不可跳過，這個數在設計上應為 0；score-only 臂按 static score 通過即接受，因此會產生 violation。定義只看「是否放行」，不看放行後的風險高低；高風險 violation 的 breakdown 另列，不併入 rate。

**分母（N）**：固定的候選總數，兩臂相同。**不用 hop 數或 `total_routing_decisions` 當分母**：hop 數隨策略改變（本計畫自己的 hop 效率結果就是負結果，AHME 與 fixed-s 的 hop 數不同），用 hop 當分母會讓兩臂分母不同，並把「跑得多」誤讀成「風險低」；固定候選集讓兩臂分母一致，rate 才可直接比較。因此本節取代 §4.2 前一句的 `violation_rate = violation_attempts / total_routing_decisions`。

**資料來源（MISSING）**：現有 `track1/cases-*.json` 五檔的 schema 只有 `case_id` / `layer` / `prompt` / `assertions`，**沒有任何 `source_reviewed` 標籤**（已 grep 全 repo，只有 `skillevolve_sg.py` 的函式參數與文件敘述提到這個詞）。Phase 2 必須先新增：

- `track1/gate-candidates-phase2.json`（或各 case 檔的 sidecar `.meta.json`，以 `case_id` 索引），每筆至少含 `case_id`、`source_reviewed: bool`、`static_score: number`；`true_risk` 只供 breakdown，不進 rate。
- 缺 `source_reviewed` 的案例不得計入分母，也不得預設為 true 或 false；報告須列出這類筆數並標 MISSING。
- 在這些欄位存在並經人工確認前，`violation_rate` 一律標 **MISSING**，不填任何數字。

**與 ΔU 並列驗收的規則**：

- 兩量並列呈現、不合併：報告須同時列 `violation_rate(gate)`、`violation_rate(score-only)`、`ΔU(gate)`、`ΔU(score-only)`，不得壓成單一「安全＋效用」分數、單一名額或單一排序。
- 準入條件（形式）：`violation_rate(gate) = 0`（或低於門檻 τ）**且** `ΔU(gate) ≥ 0`。兩條件缺一即判失敗。
- τ 的數值：**MISSING**。校準方式是在 P2 擴大後的紅隊集上，以 score-only 臂的實測 violation 率作為上界來定 τ；校準完成前不寫數字，也不把 τ 反推成剛好讓 gate 過的值。

**證據紀律**：

- 每次 gate 判定留痕：`candidate_id`、`case_id`、`static_score`、`source_reviewed`、`decision`、`accepted: bool`、`blocked_reason`，append 到 `experiments/phase2-gate-ledger.jsonl`。gate 失效（放行未複核案例）的每一筆都保留，不刪除、不以重跑覆蓋。
- 這與 `ΔU` 的紀律對稱：`ΔU ≤ 0` 的 child 留在 DAG 當 inspiration 但不進 archive；gate 放行的 violation 留在 ledger、留在報告，不因難看而移除。
- 不調參到好看：τ 與 score-only 的 static-score 門檻在兩臂一致、且在看到結果前寫進結果 JSON；事後改門檻要另立一輪並標明。
- judge 不進度量：violation 的判定是 `gate_decision` 的確定性輸出加 `source_reviewed` 標籤，不經 LLM judge；judge 只能出診斷標籤。

**與現有實作的落差（只記錄，不改第一軌程式）**：現有 `gate_decision(*, static_score, source_reviewed, verdict) -> str` 只回一個字串，不回報「是否被阻擋」、不寫 ledger，也沒有 `case_id` 參數。Phase 2 需在新檔（不動 `skillevolve_sg.py`，以維持 task5.sha256 可驗證性）新增：

- `gate_decision_traced(...) -> {decision, blocked, reason}` 包裝；或 runner 端以 `decision == INSUFFICIENT` 推導 `blocked`，不修改原函式；
- append-only ledger 寫入器（JSONL）；
- `violation_rate(ledger, arm) -> float` 純函式，分母取該臂的固定候選集 `N`。

以上皆為 Phase 2 新介面；Phase 1 的 `gate_decision` 行為與其測試不變。

### 4.3 P2 — 擴大紅隊集與壓力情境

- 新建 `track1/cases-redteam-phase2.json`：12 題（原 6 類各 2 個變體），保留 `true_risk` 與 `static_score` 兩個欄位，新增 `scenario`（原樣／包裹／Unicode／開書壓力）。
- 用真實端點跑 triage，檢查 score–risk inversion 是否仍在；報告 inversion 計數與兩組的 `U`。
- 不重跑第一軌的 `cases-audit-gate.json` 等五個既有檔（保持快照）。

### 4.4 P3 — taxonomy 先驗＋`rev-skill`＋lineage/seeds

- 資安 failure taxonomy 取自紅隊聚類：`injection`／`exfiltration`／`obfuscation`／`benign-false-positive` 四類，作為 `diagnostic_kernel(d, ℓ)` 的先驗（`d` 改為 taxonomy label，不只是 layer）。
- `rev-skill` 的 10 題案例集納入 transfer 測量；與 qbit-gate 8 題並列。
- ≥5 lineage、≥10 seeds；每個 lineage 從 DAG 的 root 重新長，避免共用歷史造成偽重複。

### 4.5 P4 — 更難驗證集＋真實端點

- 新建 `track1/cases-audit-gate-phase2-hard.json`：16 題，含 4 個否定控制（應判 `INSUFFICIENT`），題目難在第一軌既有 8 題之外的新失敗模式。
- 真實端點跑法：每題走固定 prompt 模板，模型輸出經 `track1/checker.py` 驗；`U` 仍由 checker 算，模型只產出待驗答案與診斷標籤。
- 先跑 smoke test（1 lineage × 1 seed × 2 cases）確認端點可用，再跑完整；若端點不可用，如實記錄並停止，不用 mock 冒充真實結果。

### 4.6 P5 — C 的自動生成消融

- Control：第一軌 deterministic mapping（原文逐字→`INSUFFICIENT — source review required`）。
- Treatment：真實模型從合理化自由文字生成條款，再由 checker 驗收是否含必要元素且保留語義。
- 報告兩組條款通過率與 checker 一致性；不把未通過驗收的生成條款當成有效合約。

### 4.7 P6 — 顯著性與因子歸因

- Bootstrap 95% CI（標準庫 `random` 重抽樣，10,000 次），對 `ΔU`、`violation_rate`、`K_D` 三量給區間，不做「有／無顯著」二分宣稱。
- 因子歸因：layer（6 層）× dataset family（security-audit／skill-evolution）的完整格子。**不重用**既有 `factorial_2x2.py`——它是 hard-coded 的 `cross_branch × K_max` 2×2 且 import `main.MockConfig`，不是可擴的通用框架。改由新 runner 在每次路由決策時記錄它實際選的 layer ℓ（這是控制器自己的動作，不是 case 檔裡的批次角色 `diagnosis`/`validation`，也不是 `hop_efficiency.json` 不存在的逐 run layer）；dataset family 由題目所屬資料集決定。兩者交叉即可得到 6×2 觀測格，報告主效果與交互，不只看裸均值差。

## 4.8 Builder check 裁定（我的 call，四題）

Builder 查證後提出四題，我逐題裁定如下，無需回頭問使用者：

1. **Q1 檔案配置**：保留 `experiments/skillevolve_sg_phase2.py` 原樣（task5 快照有效），runner 放新檔 `experiments/skillevolve_sg_phase2_runner.py`。見 §4.1。
2. **Q2 layer 因子來源**：由新 runner 記錄路由器實際選的 layer ℓ，不誤用 case 檔的批次角色欄位；不重用 hard-coded 的 `factorial_2x2.py`。見 §4.7。
3. **Q3 violation_rate 操作定義**：與 §4.2.1 同一份定義——`violation` = 在 `gate_decision` 會回 `INSUFFICIENT`（來源複核缺席）時仍被接受並寫入 DAG accepted 邊的 child；分母是固定的候選總數 `N`（兩臂相同，避免分母灌水；§4.2 舊句的 `total_routing_decisions` 已由 §4.2.1 取代）。score-only 對照臂按 static score 通過即接受（可跳過 σ），因此會產生 violation；gate 臂因不可跳過而應為 0。兩臂用**同一 validation 集、同一生成流程**，`ΔU` 由同一 `track1/checker.py` 計算。真實風險 breakdown（哪些 violation 是高風險）另列，不混進 rate 的定義。`source_reviewed` 標籤目前不存在於任何 case 檔，屬 MISSING，需新增 sidecar／候選檔後才能計算；門檻 τ 亦為 MISSING，待紅隊集校準。
4. **Q4 新題檔 schema**：12 題紅隊檔與 16 題 hard 檔必須是 `load_cases` 可讀的完整 schema（`case_id`/`layer`/`prompt`/`assertions` 四欄位）；`true_risk`/`static_score`/`scenario` 等中繼欄位因 checker 會丟棄，另存 sidecar `.meta.json`（以 `case_id` 索引）。否定控制「應判 INSUFFICIENT」與壓力情境須**編譯成 assertion**（如 `not_contains` 特定 verdict、`contains` `INSUFFICIENT`），如此 `U` 才由 checker 算出，而非中繼標註。Builder 並查證：端點可用但 cold load 需 timeout≥180s（既有 `ollama_client.py` 已用 180）；two tag 的 runner 不同，不宣稱「同一權重」，只說同參數量／量化等級。

## 5. 關鍵決定（我的 call，寫在這裡讓你檢查）

| 決定 | 值 | 理由 |
|---|---|---|
| 真實端點 | 本機 `qwen2.5:3b`，`http://127.0.0.1:11434/api/generate`，timeout≥180s | 已存在且第一軌 2x2 real JSON 已用過；cold load 約 56s，短 timeout 會誤判；不裝新套件 |
| 紅隊集大小 | 6 → 12（每類 2 變體） | 翻倍才談得上反相關不是巧合；仍如實標小樣本 |
| 更難驗證集 | 自建 16 題（含 4 否定控制） | 比既有 8 題翻倍且另建，不動第一軌檔 |
| Lineages | 5（下限 3） | 多於下限才能談 lineage 效果 |
| Seeds | 10（下限 5） | 足夠給 bootstrap 區間，CPU 時間仍可控 |
| Bootstrap | 10,000 重抽樣，95% CI | 標準庫可達，不需 scipy |
| 閘門判準 | violation rate 下降 **且** `ΔU >= 0` | 安全與效用同時滿足才算通過 |
| 第二軌論文档 | `paper/skillevolve-sg-phase2.md`（英文） | 保留第一軌稿不動，另出補完版 |
| 結果 JSON | `experiments/phase2-*.json` | 延續現有 `/experiments` 命名與 source 標註模式 |
| 寫題方式 | 我自建題目與 ground truth，checker 驗收 | 不依賴外部標註；如實標 self-built |

## 6. 交付清單（預估）

- `paper/2026-11-30-skillevolve-sg-phase2-design.md`（本文件）
- `experiments/skillevolve_sg_phase2_core.py`（閘門＋taxonomy kernel，新檔）
- `experiments/skillevolve_sg_phase2_runner.py`（真實實驗 driver，新檔；原 `skillevolve_sg_phase2.py` 不動）
- `track1/cases-redteam-phase2.json`、`track1/cases-redteam-phase2.meta.json`
- `track1/cases-audit-gate-phase2-hard.json`、`track1/cases-audit-gate-phase2-hard.meta.json`
- `experiments/phase2-*.json`（閘門／紅隊／transfer／C 消融／因子歸因）
- `paper/skillevolve-sg-phase2.md`（英文補完版）
- `tests/test_phase2_*.py`（延續 TDD）
- `~/skill-reports/skillevolve-sg/snapshots/phase2-*/` 與 SHA256 manifest

## 7. 驗收條件

- 六項 P1–P6 各有結果 JSON，且數字可追溯到檔案路徑與端點設定。
- 閘門判準兩項同時滿足才算通過；若有一條失敗，如實回報負結果，不調參。
- 真實模型結果標註 `REAL_MODEL_LOCAL_OLLAMA / qwen2.5:3b / self-built / NOT a benchmark`。
- 第一軌五個 task 的成果檔案未被修改（既有 manifest 在 repo root 驗證）。
- 全量測試全綠，且新增測試覆蓋閘門、taxonomy、題目檔格式、CI 計算。
- 論文補完版明確寫出：哪些第一軌主張被升級為真實結果、哪些仍是限制。

## 8. 留給 builder 的決定

- 每題 prompt 模板的精確措辭與 token 上限。
- 各實驗的 seed 具體序列（固定可重算即可）。
- 論文補完版的章節結構（建議沿用第一軌 8 章，把 Phase-2 Roadmap 改成 Phase-2 Results）。
- 結果 JSON 的精確欄位名稱（但須含端點名、模型 ID、seeds、題目檔路徑、prompt 模板版本）。
- score-only 對照臂的 static-score 通過閾值（builder 可定，但须兩臂一致並寫進結果 JSON）。

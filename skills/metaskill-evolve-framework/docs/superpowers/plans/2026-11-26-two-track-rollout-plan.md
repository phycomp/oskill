# 實作計畫：雙軌落地

對應設計：`docs/superpowers/specs/2026-11-26-two-track-rollout-design.md`（已批准 2026-11-26）
日期：2026-11-26
狀態：T1.1–T1.5、T2.1–T2.8 全數完成（T1.3/T1.5 於 2026-11-27 補做）；類別 B 真實數字已於 2026-11-28 產出（self-built set / local 3B CPU，2×2 × 2 seeds），結果為觸頂負結果、旋鈕未生效，詳見 `experiments/local_llm/factorial-2x2-local.json` 與 `paper/draft.md` §3.1。

## 執行狀態（2026-11-28）

| 任務 | 狀態 | 證據 |
|---|---|---|
| T1.1–T1.2 | done | `docs/worklogs/2026-11-26-skill-discovery.md`、`template.md` |
| T1.3 | done（2026-11-27 補做） | `2026-11-27-qbit-gate-real-iteration.md`；parent U=0 → child U=1，ΔU=+1.0 |
| T1.4 | done | `2026-11-26-parameter-calibration.md` |
| T1.5 | done | `semi-auto-loop.md`（流程）；`2026-11-27-rev-skill-semi-auto.md`（兩輪：ΔU=+0.75 → 0，S2 觸發停） |
| T2.1–T2.7 | done | `metaskill-evolve-impl/`，20 tests OK（含 track1 checker） |
| T2.8 | done | `paper/draft.md`、`experiments/sensitivity.py/json` |
| 類別 B 真實數字 | done（負結果） | `experiments/local_llm/factorial-2x2-local.json`；四格 U=1.000，ΔU 僅 A 為 +0.083±0.118（單一 seed 造成），旋鈕未生效 |

## 規劃前提

- `writing-plans` 技能未安裝；本計畫由人工依設計文檔拆解，格式比照常見 Writing Plans 慣例（任務、檔案、驗收、相依性）。
- 全程繁體中文（AGENTS.md 硬規則 1）。
- 任何 skill 的新建／修改走 `writing-skills` 的 RED→GREEN→REFACTOR（硬規則 2）。軌道 1 若動到 `SKILL.md`，逐項標記。
- 不安裝套件（硬規則 3）：軌道 2 用標準庫 `unittest`，不裝 `pytest`；不接模型 API（環境無 key），L1/L2 先 mock。
- 兩軌共用 `U`／`ΔU` 的 deterministic 定義：**U = 固定、分層抽樣的 validation 案例上的通過率；ΔU = child 減 parent 在同一組案例上的通過率差；LLM judge 只出診斷標籤，不進 ΔU。**

---

## 軌道 1 · 技能線

### T1.1 · 確認 Skill 可被 OpenCode 發現與觸發（L1 前置）

- **做什麼**：檢查 `~/.agents/skills/metaskill-evolve-framework/SKILL.md` 的 frontmatter（name、description 含打轉／改法越激進等觸發詞），並記錄目前是否被 OpenCode 索引。
- **檔案**：只讀，不修改。
- **驗收**：一句話結論——「已可被發現」或「需重新載入」，附依據（哪個檔案的哪一行）。
- **相依**：無。

### T1.2 · 建立工作日誌模板（L1 外殼）

- **做什麼**：建立一份輕量模板，欄位對應共用度量與框架決策：本次診斷指向哪一層、U/ΔU、保留／丟棄、停止原因。
- **檔案**：`docs/worklogs/template.md`（Skill 目錄下）。
- **驗收**：模板可由人填寫，五個欄位齊。
- **相依**：T1.1。

### T1.3 · 執行一次真實 skill 迭代並記錄（L1 done）

- **做什麼**：選一份「下一次真的要改的 skill」當試驗對象；用框架主導（不是凭感覺改），把過程寫進工作日誌。若修改對象是 `SKILL.md` 本身，先跑 writing-skills 的 RED→GREEN→REFACTOR。
- **檔案**：`docs/worklogs/YYYY-MM-DD-<topic>.md`；可能修改目標 skill。
- **驗收**：一份填好的工作日誌；明確寫出「診斷指向哪一層」與「為什麼停」。
- **相依**：T1.2。

### T1.4 · 參數校準：H=2 vs H=4（L2 done）

- **做什麼**：在同一真實任務上比較兩組 H。記錄「過期改動是否覆蓋有效編輯」與「P̂ 方差」的定性差異。[常做]
- **檔案**：`docs/worklogs/calibration-H.md`。
- **驗收**：至少兩組 H 的紀錄＋一句「對我的任務而言」的結論；不宣稱通用最優。
- **相依**：T1.3。

### T1.5 · 半自動迴路（L3 done）

- **做什麼**：把「診斷→提議→套用→驗收→保留／丟棄→停止」做成可重複流程；每輪強制 independent validation batch；ΔU≤0 持久化供 σ 重用；自訂停止條件（框架無內建開關）。
- **檔案**：`docs/worklogs/semi-auto-loop.md`（流程定義）；若演化對象是別的 skill，不改框架 `SKILL.md`。
- **驗收**：同一任務連續執行兩次，流程一致、產出可比；停止條件被明確寫下並觸發過至少一次。
- **相依**：T1.4。

---

## 軌道 2 · 演算法線

### T2.1 · 建立最小程式骨架（L1）

- **做什麼**：建立 `/home/sam/metaskill-evolve-impl/`，含 `README.md`（明確標「toy verification，不是 benchmark 結果」）、`pyproject.toml`（只用標準庫）、`tests/`。
- **檔案**：`README.md`、`pyproject.toml`、`tests/test_smoke.py`。
- **驗收**：`python3 -m unittest discover` 全綠。
- **相依**：無。

### T2.2 · SQLite DAG 儲存層（L1）

- **做什麼**：節點存 s,m,U,ΔU,tags,selection_counter；邊分 lineage／inspiration，皆早指向晚故無環。提供 API：新增節點、查 parent frontier、按 tag 檢索 inspiration。
- **檔案**：`mes_dag.py`、`tests/test_dag.py`。
- **驗收**：能持久化並重建一條包含 ΔU≤0 節點的圖；查詢返回正確邊類型；測試全綠。
- **相依**：T2.1。

### T2.3 · frontier 評分（L1）

- **做什麼**：實作 score = η1·U + η2·P̂ + η3·N，N=1/(1+times_selected)。P̂ 由最近 H 個 child 的 ΔU 平均。
- **檔案**：`frontier.py`、`tests/test_frontier.py`。
- **驗收**：三項各自為 0 時重現對應 greedy 失效；η=(1.0,0.5,0.25) 可配置；測試全綠。
- **相依**：T2.2。

### T2.4 · 快循環（L1）

- **做什麼**：從 training batch 取**最低分單一例子**診斷；child 在**另一個 validation batch** 上算 ΔU；診斷與驗收不分開用同一批。
- **檔案**：`fast_loop.py`、`tests/test_fast_loop.py`。
- **驗收**：diagnostic target 是最差單例；ΔU 的計算用 deterministic checker；測試全綠。
- **相依**：T2.3。

### T2.5 · 慢循環（L1）

- **做什麼**：每 H 次快迭代把 tags、diagnoses、outcomes、P̂ 摺成 synthetic meta-failure trace；Analyzer 只指一個元件（null 時 round-robin fallback）；Proposer 對五份檔出提議、Evolver 套用；child k+1 讀 child k 的檔案。
- **檔案**：`slow_loop.py`、`tests/test_slow_loop.py`。
- **驗收**：H=2 時正確觸發；合成的 trace 含必要欄位；child 累積而非各自從 parent 重來；測試全綠。
- **相依**：T2.4。

### T2.6 · Mock backbone 跑通一次完整迭代（L1 done）

- **做什麼**：用 deterministic mock（固定輸出／規則改寫）串起 DAG→frontier→快循環→慢循環→寫回。
- **檔案**：`main.py`、`tests/test_end_to_end.py`。
- **驗收**：一次完整迭代從頭跑到尾；節點與邊正確持久化；README 標明 toy 性質。
- **相依**：T2.5。

### T2.7 · 2×2 全因子對照設計（L2 done）

- **做什麼**：cross-branch 開／關 × K_max 1／正常，四格；每格只動一個旋鈕；加 multi-seed 與誤差棒。無 API key 時先定義資料格式與檢查器，數字留空。
- **檔案**：`experiments/factorial_2x2.py`、`experiments/README.md`。
- **驗收**：四格設定矩陣明確；種子數與誤差棒計算寫好；若無端點，輸出「數字留空（無 API key）」而非編造。
- **相依**：T2.6。
- **事後註記（2026-11-28）**：上述「若無端點則數字留空」是原始設計假設；本機 Ollama 已可推理，真實數字見 `experiments/local_llm/factorial-2x2-local.json`，判讀見 `paper/draft.md` §3.1（觸頂負結果，旋鈕未生效）。

### T2.8 · 投稿級設計（L3 done）

- **做什麼**：補 sensitivity 分析（H、η）、safety／收斂性評估設計、成本記錄；文稿明確區分「機制驗證」與「benchmark 增益」。
- **檔案**：`paper/draft.md`、`experiments/sensitivity.py`。
- **驗收**：完整實驗表＋文稿初稿；限制章節不迴避 H4/H5 開卷問題與 Single-Level 混淆。
- **相依**：T2.7；投稿場合待定（不阻塞 L3 設計）。

---

## 兩軌接點

| 接點 | 從 | 到 | 時機 |
|---|---|---|---|
| 工作日誌 → 參數 | T1.4 | T2.3（η/H 初值）、T2.5（停止條件假說） | T1.4 完成後 |
| 實驗證據 → Skill | T2.7 | T1.5（若改框架 `SKILL.md`，走 writing-skills TDD） | T2.7 完成後 |
| 共用限制清單 | 全軌 | `FIDELITY.md` | 任軌發現新限制即更新 |

## 執行順序建議

1. 先並行 T1.1–T1.3 與 T2.1–T2.6（兩軌獨立）。
2. T1.4 完成後把校準結果帶進 T2.3/T2.5。
3. T2.7 完成後回修 Skill；若動到 `SKILL.md`，插入 writing-skills TDD。
4. T1.5 與 T2.8 最後，因為都依賴前面的證據。

## 風險與對策

- **無 API key**：L2/L3 以本機 Ollama `qwen2.5:3b` CPU 補上自建集真實數字（非公開 benchmark、不可與論文 31B 比較）；公開 benchmark 與 API 成本仍如實留空，不編造。
- **writing-skills 成本**：若 L3 演化框架自己，每圈都要 TDD；已決定 L3 先演化別的 skill，降低成本。
- **度量分歧**：兩軌共用 deterministic checker 是硬要求；若日常 skill 任務無法程式化驗收，先做一組斷言或 human-in-loop 評分，否則接點失效。
- **套件安裝**：全程只用標準庫，避免 audit 流程與相依風險。

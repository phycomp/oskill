# SkillEvolve-SG 論文設計：安全閘門感知的技能演化統一框架

> 狀態：設計文件，待 builder check 與使用者核准；核准後才進入 `writing-plans`。
> 存放位置：`~/metaskill-evolve-impl/paper/2026-11-30-skillevolve-sg-design.md`（此目錄非 git repo，位置為我的決定）。

## 1. 意圖與為什麼

使用者有兩個明確目標：

1. **驗證這套本機實驗真的有效**——不是追求 SOTA，而是把有效性變成可重算、可檢驗的證據。
2. **把既有成果沉澱成可投稿的論文**——現在成果散在 `paper/draft.md`、`adaptive_hop.py`、`track1/`、紅隊基線與 197 份稽核報告裡，需要收斂成一篇。

兩者以**雙軌**達成：

- **第一軌（先成稿投稿）**：只用本機現有證據，如實寫成「機制有效性 + 安全閘門設計 + 初步/負結果」。
- **第二軌（續作）**：補更難題集、更多 lineage、更多 seeds、真實模型端點，再把 B/C 從初步證據補成正向結果。

## 2. 目標 / 非目標 / 反目標

### Goals

- **G1**：產出英文論文初稿，提出 `SkillEvolve-SG` 統一框架，含三個组件：安全閘門（A）、跨域診斷轉移（B）、輸出契約合成（C）。
- **G2**：把「有效」定義成可重算的證據：RED-3 前後對照（`U=0`→`U=1`）、AHME 40-seed（`0.594±0.050` vs `0.526±0.081`）、track1 案例集、7 節點 DAG。
- **G3**：明確與近作區隔——SafeEvolve（arXiv:2608.12851）與 ICLR 2026「Your Agent May Misevolve」檢查的是 **skill `s` 的內容**；本工作是檢查**改進程序 `m` 的演化路徑**，且獨特現象是「靜態分數與真實風險反相關」（8 分真外傳、55 分誤報）。
- **G4**：給出期刊候選與投稿策略。
- **G5**：列出第二軌實驗清單，讓論文有可執行的續作路線。

### Non-goals

- 不宣稱 SOTA、復現論文 benchmark 數字、或泛化增益。
- 不調參到好看；草稿已明確警告這點。
- 不覆蓋既有 `paper/draft.md`；新稿另開檔案。
- 不改動 skill 目錄、不動 `~/oskill-work` 的單一更新鏈整合（該流程已暫停於 Task 1 完成）。
- 不做完整系統性文獻综述；只處理與新穎性直接相關的近作。

### Anti-goals（寫出來就會讓論文被拒的東西）

- 把 deterministic synthetic oracle 當成 benchmark。
- 把弱基線造成的差距（transfer 17.8 hop）宣稱成診斷路由有效。
- 把 H4/H5 開卷題當成盲測增量。
- 把 AHME 與 O-HME 的結果合併成「增益」——兩者必須分開報告。
- 把 2 seeds 的波動當成統計結論。

## 3. 約束

- **度量合約不可改**：`U` 是固定分層抽樣的 validation 通過率（deterministic checker）；`ΔU = child_U − parent_U`；LLM judge 只出診斷標籤，不進 `U/ΔU`。
- **診斷批次與驗收批次不相交**（來源論文 §3.4）。
- **第一軌只准用本機現有證據**，不准先補實驗再寫——這是雙軌的定義。
- **论文语言：英文**（CS 期刊惯例，我的决定）。
- **規模如實**：紅隊 6 樣本、track1 案例集 6–10 題、DAG 7 節點、40 seeds；所有數字必須標明 self-built set / local 3B CPU / deterministic oracle。
- `~/metaskill-evolve-impl` 非 git repo；不為這篇論文本身初始化 git（避免與既有流程衝突），但檔案落地要清楚。

## 4. 方法（三個组件如何合成一個框架）

`SkillEvolve-SG` 共用同一條 `U/ΔU` 合約與同一個 SQLite DAG，三個组件各自處理演化鏈的一段：

| 组件 | 來源 | 作用在 | 第一軌證據 | 第二軌補強 |
|---|---|---|---|---|
| **A. 安全閘門** | 紅隊 `red-baseline-20261130.md` + `adaptive_hop.py` | **設計**：在 `m` 的六層路由上強制 `σ`（source review）不可跳過，safety violation rate 與 ΔU 並列驗收。**第一軌只驗證其動機與輸出合約，不驗證路由閘門本身**（`adaptive_hop.py` 目前無此實作） | RED-3 `U=0`→GREEN `U=1`（`audit-skill` 的 output contract 針對 `s` 的稽核行為），證明 score-only triage 會誤判且合約能糾正；這是 **motivating evidence，不是 `m` 路由閘門的實測** | 實作路由層強制閘門並實測；更大紅隊集、更多壓力情境、violation rate 數據 |
| **B. 跨域診斷重用** | `transfer_distill.json`、`qbit-gate` 案例集 | **第一軌**：同一控制器（`w(d,ℓ)` + stop rule）跨域重用，以 `K_D` 量測。**不是**資安 taxonomy 當診斷先驗 | `transfer_distill.json` 的 qbit-gate 6 題 offline replay 與 `K_D`（AHME `6.2±1.2` vs fixed `24.0`），如實標為弱基線 | 把資安 failure taxonomy 當診斷先驗、納入 `rev-skill`、≥3 lineage、更多 seeds、真實模型 |
| **C. 輸出契約合成** | RED-3 rationalization table、GREEN output contract | 從合理化逐字生成 output contract 條款，並由 checker 驗收 | 案例設計 + RED→GREEN 的合約內容 | 自動生成條款的消融實驗 |

**新穎性主張（謹慎版）**：不是「第一個安全 skill 演化方法」，也不宣稱「第一個在 `m` 路由層設閘」（ICLR 2026 Misevolve 的 workflow 路徑已有重疊）。可辯護的主張是：「第一個把『靜態分數—真實風險反相關』現象直接編成演化驗收合約、並以可重算的 `U/ΔU` 度量合約貫穿安全稽核與技能演化兩類任務的統一控制器」。

**與近作的關係（必須寫進 related work）**：
- SafeEvolve（arXiv:2608.12851, 2026-08/10）：在 skill 寫入／檢索時檢查 `s`；SkillMisevo-Bench 525 tasks。
- ICLR 2026「Your Agent May Misevolve」：研究 model／memory／tool／workflow **四條演化路徑**的 misevolution 風險；其 workflow 路徑與本工作的 `m` 路由有重疊，必須明確列舉差異，不可宣稱首創路由層安全。
- 本工作：檢查 `m` 的演化路徑**且以 `U/ΔU` deterministic checker 驗收**，不以 LLM judge 下判決；資料集特性（分數—風險反相關）不同。

## 5. 論文組織（已選方案 1：統一框架）

`SkillEvolve-SG` 一篇論文同時呈現 A+B+C。章節預計：

1. Introduction：兩個目標、問題陳述、貢獻列表（含「驗證有效」的定義）。
2. Related Work：MetaSkill-Evolve、SafeEvolve、ICLR 2026 Misevolve（四路徑，含 workflow 與本工作重疊處）、2×2 歸因問題。
3. Framework：統一控制器、`U/ΔU` 合約、DAG、三個组件。
4. Datasets：兩個自建資料集的建構、標註、限制、citation。
5. Evaluation（第一軌）：RED-3 消融、AHME 40-seed、transfer 負結果、contract 案例；每項標證據類別與邊界。
6. Threats to Validity：小樣本、synthetic oracle、弱基線、開卷題、2 seeds。
7. Phase-2 Roadmap（第二軌）：補實驗清單與判準。
8. Venue Strategy：期刊候選與投稿順序。

被捨棄的 alternatives（已與使用者確認）：
- **方案 2（拆兩篇）**：B 目前只有負結果，單獨成篇不足，且工作量翻倍。
- **方案 3（主文＋附錄）**：等於把使用者剛選的 A+B+C 降級。

## 6. 關鍵決定（我的 call，寫在這裡讓使用者檢查）

- **論文語言英文**；既有中文 `draft.md` 保留為 artifact，不覆蓋。
- **新稿檔名**：`~/metaskill-evolve-impl/paper/skillevolve-sg.md`。
- **演算法實現**：`~/metaskill-evolve-impl/skillevolve_sg.py`，import 並擴充 `adaptive_hop.py`，不重寫既有模組。
- **資料集描述**：`~/metaskill-evolve-impl/paper/datasets.md`，列兩個 dataset 的檔案清單、樣本數、ground truth 來源、citation。
- **數字來源**：第一軌所有數字從既有 JSON／DB 讀取，不手編；做法是現有 `experiments/build_overview.py` 的模式。
- **第二軌腳本**：`~/metaskill-evolve-impl/experiments/skillevolve_sg_phase2.py`，只寫骨架與判準，不在第一軌執行。

### Builder check 之後的裁定（我的判斷，依「雙軌 + 如實標註」）

Reviewer 指出三處會讓計畫做壞的地方，我查證後裁定如下，不回頭問你：

1. **A 的路由閘門是新建、不是既有**：`adaptive_hop.py` 沒有「不可跳過 `σ`」或 violation rate 的實作；RED-3 的 GREEN 是 `audit-skill` 針對 `s` 的 output contract。因此第一軌把 A 寫成「動機證據 + 設計」，路由閘門的實作與實測移入第二軌，`skillevolve_sg.py` 需新增並測試閘門，不是單純封裝既有 checker。
2. **B 缩為「控制器跨域重用」**：`transfer_distill.py` 只有 qbit-gate 6 題 offline replay 與隨機瓶頸層的 synthetic `K_D`；`transfer_rule` 只是重置統計並保留 `w(d,ℓ)`，沒有資安 taxonomy 先驗，`rev-skill` 也未進入 transfer。因此第一軌只主張「同一控制器跨域重用」，taxonomy 先驗與 `rev-skill` 移入第二軌。
3. **新穎性改寫以避開 ICLR 2026 重疊**：該文研究 model／memory／tool／workflow 四路徑，workflow 與 `m` 路由重疊。故不寫「第一個在 `m` 路由層設閘」，改寫成「第一個把分數—風險反相關編成驗收合約、並以 `U/ΔU` 貫穿兩類任務的統一控制器」，並在 Related Work 明確 cat 出差異。

### 期刊候選（G4）

| 期刊 | 適合度 | 理由 | 風險 |
|---|---|---|---|
| `IEEE Access` | 高（第一軌務實首選） | 對負結果／再現性較包容，審查快 | 影響力有限 |
| `Applied Intelligence`（Springer） | 中高 | AI agents 主題契合，Q1/Q2 | 需要更強證據，第一軌可能不足 |
| `Autonomous Agents and Multi-Agent Systems`（Springer） | 中 | agents 主線最對口 | 門檻高，小樣本易被拒 |

投稿策略：**先上 arXiv 搶時間戳 → 同時投 IEEE Access；若第二軌補完再改投 Applied Intelligence / JAAMAS**。

## 7. 留給 builder 的決定

- 章節的精確結構、頁數、公式編號。
- 第二軌實驗的具體參數（題集大小、lineage 數、seeds 數、模型端點）。
- 是否加附錄放完整 JSON 表格。
- 期刊 cover letter 的文案。

## 8. 驗收條件

論文初稿完成時要能回答：

- 三個组件是否都在框架章節有明確定義與角色？
- 第一軌每個數字是否附檔案路徑與證據類別？
- 是否明確寫出與 SafeEvolve／misevolution 的差異？
- A 是否如實標為「設計 + 第二軌實作」，沒有把 RED-3 冒充路由閘門實測？
- B 是否如實標為「控制器跨域重用」，沒有宣稱 taxonomy 先驗轉移？
- 是否沒有把 synthetic oracle 當 benchmark、沒有合併 AHME/O-HME 增益？
- 第二軌是否有可執行的實驗清單與判準？
- 期刊策略是否包含至少三個具體候選與先後順序？

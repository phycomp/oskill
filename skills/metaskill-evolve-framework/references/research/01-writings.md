# 01 · 著作與長文：MetaSkill-Evolve 論文全文與附錄

- **來源**：arXiv:2607.05297v1，2026-07-06，https://arxiv.org/abs/2607.05297 ；全文 HTML https://arxiv.org/html/2607.05297v1
- **作者**：Zefeng Wang, Minxi Yan, Jinhe Bi, Sikuan Yan, Volker Tresp, Yunpu Ma（LMU Munich / CUHK / MCML / MemAgents Lab）
- **可信度**：一手（論文原文，含附錄 A–G）；唯一缺项是论文未给出代码/权重仓库链接

## 核心命題（原話）

> "such self-evolution remains non-recursive: it improves only the task skill (what the agent does) while the improvement procedure (how it improves) is authored once and held fixed." —— §1

> "Can the improvement procedure itself be evolved as a first-class object alongside the task skills it produces, using the same agentic pipeline?" —— §1, Research Question

> "every branch carries both a task skill s and a branch-local meta-skill m=(ψ,σ,α,π,ε)" —— Abstract

## 1. 物件與符號

- **task skill s**：Markdown 格式的 agent 程序，規定流程、工具、啟發式。效用 U(s)=E[r(A_s(x),y)]，以 held-out validation batch 的準確率估計。
- **branch state b=(s,m,h)**：s 任務技能、m 分支區域的後設技能、h 迭代歷史。
- **meta-skill m=(ψ,σ,α,π,ε)**：五個元件各自也是一份 SKILL.md，分別被五個專家 agent 消費：
  - ψ 診斷策略（Analyzer）：失敗 → tag φ + 自由形式分析 a
  - σ 分享策略（Retriever）：選同分支/跨分支的 inspiration
  - α 分配策略（Allocator）：決定 child 預算 K∈[1,Kmax]
  - π 編輯提議策略（Proposer）：由 (f,a,I) 產生具體編輯 δ
  - ε 編輯執行策略（Evolver）：寫入磁碟並驗證一致性
- **meta-productivity** P(m|s)=E[(1/K)Σ(U(s'_k)−U(s))]：每個 child 平均帶來的效用增量。這是慢循環的優化目標，與當下 U(s) 不同。

## 2. 演化圖（SQLite DAG）

- 節點 v 存 (s_v, m_v, U_v, ΔU_v, φ_v) + branch path + selection counter。
- 兩種邊：lineage（父子）、inspiration（跨分支 retrieved）。皆由早指向晚，故無環。
- 只有 ΔU_v>0 的 child 進入 archive（可當未來 parent）；ΔU≤0 仍持久化，可供 σ 當 inspiration。
- 用持久 DAG 而非固定 beam：可回訪被降權的 lineage、支援跨分支檢索、保留完整 provenance。

## 3. Frontier 選擇（Eq. 4）

v* = argmax_{v∈F} [η1·U_v + η2·P̂_v + η3·N_v]，N_v = 1/(1+times_selected_v)

三項各自針對 greedy search 的一種失效：
- U_v：exploitation，避免追蹤弱 parent 上的噪聲增益
- P̂_v：trajectory quality，把力氣從停滯的高分點轉移到仍能源源產出好後代的節點
- N_v：visitation cooling，被選 k 次的節點要比未選過的兄弟多 η3·k/(k+1) 才會再被選，防止預算壟斷

設 η2=0 → frontier 鎖死在停滯的高分節點；η3=0 → 塌縮到單一 lineage；η1=0 → 信任單 child 的噪聲增益。做法上「不按 lineage 過濾，多樣性是分數的性質，不是結構約束」。

## 4. 快循環（Algorithm 1，每個 task-skill 迭代）

1. 從 SQLite 還原 s_v、m_v 到磁碟（DAG 才是狀態來源，工作目錄不算）
2. 在 D_train 評 s_v 收集失敗；若無失敗則 all_passed
3. 取 **分數最差** 的單一例子 f（刻意高信號；靠 ΔU 驗證對沖離群值）
4. Analyzer(f, m_v.ψ) → φ, a
5. Retriever(φ, b_v, m_v.σ) → I（超取 3× budget 再 LLM rerank）
6. Allocator(h_v, a, I, m_v.α) → K
7. for k=1..K：還原 s_v → Proposer(f,a,I,m_v.π) → δ；Evolver(s_v,δ,m_v.ε) → s'_k；在 D_val 評 ΔU_k
8. 若 t mod H = 0 更新 m_v；提交 {⟨s'_k, ΔU_k, m_v⟩} 到 G；同步 frontier

## 5. 慢循環（Algorithm 2，每 H 次快迭代）

- 驅動訊號：P̂ = (1/|H|)Σ_{u∈H} ΔU_u（最近 H 個後代的平均增量）
- 把 H 窗口的 tags、diagnoses、outcomes + P̂ 重寫成一個 **synthetic meta-failure trace f_m**，讓同一個 Analyzer prompt 服務兩個時間尺度
- Analyzer 只指出 {ψ,σ,α,π,ε} 中最該負責的**單一**元件；這個診斷決定 φ_m、但不縮小編輯範圍
- Retriever 取跨分支同 φ_m 的 lineage；Allocator 決定 K_m
- Proposer/Evolver **一次改全部五個檔案**（Proposer sequential、Evolver parallel，一檔案一 worker），維持元件間一致性
- **累積式 children**：child k+1 讀的是 child k 寫入的檔案，不是 parent 的；避免 K_m 次獨立覆寫平均回 parent
- 三個保護細節：(1) null/任務技能診斷時對五元件 round-robin fallback，慢循環永不中止；(2) whole-mm rewrite；(3) accumulating children
- 分支間唯一的策略交流管道是 meta-level retrieval，沒有共享全局狀態

## 6. 實驗

### 主結果（held-out test accuracy, %）

| Method | OfficeQA | SealQA | ALFWorld |
|---|---|---|---|
| No-Skill | 31.78 | 29.17 | 92.31 |
| Static skill | 36.09 | 29.41 | 90.38 |
| Single-Level (凍結慢循環) | 48.94 | 37.21 | 92.31 |
| MetaSkill-Evolve | 55.32 | 45.26 | 94.23 |
| Δ vs No-Skill | +23.54 | +16.09 | +1.92 |

慢循環單獨貢獻：+6.38 / +8.05 / +1.92。五個 pipeline agent 共用單一 frozen Gemma-4 31B，無微調，增益全部歸因於進化出的 skill / meta-skill。

### 消融（Table 3）

| 配置 | OfficeQA | SealQA | ALFWorld |
|---|---|---|---|
| Full | 55.32 | 45.26 | 94.23 |
| −ψ | 39.09 | 39.63 | 88.46 |
| −σ | 39.09 | 40.54 | 88.46 |
| −α (K=2 凍結) | 35.58 | 40.54 | 88.46 |
| −π | 37.59 | 36.84 | 86.54 |
| no cross-branch | 39.84 | 41.44 | 92.31 |
| no meta-updates | 48.94 | 37.21 | 92.31 |

- 每個 typed 元件都有貢獻，沒有任何單一消融能追平完整系統。
- 主導元件隨領域變：OfficeQA 是 α（−19.7），SealQA 是 π（−8.42），ALFWorld 也是 π（−7.69）。
- ALFWorld 上「no cross-branch」恰好回到 Single-Level 的 92.31，表示該 benchmark 的 +1.92 全部來自跨分支轉移（object-disambiguation、deferred-placement 子技能）。
- ε 沒有獨立消融行：總是執行；−π 時它吃原始分析而非結構化提議。

### 預設超參數（Appendix D）

η1=1.0、η2=0.5、η3=0.25；H=2；5 次快迭代（H=2 時兩次 meta-update）；K∈[1,3]，初始 K=2；frontier size K_F=3；連續 5 次沒有 frontier 改善則早停；category-aware round-robin 每 batch 6 類 × 3 樣本；p_cross=0.2、L_same=3、L_cross=2（3× 超取後 LLM rerank）；evaluation concurrency 16（QA 用 vLLM 時 128，只影響吞吐不影響準確率）。

### 限制（作者自述）

1. 三個 curated benchmark，對開放式長時程真實任務（回饋更嘈雜）的遷移未驗證。
2. 五 agent pipeline 本身固定：進化的是它產出的 skill，不是它的角色與連線。
3. meta-update 用固定 horizon H。

## 和先验不一样的地方

- **推翻**：我先驗第 4 條以為「改進程序是寫死的工程細節」。論文把它建成一等、分支區域、可進化的物件 m=(ψ,σ,α,π,ε)，而且每個元件就是一份 SKILL.md，所以同一套 pipeline 能递归改它。**標：推翻**
- **推翻**：我先驗第 3 條以為「.selection 就是挑高分 skill」。論文證明 U(s) 與 P(m|s) 不是同一件事：當下分數中等但改進策略仍在不斷產出更好後代的 branch，比停滯的高分 branch 更值得延伸。**標：推翻**
- **加深**：我先驗第 2 條知道 analyze→propose→evolve，但不知道中間還缺兩個 typed 階段：Retriever（跨分支分享）與 Allocator（自適應 child 預算）。**標：加深**
- **加深**：跨分支分享不是越多越好——過度檢索會把結構不同失敗的無關 inspiration 帶進來，形成噪聲（Appendix D）。**標：加深**
- **新增**：visitation cooling N_v=1/(1+times_selected_v)：被選過的節點要有額外優勢才會再被選，防止預算被單一 lineage 壟斷。**標：新增**
- **新增**：把最近 H 個後代的 ΔU、tags、diagnoses 重寫成 synthetic meta-failure trace，讓同一個 Analyzer prompt 服務快、慢兩個時間尺度。**標：新增**
- **新增**：慢循環一次改全部五個 meta 檔案，且 child k+1 讀 child k 的檔案（累積式），避免五次獨立覆寫平均回原點。**標：新增**
- **新增**：在已接近天花板的 benchmark 上，瓶頸是「驗證集裡 failures 太少」而不是訓練資料不足；擴大 val 比擴大 train 更有效（Appendix G，數值已封存）。**標：新增**
- **加深**：ALFWorld 的 static skill 反而 −1.93，單層 evolution 也只回到 baseline，全部 +1.92 來自慢循環/跨分支——支持「改進策略」而非「skill 本身」才是Saturation 後的槓桿。**標：加深**

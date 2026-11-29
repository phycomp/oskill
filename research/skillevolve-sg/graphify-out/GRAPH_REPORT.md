# Graph Report - specs  (2026-11-28)

## Corpus Check
- Corpus is ~2,415 words - fits in a single context window. You may not need a graph.

## Summary
- 148 nodes · 233 edges · 13 communities (12 shown, 1 thin omitted)
- Extraction: 91% EXTRACTED · 8% INFERRED · 2% AMBIGUOUS · INFERRED: 18 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- O-HME 機制、archive 共享統計與負結果
- AHME 公式與 UCB 診斷路由
- DGM 比較與演算法差異
- 六層語義、三情境與移轉度量
- 軌道 2 原型與實驗驗證
- 兩軌接點與 frontier 評分
- 蒸餾效率與誠實報告
- 安全守門與後續工作
- 軌道 1 工程紀律與停止
- 雙軌框架與方案選擇
- 對照設計與元件歸因
- 治理硬規則與技能紀律
- AHME 演示工具

## God Nodes (most connected - your core abstractions)
1. `軌道 2：跑實驗、驗證、投稿（演算法線）` - 20 edges
2. `演算法差異比較表（13 維度，附出處）` - 16 edges
3. `O-HME（Open-ended Hop Meta-Evolution，開放式跳躍元演化）` - 13 edges
4. `可編輯層級集合 L = { s, ψ, σ, α, π, ε }, |L| = 6` - 12 edges
5. `DGM（Darwin Gödel Machine，arXiv:2505.22954 v3）` - 12 edges
6. `實測負結果：目前不能宣稱 O-HME 優於 AHME` - 9 edges
7. `雙軌落地設計：MetaSkill-Evolve 蒸餾成果` - 8 edges
8. `軌道 1：日常 agent 不再打轉（技能線）` - 8 edges
9. `AHME（本研究）` - 8 edges
10. `Archive 層級共享 UCB 統計（修復單 lineage 退化）` - 8 edges

## Surprising Connections (you probably didn't know these)
- `三個 curated benchmark` --conceptually_related_to--> `四條件階梯（No-Skill → Static → Single-Level → Ours）`  [AMBIGUOUS]
  .agents/skills/metaskill-evolve-framework/docs/superpowers/specs/2026-11-26-two-track-rollout-design.md → .agents/skills/metaskill-evolve-framework/docs/superpowers/specs/2026-11-26-two-track-rollout-design.md  _Bridges community 10 → community 9_
- `視野歸一化跳效率 ρ_t（本設計對度量的主要補充，非論文原有）` --semantically_similar_to--> `蒸餾效率 ρ_t^distill（新增通過核對證據卡數／尚缺證據卡數+ε）`  [INFERRED] [semantically similar]
  specs/2026-11-28-adaptive-hop-evolution-design.md → specs/2026-11-28-adaptive-hop-evolution-design.md  _Bridges community 1 → community 6_
- `從父代 fixed 狀態繼續編輯（parent-state resuming）` --semantically_similar_to--> `DGM（Darwin Gödel Machine，arXiv:2505.22954 v3）`  [INFERRED] [semantically similar]
  docs/superpowers/specs/2026-11-28-dgm-comparison-and-ohme-design.md → docs/superpowers/specs/2026-11-28-dgm-comparison-and-ohme-design.md  _Bridges community 2 → community 7_
- `AGENTS.md 硬規則 1／2／3` --references--> `雙軌落地設計：MetaSkill-Evolve 蒸餾成果`  [EXTRACTED]
  .agents/skills/metaskill-evolve-framework/docs/superpowers/specs/2026-11-26-two-track-rollout-design.md → .agents/skills/metaskill-evolve-framework/docs/superpowers/specs/2026-11-26-two-track-rollout-design.md  _Bridges community 9 → community 11_
- `雙軌落地設計：MetaSkill-Evolve 蒸餾成果` --references--> `arXiv:2607.05297`  [EXTRACTED]
  .agents/skills/metaskill-evolve-framework/docs/superpowers/specs/2026-11-26-two-track-rollout-design.md → .agents/skills/metaskill-evolve-framework/docs/superpowers/specs/2026-11-26-two-track-rollout-design.md  _Bridges community 9 → community 5_

## Hyperedges (group relationships)
- **兩軌回饋環節（工作日誌／乾淨對照／共用限制清單）** — agents_skills_metaskill_evolve_framework_docs_superpowers_specs_2026_11_26_two_track_rollout_design_track1, agents_skills_metaskill_evolve_framework_docs_superpowers_specs_2026_11_26_two_track_rollout_design_track2, agents_skills_metaskill_evolve_framework_docs_superpowers_specs_2026_11_26_two_track_rollout_design_junction, agents_skills_metaskill_evolve_framework_docs_superpowers_specs_2026_11_26_two_track_rollout_design_udelta, agents_skills_metaskill_evolve_framework_docs_superpowers_specs_2026_11_26_two_track_rollout_design_fidelity [EXTRACTED 0.98]
- **約束治理（硬規則、TDD、安裝前審查、工程外殼）** — agents_skills_metaskill_evolve_framework_docs_superpowers_specs_2026_11_26_two_track_rollout_design_agents_rules, agents_skills_metaskill_evolve_framework_docs_superpowers_specs_2026_11_26_two_track_rollout_design_writing_skills, agents_skills_metaskill_evolve_framework_docs_superpowers_specs_2026_11_26_two_track_rollout_design_audit_skill, agents_skills_metaskill_evolve_framework_docs_superpowers_specs_2026_11_26_two_track_rollout_design_engineering_discipline [EXTRACTED 0.95]
- **軌道 2 L1 最小可跑原型元件組** — agents_skills_metaskill_evolve_framework_docs_superpowers_specs_2026_11_26_two_track_rollout_design_prototype_stack, agents_skills_metaskill_evolve_framework_docs_superpowers_specs_2026_11_26_two_track_rollout_design_sqlite_dag, agents_skills_metaskill_evolve_framework_docs_superpowers_specs_2026_11_26_two_track_rollout_design_frontier, agents_skills_metaskill_evolve_framework_docs_superpowers_specs_2026_11_26_two_track_rollout_design_synthetic_meta_failure, agents_skills_metaskill_evolve_framework_docs_superpowers_specs_2026_11_26_two_track_rollout_design_impl_path [EXTRACTED 0.92]
- **兩軌共用度量與視野歸一化流程** — 2026-11-28-adaptive-hop-evolution-design_metric_U, 2026-11-28-adaptive-hop-evolution-design_metric_delta_U, 2026-11-28-adaptive-hop-evolution-design_formula_2, 2026-11-28-adaptive-hop-evolution-design_formula_3, 2026-11-28-adaptive-hop-evolution-design_formula_4, 2026-11-28-adaptive-hop-evolution-design_formula_5, 2026-11-28-adaptive-hop-evolution-design_hop_efficiency [EXTRACTED 1.00]
- **演示工具逐條實作公式 (1)–(16)** — 2026-11-28-adaptive-hop-evolution-design_demo_tool, 2026-11-28-adaptive-hop-evolution-design_formula_1, 2026-11-28-adaptive-hop-evolution-design_formula_2, 2026-11-28-adaptive-hop-evolution-design_formula_3, 2026-11-28-adaptive-hop-evolution-design_formula_4, 2026-11-28-adaptive-hop-evolution-design_formula_5, 2026-11-28-adaptive-hop-evolution-design_formula_6, 2026-11-28-adaptive-hop-evolution-design_formula_7, 2026-11-28-adaptive-hop-evolution-design_formula_8, 2026-11-28-adaptive-hop-evolution-design_formula_9, 2026-11-28-adaptive-hop-evolution-design_formula_10, 2026-11-28-adaptive-hop-evolution-design_formula_11, 2026-11-28-adaptive-hop-evolution-design_formula_12a, 2026-11-28-adaptive-hop-evolution-design_formula_12b, 2026-11-28-adaptive-hop-evolution-design_formula_12c, 2026-11-28-adaptive-hop-evolution-design_formula_13, 2026-11-28-adaptive-hop-evolution-design_formula_14, 2026-11-28-adaptive-hop-evolution-design_formula_15, 2026-11-28-adaptive-hop-evolution-design_formula_16 [EXTRACTED 1.00]
- **三個目標應用情境共用同一控制器，只替換層語義** — 2026-11-28-adaptive-hop-evolution-design_scenario_video, 2026-11-28-adaptive-hop-evolution-design_scenario_3d, 2026-11-28-adaptive-hop-evolution-design_scenario_profile, 2026-11-28-adaptive-hop-evolution-design_editable_layers_L, 2026-11-28-adaptive-hop-evolution-design_transfer_metric [EXTRACTED 1.00]
- **O-HME 新增公式 (17)–(23) 共同構成完整機制** — docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_formula_17, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_formula_18, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_formula_19, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_formula_20, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_formula_21, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_formula_22, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_formula_23 [EXTRACTED 1.00]
- **負結果集群：共享統計未節省 hop、消融與降 F 皆不如 AHME** — docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_negative_result, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_first_success_hops, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_later_generation_slower, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_novelty_bonus_ablation, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_f05_f03, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_parent_state_resuming [EXTRACTED 1.00]
- **下一步六項讓比較公平** — docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_future_work, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_formula_18, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_parent_state_resuming, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_harder_case_sets, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_formula_21, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_hyperparam_calibration, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_safety_detector_missing, docs_superpowers_specs_2026_11_28_dgm_comparison_and_ohme_design_no_public_benchmark [EXTRACTED 1.00]

## Communities (13 total, 1 thin omitted)

### Community 0 - "O-HME 機制、archive 共享統計與負結果"
Cohesion: 0.12
Nodes (28): AHME 公式 (1)–(16)（O-HME 保留不改）, AHME 目標函數 (6), Archive A={b_i}（保留所有功能完整子代，含低分者）, 分支狀態 b=(s,m,h,τ) 與編輯痕跡 τ=(ℓ_0,…,ℓ_{k−1}), 類別 B 對照（cross-branch 與 k_max 等價、四格無鑑別力）, experiments/ahmc_demo.py（O-HME「archive 知曉」最小具體化）, DGM open-ended archive（保留所有世代、任何節點非零被選機率）, 診斷先驗 w(d,ℓ) (+20 more)

### Community 1 - "AHME 公式與 UCB 診斷路由"
Cohesion: 0.10
Nodes (24): LLM judge 診斷標籤 d_t ∈ L（只出診斷標籤，不進 U／ΔU）, 公式 (10)：ℓ_t = argmax_{ℓ∈L}[μ̂_ℓ + β·√(2 ln(t+1)/(n_ℓ+1))], 公式 (11)：V_t = max_{ℓ∈L}[μ̂_ℓ + β·√(2 ln(t+1)/(n_ℓ+1))], 公式 (12a)：V_t ≤ λ（沒有層值得再跳）, 公式 (12b)：U(b_t) ≥ 1 − ε_U（觸頂）, 公式 (12c)：t ≥ B 或成本用盡（預算耗盡）, 公式 (13)：h_t = clip(ceil(h₀/(1+V_t)), h_min, h_max), 公式 (14)：F(b)=η₁·U(b)+η₂·P̂_h(b)+η₃·N(b)，η=(1.0,0.5,0.25) 沿用論文 (+16 more)

### Community 2 - "DGM 比較與演算法差異"
Cohesion: 0.18
Nodes (19): 2026-11-28-adaptive-hop-evolution-design.md, AHME（本研究）, arXiv:2505.22954 v3（Darwin Gödel Machine）, arXiv:2607.05297, 剩餘視野 ρ、可變視野 h_t、預算 B/C（公式 (5)(12)(13)）, 演算法差異比較表（13 維度，附出處）, 設計：比較 DGM 與 AHME，並合成 O-HME（Open-ended Hop Meta-Evolution）, DGM（Darwin Gödel Machine，arXiv:2505.22954 v3） (+11 more)

### Community 3 - "六層語義、三情境與移轉度量"
Cohesion: 0.15
Nodes (16): 分支狀態 b = (s, m, h), 可編輯層級集合 L = { s, ψ, σ, α, π, ε }, |L| = 6, 固定 H 基線政策 π₀（永遠編輯 s），不人為截斷, 公式 (1)：b_{t+1} = 𝒯_{ℓ_t}( b_t ; τ_t ), 公式 (15)：K_D(δ) = min{ B : U_D(b_B) ≥ U*_D − δ }, 層 α（改動幅度，改變收斂／發散速度）, 層 ε（停止判據，改變平台期判定）, 層 π（層級路由，改變下一跳可選層集合） (+8 more)

### Community 4 - "軌道 2 原型與實驗驗證"
Cohesion: 0.27
Nodes (10): mock／proxy backbone, frozen Gemma-4 31B, /home/sam/metaskill-evolve-impl/, multi-seed 與誤差棒, Python + SQLite + pytest, safety 與收斂性評估, H 個後代摺成 synthetic meta-failure trace, loversky02/metaskill-evolve 第三方 $0 重現 (+2 more)

### Community 5 - "兩軌接點與 frontier 評分"
Cohesion: 0.24
Nodes (10): η／H 參數（H=2 為預設）, frontier 評分 η1U+η2P̂+η3N, 兩軌的接點, arXiv:2607.05297, N=1/(1+times_selected), H 與 η 的 sensitivity 分析, SKILL.md（6 招式、5 心智模型）, SQLite DAG（s,m,U,ΔU,tags,selection counter；lineage／inspiration 邊） (+2 more)

### Community 6 - "蒸餾效率與誠實報告"
Cohesion: 0.22
Nodes (9): Adaptive-Hop Meta-Evolution（AHME）— 自適應跳數演化演算法, 2026-11-28-dgm-comparison-and-ohme-design.md（比較 Darwin Gödel Machine arXiv:2505.22954 與 AHME）, 蒸餾應用（論文→skill，一跳=檢索一塊證據並寫入一節）, 蒸餾效率 ρ_t^distill（新增通過核對證據卡數／尚缺證據卡數+ε）, 公式 (16)：ρ_t^distill =（新增且通過核對的證據卡數）/（尚缺證據卡數+ε）, 如實報告負結果，不調參到好看為止；失敗 trace 必須保留, O-HME 最小版實測負結果（共享統計未節省 hop）, O-HME（新增公式 (17)–(23)） (+1 more)

### Community 7 - "安全守門與後續工作"
Cohesion: 0.22
Nodes (9): 公式 (23)：安全守門 selectable=False（保留但不參與 (18)）, 下一步（若要讓比較公平，共 6 項）, 更難的案例集（7–8 跳即觸頂使父代Resume成平凡解）, η₄, T, μ, m₀, r, θ_k 需校準（不編造來源）, 沒有公開 benchmark 數字（self-built / 3B CPU / 不可比對 DGM 或論文 Table 1）, 從父代 fixed 狀態繼續編輯（parent-state resuming）, 安全守門 (23) 只定義條件，沒有實作偵測器, 安全守門（失去可繼續編輯能力／診斷 trace 出現評測指標操弄） (+1 more)

### Community 8 - "軌道 1 工程紀律與停止"
Cohesion: 0.36
Nodes (8): deterministic checker 與 LLM judge 分工, 常規工程紀律（版本快照、ledger、獨立驗收批次）, FIDELITY 驗證記錄與限制清單, H4/H5 開卷問題, 演化框架自己（軌道 2 L3 消融）, 診斷→提議→套用→驗收→保留／丟棄→停止, 停止條件（框架沒有內建開關）, 軌道 1：日常 agent 不再打轉（技能線）

### Community 9 - "雙軌框架與方案選擇"
Cohesion: 0.40
Nodes (6): 三個 curated benchmark, 雙軌落地設計：MetaSkill-Evolve 蒸餾成果, 不換更大模型、不做 fine-tune, A 技能優先, B 演算法優先, C 雙軌並行（選定）

### Community 10 - "對照設計與元件歸因"
Cohesion: 0.50
Nodes (5): 獨立建構者審讀（5 題）, 乾淨的元件歸因（每次只動一個變因）, 2×2 全因子（cross-branch 開／關 × K_max 1／正常）, 四條件階梯（No-Skill → Static → Single-Level → Ours）, Single-Level 對照混淆

### Community 11 - "治理硬規則與技能紀律"
Cohesion: 0.67
Nodes (3): AGENTS.md 硬規則 1／2／3, audit-skill, writing-skills RED→GREEN→REFACTOR 與部署清單

## Ambiguous Edges - Review These
- `loversky02/metaskill-evolve 第三方 $0 重現` → `frozen Gemma-4 31B`  [AMBIGUOUS]
  .agents/skills/metaskill-evolve-framework/docs/superpowers/specs/2026-11-26-two-track-rollout-design.md · relation: conceptually_related_to
- `四條件階梯（No-Skill → Static → Single-Level → Ours）` → `三個 curated benchmark`  [AMBIGUOUS]
  .agents/skills/metaskill-evolve-framework/docs/superpowers/specs/2026-11-26-two-track-rollout-design.md · relation: conceptually_related_to
- `Archive 層級共享 UCB 統計（修復單 lineage 退化）` → `F=0.5／0.3 降低實驗仍較差、多樣性明顯上升`  [AMBIGUOUS]
  docs/superpowers/specs/2026-11-28-dgm-comparison-and-ohme-design.md · relation: conceptually_related_to
- `公式 (22)：目標函數 J = E[Σ_{t<τ} γ^t ρ_t] + μ·Diversity(A_T)` → `實測負結果：目前不能宣稱 O-HME 優於 AHME`  [AMBIGUOUS]
  docs/superpowers/specs/2026-11-28-dgm-comparison-and-ohme-design.md · relation: conceptually_related_to

## Knowledge Gaps
- **34 isolated node(s):** `H 個後代摺成 synthetic meta-failure trace`, `mock／proxy backbone`, `multi-seed 與誤差棒`, `frozen Gemma-4 31B`, `safety 與收斂性評估` (+29 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 34 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `公式 (10)：ℓ_t = argmax_{ℓ∈L}[μ̂_ℓ + β·√(2 ln(t+1)/(n_ℓ+1))]` connect `AHME 公式與 UCB 診斷路由` to `六層語義、三情境與移轉度量`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **What connects `H 個後代摺成 synthetic meta-failure trace`, `mock／proxy backbone`, `multi-seed 與誤差棒` to the rest of the system?**
  _34 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `O-HME 機制、archive 共享統計與負結果` be split into smaller, more focused modules?**
  _Cohesion score 0.12169312169312169 - nodes in this community are weakly interconnected._
- **Why does `可編輯層級集合 L = { s, ψ, σ, α, π, ε }, |L| = 6` connect `六層語義、三情境與移轉度量` to `AHME 公式與 UCB 診斷路由`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Should `AHME 公式與 UCB 診斷路由` be split into smaller, more focused modules?**
  _Cohesion score 0.10144927536231885 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `loversky02/metaskill-evolve 第三方 $0 重現` and `frozen Gemma-4 31B`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `四條件階梯（No-Skill → Static → Single-Level → Ours）` and `三個 curated benchmark`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._


## O-HME 新增公式索引 (17)–(23)

以下七條取自本圖節點標題，源自 `2026-11-28-dgm-comparison-and-ohme-design.md`；依設計文件標記為本研究擴充，非論文推導。

- 公式 (17)：痕跡新穎度 Δ_i = min_{j≠i} (1 − |τ_i∩τ_j|/|τ_i∪τ_j|)
- 公式 (18)：父代選擇 softmax[(η₁U_i+η₂P̂_i+η₃N_i+η₄Δ_i)/T]
- 公式 (19)：archive 層級共享 n_ℓ^A ← n_ℓ^A + Σ_i w(d_t^{(i)},ℓ)
- 公式 (20)：archive 層級共享 μ̂_ℓ^A 更新
- 公式 (21)：分層評估 m_k=m₀·r^k，promote iff U_{m_k}≥θ_k
- 公式 (22)：目標函數 J = E[Σ_{t<τ} γ^t ρ_t] + μ·Diversity(A_T)
- 公式 (23)：安全守門 selectable=False（保留但不參與 (18)）

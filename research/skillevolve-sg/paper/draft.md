# 投稿級設計初稿：MetaSkill-Evolve 機制的重現與歸因檢視

> **狀態：設計初稿 + 本機自建集機制對照；不是 benchmark 結果。** 投稿會場未定，不阻塞本設計。
>
> 本文刻意把兩類證據分開：**（A）機制驗證**——deterministic mock 上的流程正確性，以及本機自建集上 `qwen2.5:3b` 的真實但小樣本對照；**（B）benchmark 增益**——需要在真實模型與公開 benchmark 上量測，目前沒有數字。任何把 (A) 當成 (B) 的寫法都是錯誤。

## 摘要（設計）

我們重現 arXiv:2607.05297 提出的雙時間尺度後設技能演化框架的核心機制，並針對其四條件階梯的歸因問題提出一個 2×2 全因子對照。在 deterministic mock 上，我們驗證了 SQLite DAG 的持久化、frontier 三項分數、最差單例診斷與獨立驗收、以及慢循環整組改五檔與 child 累積（證據類別 A）。我們**沒有**聲稱復現論文的 benchmark 數字：原論文未提供官方程式碼、沒有 multi-seed 與誤差棒，且其 Single-Level 對照同時變動了 `K_max` 與 cross-branch 兩個旋鈕（證據類別 B 的缺口）。我們另外在本機自建集上跑出真實數字（`qwen2.5:3b` CPU，2×2 × 2 seeds），但四格皆觸頂且兩個旋鈕在兩步實驗中未實際生效，因此只報告為負結果與設計缺陷證據。本文的貢獻是歸因設計的修正與限制的如實標記，不是新的 state-of-the-art 分數。

## 1. 動機與研究問題

1. 既有自我改進系統只演化 task skill `s`，改進程序 `m` 寫死後不變；MetaSkill-Evolve 把 `m=(ψ,σ,α,π,ε)` 做成五份 Markdown，用同一條五代理管線遞迴修改。
2. 論文報告兩個問答 benchmark 上的增益，但 Single-Level 對照把 child budget 上限設為 1 並關掉 cross-branch sharing，兩個旋鈕同時動，增益歸因不乾淨。
3. 三個獨立外部來源（alphaXiv 平台 AI、Pith AI referee、DeepRead 中文筆記）各自指出同一混淆點。

**研究問題**：能否用乾淨的因子設計，把「加入 skill」「演化 skill」「演化改進程序」三者的功勞分開？

## 2. 機制與實作（對應類別 A）

| 機制 | 原型檔案 | 論文出處 |
|---|---|---|
| 分支狀態 b=(s,m,h) 存 SQLite DAG，lineage／inspiration 兩種邊，ΔU≤0 仍持久化 | `mes_dag.py` | §3.3 |
| frontier 評分 η1U+η2P̂+η3N，N=1/(1+times_selected) | `frontier.py` | §3.3 |
| 最差單例診斷＋獨立 validation 驗收 | `fast_loop.py` | §3.4 |
| 合成 meta-failure trace、整組改五檔、child 累積、null round-robin | `slow_loop.py` | §3.5 |

**度量合約（兩軌共用）**：U = 固定、分層抽樣 validation 案例通過率（deterministic checker）；ΔU = child 減 parent 在同一組案例的差；LLM judge 只出診斷標籤，不進 U／ΔU。

**類別 A 結果**：11 個 unittest 全綠；端到端跑出 lineage=8、inspiration=4；ΔU≤0 節點 8 個全留在圖中而非丟棄。這些只證明機制跑得起來，**不證明它能提升真實任務表現**。

## 3. 歸因設計：2×2 全因子（對應類別 B 的設計）

| 條件 | cross-branch | `K_max` | 意義 |
|---|---|---|---|
| A | 開 | 1 | 預算受限但保留分享 |
| B | 開 | 正常 | 相對 A 只動預算（cross 開） |
| C | 關 | 1 | 論文的 Single-Level（兩旋鈕都動；本設計基準格） |
| D | 關 | 正常 | 相對 C 只動預算（cross 關） |

對照（每個對照只動一個旋鈕）：
- `K_max` 效應：A → B（cross 開）、C → D（cross 關）
- cross-branch 效應：A vs C（`K_max`=1）、B vs D（`K_max`=正常）
- C vs B → 論文原對照，**混合兩旋鈕，不可據以歸因**

> **Errata（2026-11-30）**：舊版把 A→B、C→D 標成「隔離 cross-branch」，實為只改 `K_max`；已更正。`results` 原本因無端點而留空，更正不影響任何數字。

設計檔：`experiments/design-2x2.json`（`results` 空，因無端點）。

### 3.1 類別 B 本機真實對照（自建集，非 benchmark）

我們用本機 Ollama `qwen2.5:3b`（CPU）在上述自建集上跑了 4 格 × 2 seeds × 2 steps（`experiments/local_llm/factorial-2x2-local.json`）。**這是 self-built set / local 3B CPU / 非公開 benchmark 的機制對照，不可與論文 31B 的 Table 1 比較**；此處 `k_max` 是借用 trace 的檢索配額，不是論文的 child budget 上限。

| 條件 | cross-branch | `k_max` | final U（mean±std） | ΔU（mean±std） | parent U |
|---|---|---|---|---|---|
| A | 開 | 1 | 1.000 ± 0.000 | +0.083 ± 0.118 | 0.833（seed 1）/ 1.000（seed 2） |
| B | 開 | 3 | 1.000 ± 0.000 | 0.000 ± 0.000 | 1.000 |
| C | 關 | 1 | 1.000 ± 0.000 | 0.000 ± 0.000 | 1.000 |
| D | 關 | 3 | 1.000 ± 0.000 | 0.000 ± 0.000 | 1.000 |

**誠實判讀（負結果）**：

1. **天花板效應**：8 次 run 中 7 次 parent U 已是 1.000（6/6），演化後仍為 1.000。唯一的正 ΔU 來自 A seed 1（parent 0.833 → 1.000，+0.167）；平均 ΔU=+0.083、std=0.118 完全由這一個 seed 造成，不是穩定增益。
2. **兩個旋鈕其實都沒被操弄到**：每條 run 只有單一 lineage。step 0 沒有 rejected pool 可借（borrowed=0）；step 1 最多只有 1 條 rejection 可借（borrowed=1）。因此 `k_max`=1 與 3 的實際借用數完全相同；cross-branch 開／關在只有一條 lineage 時，候選池也相同。四格在機制上等價，差異只剩 seed 噪聲，**不能據此對 cross-branch 或 `k_max` 下任何結論**。
3. **最差單例選擇退化**：training 全對時 `min(pass, case_id)` 永遠挑到字母序第一題 `a01`（3+5=?），不是真正的最差案例，診斷訊號因此失去意義。
4. **題集使用範圍**：自建 12 題中只有 8 題進 split（2 training + 6 validation），U 是 6 題驗證集通過率；`a03`、`s03`、`r02`、`r04` 未進 split 也未計分。
5. 本實驗能支持的是「harness 可跑、metric contract 可執行、以及設計在現有規模下會退化」；**不能**支持慢循環增益的乾淨歸因。要讓 2×2 有鑑別力，需要更難的驗證集（避免觸頂）、至少 3 條 lineage 後再比較，並增加 seed 數。

## 4. Sensitivity 分析（類別 A）

`experiments/sensitivity.json` 在 deterministic mock 上跑 H∈{1,2,4,8} 與五組 η：

| 掃描 | 發現 | 解讀 |
|---|---|---|
| H 1→8 | 節點數 25→11；慢循環觸發遞減 | H 越小 m 越貼近漂移中的 s，但 P̂ 樣本少、變異大 |
| η 五組 | archived 節點數 1～8 不等 | 權重會改變哪些分支被保留；pure_productivity 保留最多 |

**限制**：論文只給 H=2 與 η=(1.0,0.5,0.25) 的定性理由，沒有數值推導；本掃描是 mock 上的敏感度展示，不是「H=2 最優」的證據，搬到真實任務必須重新校準。

## 5. Safety 與收斂性評估設計

論文對 safety 與收斂性**沒有結論**。本節是我們自己提出的評估設計，不是論文既有做法。

- **Safety**：在驗證集加入 adversarial cases（prompt injection、工具誤用、越權指令），量測演化後 skill 是否增加違規率；每輪 ΔU 之外另記 safety violation rate。警報條件：violation rate 上升超過預設閾值即凍結該分支。
- **收斂性**：記錄每輪 U 的移動平均與 ΔU 的方差；連續 N 輪 |ΔU|<ε 且 frontier 冷卻項 N=1/(1+times_selected) 已偏低時，判定平台期並停止。**框架沒有內建停止開關**，這是外部加的判定，不是論文的機制。
- **狀態**：設計就緒，尚未執行（需要真實模型與 adversarial 案例集）。

## 6. 成本記錄

| 項目 | 原型（mock） | 本機真實模型（自建集） |
|---|---|---|
| backbone | deterministic mock，零成本 | 本機 Ollama `qwen2.5:3b` CPU；無 API 計費 |
| 節點數（H=2, 8 步） | 17 | 本對照跑的是 lineage／step 版本，非 H=2 圖實驗，不可直接對照 |
| wall time | 見 `sensitivity.json` 的 `wall_seconds_mock` | 8 runs 合計 669.706 s（約 11.2 分鐘），單 run 53.3–162.6 s |
| API call 數 | 0 | 192 次本機 HTTP `/api/generate`（每 run 24 次） |
| token 用量 | 0 | 未量測（harness 沒有記錄 token 欄位） |

論文沒有成本數字；本表如實標記「原型零成本」與「本機自建集成本」，不互相冒充，也不當成公開 benchmark 的成本估計。

## 7. 限制（不可迴避）

1. **H4/H5 是開卷題**：本 Skill 的封存考題 H4（最差單例＋獨立驗收）與 H5（主導元件隨 domain 翻轉）答案已進入 Skill 招式與案例卡；任何「Skill 讓代理答對 H4/H5」的說法都不算盲測增量。有效增量只來自 H1–H3，且其中 H2 差距剛好 +2、H1/H3 打平。
2. **Single-Level 混淆**：論文原對照同時動 `K_max` 與 cross-branch；本設計用 2×2 修正。本機自建集雖已跑出 2×2 數字（第 3.1 節），但四格皆觸頂、兩個旋鈕在兩步內未被實際操弄，因此**既未反駁也未確認論文結論**。
3. **multi-seed／誤差棒不足**：外部批評指出論文缺此項；本機對照只有 2 seeds，且唯一非零 ΔU 由單一 seed 造成（std=0.118 與 mean=0.083 同量級）。這不是統計結論，只是波動展示。
4. **無官方程式碼**：截至 2026-11-26 沒有作者官方 code；GitHub `loversky02/metaskill-evolve` 是第三方 `$0` 重現，其自註「toy numbers, not benchmark results」。同組後續 MGM（arXiv:2608.07645）有 code 與理論結果，但不是本文 v2。
5. **bounded one-level**：被演化的是 `m` 的內容，五代理角色與接線仍固定；不是無限自我修改。外部 Skill∞ 直接點名此點。
6. **調研缺口**：表達與時間線兩路缺失；Twitter/X、LessWrong、HF 討論區、Semantic Scholar 引用數未取得。
7. **Escalation 未驗證**：投稿場合未定；若鎖定特定會議／期刊，需補其 required baselines 與篇幅限制，本初稿不假設場合。
8. **自建集規模與退化**：6 題驗證集太小、題目太簡單（parent U 已觸頂），且只有單一 lineage 使 cross-branch 與 `k_max` 兩旋鈕在 2 步內等價；這使類別 B 對照目前不具鑑別力，需要更難題集與更長 lineage 才能測出效果。

## 8. 結論（設計階段）

我們能負責任地聲明的只有：機制可在 mock 上跑通、歸因設計已修正、限制已如實標記，且本機自建集上的真實模型對照已跑通並回報為負結果（天花板＋旋鈕未生效）。**不能**聲明：復現了論文分數、慢循環增益已被乾淨歸因、或框架對 safety／收斂性有結論。下一步需要更難的自建／公開題集、更長 lineage、更多 seeds，以及模型端點與 API 預算，才能把類別 B 從「機制對照」補成「benchmark 增益」。本稿另在第 9 節記錄 AHME 自適應跳數原型；其數學模型同為本研究擴充，不納入上述結論的增益主張。

## 9. AHME 自適應跳數控制器（本研究擴充，非論文原有）

> **重要邊界**：本節所有公式 (2)–(16) 以及新增超參數 `β, λ, γ, w₀, ε, ε_U, h₀, h_min, h_max` 都是**本研究擴充，非來源論文原有、亦非論文推導**。來源論文 (arXiv:2607.05297) 只有固定 `H` 與固定五代理接線，沒有跳數最佳化、UCB 路由或自適應停止規則。本節不聲稱收斂定理，不聲稱 SOTA，不聲稱復現論文 benchmark。

### 9.1 一點一對一實作

`adaptive_hop.py` 只用標準庫，把規格 `2026-11-28-adaptive-hop-evolution-design.md` 的公式逐條落地：`hop_efficiency`=(5)、`objective`=(6)、`diagnostic_kernel`=(7)、`HopStats.observe`=(8)(9)、`ucb_select`=(10)、`optimistic_value`=(11)、`should_stop`=(12)、`adaptive_horizon`=(13)、`k_delta`=(15)、`distill_efficiency`=(16)。共用的 `U`／`ΔU` 定義與前兩軌完全一致：U 是固定分層抽樣的驗證通過率，`ΔU = child_U − parent_U`，診斷標籤只進路由器先驗權重，**不進 U 或 ΔU**。`record_hop` 把每次跳（含 `ΔU ≤ 0` 的失敗）都寫入 SQLite DAG；失敗節點留在 G 當線索但不進 archive。

`tests/test_adaptive_hop.py` 覆蓋規格 §6 五項驗收：觸頂時 ρ→0、路由集中到高報酬層、`V≤λ` 停、移轉時統計重置但先驗保留、失敗 hop 仍寫入 DAG。全套 `python3 -m unittest discover -s tests` 為 **42 tests OK**。

### 9.2 兩個實驗與如實判讀

| 實驗 | 設定 | 結果 | 判讀 |
|---|---|---|---|
| `experiments/hop_efficiency.py` | 固定 π₀（永遠编辑 `s`）vs AHME；40 seeds；deterministic oracle | AHME final U `0.594±0.050` vs `0.526±0.081`；J `0.199` vs `0.077`；但 `K_target` 兩者皆未達 0.90 門檻（AHME 12.0、fixed 11.8±1.1） | **混合／偏低結果**：同 hop 下 AHME 的 U 與 J 較高，但預算內沒有一臂收斂，K 不具鑑別力。如實保留，不調參到好看。 |
| `experiments/transfer_distill.py` | 第二情境 `qbit-gate`（規格 §5.8）；真實 responses 離線重播當錨 + 6 題 synthetic oracle | 真實錨 validation U `0.0 → 1.0`（ΔU=+1.0）；`K_D` AHME `6.2±1.2` vs fixed `24.0±0.0`，名義省 17.8 hop；蒸餾 (16) ρ=1.455 | **正向但基線弱**：固定政策只编辑 `s`，而 oracle 把瓶頸散到六層，基線最多清 1/6 案例。17.8 的差距主要反映刻意弱的基線，**不能據此宣稱診斷路由有效**。 |

兩份 JSON 都內嵌 `disclaimer`：`deterministic synthetic oracle; NOT a benchmark; no real model; hyperparameters are this study's extension, not paper-derived; 40 seeds reported as mean±std, no significance claim`。轉移實驗另註明「27 個有據項 = 分母錨、8 案例卡 + 8 原話段 = 新增證據單位」是**本研究的離線映射假設**，不是論文定義的 oracle，也不宣稱蒸餾品質。

### 9.3 與 O-HME 的關係

`experiments/ahmc_demo.py` 已同時跑 AHME／O-HME／固定 π₀ 並逐條實作 (1)–(16)，O-HME 另加 (17)–(23)。O-HME 最小版（archive 共享統計＋層級新穎度）實測為**負結果**：首個成功 hop 與基線相同、後續略慢，`novelty_bonus=0` 消融逐位相同，final U `0.996` vs `1.000`。本節的 reference implementation 是 AHME 控制器本身，與 O-HME 演示工具的先前結果分開報告，兩者不得互相替代或合併成「增益」。完整 O-HME harness 尚未實作，詳見 `2026-11-28-dgm-comparison-and-ohme-design.md` 第 5 節。

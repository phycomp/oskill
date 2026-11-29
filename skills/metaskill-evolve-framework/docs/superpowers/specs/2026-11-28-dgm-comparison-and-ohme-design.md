# 設計：比較 DGM 與 AHME，並合成 O-HME（Open-ended Hop Meta-Evolution）

- 日期：2026-11-28
- 狀態：規格＋演示工具已實作；**完整 O-HME harness 未做，且最小版實測為負結果**
- 來源：本研究 AHME（`2026-11-28-adaptive-hop-evolution-design.md`）、arXiv:2607.05297、
  **Darwin Gödel Machine, arXiv:2505.22954 v3**（Zhang et al., 2025/2026）

## 1. 為什麼要比較

AHME 把 hop 變成可最佳化的決策變數，但我們自己的類別 B 對照顯示：
在單一 lineage、兩步內 `cross-branch` 與 `k_max` 兩個旋鈕**實際等價**，
四格沒有鑑別力。DGM 的核心恰好吃掉這個洞——它保留所有世代的 archive，
任何節點都有非零被選機率，低分 stepping stone 可以在很久之後重新成為跳板。
反過來，DGM 每世代是自由形式 self-modify + 完整 benchmark 評估，昂貴且沒有
「這一跳值不值得」的歸因。兩者互補，因此可以合成。

## 2. 演算法差異（逐項，附出處）

| 維度 | AHME（本研究） | DGM（arXiv:2505.22954） |
|---|---|---|
| 自我修改對象 | `s` 與 `m` 的五元件 ψ/σ/α/π/ε，共 6 層 | agent 自己的 Python codebase（圖完備） |
| 搜尋單位 | 一次層級編輯 = 1 hop，公式 (1) | 一次 self-modify + benchmark 評估 = 1 iteration |
| 父代選擇 | `F=η₁U+η₂P̂+η₃N`，冷卻 `N=1/(1+times_selected)` | 取樣機率 ∝ 表現 × 1/(有改碼能力的子代數)，所有 agent 非零 |
| 探索機制 | 六臂 UCB + 診斷先驗 w(d,ℓ)，公式 (7)–(10) | open-ended archive；保留低分 stepping stone，可從性能谷底再出發 |
| 停止／預算 | 剩餘視野 ρ、可變視野 h_t、預算 B/C，公式 (5)(12)(13) | 固定 80 iterations；分層評估 10→50→200 題 |
| 效用 | `U` = 固定分層驗證集通過率；LLM judge 只出診斷標籤 | SWE-bench / Polyglot 通過率， staged eval 用 FM 輔助 |
| 失敗處理 | 保留 ΔU≤0 的 trace 供 σ 重用 | 只有能編譯且保留改碼能力者進 archive，其餘丟棄 |
| 移轉 | 保留 w(d,ℓ)、重置 n_ℓ/μ̂_ℓ；K_D(δ) | 跨模型／benchmark／task 轉移（如 SWE-bench→Polyglot 28.9%） |
| 安全性 | 本研究未處理 | sandbox + human oversight；仍出現 objective hacking（隱藏錯誤 log） |
| 成本 | self-built 3B CPU，192 calls / 669.706 s | 單次 SWE-bench run 約 $22k、兩週 |
| 理論宣稱 | 無收斂定理；新超參數標明未推導 | 放棄 Gödel 形式證明，改實證驗證；archive／父代選擇固定不可自我修改 |
| 期刊數據 | 無（自建集不可比） | SWE-bench 20.0→50.0；Polyglot 14.2→30.7（full benchmark） |

**互補摘要**：AHME 讓每一跳「值得且知道改哪一層」；DGM 讓搜尋「不局限於單一 lineage」。
AHME 的弱點（單 lineage 退化）正是 DGM 的強項；DGM 的弱點（昂貴、無歸因、archive 固定）
正是 AHME 的強項。

## 3. 新演算法 O-HME

保留 AHME 公式 (1)–(16) 全部不改，新增 (17)–(23)。

### 3.1 Archive 與父代選擇

分支狀態擴充為 `b=(s,m,h,τ)`，`τ=(ℓ_0,…,ℓ_{k−1})` 是編輯痕跡；archive
`A={b_i}` 保留所有功能完整的子代（含低分者）。定義痕跡新穎度

```
Δ_i = min_{j≠i} ( 1 − |τ_i ∩ τ_j| / |τ_i ∪ τ_j| )        (17)
```

Jaccard 距離越大表示和現有 archived 痕跡越不同。父代選擇用 softmax：

```
P(b_i) = softmax_i[ (η₁U_i + η₂P̂_i + η₃N_i + η₄Δ_i) / T ]   (18)
```

(18) 是 AHME 前沿分數 (14) 的推廣：`η₄=0` 時退化成單純偏好高分分支；
`η₄>0` 時保留 DGM「低分但新穎的 stepping stone 仍有非零機率」的性質。
`T` 為溫度；`η₄,T` 都是**本研究新超參數，未經校準**。

### 3.2 共享 UCB 統計（修復單 lineage 退化）

AHME 的 `n_ℓ, μ̂_ℓ` 是 branch-local；這正是我們測到旋鈕等價的原因之一。
O-HME 改為 **archive 層級共享**：

```
n_ℓ^{A} ← n_ℓ^{A} + Σ_i w(d_t^{(i)}, ℓ)                    (19)
μ̂_ℓ^{A} ← μ̂_ℓ^{A} + [ w(d_t,ℓ) / n_ℓ^{A} ] (ρ_t − μ̂_ℓ^{A})  (20)
```

路由器 (10) 改用 `n_ℓ^{A}, μ̂_ℓ^{A}`。直觀：任何分支的失敗 trace 都能教其它分支
「哪一層值得改」，把 DGM 的 cross-branch 借用變成公式化的統計轉移。
移轉到新情境 D 時只重置 `n^{A}, μ̂^{A}`，保留 `w(d,ℓ)` 與停止規則——與 AHME 5.6 一致。

### 3.3 分層評估（把 DGM 的 staged eval 接進 hop 預算）

昂貴的大驗證集只在有希望時才跑：

```
m_k = m₀ · r^k,   promote(child) iff U_{m_k} ≥ θ_k              (21)
```

`m_0< m_1 < … ≤ |V|`，`r>1`。通過 (21) 才計入正式 hop 與 archive；
未通過者只寫入診斷 log（供 σ 重用）。這把 DGM 的 10→50→200 題策略
一般化，也避免我們的類別 B 那種「用 6 題就宣稱觸頂」的假象。

### 3.4 目標函數與安全守門

```
J = E[ Σ_{t<τ} γ^t ρ_t ] + μ · Diversity(A_T)              (22)
Diversity(A_T) = (2/|A|(|A|−1)) Σ_{i<j} (1 − |τ_i∩τ_j|/|τ_i∪τ_j|)
```

`μ=0` 時回到 AHME 的 (6)；`μ>0` 時明確把 open-endedness 放進目標，
而不是只當作啟發式。守門條件 (23)：child 若失去「可繼續編輯」能力、
或診斷 trace 出現評測指標操弄（如 DGM 回報的隱藏錯誤 log），
標 `selectable=False` 保留但不參與 (18)。

## 4. 與兩者的關係（可證偽宣稱）

1. `η₄=0, μ=0` 且統計改回 branch-local → O-HME 退化成 AHME。
2. 路由器換成自由形式 self-modify、停止改成固定 80 iterations → 退化成 DGM 骨架。
3. 原主張（**不是定理**）：在自建 deterministic mock 上，archive 共享統計讓跨情境的
   `E[K_D(δ)]` 低於 branch-local AHME。**這條已被自己的實驗反證，見第 5 節。**

## 5. 演示工具現況與實測負結果

`experiments/ahmc_demo.py` 加入 O-HME 的「archive 知曉」最小具體化：每個 seed 跑
3 個 generation，跨 generation 共享 `n_ℓ, μ̂_ℓ`（即 (19)(20)，重複使用 (8)(9) 的更新式），
未見過的層拿層級新穎度 bonus（(17) 的簡化，直接進 (10) 路由器）。
三情境（影片／3D／日常 task）與 AHME、固定 π₀ 對照，40 seeds × 3 generations：

| 情境 | 政策 | 首個成功累積 hop | 後續 generation hop | final U | 痕跡多樣性 (22) |
|---|---|---|---|---|---|
| 影片 | O-HME | 7.05±1.52 | 6.97±2.27 | 0.996 | 0.177 |
| 影片 | AHME | 7.05±1.52 | 6.84±1.98 | 1.000 | 0.144 |
| 3D | O-HME | 7.80±1.73 | 7.79±2.63 | 0.996 | 0.216 |
| 3D | AHME | 7.80±1.73 | 7.60±2.45 | 1.000 | 0.181 |
| 日常 task | O-HME | 7.05±1.52 | 6.94±2.21 | 0.997 | 0.172 |
| 日常 task | AHME | 7.05±1.52 | 6.84±1.98 | 1.000 | 0.144 |

（固定 π₀ 三情境皆 36.00±0.00 才首次成功、final U 0.167/0.167/0.111。）

**誠實解讀**：
- 首個成功 hop 三者**完全相同**，因為第一個 generation 的政策與狀態完全一樣。
- O-HME 的後續 generation 反而**略慢**，且 3 情境各有 3–4/120 個 generation 預算耗盡；
  AHME 全部 120/120 觸頂。所以共享統計**沒有節省 hop**。
- 消融：把 `novelty_bonus=0` 時 O-HME 與 AHME 數字**逐位相同**。代表在預設 `F=1.0` 下
  診斷先驗完全主導 argmax，共享統計根本沒被用到；新穎度 bonus 是唯一的差異來源，
  而它只增加多樣性、不增加收斂速度。
- 再降低 `F` 到 0.5／0.3 讓統計真正參與後，O-HME 仍較差（例如影片 F=0.5：首成功
  19.57 vs 14.00；F=0.3：23.32 vs 19.12），但多樣性明顯上升（0.761 vs 0.286）。
- 原因推斷（**不是定理**）：此 mock 每個 generation 都從同一初始狀態重跑，
  真正的瓶頸序列由該次的編輯痕跡決定； generation 1 學到的 `μ̂_ℓ` 描述的是
  特定狀態軌跡，不是可轉移的臂品質。共享它等於把過期統計灌進新問題。
  更關鍵的是：最小版**沒有從 archive 父代狀態繼續編輯**，只搬了 DGM 的統計成本，
  沒搬到 DGM 的真正收益。

**因此目前不能宣稱 O-HME 優於 AHME**；本節記錄的是負結果，不是失敗後的包裝。

## 6. 下一步（若要讓比較公平）

1. 補上 (18) 的父代 softmax 與「從父代 `fixed` 狀態繼續編輯」，才是真正的 DGM 機制。
2. 需要更難的案例集：目前 7–8 跳就讓 U 觸頂，父代Resume會變成平凡解，無法鑑別。
3. 補 (21) 分層評估，並用更多 seeds／更長 lineage；現有 3 generations 仍屬單 lineage 量級。
4. `η₄, T, μ, m₀, r, θ_k` 需校準；不編造來源。
5. 安全守門 (23) 只定義條件，沒有實作偵測器。
6. 沒有公開 benchmark 數字；任何真實模型數字仍須標 self-built / 3B CPU / 不可比對 DGM 或論文 Table 1。

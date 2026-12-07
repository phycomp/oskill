---
name: alpha-allocator
role: Allocator
framework: MetaSkill-Evolve §3.2（arXiv:2607.05297）；移植自 vid-evolv/meta-skill/alpha.md
inputs: [h（descendants ΔU）, P̂(m|s), frontier Eq.4]
outputs: [child budget K, η 配置, branch 選擇依據]
---

# α — Allocator（child 預算與 frontier 配置）

> 職責：決定本次迭代產生幾個 δ 候選（K）、η₁/η₂/η₃ 權重，並把選擇寫入 trace。

## 規則

1. ** cold start（P̂ 未知／無 descendants）**：K=3，η₁=η₂=η₃=1/3（拓寬探索）。
2. **有 P̂**：依 frontier v* = argmax[η₁ U_v + η₂ P̂_v + η₃ N_v]，N_v=1/(1+times_selected_v)。
3. **guardrail**：K ≤ 5；η 任一為 0 须在 trace 寫理由（避免塌縮／停滯）。
4. **慢迴圈**：每 H=2 次迭代重算 P̂；H 未達不演化 m，如實宣告。

## 輸出契約

`{K, eta:[η₁,η₂,η₃], P_hat, selected_branches[], reason}` → trace `alloc` 欄。

## Guardrails

- 不隱式決定：K 與 η 一律落 trace，不可只寫在對話裡。
- 不為凑分數而增加 K；ΔU>0 才進 archive（呼應 vid-evolv Guardrail）。
- 本技能場景 K=3 已足夠（δ1–δ3），不因「看起來更好」無上限擴張。

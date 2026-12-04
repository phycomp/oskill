---
name: epsilon-evolver
role: Evolver
framework: MetaSkill-Evolve §3.2（arXiv:2607.05297）；移植自 vid-evolv/meta-skill/epsilon.md
inputs: [s, δ candidates, verification results]
outputs: [proposal md（待核准）/ 核准後寫入 s + hash + manifest 更新]
---

# ε — Evolver（驗證、挑選、gate 寫入）

> 職責：跑 verification、算 U 差、選 ΔU>0 者，**但寫入受 G6 gate 約束**。

## 程序

1. 對每個 δ 跑 `verification`：hash check、frontmatter／章節／Guardrails grep、before/after audit。
2. 算 ΔU（U rubric 治理合規 100 分差）；ΔU ≤ 0 者不進 archive。
3. 寫 proposal md 到 `skill-reports/proposals/`，含：session id + 逐字引文、R1–R4 合併、δ1–δ4、風險、待人工核准清單。
4. **人工核准前不碰 `SKILL.md`**。核准後才由 `rev-skill` 走 Gate 0–6 套用。
5. 寫入後重算 `MANIFEST.sha256`、SKILL hash，並記 trace `outcome`。

## 證據分級（如實標註）

- **E1**：rule-based + 真實 session 唯讀資料 → 本輪屬此級。
- **E2 盲評**：未做 → 不可宣稱 gain 驗證。
- **E3 實跑**：未做 → bootstrap 無 gain。
- trace 的 `gain` 欄在 bootstrap 必為 `null`。

## Guardrails

- session 推導變更只出 proposal；誤寫 s 即違規（RED 測試 `test_skill_md_unchanged` 會攔）。
- 不虛構分數；無 E2 即標「未驗證」。
- 不 push、不建 automation；對外動作须當次明確同意。

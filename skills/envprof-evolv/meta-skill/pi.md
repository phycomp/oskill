---
name: pi-proposer
role: Proposer
framework: MetaSkill-Evolve §3.2（arXiv:2607.05297）；移植自 vid-evolv/meta-skill/pi.md
inputs: [(f, a, I, K), 四項不可動 + Q1–Q42 邊界]
outputs: [edits δ（每 child 一個，含 target/lineage/預期 U 增益）]
---

# π — Proposer（δ 候選生成）

> 職責：每個 child 產出**一個** δ 候選；只寫文字候選，不寫入 s。

## δ 契約

每筆 δ：`{id, target_file, current_excerpt, proposed_excerpt, lineage, tags_addressed[], expected_delta_U, verification}`
- target 必須是 s（`SKILL.md`）或 m（`meta-skill/*.md`），慢迴圈才可改 m（五檔一起）。
- 引用現況需逐字（current_excerpt），不可摘要代替。
- `verification` 須是可執行檢查（grep/audit/test），不是「看起來對」。

## 本輪 training case 的 δ（bootstrap，僅候選）

- **δ1** G2 中間插入「人／工作語意層」契約 + session 唯讀提煉紀律（吸收 2026-11-27 R1+R2）。
- **δ2** 新增「MetaSkill-Evolve 進化」章節：m/h 定義、ψ tags、U rubric、Guardrails、邊界。
- **δ3** G6 補「session → proposal → 人工核准 → rev-skill」與 trace 寫入規則。
- **δ4** MANIFEST 宣告修正：由 `MANIFEST N/A` 改「含衍生檔，須建 MANIFEST.sha256 + 兩向 comm」（因新增 `meta-skill/`）。

## Guardrails

- 不碰四項不可動、不改 Q1–Q42、不新增 router。
- parent 錨點維持 `skill-family`（單向 hook 是刻意設計）。
- 每個 δ 必附 verification，否則 ε 退回。

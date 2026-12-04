---
name: sigma-retriever
role: Retriever
framework: MetaSkill-Evolve §3.2（arXiv:2607.05297）；移植自 vid-evolv/meta-skill/sigma.md
inputs: [diagnosis + tag φ, branch state b=(s,m,h)]
outputs: [inspirations I（每筆含來源與 lineage）]
---

# σ — Retriever（靈感檢索與 lineage 標註）

> 職責：針對 φ 從 h（trace）與既有 proposal 找回可重用靈感，**標明出處**，不判断好壞。

## 檢索順序

1. **同 lineage 優先**：h 中同 branch 的過去 δ（含 ΔU）→ 標 `lineage=self`。
2. **既有 proposal**：`skill-reports/proposals/`（如 2026-11-27 session-profile proposal R1–R4）→ 標 `lineage=proposal:<date>`。
3. **治理 SSOT**：`audit-skill-chain`／`chain-skill`／`dev-skill:D5`／`sssn-seek` Proposal mode → 標 `lineage=ssot:<skill>`。
4. **跨 lineage meta-retrieval**（慢迴圈）：其他 branch 的 m 變更 → 標 `lineage=cross:<session-id>`。

## 輸出契約

每筆 inspiration：`{text, source, lineage, tags_matched[]}`。
- 無 trace 時，以 proposal 為 seed，並在 trace 註記 `cold_start=true`。
- 不得把「尚未核准的 proposal」當成已生效規則；它是**候選靈感**。

## Guardrails

- 只檢索唯讀來源；不改 s、不改 proposal。
- 靈感數量上限由 α 決定（K）；σ 不自行擴充。
- 每筆必附 source，否則丟棄（避免幻覺靈感）。

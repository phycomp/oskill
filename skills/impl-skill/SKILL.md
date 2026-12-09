---
name: impl-skill
description: Use when sedimenting or implementing a reusable skill from completed work, conversation learnings, or local workflows, especially to turn ad-hoc fixes into a documented ~/.agents/skills entry with scripts/references and a clear trigger-only description. 已完成 本機 清除 觸發 描述
---

# Impl-Skill (技能沉澱實作)

## Overview
`impl-skill` is the practical, default workflow for turning real work into a reusable skill in this environment. It keeps the core `writing-skills` principle (ground the skill in observed failures/gaps and make it discoverable) but optimizes for fast, evidence-based sedimentation from actual sessions.

**Core rule:** Do not document hypotheticals. Capture what was actually needed: paths, commands, decisions, pitfalls, and verification steps observed in use.

## When to Use
- After solving a non-obvious setup/debug/workflow you will likely repeat
- When a user asks to 「沉澱/整理/封裝」a process into a skill
- When an ad-hoc answer should become a stable, discoverable `SKILL.md` (+ scripts/references if needed)
- When updating an existing skill based on new evidence

**When NOT to use:** one-off facts, secrets/credentials, purely project-local conventions (put in project docs), or trivial steps already obvious from standard docs.

## Workflow (Default)

### 1) Baseline & Evidence (RED-lite)
- Identify the **baseline gap**: what was missing/confusing without the skill (e.g. missing CLI entry, wrong file loaded, conversion required, env/WSL vs native differences).
- Collect concrete evidence from the session: file paths, configs, commands run, errors, and verified outcomes.
- Define the target location/name: prefer `~/.agents/skills/<skill-name>/SKILL.md` for cross-runtime reuse.

### 2) Design for Discovery
- **Name:** letters/numbers/hyphens, action- or domain-specific (e.g. `input-xjs`).
- **Description (frontmatter):** third-person, starts with `Use when...`, lists triggering conditions/symptoms/contexts only; **no workflow summary**. Keep concise (<500 chars preferred).
- **Keywords:** include tools, filenames, error symptoms, platforms users will mention.

### 3) Write the Skill (GREEN)
Create `SKILL.md` with:
- **Overview:** what it is + core principle (1-2 sentences)
- **When to Use / Not for:** concrete triggers and boundaries
- **Quick Reference:** key paths/assets/commands/tables
- **Procedure:** minimal, ordered steps that address observed gaps
- **Verification:** how to confirm success (and native/real-environment checks when relevant)
- **Common Mistakes:** observed pitfalls + fixes

Add supporting files only when they add reuse value:
- `scripts/` for runnable helpers, `references/` for heavy docs/assets
- Invoke via interpreter in docs (`python3 scripts/tool.py`, `bash scripts/tool.sh`)

### 4) Verify & Refine (REFACTOR-lite)
- Sanity-check frontmatter, paths, and commands against evidence.
- Ensure steps resolve the baseline gaps; remove speculative/hypothetical content.
- If the skill enforces discipline under pressure, escalate to full `writing-skills` testing (pressure scenarios, rationalization table).

## Quick Template
```markdown
---
name: skill-name
description: Use when [specific triggering conditions/symptoms]
---

# Skill Name

## Overview
[What it is. Core principle.]

## When to Use
- [Triggers/symptoms/contexts]
**Not for:** [boundaries]

## Quick Reference
[Paths/commands/table]

## Procedure
1. ...
2. ...

## Verification
- ...

## Common Mistakes
- **Symptom/cause:** fix
```

## Comparison: `impl-skill` vs `writing-skills`

| Aspect | `impl-skill` (default, sedimentation) | `writing-skills` (full TDD for skills) |
|---|---|---|
| Primary goal | Turn completed, evidence-based work into a reusable skill quickly | Author bulletproof skills via strict RED-GREEN-REFACTOR |
| Baseline (RED) | Document observed gaps/evidence from real session/work | Run pressure scenarios without skill; capture rationalizations verbatim |
| Validation (GREEN) | Sanity-check against known paths/commands/outcomes; verify in real/native env when applicable | Run scenarios with skill; agent must comply under pressure |
| Refactor | Patch from new evidence/pitfalls; escalate if discipline risk appears | Close loopholes, rationalization table, red flags, re-test until bulletproof |
| Best for | Technique/reference/setup skills, local workflows, post-fix sedimentation | Discipline-enforcing/process skills with compliance/rationalization risk |
| Artifacts | `SKILL.md` + optional `scripts/`/`references/` grounded in evidence | Same, plus test scenarios/rationalization tracking as needed |
| Rigor/cost | Lighter, faster, evidence-first | Higher rigor, slower, required when failure = agents violate rules |
| When to escalate | If baseline shows rule-skipping, high-stakes compliance, or repeated misuse | Always the standard for discipline skills and major edits to them |

## Common Mistakes
- **Workflow in description:** causes agents to follow summary instead of reading the skill; keep description to triggers only.
- **Hypothetical steps:** include only paths/commands verified or clearly derivable from evidence.
- **No baseline:** writing without stating what gap it fixes leads to vague, low-value skills.
- **Over-bundling:** inline simple content; add files only for reusable tools/heavy refs.
- **Skipping real-environment verification:** for IME/network/GUI/system setup, confirm on the target/native environment, not only WSL or theory.
- **Using `impl-skill` for discipline skills:** switch to full `writing-skills` TDD when compliance under pressure matters.

## 生命週期與退役（2026-12-09 精煉：吸收 skill-crud C/D）

本技能為治理鏈的「建立/沉澱」站（`skill-gvnor` 入口 → 本技能 → `audit-skill` 把關），同時承接原 `skill-crud` 的 Create 與 Delete：

- **Create**：走上方 Workflow；紀律型（agent 壓力下跳規則）升級完整 TDD（壓力情境＋合理化表），輕量路徑不得冒充。
- **Delete/退役**：先由擁有者決定「保留 thin alias」或「整體移除」→ 先改 allow-list SSOT（`~/.config/skill-timer/self-developed.list` 刪名）→ 同步索引（`skill-family`/`chain-skill` 退役後以 `skill-gvnor` 為準）→ `grep -rl "<name>"` 清引用 → 歷史 changelog 保留不改寫 → 交付前寫 task-changelog 三處（logs＋log-index＋CHANGELOG）。
- **Update/Review**不在本技能：走 `rev-skill` Gate 0–6（入口同為 `skill-gvnor`）。

## References

- `references/eval-and-microtest.md` — 紀律型升級細節（TDD Iron Law、micro-test 5+ reps、eval 迴圈、部署前 checklist），自 skill-crud 全文還原（2026-12-09 方案 A）。

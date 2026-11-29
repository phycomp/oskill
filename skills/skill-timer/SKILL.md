---
name: skill-timer
description: Schedule a weekly Sunday-22:00 systemd user timer that runs the self-developed skill logic-compliance chain and writes a report. Use when the user asks for a scheduled/recurring skill check, a "system-timer", weekly skill audit, or automatic doc-layer/code-layer compliance check. Triggers on "每週檢查技能", "system-timer", "排程檢查", "定時檢查 skill", "weekly skill audit".
---

# Skill Timer

Run the skill compliance chain on a schedule. **Report only — never auto-write a skill.**

**Core invariant:** the timer produces a Markdown report under `~/skill-reports/weekly/`. It never edits a skill, never installs/updates, and never publishes. Fixes are proposed as unified diffs for a human to apply later.

## When to Use

- User asks for a recurring/weekly check of self-developed skills
- User says "system-timer", "排程檢查", "定時檢查 skill"
- A cron/systemd timer must invoke skill logic

## Chain order (fixed — do not skip or reorder)

1. `audit-skill` — security gate. `REJECT` → mark SKIP with reason.
2. `chain-skill` — parent-child chains and redundancy review.
3. `rev-skill` — Logic Consistency Check **steps 8–9** (doc layer + code layer).
4. **`viz-dboard`** — hooked by `rev-skill` step 9; verifies demos (backend, skill's own examples, listed apps).

This timer is a **review goal**, so step 4 is required. For a publish/push workflow the hook is skipped (`viz-dboard` is not needed to push). Do not duplicate a child's steps; invoke each by name.

## Target selection

- Source of truth: a curated allow-list at `~/.config/skill-timer/self-developed.list` (one skill name per line), intersected with existing sha256 manifests in `~/skill-reports/manifests/`.
- **A manifest alone does NOT mean self-developed** — third-party skills were audited too and also have manifests. Anything not in the allow-list is third-party → never checked, never touched.
- **Never create marker files inside skill directories** (e.g. `.self-developed`) — they change manifest bytes and cause drift.

## Artifacts

| Path | Purpose |
|------|---------|
| `~/.config/systemd/user/skill-logic-check.service` | oneshot, calls the wrapper |
| `~/.config/systemd/user/skill-logic-check.timer` | `OnCalendar=Sun 22:00`, `Persistent=true` |
| `~/.local/bin/skill-logic-check.sh` | wrapper; read-only prompt, timeout, exit 1 on findings |
| `~/.config/skill-timer/prompt.md` | fixed read-only prompt template |
| `~/.config/skill-timer/opencode.json` | read-only agent config — OpenCode v2 loads it from the **current directory**, so the service sets `WorkingDirectory=%h/.config/skill-timer` (`OPENCODE_CONFIG` is ignored) |
| `~/.config/skill-timer/self-developed.list` | curated allow-list of self-developed skills |
| `~/skill-reports/weekly/<YYYY-MM-DD>/report.md` | report (established report root) |
| `~/skill-reports/weekly/latest` | symlink to latest report |

Enable with `systemctl --user daemon-reload && systemctl --user enable --now skill-logic-check.timer`.
Check `loginctl show-user "$USER" -p Linger`; if off, tell the user it must be enabled for 22:00 runs while logged out — do not silently change it.

## Report contents

1. Metadata: timestamp, target list, chain versions
2. `audit-skill` gate verdict per skill
3. `chain-skill` chain/redundancy findings
4. `rev-skill` step 8–9 doc-layer findings
5. `viz-dboard` code-layer findings (demo backends)
6. **Proposed unified diffs — never applied**
7. Summary: pass / needs human review / REJECT

## Guardrails

- Read-only agent prompt: no edit/write/bash tools.
- No auto-apply; no `git commit` of skill changes from the timer.
- Do not duplicate `audit-skill` workflow here.
- When authoring or editing any skill (including this one), follow `writing-skills` TDD — RED baseline, GREEN, REFACTOR.

## Common mistakes

| Mistake | Consequence | Fix |
|---------|-------------|-----|
| Omitting `viz-dboard` from the chain | code layer never verified | always run step 4 |
| New report root instead of `~/skill-reports/` | findings invisible to existing workflow | use `~/skill-reports/weekly/` |
| Marker files inside skill dirs | manifest drift | use allow-list file only |
| Treating every manifest as self-developed | third-party skills get checked | intersect allow-list + manifest |
| Auto-applying diffs at 22:00 | unaudited skill mutation | report only |

## References

- `audit-skill` — security gate
- `chain-skill` — refactor / parent-child chains
- `rev-skill` — Logic Consistency Check steps 8–9
- `viz-dboard` — demo compliance hook (step 9 target)
- `writing-skills` — mandatory TDD process for skill edits
- Logic check: 2026-11-22 — created via RED baseline (baseline omitted `viz-dboard`, used a new report root, and wrote marker files). GREEN passed; REFACTOR found "every manifest = self-developed" loophole (42 → 22 targets via allow-list). Goal-conditioned hook added: review → `viz-dboard`; push → skip. Second pass: schedule changed from `Sun 00:00` to `Sun 22:00`; description, artifact table, Linger note, common-mistakes row, and systemd timer unit updated together so doc matches runtime.

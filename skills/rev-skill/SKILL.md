---
name: rev-skill
description: Alias for audit-skill plus skill rename and top-to-bottom logic consistency checking. Use when the user asks to "review a skill", "audit a skill", "check skill security", "check whether rules are logically consistent", "review rules top to bottom", or "rename a skill" — delegates security workflow to audit-skill, provides rename plus logic-consistency workflows that write corrections into the skill, and hooks viz-dboard to verify doc-layer and code-layer demo compliance. Prefer audit-skill directly for pure security reviews.
---

# rev-skill (Alias → audit-skill)

This skill delegates all **security** review to `audit-skill`. It adds two local capabilities: **Rename** and **Logic Consistency Check** (top-to-bottom rule audit that writes corrections into the skill).

## When to Use

- User asks to "review a skill" or "audit a skill" and mentions `rev-skill` by name
- User says "檢查規則是否符合邏輯" / "由上至下" / "將之寫入" — run the Logic Consistency Check below
- Backward compatibility with existing workflows that reference `rev-skill`

## Rename Capability

rev-skill can **rename** an existing skill (directory + frontmatter + repo) in one workflow:

### Rename Workflow

1. **Copy** the source skill directory to the new name:
   ```bash
   cp -r ~/.agents/skills/<old-name> ~/.agents/skills/<new-name>
   ```

2. **Update frontmatter** in `SKILL.md`:
   - `name:` → new name
   - `description:` → update if needed (keep "Use when..." format)

3. **Update `README.md`** (if exists): title, install command, contents list.

4. **Re-audit** with `audit-skill`:
   ```bash
   python3 ~/.agents/skills/audit-skill/scripts/audit_skill.py ~/.agents/skills/<new-name>
   ```

5. **Git setup** (if publishing):
   ```bash
   cd ~/.agents/skills/<new-name>
   rm -rf .git
   git init -b main
   git config user.name <name>
   git config user.email <email>
   git add -A
   git commit -m "Initial commit: <new-name> skill"
   gh repo create <owner>/<new-name> --public --source=. --remote=origin --push
   ```

6. **Update parent-child references** in any skill that referenced the old name.

7. **Deprecate the old skill** (optional): replace old SKILL.md with a thin alias pointing to the new name, or remove entirely.

### Rename Checklist

- [ ] Directory renamed/copied
- [ ] `name:` field updated in SKILL.md
- [ ] `description:` field updated (still starts with "Use when...")
- [ ] README.md updated (title, install command)
- [ ] Audit passed (APPROVE or CAUTION with consent)
- [ ] Drift manifest generated
- [ ] Git repo created and pushed (if publishing)
- [ ] Parent-child references updated in dependent skills
- [ ] Old skill deprecated or removed

## Logic Consistency Check (由上至下檢查規則是否符合邏輯，並寫入)

Security scanning answers "is this skill safe?" — it does **not** answer "are its rules logically coherent?" A skill can score 0/100 LOW SAFE and still teach stale or contradictory behavior. This capability checks the rules from top to bottom and **writes the corrections into the SKILL.md**.

### When to use
- A bug fix changed behavior, but the skill documenting it may still teach the old behavior.
- User says "檢查規則是否符合邏輯", "由上至下", or "將之寫入".
- Before re-audit: logic errors survive a security scan.

### Procedure — read in order, do not skip
1. **Frontmatter**: `name:` matches the directory; `description:` starts with "Use when..." and mentions **every** capability the body claims. A capability present in the body but absent from the description is inconsistent.
2. **Core invariant / overview**: identify the single invariant. Every later rule must be a consequence of it — if a rule contradicts it, the rule is stale or the invariant is wrong.
3. **When to Use**: every listed symptom must be resolvable by some rule later in the document.
4. **Rules, in order**: for each rule ask —
   - Does it contradict an earlier rule or the core invariant?
   - Does its code example actually implement the rule it claims to?
   - Did behavior change while this rule kept the superseded approach (e.g. post-hoc `st.info` correction still documented after switching to option filtering)?
5. **Examples / Common mistakes**: the "Fix" column must match the **current** Rules, not an earlier version.
6. **Cross-references / parent-child links**: referenced skills exist and responsibilities do not overlap.
7. **File hygiene**: no stray terminators (`EOF`), duplicate headings, or leftover artifacts.
8. **Documentation compliance ≠ implementation compliance** (critical): when a rule mandates a backend, widget, or API, open the **actual code** and confirm it complies. A README line, a Demo-Tools table, or a `legacy` / `exception` label in documentation does **not** make a violating implementation compliant. If code contradicts a rule, either convert the code or remove it from the documented demos — never paper over it with a nuance clause.
9. **Conditional demo hook — only for review workflows**:
   - **If the workflow's goal is a logic/compliance review** (e.g. `chain-skill` refactor, `skill-timer` weekly check): after the logic check, invoke `viz-dboard` by name — it owns Demo Tools, backend rules, and demo-code verification — to confirm "doc compliance + code compliance":
     - **Doc layer** — every example/table/guardrail in the skill's `SKILL.md` obeys the rule.
     - **Code layer** — every listed demo's `app.py` actually uses the mandated backend.
     For `qbit-viz`: the single integrated `qbit-gate-viz/app.py` covers 2D matplotlib plus 3D PyVista + Panel; `bloch-evolution-viz/app.py` is a **retired standalone demo** — do not list it as valid. Plus its own snippets. Record the verdict in the `Logic check:` line; fix both layers if either fails. **Do not copy viz-dboard's demo rules here — hook only.**
   - **If the workflow's terminal action is publishing/pushing** (e.g. `publish-to-github`): do **not** invoke `viz-dboard` — no drawing or demo verification is needed. The predicate is the workflow goal, not the skill name.
10. **Distilled-first implementation prerequisite**: confirm the skill points to `viz-dboard`'s **Demo Implementation Prerequisite — Distilled-First** rule before any demo code is written or changed. The prerequisite is: `~/薦家/布球/INDEX.md` → matching `*_distilled.md` (the `file-distill` outputs) → only then raw `.py` experiments or sibling demos. Do **not** copy the read-order table or rationalization table into this skill — `viz-dboard` owns it; just verify it is present and that the skill's demo entries do not teach "read raw source first".
    - If the user says a evolved feature must live **inside an existing `app.py`** (not a standalone demo), also verify the Demo Tools table lists one integrated app and marks any retired standalone demo as such. A stale "two demos" entry is a logic error — write the correction into the skill.
    - Red flag to counter explicitly: "distilled notes are second-hand, the raw `.py` is authoritative" — this rationalization was observed in the RED baseline and is false here because raw scripts contain superseded backends.
    - **Path invariant**: verify the canonical root is the **traditional-character** `~/薦家/布球/` (`薦`, not 荐). Any surviving `~/荐家/` is a logic error — it silently creates a second empty tree and makes `cd A 2>/dev/null || cd B` pick the wrong one. Never use that fallback pattern for these paths; use the literal `~/薦家/...` and `test -d` first.

### Write the result
- Edit `SKILL.md` in place with the corrections — do not merely report them.
- Add a `Logic check:` line under `References` recording the date and what was corrected (or "no stale rules found").
- Re-audit and refresh the drift manifest:
  ```bash
  python3 ~/.agents/skills/audit-skill/scripts/audit_skill.py ~/.agents/skills/<name>
  python3 ~/.agents/skills/audit-skill/scripts/audit_skill.py --verify ~/skill-reports/manifests/<name>.sha256 ~/.agents/skills/<name>
  ```

### Checklist
- [ ] `name` / `description` cover all capabilities in the body
- [ ] Core invariant consistent with every rule
- [ ] No stale rule contradicts a newer one
- [ ] Code examples implement their own rule
- [ ] Common mistakes match current rules
- [ ] Cross-references valid, no overlapping responsibility
- [ ] No stray `EOF` / duplicate headings
- [ ] Goal-based hook applied: review → `viz-dboard` verifies doc layer + code layer; publish/push → no viz-dboard; no demo rules duplicated here
- [ ] Distilled-first prerequisite verified in `viz-dboard` (INDEX.md + matching `*_distilled.md` before raw .py / sibling demo); no read-order table duplicated here
- [ ] Integrated demo (not standalone) reflected in Demo Tools when the user requires it
- [ ] No `legacy` / `exception` label used to excuse a rule violation
- [ ] Corrections written into `SKILL.md`
- [ ] Audit + drift re-run

## 6. Gate 0–6（更新既有技能的唯一閘門來源）

> 本節為 Gate 0–6 的唯一規則來源（2026-12-09 分層重構還原；`skill-crud`/`skill-gvnor`/`skill-family` 只引用不重寫）。安全掃描細節委派 `audit-skill`，路由與證據組裝委派 `skill-gvnor`，本節只定閘門順序與放行條件。

| Gate | 動作 | 放行條件 |
|---|---|---|
| Gate 0 Consent | 呈現精確 diff 提案，取得擁有者對**本輪提案**的明確肯定 | 無授權/沉默/舊授權 → 只做只讀報告 |
| Gate 1 Pre-audit | `audit_skill.py <skill>` 產 pre report＋sha256 manifest | manifest 存在且可 `--verify` |
| Gate 2 RED | 先寫會失敗的測試/契約（壓力情境或 grep 斷言）並目擊失敗 | RED 逐字紀錄在案 |
| Gate 3 GREEN | 最小修正使測試轉綠；同步 SKILL.md 與實作一致 | GREEN 通過 |
| Gate 4 Cleanup | 清 __pycache__/cache/opencode-stray 檔（勿刪 skill .pycall） | 工作樹僅預期檔 |
| Gate 5 Re-audit + drift | 重跑 audit；`--verify` 對 pre manifest；非預期檔名出現即停查 | drift 僅預期檔 |
| Gate 6 交付 | report＋manifest＋RED→GREEN＋consent＋drift 一併交付 | 缺任一證據不得宣稱完成 |

Iron Law（三缺一停手）：完整 audit report（含 verdict）＋真實 sha256 manifest＋explicit consent。硬期限是降級交付觸發器，不是跳步理由。


## Delegation

**Do not duplicate audit-skill's workflow here.** Instead:

1. Load and follow `audit-skill` (SKILL.md + scripts/audit_skill.py)
2. All security scanning, manifest recording, and verdict logic is in `audit-skill`
3. This skill adds no additional **security** capabilities; its local additions are Rename and Logic Consistency Check (above)

## What audit-skill provides

- Content summary (files, commands, network, credentials)
- Static scan via SkillSpector (with noise triage)
- Manual malicious-intent scan
- False-positive discipline
- Risk assessment (APPROVE / CAUTION / REJECT)
- sha256 manifest + drift check
- Mandatory gate for all skill work

## External Trust Anchors
- NVIDIA SkillSpector (optional, for static scan)
- GitHub (for source fetching)

## Guardrails
Same as audit-skill. See `audit-skill` SKILL.md for the full list.

## References
- `audit-skill` SKILL.md — full security workflow
- `audit-skill` scripts/audit_skill.py — scanner helper
- Logic check: 2026-11-27 — added top-to-bottom Logic Consistency Check; fixed description / thin-alias claim / stray `EOF`. Second pass: added step 8 "documentation compliance ≠ implementation compliance" (source of truth, hooked from `viz-dboard` Demo Tools). Third pass: added step 9 "hook the implementation demo after the logic check" (doc layer + code layer), hooked from `viz-dboard`. Fourth pass: step 9 now explicitly hooks `viz-dboard` by name as the verifier (no demo rules copied into this skill); description updated accordingly. Fifth pass: hook is now **goal-conditioned** — review workflows hook `viz-dboard`, publish/push workflows skip it. Sixth pass (user rule): added step 10 "distilled-first implementation prerequisite" — verify `viz-dboard` owns the read-order rule (`INDEX.md` → matching `*_distilled.md` → raw `.py`), counter the "raw source is authoritative" rationalization from RED baseline, and correct stale standalone-demo entries when the user requires one integrated `app.py`. Seventh pass: corrected step 9's stale "two demos" qbit-viz example to the single integrated `qbit-gate-viz/app.py`, marked `bloch-evolution-viz/app.py` retired, and added retired-demo marking to this check's scope.

> **Note for reviewers:** when auditing another skill, apply both gates — `audit-skill` for safety, then **Logic Consistency Check** above for rule coherence. A 0/100 LOW SAFE verdict is not a logic verdict.
# skill-gvnor references — 技能鏈深度重構附錄（自 chain-skill 全文還原，2026-12-09）

> 來源：oskill git `fd0f7b6:skills/chain-skill/SKILL.md` §1–§6、Chinese conversion（精煉時降 alias 遺失細節，依方案 A 補回）。SKILL.md 只留六階段摘要；執行深度盤點/建鏈/中文化時讀本檔。

## 1. Inventory

List the skills under review and capture for each:

- `name` and `description`
- Trigger conditions
- Core actions (what it does)
- Inputs/outputs
- Dependencies on other skills or tools

### Self-developed skills

> **唯一來源宣告：** `~/.config/skill-timer/self-developed.list`（由 `skill-timer` 擁有）是「哪些 skill 算自行開發」的 single source of truth。下表**僅供重構盤點索引**，不是判定依據。增刪 skill 時先改 allow-list，再同步下表。

Example inventory (self-developed skills):

| Skill | Triggers | Core actions | Lower-level hooks |
|---|---|---|---|
| `paperclip-launch` | install/launch Paperclip | managed CLI, service, health, repairs | `repo-pull` (for env-profile) |
| `assign-maus` | deploy/assign OpenMausBot | create bots/channels, kickoff, assign tasks | `paperclip-launch` (if Paperclip needed) |
| `audit-skill` | any skill work | security scan, manifest, verdict | none |
| `repo-pull` | clone/update repo | git clone/pull, install script | none |
| `rev-skill` | review/audit a skill, check rule logic | security alias → `audit-skill`; rename; top-to-bottom Logic Consistency Check | `audit-skill` (security gate) |
| `publish-to-github` | publish to GitHub | git init, create repo, push, release | `audit-skill` (before publish) |
| `quant-algo-auto` | quant trading/channel ops | strategy, backtest, risk, content | none |
| `quantdinger-atlascloud` | QuantDinger + AtlasCloud 量化部署/接入 | deploy, LLM backend config, smoke test, paper-live | `quant-risk-bt` (strategy/risk boundary) |
| `viz-dboard` | visualize skill hierarchies | inventory, build hierarchy, render SVG | `chain-skill` (optional, post-refactor) |
| `social-router` | social content loop | produce → publish → feedback orchestration | platform skills (by goal) |
| `rmbkgrnd-windows` | Windows 11 背景自啟清理／還原（開機一堆東西、記憶體快滿、永久不要啟動） | 唯讀盤點 → 分類 → 備份 → dry-run → 提權套用 → 讀回驗證 → 交還原卡 | none（自帶 `scripts/audit|trim|restore.ps1`；不 hook 其他 skill） |

### External (installed) skills

| Skill | Source | Role | Hooked by |
|---|---|---|---|
| `grill-me` | `vinvcn/mattpocock-skills-zh-cn` | 持續追問式計畫壓力測試（wrapper → `grilling`） | `assign-maus`（指派任務前可選） |
| `grilling` | `vinvcn/mattpocock-skills-zh-cn` | 實際執行 grill 流程 | `grill-me` |

## 2. Analyze usage scenarios

For each skill, answer:

- When does a user or agent reach for it?
- What problem does it solve that no other skill covers?
- Which skills are always used together?

Group skills that share triggers or are always co-invoked. A trigger that is
not resolvable by a later rule is a stale trigger — remove it or write the rule.

## 3. Remove redundancy

- Merge skills whose descriptions overlap and whose bodies duplicate guidance.
- Split skills that mix unrelated concerns (e.g., install + publish).
- Keep one source of truth for shared reference (e.g., GitHub publishing steps).
- If two skills teach the same rule, the child owns it and the parent hooks it —
  neither duplicates it.

## 4. Build parent-child chains

Design a hierarchy where:

- **Parent skills** orchestrate a workflow and delegate to children.
- **Child skills** are atomic, single-purpose capabilities.

Example chains:

```
paperclip-launch
  └── repo-pull          (pull env-profile before install)

publish-to-github
  └── audit-skill        (security gate before publish)

assign-maus
  └── paperclip-launch   (only if Paperclip must be running)

chain-skill
  └── rev-skill          (logic coherence; review goal only)
        └── viz-dboard    (doc layer + code layer compliance)
```

## 5. Hook lower-level skills — only when needed

When a parent needs a child's capability, reference it explicitly:

- In prose: "Run the `audit-skill` skill before publishing."
- In a checklist: "Prerequisite: `repo-pull` completed."
- In code: invoke the child skill by name.

Do not duplicate the child's steps in the parent; hook instead.

### Need-based predicate

Hook by **workflow goal**, not by skill name:

- Goal is a **logic/compliance review** → hook `rev-skill` → `viz-dboard`.
- Goal is **publishing/pushing** → hook `audit-skill` only; do **not** hook
  `viz-dboard` (no drawing or demo verification needed).
- User explicitly asks to "visualize / mindmap / show skill map" → hook
  `viz-dboard` for the mindmap.

A hook without a matching goal is a violation — it adds cost and blurs ownership.

### Optional visualization hook

After completing a refactor (Step 4), optionally invoke `viz-dboard` to render a mindmap of the resulting hierarchy:

- Trigger: user asks to "visualize", "mindmap", or "show skill map"
- Input: the parent-child chains defined in Step 4
- Output: SVG file (e.g., `skill-map.svg`)
- This is a **conditional hook** (dashed line in mindmap): only invoked on explicit request, not part of the core workflow.

## 6. Validate — close the loop

Run the stages in order; a later stage cannot replace an earlier one.

- **Scenario coverage** — every trigger in the inventory resolves to a rule.
- **Strict logic** — `rev-skill` Logic Consistency Check passes; no rule
  contradicts the invariant, no stale rule survives a behavior change.
- **Doc compliance** — the skill's own SKILL.md matches current reality. A
  stale "two demos" entry after the features were folded into one `app.py` is
  a doc-layer failure, even if the code is correct.
- **Code compliance** — open the actual code. A README line, a Demo-Tools
  table, or a `legacy` label does **not** make a violating implementation
  compliant. If code contradicts a rule, fix the code or remove the demo from
  the documented set — never paper over it with a nuance clause.
- **Need-based hook** — `chain-skill → rev-skill → viz-dboard` is used for a
  review goal; a publish/push workflow skips `viz-dboard`. Do not duplicate
  either check here — each is the single source of truth for its own layer.
- **Path invariant** — the canonical root is the traditional-character
  `~/薦家/布球/` (`薦`, not 荐). Any `~/荐家/` is a logic error: it creates a
  second empty tree and makes `cd A 2>/dev/null || cd B` pick the wrong one.
  Use the literal `~/薦家/...` and `test -d` first; never the fallback pattern.
- **Loop closure** — corrections are written into SKILL.md (not merely
  reported), then audit + drift verify are re-run. Record the date and change
  in the `Logic check:` line.

Before finalizing a refactor, hook `chain-skill → rev-skill → viz-dboard` for
the review goal; `rev-skill` judges rule coherence and hooks `viz-dboard` to
verify doc-layer and code-layer demo compliance.

## Chinese conversion (merged from rev-skill)

When converting a skill into Traditional Chinese (繁體中文):

- Preserve code, commands, file paths, URLs, identifiers, and API names.
- Translate prose, headings, explanations, and comments.
- Keep trigger keywords (English and/or Chinese) for discoverability.
- Ensure `description` still starts with "Use when...".
- Validate frontmatter and relative links after editing.
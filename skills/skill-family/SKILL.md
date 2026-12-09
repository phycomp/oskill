---
name: skill-family
description: >
  Closed-loop skill family router / unified entry point to all self-developed skills
  (absorbed from skill-router). Parent skill that routes viz target / skill
  hierarchy → hook child skill (draw/SVG, push, social, mindmap, svg). Implements
  need-based predicate, inherits chain-skill six-stage closure, rev-skill Iron Law,
  and supports continuous evolution via darwin-skill-style periodic review. Owns the
  self-developed skills index + repo sync rule. All replies/output documents use
  繁體中文（正體中文）.
version: "1.3.3"
---

# Skill-Family — Closed-Loop Skill Family Router

> Extracted from verified five-family closure (topic/sci/social/push/viz, 2026-11-24 GREEN batch). Implements parent→hook→existing-local→function-set→distill cycle. Supports continuous evolution via darwin-skill mechanism.
>
> **L0 入口層（2026-12-09 分層重構）：** 本技能只做發現/索引與 task→hook 第一跳；技能治理（audit/inspect/revised/CRUD 編排）→ `skill-gvnor`（L1）；同步推送 → `push-router`（§6 SSOT）。
>
> **Option A 合併（2026-11-24）：** 統一入口責任吸收自 `skill-router`（Available skills 索引 + Routing 清單 + Repo sync rule），`skill-router` 已標為 DEPRECATED。

## 0. Self-developed Skills Index (absorbed from skill-router, 2026-11-24)

> **唯一來源宣告：** `~/.config/skill-timer/self-developed.list`（由 `skill-timer` 擁有）是「哪些 skill 算自行開發」的 single source of truth。此表僅供路由索引，不是判定依據。增刪 skill 時先改 allow-list，再同步此表。

- **task→hook**：個人技能鏈任務（盤點／開發／檢視／沉澱／進化）依目標 hook `envprof-evolve` → `skill-family` → `chain-skill`／`rev-skill`／`darwin-skill`；不新增 router。

| Skill | Purpose | Hook |
|---|---|---|
| `skill-router` | DEPRECATED → merged into skill-family | — |
| `paperclip-router` | Company-ops + marketing family parent / single entry (goal→hook, darwin evolution) | `paperclip-*`, `market-*/marketing-*` children (by goal); `paperclip-launch` original in allow-list |
| `paperclip-launch` | Install/start/auto-start Paperclip | `repo-pull` (optional); `paperclip-router` (parent) |
| `assign-maus` | Deploy/assign OpenMausBot bots and tasks | none |
| `audit-skill` | Security gate for external install/publish/re-review; 本機 develop 不 hook（2026-11-26） | none |
| `rev-skill` | Discipline flow: review/fix/rename existing skill | `audit-skill` (security gate); audit → RED → GREEN → re-audit → drift |
| `skill-crud` | 技能生命週期 C/R/U/D 單一入口（R/U 已 hook `skill-gvnor`，2026-11-26） | `skill-gvnor` (R/U 路由＋evidence bundle); `audit-skill` (安全證據); `rev-skill` (Gate 0–6); `chain-skill` (D 去重／索引同步); `task-changelog` (異動日誌) |
| `skill-gvnor` | 技能治理家族 parent / 單一入口（audit／inspect／revised／CRUD 四能力 goal→hook；2026-11-27） | `audit-skill` (audit); `inspec-skill`＋`using-superpowers` (inspect); `rev-skill` (revised Gate 0–6); `skill-crud` (CRUD，R/U 已 hook 本技能); `writing-skills`／`writing-plans` (TDD 與施工圖); `chain-skill` (去重／索引同步) by goal |
| `distill-router` | Distill/sediment family parent / single entry (goal→hook, darwin evolution) | `file-distill`, `topic-distill`, `sci-research-distill`, `sci-sediment`, `topic-viz`, `cangjie-skill`, `huashu-nuwa`, `impl-skill` (by goal) |
| `topic-router` | topic + Obsidian knowledge-base family parent / single entry (goal→route/refer, darwin evolution) | `skill-seek` (direct); `obsidian-automation`, `obsidian-markdown`, `para-memory-files` (direct, main parent); `topic-distill` (refer→`distill-router`), `topic-viz` (refer→`viz-router`) |
| `repo-pull` | Clone/update a Git repository | none |
| `publish-to-github` | Publish a new folder/skill as a repo (GitHub 產品化) | `audit-skill` (before publish)；`push-repo` (safe push/verify；不直推) |
| `push-router` | Push/git family parent / single entry (goal→hook, darwin evolution) | `push-repo`, `quantum-website`, `push-env-profile`, `git-commit-and-push`, `ljg-push`, `publish-to-github`, `repo-pull`, `paperclip-deploy-push` (by goal)；`git-push` 已封存 |
| `skill-timer` | Owns the self-developed allow-list | hook: read `~/.config/skill-timer/self-developed.list` |
| `vid-router` | Video family parent / single entry (goal→hook, darwin evolution) | `video-autopilot`, `video-agent-*`, `yt-vid`, `video-download/edit/use/translate/understand`, `remotion-*`, `video-toolkit` (by goal) |
| `quant-algo-auto` | DEPRECATED → quant-risk-bt + quant-channel (+ yt-vid)（已封存） | none |
| `quant-channel` | Quant/finance channel topic planning (quant-specialized) | `yt-vid` (general video), `quant-risk-bt` (strategy accuracy) |
| `quant-router` | Quant/investment family parent / single entry (goal→hook, darwin evolution) | `quant-channel`, `quant-risk-bt`, `quant-viz`, `quantdinger-atlascloud`, `stock-analysis`, `stock-market`, `crypto-report`, `dcf-valuation`, `financial-modeling`, `investment-memo` (by goal) |
| `quantum-router` | Quantum family parent / single entry (goal→hook, darwin evolution) | `quantum-algo-qkd`, `quantum-pqc`, `ecc-crypto`, `qbit-arch`, `qbit-gate`, `qbit-viz`, `quixer-quantum-transformer`, `topological-insulator`, `generic-qcable` (by goal); `quantum-llm` (LLM-driven quantum/EM) |
| `llm-router` | LLM family parent / single entry (goal→hook, darwin evolution；2026-11-26) | `quantum-llm` → `em-llm`（LLM-driven quantum/EM compute）; `ai-ml-app-engineering`, `llm-parser`, `agents`, `agents-sdk`, `qmd-skill` (by goal); `em-llm` (direct when goal = EM sim) |
| `viz-router` | Visualize skill hierarchies as mindmap SVG + codebase graph | `mindmap-viz` (draw/validate step), `graphify` (codebase knowledge graph; 2026-11-27 註冊), `topic-viz` (refer→child), `toolkit-viz` (demo/display platform) |
| `mindmap-viz` | Draw mindmap SVG + XML validate (child) | none (child; hooked by `viz-router`) |
| `skill-family` | Closed-loop family router (parent; goal→hook, darwin evolution) | `viz-router`, `social-router`, `push-repo`, `topic-distill`, `sci-sediment` (by goal) |
| `envprof-evolve` | env-profile 管線＋個人技能鏈的開發／檢視／沉澱／優化 SOP（非 router，不改 Q1–Q42） | `audit-skill`, `darwin-skill`, `skill-family` (G0–G7 既有流程；不新增 router) |
| `evolv-router` | 進化家族 parent / 單一入口（goal→hook，darwin evolution；S0-S6/E0-E3/A19/A20/holdout/rollback/人審） | `evolv-skill`（L1 執行）；`darwin-skill`（規則來源）；`chain-skill`（閉環治理）；`skill-gvnor`（修改技能檔案時治理） |
| `chain-skill` | Review/refactor skill collections into parent-child chains | none |
| `dev-skill` | 技能開發編排 SOP：一次建立新技能＋parent-child 鏈＋allow-list／交叉索引／changelog 同步（2026-11-26） | `skill-family`（建 parent）；`chain-skill`（建鏈／六階段）；`skill-timer` allow-list（SSOT）；`task-changelog`（異動日誌）；本機 develop 不 hook `audit-skill` |
| `refactor-skill` | Refactor a skill collection into modular parent-child chains | `chain-skill` |
| `rmbkgrnd-windows` | Windows 11 背景自啟清理與還原（Run／啟動資料夾／登入觸發排程／自動服務；只降級不刪除，每筆讀回） | 無下層 hook；提權靠 `Start-Process -Verb RunAs`，腳本 `scripts/audit|trim|restore.ps1` |
| `social-router` | Orchestrate social content loop (produce → publish → feedback) | platform skills (by goal) |
| `sssn-seek` | OpenCode session 列舉／匯出 Markdown／跨 session 關鍵字檢索（DB 唯讀） | none (child; hooked by `sssn-router`) |
| `sssn-watch` | OpenCode session DB watermark 輪詢／關鍵字監看／變更報告（排程情境） | none (child; hooked by `sssn-router`) |
| `sssn-router` | OpenCode session 家族 parent / 單一入口（列舉/匯出/檢索/監看輪詢，goal→hook，darwin evolution） | `sssn-seek`, `sssn-watch` (by goal) |
| `txt-router` | 文件轉換家族 parent / 單一入口（goal→hook，darwin evolution；v1.1.0 擴充 10 特化 child） | `txt-proc`（text→md→pptx、md→docx）, `pptx-manipulation`（既有 PPTX 編輯）兩主要 child by goal；另 `ai-slides`／`dev-slides`／`html-slides`／`html-to-ppt`／`md-slides`／`md-to-office`／`ppt-visual`／`nature-paper2ppt`／`office-mcp`／`office-to-md` 特化入口 by goal（只路由、不重複技術規則）；`text2pptx-pipeline`／`txt-genoffice` DEPRECATED → txt-proc（不 hook） |

### Routing (absorbed from skill-router)

- Paperclip tasks/agents/company governance/deploy/launch, marketing plan/ideas/council/psychology/loops, co-marketing/influencer/community/email/TikTok → hook `paperclip-router` (parent)。
- Installing Paperclip → `paperclip-launch`（由 `paperclip-router` hook）
- Deploying/assigning AI bots → `assign-maus`
- Security review before install/publish → `audit-skill`
- Cloning/updating a repo → `repo-pull`
- Translating a skill to Chinese → `chain-skill` (Chinese conversion section)
- Publishing a **new** folder/skill → `publish-to-github`（產品化；安全 push/verify 委派 `push-repo`）
- Quant/channel topic planning → `quant-channel`; general video → `yt-vid`; quant strategy/risk → `quant-risk-bt` (`quant-algo-auto` deprecated)
- Session 列舉／匯出 Markdown／跨 session 關鍵字檢索／輪詢監看新訊息 → `sssn-router` (parent) → `sssn-seek` / `sssn-watch` by goal。
- Visualizing skill hierarchy → `viz-router`
- Topic distill/visualization, Obsidian notes/PARA memory, knowledge base → `topic-router` (parent)；`topic-distill` 主父 `distill-router`、`topic-viz` 主父 `viz-router`（本 router 僅命名入口轉介）；obsidian-* 直接 hook。
- Skill governance (建立／審查／稽核／修正／改名／退役／選用 agent skill, 或 router 正要自己用 shell 硬做技能任務) → `skill-gvnor` (parent, goal→hook 單一入口) → `audit-skill` / `inspec-skill` / `rev-skill` / `skill-crud` / `chain-skill` / `writing-skills` / `writing-plans` by goal；統一 evidence bundle，不重複 child 規則全文。
- Reviewing/refactoring skills → `chain-skill`
- 優化個人技能流程／延續 env-profile 重構／跑 audit·darwin·push gate／從 session 沉澱提案 → `envprof-evolve`（SOP，不新增 router）
- 設計/執行進化演算法、產生進化能力、驗證進化能力、改進演算法、技能進化閉環 → `evolv-router` (parent) → `evolv-skill`（執行）/ `darwin-skill`（規則來源）/ `chain-skill`（閉環治理）by goal。
- Refactoring a skill collection → `refactor-skill`
- Social content loop (produce / publish / feedback) → `social-router`
- Text/Markdown → PPTX/docx, or editing an existing .pptx → `txt-router` (parent) → `txt-proc` / `pptx-manipulation` by goal; `text2pptx-pipeline` deprecated (not hooked)
- **Syncing updated skills to a repo → this skill (single source of truth)**
- Determining "self-developed" → `skill-timer` allow-list (do not duplicate here)

### Repo Sync Rule (absorbed from skill-router, single source of truth)

> **Repo SSOT**：`~/oskill`（`github.com/phycomp/oskill`，`main`）。`~/oskill-work` 自 2026-12-07 起 deprecated，僅供歷史追溯；完整治理規則見 `~/oskill/SSOT.md`。下列流程若與該檔衝突，以該檔為準。

- **When to sync (REQUIRED triggers):**
  | Trigger | Evidence |
  |---|---|
  | User explicitly asks to push / sync skills to a repo | their words |
  | A self-developed skill is `dirty` or `unpushed` | `git status --porcelain` + `git log @{u}..HEAD` |
  | A skill was edited and writing-skills deployment requires commit + push | `dirty` after the edit |
- **Target selection (do not guess):**
  | Condition | Target |
  |---|---|
  | Skill has its own `origin` remote | that `origin` (`git remote get-url origin`) |
  | No remote, or user names a shared repo | `phycomp/oskill` → `skills/<name>/` |
  | Destination ambiguous | ask before pushing; never pick a "reasonable" default |
- **Procedure:**
  1. Read the allow-list at `~/.config/skill-timer/self-developed.list`. This is the authoritative definition of "self-developed"; do not keep a second list.
  2. Inventory every allowed skill: `git status --porcelain` and `git log @{u}..HEAD` → `dirty` / `unpushed` / `synced` / `NO-GIT`.
  3. For each target, compare local against remote. Overwrite only when local is newer (e.g., updated stale references).
  4. Commit with a scoped message, push, then verify `dirty=0 / unpushed=0` on every repo involved.
  5. Report the tally: total repos, synced, dirty, unpushed.
- **Guardrails:**
  - Never guess the remote; `git remote get-url origin` is authoritative.
  - Never duplicate the self-developed list — hook `skill-timer`'s allow-list.
  - Never push third-party skills (`using-superpowers`, `writing-skills`) or deprecated aliases (`inspect-skill`).
  - `NO-GIT` is not an error: use oskill when the user says so.
  - A push is complete only after the tally shows zero dirty and zero unpushed.

## 1. Parent Node — skill-family (目標 → hook 決策)

skill-family 是 skill-family 閉環的 **parent**：負責「目標 → hook child」的路由決策。實際繪製（draw/SVG）、推送（push）、社群（social）等能力由 hooked child skill 完成，skill-family 不自行產出圖檔或執行原子能力。

### 目標判斷（Need-based predicate）
- User asks to visualize/mindmap a set of skills → hook `mindmap-viz` (draw + validate) via skill-family（skill-family 僅 route）。
- User asks to list sessions, export/backup conversation to Markdown, search keyword across sessions, or watch/poll sessions for new messages → hook `sssn-router` (parent) → `sssn-seek` / `sssn-watch` by goal。
- User asks for social post/community content → hook `social-router` (parent) → `social-media-suite` (child/index)。
- User asks for push/uptrack → hook `push-router` (parent) → 依 goal 導向 `push-repo` / `quantum-website` / 其他 push child。
- User asks for topic distill/analysis, Obsidian notes/PARA memory, knowledge base → hook `topic-router` (parent) → 命名入口轉介 `topic-distill`（主父 `distill-router`）/ `topic-viz`（主父 `viz-router`）；obsidian-* / `skill-seek` 直接 hook。
- User asks for crypto/research verification → hook `sci-sediment` (parent) → `sci-router`。
- User asks to distill/sediment topics, files, books, a person's thinking → hook `distill-router` (parent) → 依 goal 導向 `*-distill` / sediment children。
- User asks about quant trading, backtesting, QuantDinger/AtlasCloud deploy/setup, stock/crypto analysis, DCF, financial modeling → hook `quant-router` (parent) → 依 goal 導向 quant/investment children。
- User asks about quantum computing, QKD, PQC, qubit, quantum ML, topological insulator → hook `quantum-router` (parent) → 依 goal 導向 quantum children。
- User asks about local LLM backend（Ollama／OpenCode API）, LLM-driven computation, LLM tool-use/agent/RAG, or which LLM skill → hook `llm-router` (parent) → `quantum-llm` → `em-llm`（LLM-driven quantum/EM），其餘 by goal。
- User asks to review/fix/rename an existing skill (audit gate → RED → GREEN → re-audit → drift) → hook `rev-skill`（discipline-enforcing；security gate → `audit-skill`）。
- User asks to design/run evolution algorithm, produce/verify evolution capability, improve evolution loop, or evolve a skill → hook `evolv-router` (parent) → `evolv-skill`（L1 執行）/ `darwin-skill`（規則來源）/ `chain-skill`（閉環治理）by goal。
- User asks about video production/editing/Remotion/video-agent team → hook `vid-router` (parent) → 依 goal 導向 vid/video-autopilot/remotion children。
- User asks about Paperclip tasks/agents/company governance/deploy or marketing plan/ideas/council/psychology/loops/relationships/channels → hook `paperclip-router` (parent) → 依 goal 導向 paperclip-*/marketing-* children。
- User asks for text/Markdown → PPTX/docx, or to edit an existing .pptx → hook `txt-router` (parent) → 依 goal 導向 `txt-proc` / `pptx-manipulation`；`text2pptx-pipeline` deprecated 不 hook。
- Do not inline child steps here; children own their rules, skill-family owns the goal→hook decision。

### 禁止分岔宣告（唯一入口）

**本技能是自研技能家族的唯一 router 入口**。下級 parent（`sssn-router`、`social-router`、`push-router`、`topic-router`、`quant-router`、`quantum-router`、`llm-router`、`evolv-router`、`vid-router`、`paperclip-router`、`txt-router` 等）與 child 原子能力不得被直接 description 命中而繞過本 router；除非本技能明確 hook，否則不得自行展開本表路由或 §5 六階段。

- 反向錨點：下級 router SKILL.md 應標 `Entry: 由 skill-family hook`（既有 router 已各自的契約／索引宣告歸屬）。
- 唯一性檢查：任何新家族 router 若宣稱「統一入口／unified entry point」，須先與本表比對；重複持有本路由表或 §5 六階段全文即視為分支，須收斂為 hook。

## 2. Hook 下級 — child 原子能力

Each child skill owns its atomic capability and rules：

| Child Skill | Hook Target | Responsibility |
|---|---|---|
| `mindmap-viz` | SVG mindmap draw + validate | Render SVG + SVG parse validation。 |
| `social-router` | Social post/community routing | Parent of social family; hook `social-media-suite` for suite-level ops。 |
| `push-repo` / `quantum-website` | Push/transfer operations | Token-safe，使用 GIT_ASKPASS（見 `quantum-website` D3 引用的 scripts/push.sh）。 |
| `topic-distill` | Topic distill/analysis | Master version 1.2.0；`scenario-router` 已 deprecated→`skill-seek`。 |
| `sci-sediment` | Science sediment — v2.0.0 雙分支（2026-11-25） | 共用核心 C1–C4 + Branch A 四區塊科學結果 + Branch B 11 步驟市場/商業計畫；已合併 `sci-concept-valid`（2026-11-24）與 `sci-research-distill`（2026-11-25，deprecated alias）。 |
| `txt-router` | 文件轉換家族 parent / single entry | Parent of txt family; hook `txt-proc` / `pptx-manipulation`（主要）+ 10 個 skill-seek 整合特化 child（by goal，詳見 txt-router v1.1.0）。 |
| `evolv-router` | 進化家族 parent / single entry | Parent of evolution family; hook `evolv-skill`（L1 執行）、`darwin-skill`（E0-E3/9維/rubric 規則來源）、`chain-skill`（閉環治理）、`skill-gvnor`（改技能時治理）。 |

### Need-based predicate detail
- User asks to draw mindmap of skill hierarchy → hook `mindmap-viz` (draw + validate)。
- User asks to post to social → hook `social-router` → `social-media-suite`。
- User asks to push code/repo → hook `push-router`（parent）→ 依 goal 導向 push child。
- User asks to list sessions, export/backup conversation to Markdown, search keyword across sessions, or watch/poll sessions for new messages → hook `sssn-router`（parent）→ `sssn-seek` / `sssn-watch` by goal。
- User asks to distill topic from docs → hook `topic-router` → 轉介 `distill-router` → `topic-distill`（主父）；索引用 `skill-seek`（topic-router 直接 hook）。
- User asks to verify crypto/research → hook `sci-sediment`。
- User asks to distill/sediment → hook `distill-router`（parent）→ `*-distill` children。
- User asks quant/investment（含 QuantDinger/AtlasCloud 接入）→ hook `quant-router`（parent）→ quant children。
- User asks quantum computing/QKD/PQC → hook `quantum-router`（parent）→ quantum children。
- User asks to review/fix/rename an existing skill → hook `rev-skill`（Iron Law: audit → RED → GREEN → re-audit → drift）。
- parent never duplicates child steps; children own their rules。

## 3. hook 既有本機

既有本機 skill 作為 hook 目标，承接既有能力：

| Family | Existing Local Skill | Hook Target | Role |
|---|---|---|---|
| viz | `viz-router` → `mindmap-viz` | SVG mindmap draw + validate | viz-router 僅 route；mindmap-viz 負責繪製+驗證。 |
| social | `social-router` → `social-media-suite` | social-router 為 parent；social-media-suite 為 child/index（v2.1.0）。 |
| push | `push-repo` / `quantum-website` | 合併自 push-streamlit v1.3.1；hook `push-repo`（GIT_ASKPASS）。 |
| topic | `topic-router` → `skill-seek` + obsidian-* | topic-router 為命名入口 parent；`topic-distill` 主父 `distill-router`、`topic-viz` 主父 `viz-router`（轉介不奪主父）；`scenario-router` deprecated→`skill-seek`。 |
| sssn | `sssn-router` → `sssn-seek` / `sssn-watch` | Session 列舉/匯出/檢索/DB watermark 監看輪詢 | sssn-router 僅 route；sssn-seek 負責查詢與匯出；sssn-watch 負責變更偵測與報告。 |
| sci | `sci-router` → `sci-sediment` | sci-concept-valid → deprecated + replaced_by:sci-sediment。 |
| distill | `distill-router` → `*-distill` | file-distill / topic-distill / sci-research-distill 核心；蒸餾語意 child 標跨家族。 |
| quant | `quant-router` → quant/investment children | quant-channel / risk-bt / viz / stock / crypto / valuation 等 child；quant-algo-auto deprecated→risk-bt+channel。 |
| quantum | `quantum-router` → quantum children | quantum-algo-qkd / pqc / qbit / quixer / TI 等；cryogenic-cable deprecated→generic-qcable。 |
| push | `push-router` → push/git children | 含 `push-env-profile`（剖面 kit 領域流程，由 push-router 內部 hook）；9 child。 |
| skill-governance | `rev-skill`（discipline-enforcing） | 修改既有 skill 的 audit→RED→GREEN→re-audit→drift 紀律；security gate → `audit-skill`。 |
| evolv | `evolv-router` → `evolv-skill` | 進化閉環 parent；hook `evolv-skill`（L1 執行）、`darwin-skill`（規則來源）、`chain-skill`（閉環治理）；S0-S6/E0-E3/A19/A20/holdout/rollback/人審。 |
| paperclip | `paperclip-router` → paperclip-* children | 公司/agent 治理、任務派送、agent 建立、部署、啟動；`paperclip-launch` 原在 allow-list。 |
| market | `paperclip-router` → market-*/marketing-* children | 行銷 context/策略/點子/顧問/心理/loop/關係/頻道/研究；`video-market-analysis` 主父 `vid-router`。 |
| vid | `vid-router` → video/remotion/video-agent children | 影片全流程/剪輯/Remotion/團隊角色；`video-agent-jianying-editor` deprecated→editor。 |
| txt | `txt-router` → `txt-proc` / `pptx-manipulation` | `txt-router` 為 parent；`txt-proc` text→md→pptx/md→docx，`pptx-manipulation` 既有 PPTX 編輯；`text2pptx-pipeline` deprecated→txt-proc。 |

## 4. 功能集合（Function Set）

功能模組以九大 family 為映射（五大核心 + 四個 2026-11-24 重構整合家族）：

1. **draw** — `mindmap-viz`：skill hierarchy → SVG mindmap + validate。
2. **push** — `push-router` → `push-repo` / `quantum-website` / `push-env-profile`：repo transfer + 剖面 kit，使用 GIT_ASKPASS 確保 token 安全。
3. **social** — `social-router` / `social-media-suite`：社群發文、群組管理。
4. **mindmap** — `mindmap-viz` / `hierar-viz`：視覺化 skill/hierarchy 為 SVG。
5. **svg** — `mindmap-viz`：輸出 SVG 格式 mindmap，以 `xml.etree.ElementTree` parse 驗證。
6. **distill** — `distill-router` → `*-distill`：主題／檔案／書／人物蒸餾沉澱。
7. **quant** — `quant-router` → quant/investment children：量化交易／風控／股票／加密／估值／頻道選題（`quant-channel`）。
8. **quantum** — `quantum-router` → quantum children：QKD／PQC／qubit／QML／拓撲材料。
9. **skill-governance** — `rev-skill`（audit gate → `audit-skill`）：修改既有 skill 的 RED→GREEN→re-audit→drift 紀律。
10. **paperclip** — `paperclip-router` → paperclip-*：公司/agent 治理、任務派送、部署、啟動。
11. **market** — `paperclip-router` → market-*/marketing-*：行銷策略/點子/顧問/心理/loop/關係/頻道/研究。
12. **vid** — `vid-router` → video/remotion/video-agent：影片全流程/剪輯/Remotion/團隊角色。
13. **topic** — `topic-router` → `skill-seek` + obsidian-*/`para-memory-files`：主題命名入口轉介 + Obsidian 知識庫/PARA 記憶（蒸餾/視覺化主父分屬 distill-router/viz-router）。
14. **txt** — `txt-router` → `txt-proc`（text→md→pptx、md→docx）/ `pptx-manipulation`（既有 PPTX 編輯）；`text2pptx-pipeline` deprecated→txt-proc。
15. **sssn** — `sssn-router` → `sssn-seek` / `sssn-watch`：OpenCode session 列舉、匯出 Markdown、跨 session 關鍵字檢索、DB watermark 監看輪詢（唯讀）。
16. **evolv** — `evolv-router` → `evolv-skill`：進化演算法閉環（S0-S6）、能力產生/驗證、A19/A20、holdout、rollback、人審；規則來源 `darwin-skill`。

## 5. 閉環六階段（chain-skill 風格）

1. **Plan** — 本 plan 與 spec（five-family GREEN report）對齊。
2. **Code** — 技能檔已建（skill-family + child skills）。
3. **Test** — 以 chain-skill/rev-skill 邏輯一致性檢查。
4. **Verify** — audit/rev-skill 通過：allow-list SSOT、hook 映射無衝突、Version Log 更新。
5. **Review** — whole-branch review（native 執行，no worker mechanism）。
6. **Close** — distill 成 skill-family SKILL.md，納入 allow-list SSOT、Version Log 更新。

## 6. Evolution — darwin-skill 進化規則

E0–E3／9 維 rubric／keep-revert 棘輪的規則單一來源為 `darwin-skill`。本 router 不重複其實作；需要進化時 hook `darwin-skill`，依它的流程執行。

## 7. Cross-family references（明確父節點）

When entering another family, explicit parent is noted：

| Target Family | Explicit Parent | Hook Child |
|---|---|---|
| `social-xxx` | `social-router` (parent) → `social-media-suite` (child/index) | social-media-suite v2.1.0 |
| `topic-xxx` / `obsidian-*` | `topic-router` (parent) → `skill-seek` + obsidian-*/`para-memory-files` (direct)；`topic-distill` 主父 `distill-router`、`topic-viz` 主父 `viz-router` (refer-only) | topic-distill v1.2.0；para-memory-files symlink→Paperclip |
| `push-xxx` | `push-repo` / `quantum-website` (parent) | 合併自 push-streamlit v1.3.1 |
| `viz-xxx` | `viz-router` (parent) → `mindmap-viz` (hook for SVG) | mindmap-viz (本工具) |
| `sci-xxx` | `sci-router` v2.0.0 (parent; goal→hook only) → `sci-sediment` v2.0.0 (Branch A 結果/驗證、Branch B 市場/商業計畫); `sci-research-distill` deprecated → `sci-sediment` | sci-sediment v2.0.0 |
| `paperclip-xxx` / `market-xxx` | `paperclip-router` (parent) → paperclip-*/marketing-* children | `video-market-analysis` 主父 `vid-router`，行銷視角跨家族參考 |
| `vid-xxx` / `remotion-*` | `vid-router` (parent) → video/remotion/video-agent children | `video-agent-jianying-editor` deprecated→`video-agent-editor` |
| `quant-xxx` | `quant-router` (parent) → quant/investment children | `quantdinger-atlascloud` (deploy/AtlasCloud LLM)；`quant-algo-auto` deprecated→risk-bt+channel+yt-vid |
| `llm-xxx` / `em-llm` / `quantum-llm` | `llm-router` (parent; 2026-11-26) → `quantum-llm` → `em-llm`（LLM-driven quantum/EM compute）；純 EM sim 可直接 hook `em-llm` | 量子本體知識仍屬 `quantum-router`；backend 規則由 `em-llm` owns |
| `txt-xxx` / `pptx-xxx` | `txt-router` (parent) → `txt-proc` / `pptx-manipulation`（主要 children）+ 10 特化 child（by goal） | `text2pptx-pipeline`／`txt-genoffice` deprecated→txt-proc，不 hook |
| `sssn-xxx` / session 對話 | `sssn-router` (parent) → `sssn-seek` / `sssn-watch` (by goal) | 列舉/匯出/檢索/DB watermark 監看輪詢；唯讀，不重複 child 規則 |
| `evolv-xxx` / evolution loop | `evolv-router` (parent) → `evolv-skill` (L1 執行) / `darwin-skill` (規則來源) / `chain-skill` (閉環治理) | S0-S6、E0-E3、A19/A20、holdout、rollback、人審；無 E2 不宣稱進化 |

- 「明確寫出其父節點」：每個 family 入口處標註 parent skill，避免歧義。
- 如需跨 family 流程，以 parent → hook chain 為序。

## Version Log

- 1.3.3 — 2026-12-07：Repo Sync Rule 指向 `~/oskill/SSOT.md`，宣告 `~/oskill` 為唯一上游、`~/oskill-work` deprecated；治理判定（allow-list）與可攜掛載清單的角色分工以該檔為準。
- 1.3.2 — 2026-12-06：同步 quant 家族接入點：`quant-router` child 清單納入 `quantdinger-atlascloud`（QuantDinger 部署 + Atlas Cloud/OpenAI 相容 LLM 後端）；更新 quant routing/index/cross-family 轉介文字。allow-list SSOT (`self-developed.list`) 已同步。
- 1.3.1 — 2026-11-27：新增 `evolv-router`（進化家族 parent／單一入口；把進化閉環規則 S0-S6、E0-E3、A19/A20、holdout、人審、rollback、單一假設、停止條件設計入 router；child 指向 `evolv-skill`，規則來源 hook `darwin-skill`，閉環治理 hook `chain-skill`）。同步 Index／Routing／Need-based predicate／hook 表／Function Set／Cross-family；僅更新 skill-family 索引路由，未改 allow-list SSOT（需另行確認）。
- 1.3.0 — 2026-11-27：新增 `skill-gvnor`（技能治理家族 parent／單一入口，audit／inspect／revised／CRUD 四能力 goal→hook＋統一七欄位 evidence bundle；比較 `writing-plans`／`writing-skills`／`using-superpowers` 後建立，只路由不重複 child 規則）。同步 Index／Routing／Need-based predicate／Cross-family／allow-list SSOT；`skill-crud` R/U 改 hook `skill-gvnor` 消除全文 drift。別名指向未改，僅文件化。
- 1.2.0 — 2026-11-26：新增 `dev-skill`（技能開發編排 SOP：一次建立新技能＋parent-child 鏈＋allow-list／交叉索引／changelog 同步的 D0–D6 流程；固化上輪 `skill-family llm-router` + `chain-skill quantum-llm, em-llm` 已完成流程）。同步 Index／allow-list SSOT；本機 develop 不 hook `audit-skill` 裁決一致。
- 1.1.9 — 2026-11-26：新增 LLM 家族 — `llm-router`（parent）→ `quantum-llm` → `em-llm`（`chain-skill quantum-llm, em-llm` 建立的 parent-child 鏈）；同步 Index／Routing／Need-based predicate／Cross-family 表；allow-list += `llm-router`, `quantum-llm`, `em-llm`。
- 1.1.8 — 2026-11-25：新增 `sssn-watch`（DB watermark 輪詢/關鍵字監看/變更報告，排程情境）；`sssn-router` v1.1.0 掛入 sssn-watch goal→hook；同步 Index／Routing／Need-based predicate／hook 表／Function Set／Cross-family。allow-list += `sssn-watch`。
- 1.1.7 — 2026-11-25：新增 `sssn-router` 家族（OpenCode session 對話 parent／單一入口：列舉/匯出 Markdown/跨 session 關鍵字檢索，hook `sssn-output`）；同步 Index／Routing／Need-based predicate／hook 表／Function Set／Cross-family。allow-list += `sssn-output`, `sssn-router`。
- 1.1.6 — 2026-11-25：`txt-router` v1.1.0 以 `skill-seek` 盤點 `pptx`／`ppt`／`投影片`／文件轉換規則，裁定「僅簡報相關」＋「路由規則進 parent」，新增 10 個特化 child 的 goal→hook 路由；技術規則仍留 child。同步 Index／hook 表／Cross-family 表；allow-list 不變（27 筆，無新增 skill）。
- 1.1.5 — 2026-11-24：新增 `txt-router` 家族（文件轉換 parent／入口：`txt-proc` text→md→pptx/md→docx、`pptx-manipulation` 既有 PPTX 編輯；`text2pptx-pipeline` deprecated→txt-proc 不 hook）；同步 Index／Routing／predicate／hook 表／Function Set／Cross-family，allow-list += txt-router（27 筆，candidate 一致）。
- 1.1.4 — 2026-11-24：新增 `topic-router` 家族（topic-xxx/xxx-topic + Obsidian 知識庫 obsidian-automation/obsidian-markdown/para-memory-files + skill-seek 承接 topic-seek）；語意分層避免雙父：`topic-distill` 主父 `distill-router`、`topic-viz` 主父 `viz-router`，本 router 僅命名入口轉介。`topic-post`/`topic-workflow-auto` deprecated 不 hook。同步 Index／Routing／predicate／hook 表／Function Set／Cross-family，allow-list += topic-router（26 筆，candidate 一致）。
- 1.1.3 — 2026-11-24：新增 `paperclip-router` 家族（paperclip-* 公司營運 + market-*/marketing-* 行銷職能，cross-family 標註 `video-market-analysis` 主父 `vid-router`）；同步 Index／Routing／Need-based predicate／hook 表／Function Set／Cross-family 表，allow-list += paperclip-router（candidate 一致）。
- 1.1.2 — 2026-11-24：新增 `vid-router` 家族（vid-xxx/xxx-vid/video-*/video-autopilot/remotion-*）；`video-agent-jianying-editor` deprecated 標註。同步 Index／Routing／hook 表／Function Set／Cross-family 表，allow-list += vid-router。
- 1.1.1 — 2026-11-24：quant 家族 `quant-algo-auto` 拆解 deprecated → `quant-risk-bt` + 新建 `quant-channel` + `yt-vid`；同步 index、predicate、hook 表。allow-list += quant-channel。
- 1.1.0 — 2026-11-24：Option A 合併（統一入口責任吸收自 `skill-router`）：新增「0. Self-developed Skills Index（absorbed from skill-router）+ Routing + Repo sync rule」段，Index 表新增 `skill-router` DEPRECATED 行，frontmatter version 1.0.0 → 1.1.0。
- 1.0.0 — 2026-11-24：初始建立。以五家族 GREEN 閉環為藍本，抽象出 parent → hook 下級 → hook 既有本機 → 功能集合（draw/push/social/mindmap/svg）→ 沉澱 的閉環；加入 darwin-skill 風格 S1-S6 進化機制與跨家族父節點對照表。

## Notes
- 使用者語言：繁體中文（文件 prose 以繁體中文為主）。
- no worker mechanism（已確認）。
- allow-list 為 SSOT（增刪 skill 先改 allow-list 再同步 Inventory）。
- report-only / skill-timer invariant：排程型變更不得 publish/commit。
- 憑證只記路徑存在 yes/no；token 不進 remote URL／git config／history。
- Evolution: 參考 darwin-skill S1-S6，可在 chain-skill 六階段下持續微調目錄/hook 映射。
Logic check: 2026-11-26 (rev-skill / quantum-website 規則搬移) — 現行引用同步指向 `quantum-website`；僅引用同步，規則語意不變。Gate 0 explicit consent；Gate 1 `skill-family-qw-move-pre.sha256`；Gate 2 RED `tests/test_quantum_website_rule_move.py`；Gate 3 GREEN；Gate 5 drift 僅預期檔。
Logic check: 2026-11-26 (dev-skill 沉澱) — 依使用者指令把上輪 `skill-family llm-router` + `chain-skill quantum-llm, em-llm` 流程沉澱為 `dev-skill` orchestrator（D0–D6）；只 hook 既有技能、不重述其規則。allow-list SSOT 先補 `dev-skill`，再同步本表 Index 與 `chain-skill` inventory；Version 1.1.9 → 1.2.0。本機 develop 不 hook `audit-skill` 一致。
Logic check: 2026-11-27 (skill-gvnor 索引同步) — allow-list SSOT 先補 `skill-gvnor`，再同步本表 Index／Routing／Cross-family 與 Version 1.3.0；`skill-crud` R/U 已 hook `skill-gvnor` 的異動同步反映於 Index 列。Gate 0 explicit consent（上輪授權＋「繼續」）；Gate 1 `skill-family-gvnor-index-pre.sha256`（0 findings，verdict APPROVE）；Gate 2 RED `tests/test_index_sync.py` 7 項（6 失敗、1 通過）；Gate 3 GREEN；Gate 5 drift verify。別名指向未改（`inspect-skill`→`chain-skill`／`inspec-skill` 現行），維持文件化。

Logic check: 2026-11-27 (chain-fix) — viz-router 列註冊 graphify（2026-11-27）+ toolkit-viz（展示平台 child）。孤兒 skill 補登。drift 只 SKILL.md，verdict APPROVE。

Logic check: 2026-11-27 (evolv-router 設計入路由) — 依使用者明確授權建立 `evolv-router`（S0-S6/E0-E3/A19/A20/holdout/rollback/人審/單一假設/results.tsv），child 指向 `evolv-skill`，規則來源 hook `darwin-skill`，閉環治理 hook `chain-skill`；同步 skill-family index/routing/predicate/hook/function/cross-family/version。Gate 0 consent 明確；Gate 1 baseline `skill-family-pre-evolv-router.sha256`；RED `/tmp/opencode/test_evolv_router_redgreen.py` 失敗後 GREEN 通過；re-audit/drift 見交付證據。未改 allow-list SSOT（未授權）。

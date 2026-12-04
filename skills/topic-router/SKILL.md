---
name: topic-router
description: >
  Use when the user asks about topic distillation/visualization/topic-post, Obsidian note linking/markdown/PARA memory, knowledge base workflows, or which topic/obsidian skill to use. topic 主題家族與 Obsidian 知識庫家族 parent / 單一入口：依目標把 request 轉介到既有 topic-* 命名技能（topic-distill／topic-viz，主父分別為 distill-router／viz-router）與 obsidian 知識管理技能（obsidian-automation／obsidian-markdown／para-memory-files），本身不重複 child 的領域規則；chain-skill 六階段閉環 + darwin-skill 進化規則（E0-E3 / 9 維 rubric / keep-revert 棘輪）。所有回覆／文件使用繁體中文（正體中文）。
version: "1.0.0"
user-invocable: true
---

# Topic Router — topic 主題家族 + Obsidian 知識庫家族父節點 / 單一入口

> 2026-11-24 重構整合：以 chain-skill 六階段閉環 + darwin-skill 進化規則建立。topic-router **只做「目標 → 轉介/hook child」決策**，不重複 child 的領域規則。整合範圍：`topic-xxx`／`xxx-topic` 命名技能 + obsidian 相關知識管理技能。

## 0. 雙父節點防護（語意分層，重要）

`topic-distill`／`topic-viz` 在本機已有明確主父，topic-router **不奪取主父角色**，只做「命名入口轉介」：

| Child | 主父（owns 規則） | topic-router 角色 | 避免雙父做法 |
|---|---|---|---|
| `topic-distill` (v1.2.0) | `distill-router`（蒸餾家族 parent） | 命名入口轉介：使用者說「topic 蒸餾/topic-distill」時導向，但實際蒸餾規則由 distill-router 承接 | goal→hook 表標「轉介→主父 distill-router」，不重複 hook 為本 router child |
| `topic-viz` (master, `.opencode`) | `viz-router`（viz 家族 parent） | 命名入口轉介：視覺化規則由 viz-router／topic-viz 承接 | 同上，標主父 viz-router |
| `topic-post` | `topic-distill`（deprecated 後 replaced_by） | 僅 historical，標 deprecated 不 hook | — |
| `topic-workflow-auto` | `topic-distill` + `distill-router`（deprecated 後 replaced_by） | 僅 historical，標 deprecated 不 hook | — |
| `skill-seek`（原 topic-seek） | 無（獨立索引技能） | 直接 hook：找/topic 技能索引 → `skill-seek` | 本 router 直接 hook |
| `obsidian-automation`／`obsidian-markdown`／`para-memory-files` | 無（本 router 首度建立父節點） | 直接 hook 為主父 | 本 router 直接 hook |

## 1. Parent Node — 目標 → 轉介/hook 決策（need-based predicate）

topic-router 是「topic 主題 + Obsidian 知識庫」的 **單一入口**：使用者提出相關需求時先載本 skill，再依目標轉介或 hook。判定依 **goal，不是 skill 名稱**；parent 不 inline child 步驟。

### topic-* 命名家族（轉介為主）

| Goal | Hook / 轉介 | Skip when |
|---|---|---|
| 特定主題蒸餾：本機找檔→subtopics→md 整合→web 充實→沉澱技能/網站/社群 | 轉介 → `distill-router`（主父）→ `topic-distill` (v1.2.0) | 僅檔案整理 → `distill-router` → `file-distill`；僅視覺化 → 下方 topic-viz |
| 重構/蒸餾技術文件→規格＋視覺化 demo 工具沉澱（architecture/flow/data charts/toolkit-viz） | 轉介 → `viz-router`（主父）→ `topic-viz`（master, `.opencode`） | 純文字蒸餾 → `distill-router` → `topic-distill` |
| 整理文件成社群貼文（FB/YouTube，PQC/QKD 等）、topic post | `topic-post` 已 DEPRECATED → `distill-router` → `topic-distill` + `social-router`/`social-post` | 視覺化卡片 → `topic-viz` |
| 主題蒸餾＋發布 S1-S6 自動化工作流 | `topic-workflow-auto` 已 DEPRECATED → `distill-router` → `topic-distill` + `push-router`/`social-router`（依發布目標） | — |
| 尋找/定位本機自行開發技能（關鍵字/Pattern，topic-seek 舊名） | `skill-seek`（直接 hook） | 要剖析技能鏈 → `audit-skill-chain`（跨家族） |

### Obsidian 知識庫家族（直接 hook 為主父）

| Goal | Hook（既有 child） | Skip when |
|---|---|---|
| 自動化 Obsidian 知識管理：筆記連結、個人知識庫工作流、批次整理 | `obsidian-automation` | 只寫單篇 md 語法 → `obsidian-markdown` |
| 編寫/編輯 Obsidian Flavored Markdown：wikilinks／embeds／callouts／properties／標籤 | `obsidian-markdown` | 要自動化工作流 → `obsidian-automation` |
| PARA 檔案式記憶系統：facts／daily notes／entity records／週彙整／recall／ tacit patterns | `para-memory-files`（symlink → Paperclip 實例） | 要 vaporize 沉澱成技能 → `distill-router` |
| 會議記錄／週報等筆記範本（非 Obsidian 專屬，邊緣） | `meeting-notes`／`weekly-report`（可選；一般筆記技能） | 嚴格 Obsidian 工作流 → 上面三個 child |

### Need-based predicate 細則
- 一個 request 命中單一 goal → 只 hook/轉介該 child，不廣播。
- 跨 goal（例：主題蒸餾 → 視覺化 → Obsidian 沉澱）→ 依序 `distill-router` → `viz-router` → `obsidian-*`，parent 只處理銜接。
- 邊界語意（children / 主父已宣告）：
  - `topic-distill` 主父 `distill-router`，`topic-viz` 主父 `viz-router` → topic-router 只做命名入口轉介，不宣稱擁有規則。
  - `obsidian-markdown`（單篇語法）vs `obsidian-automation`（工作流自動化）vs `para-memory-files`（PARA 記憶結構）→ 依 goal 分流。
  - `topic-post`／`topic-workflow-auto` 已 deprecated → 僅供追溯，不為現行 hook。
  - `skill-seek` 承接舊名 `topic-seek`，是直接 hook 的技能索引（非蒸餾流程）。
- `para-memory-files` 為 symlink 至 Paperclip 實例技能（`.claude/skills` → `.paperclip/instances/...`），hook 存在性驗證需解析 symlink。
- parent 不自行產出蒸餾/視覺化/筆記內容；children own their rules。

## 2. 既有本機 child 盤點（不另開發）

| Child | 型式 | 位置 | 狀態 | 主父 |
|---|---|---|---|---|
| `topic-distill` | `*-distill` | `.opencode/skills` | 1.2.0／活動（allow-list） | `distill-router`（本 router 轉介） |
| `topic-viz` | 蒸餾視覺化 | `.opencode/skills`（master） | 活動 | `viz-router`（本 router 轉介） |
| `topic-post` | 文件→社群貼文 | `.agents/skills` | DEPRECATED → `topic-distill` | historical |
| `topic-workflow-auto` | 蒸餾+發布工作流 | `~/.agents/skills-archive/` | 已封存 → `topic-distill` + `distill-router` | historical |
| `skill-seek`（原 topic-seek） | 技能索引 | `.agents/skills` | 1.0.0／活動 | 本 router 直接 hook |
| `obsidian-automation` | Obsidian 工作流 | `.agents/skills` | 活動 | 本 router（首度建立） |
| `obsidian-markdown` | Obsidian md 語法 | `.agents/skills` | 活動 | 本 router（首度建立） |
| `para-memory-files` | PARA 記憶 | `.claude/skills`（symlink→Paperclip） | 活動 | 本 router（首度建立） |
| `meeting-notes`／`weekly-report` | 筆記範本（邊緣） | `.agents/skills` | 活動 | 可選 hook |

- **不另開發**：以上 child 全部既有本機技能；topic-router 不新建重複技能。
- `.agents/skills/topic-viz` 舊版已封存（skills-archive）；僅 `.opencode/skills/topic-viz`（master）為活動版本。

## 3. 功能集合（Function Set）

1. **主題蒸餾轉介** — `distill-router` → `topic-distill`（本 router 不重複蒸餾規則）。
2. **視覺化轉介** — `viz-router` → `topic-viz`（本 router 不重複 viz 規則）。
3. **技能索引** — `skill-seek`（原 topic-seek）。
4. **Obsidian 工作流** — `obsidian-automation`。
5. **Obsidian md 語法** — `obsidian-markdown`。
6. **PARA 記憶** — `para-memory-files`。
7. **筆記範本（邊緣）** — `meeting-notes`／`weekly-report`。

## 4. 閉環六階段（chain-skill 風格）

1. **Plan** — 本 skill 與 topic/Obsidian 家族盤點對齊（topic-* 命名 + obsidian-* 知識管理；標註既有主父避免雙父）。
2. **Code** — 本 SKILL.md + child skills 既有，不另開發。
3. **Test** — darwin-skill E0 體檢 + chain-skill Logic Consistency Check（無雙父衝突、deprecated 不 hook）。
4. **Verify** — allow-list SSOT 同步（topic-router 納入）+ hook 目標存在性驗證（含 symlink 解析）。
5. **Review** — whole-branch review（native，no worker mechanism）。
6. **Close** — distill：Version Log + chain-skill Inventory + skill-family 索引同步。

## 5. Cross-family references（明確父節點）

| Target Family | Explicit Parent | 說明 |
|---|---|---|
| `distill-xxx` | `distill-router`（parent） | `topic-distill` 主父；topic-router 僅命名入口轉介 |
| `viz-xxx` | `viz-router`（parent）→ `topic-viz` | `topic-viz` 主父；topic-router 僅命名入口轉介 |
| `paperclip-xxx` / `market-xxx` | `paperclip-router`（parent） | `para-memory-files` symlink 源自 Paperclip 實例，底層平台操作看 paperclip-router |
| `social-xxx` | `social-router`（parent） | `topic-post` deprecated 後貼文發布導向 social 家族 |
| `skill-family` | `skill-family`（parent router，unified entry） | 跨家族路由總入口 |

- 跨家族流程以 parent → hook chain 為序；每個 family 入口標註 parent，避免歧義。
- topic-router 對 `topic-distill`／`topic-viz` 是「轉介」不是「擁有」，避免與 distill-router／viz-router 形成雙父。

## 6. Evolution — darwin-skill 進化規則

E0–E3／9 維 rubric／keep-revert 棘輪的規則單一來源為 `darwin-skill`。本 router 不重複其實作；需要進化時 hook `darwin-skill`，依它的流程執行。

## Version Log
- 1.0.0 — 2026-11-24：初始建立。以 chain-skill 六階段 + darwin-skill 進化規則重構 topic 主題家族（topic-xxx／xxx-topic）+ Obsidian 知識庫家族；語意分層避免雙父（topic-distill 主父 distill-router、topic-viz 主父 viz-router，本 router 僅命名入口轉介）；obsidian-automation／obsidian-markdown／para-memory-files 首度建立主父；topic-post／topic-workflow-auto deprecated 標註；skill-seek 承接 topic-seek 舊名。

## Notes
- 使用者語言：繁體中文（文件 prose 以繁體中文為主）。
- no worker mechanism（native 執行）。
- allow-list 為 SSOT：topic-router 納入改 allow-list 後同步 chain-skill / skill-family 索引。
- 不另開發：child 全部既有本機技能；蒸餾/ viz / social / paperclip 各有自己的 parent，不重複 hook。
- `para-memory-files` 為 symlink（`.claude/skills` → Paperclip 實例），存在性驗證需 `os.path.realpath`。

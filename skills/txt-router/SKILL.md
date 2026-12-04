---
name: txt-router
description: >
  文件轉換家族 parent / 單一入口：依目標把 request route 到 txt 家族 child skill（純文字→Markdown→PPTX、Markdown→Word、既有 PPTX 編輯/操作，以及由 skill-seek 盤點整合的簡報／文件轉換特化 child），本身不重複 child 的領域規則；chain-skill 六階段閉環 + darwin-skill 進化規則。Use when the user asks to convert text to pptx, text→md→pptx, Markdown→pptx/docx, generate slides from text, create/edit/manipulate PowerPoint files, HTML/Markdown to PPTX, presentation visual design, or which txt/pptx skill to use. 所有回覆／文件使用繁體中文（正體中文）。
version: "1.1.0"
user-invocable: true
---

# Txt Router — 文件轉換家族父節點 / 單一入口

> 2026-11-24 整合建立：`txt-router` **只做「目標 → hook child」決策**，不重複 child 的領域規則；實際轉換／編輯由 hooked child skill 承接。
> 2026-11-25 擴充：以 `skill-seek` 盤點 `pptx`／`ppt`／`投影片`／文件轉換規則，裁定「僅簡報相關」＋「路由規則進 parent」；10 個特化 child 的路由規則併入，技術規則仍留各 child。
> `skill-family` 是跨家族統一入口（上級 parent）；`txt-router` 是其下的 txt 家族 parent。

## 1. Parent Node — 目標 → hook 決策（need-based predicate）

| Goal | Hook（child） | Skip when |
|---|---|---|
| 純文字 → Markdown → PPTX／文字轉投影片／由大綱產生簡報／text to pptx／markdown 轉 pptx／genoffice 轉換 | `txt-proc` | 修改既有 `.pptx` → `pptx-manipulation`；只要 md → docx → `txt-proc`（AHHA 段）；明確 AI 一次成型 → `ai-slides` |
| Markdown → Word／md 轉 docx／Word 精簡版（刪空行、縮小行距與段落間距） | `txt-proc`（AHHA md→Word + python-docx `make_compact()` 規則） | 要 PPTX → `txt-proc`（PPTX 段）；Markdown → Office 泛用 → `md-to-office` |
| 既有 PowerPoint 檔案操作／pptx 編輯／加圖表／抓取文字／python-pptx 程式化建立或修改 | `pptx-manipulation` | 從零由純文字建立新簡報 → `txt-proc`；只要視覺規格 → `ppt-visual` |
| AI 一次成型完整簡報／由 outline 直接產出 polished slides／AI投影片 | `ai-slides` | 一般 text→md→pptx → `txt-proc` |
| 開發者導向投影片／dev slides／開發簡報 | `dev-slides` | 一般文字轉簡報 → `txt-proc` |
| HTML 投影片／HTML 簡報 | `html-slides` | 要 PPTX 檔 → `html-to-ppt`／`txt-proc` |
| HTML/Markdown → PPTX（Marp）／marp slides → pptx | `html-to-ppt` | 純 Markdown 投影片 → `md-slides`；一般文字 → `txt-proc` |
| 純 Markdown 投影片／Marp slides／markdown 轉簡報 | `md-slides` | HTML → PPTX → `html-to-ppt` |
| Markdown → Office（pandoc，含 PPTX）／md 轉 office | `md-to-office` | 只要 PPTX 且要 compact/theme → `txt-proc` |
| 簡報視覺設計／slide layout／visual concept／版面規格（不建檔） | `ppt-visual` | 要實際修改既有 `.pptx` → `pptx-manipulation` |
| 學術論文／研究筆記 → 中文 PPTX／文獻做 PPT／組會 PPT | `nature-paper2ppt` | 一般文字 → `txt-proc` |
| PowerPoint MCP 工具（create_pptx／extract_from_pptx／md_to_pptx／get_pptx_outline／pptx_to_html） | `office-mcp` | 單一檔案編輯 → `pptx-manipulation` |
| Office/PPTX → Markdown 擷取／office 轉 md | `office-to-md` | 只要文字擷取 → `pptx-manipulation` |
| `text2pptx-pipeline`／`txt-genoffice`（舊名） | `txt-proc`（deprecated 別名，不 hook） | 僅供回溯，不為現行 hook 目標 |

### Need-based predicate 細則

- 一個 request 命中單一 goal → 只 hook 該 child，不廣播。
- 來源是純文字／Markdown 且要「新簡報」→ `txt-proc`；來源是既有 `.pptx` 且要修改／擷取 → `pptx-manipulation`。
- `txt-proc` 為通用預設；`ai-slides`／`dev-slides`／`html-slides`／`html-to-ppt`／`md-slides`／`md-to-office`／`nature-paper2ppt` 為特化入口，依使用者明確格式／來源／領域切換，不同時 hook。
- `ppt-visual` 只給視覺規格；`office-mcp` 只給 PowerPoint MCP 工具；`office-to-md` 只做 Office → Markdown 擷取。
- `txt-proc` 同時具備 PPTX 產生與 md→Word 兩條管線；依 goal 使用對應段，不整份照抄 child 規則。
- `text2pptx-pipeline` 已 `deprecated → txt-proc`，`txt-genoffice` 亦同；兩者只保留給追溯，不列為 hook 目標。
- parent 不自行產出簡報／Word 檔，不重複 child 的工具、參數與測試規則。
- 本輪整合僅含「簡報／文件轉換」直接相關路由；`representation` 泛用語義、`pip install python-pptx` 套件清單、非簡報技能的 `create_pptx` 工具欄位一律排除。

## 2. 本機 child 盤點（不另開發）

| Child | 位置 | 狀態 | 角色 |
|---|---|---|---|
| `txt-proc` | `.opencode/skills` | 1.3.0／活動（主要） | text→md→pptx（python-pptx / genoffice CLI、compact、theme）；AHHA md→docx；Word compact 後處理 |
| `pptx-manipulation` | `.agents/skills` | 1.0／活動（主要） | python-pptx 既有簡報程式化建立／編輯／擷取（形狀、圖片、圖表、表格） |
| `ai-slides` | `.agents/skills` | 活動（installed） | AI 由大綱一次產生完整投影片 |
| `dev-slides` | `.agents/skills` | 活動（installed） | 開發者導向投影片／開發簡報 |
| `html-slides` | `.agents/skills` | 活動（installed） | HTML 投影片／HTML 簡報 |
| `html-to-ppt` | `.agents/skills` | 活動（installed） | HTML/Markdown → PPTX（Marp） |
| `md-slides` | `.agents/skills` | 活動（installed） | 純 Markdown 投影片（Marp → PPTX/HTML/PDF） |
| `md-to-office` | `.agents/skills` | 活動（installed） | Markdown → Office（pandoc，含 PPTX） |
| `ppt-visual` | `.agents/skills` | 活動（installed） | 簡報視覺設計／版面規格／圖形建議 |
| `nature-paper2ppt` | `.agents/skills` | 活動（installed） | 學術論文／研究筆記 → 中文 PPTX（含來源圖與講者註記） |
| `office-mcp` | `.agents/skills` | 活動（installed） | PowerPoint MCP 工具（create/extract/md_to_pptx/outline/html） |
| `office-to-md` | `.agents/skills` | 活動（installed） | Office/PPTX → Markdown 擷取 |
| `text2pptx-pipeline` | `.opencode/skills` | DEPRECATED → `txt-proc`（not hooked） | 僅供回溯 |
| `txt-genoffice` | `.opencode/skills` | DEPRECATED → `txt-proc`（not hooked） | 僅供回溯（補充別名） |

- 兩個主要活動 child（`txt-proc`、`pptx-manipulation`）為既有本機技能；10 個特化 child 為 `skill-seek` 盤點後併入路由，技術規則仍留在各 child，`txt-router` 不另開發或重寫。
- 全部 child 皆為既有本機技能；`txt-router` 只維護路由規則。

## 3. 功能集合（Function Set）

1. **文字轉簡報** — `txt-proc`：純文字 → Markdown → PPTX（含 compact／theme／genoffice CLI）。
2. **Markdown 轉 Word** — `txt-proc`：AHHA md→docx 工作流 + python-docx compact（`make_compact()`）。
3. **既有 PPTX 操作** — `pptx-manipulation`：python-pptx 編輯、加圖表／圖片／表格、擷取文字。
4. **特化簡報入口** — `ai-slides`／`dev-slides`／`html-slides`／`html-to-ppt`／`md-slides`／`md-to-office`／`nature-paper2ppt`：依格式／來源／領域切換，只路由不重複規則。
5. **簡報視覺與工具** — `ppt-visual`（視覺規格）、`office-mcp`（PowerPoint MCP 工具）。
6. **Office → Markdown** — `office-to-md`：PPTX/Office 擷取為 Markdown。
7. **別名回溯** — `text2pptx-pipeline`／`txt-genoffice`：deprecated → `txt-proc`，不 hook。

## 4. 閉環六階段（chain-skill 風格）

1. **Plan** — 本 skill 與 txt 家族盤點對齊（12 活動 child + 2 deprecated 別名；「僅簡報相關」界定）。
2. **Code** — 本 SKILL.md 更新路由表；child skills 既有，不另開發。
3. **Test** — chain-skill Logic Consistency Check（goal→hook 無衝突、hook 目標存在性、特化與通用入口不廣播）。
4. **Verify** — allow-list SSOT 同步（`txt-router` 已在內）+ `skill-family`／`chain-skill` 索引一致。
5. **Review** — whole-branch review（native，no worker mechanism）。
6. **Close** — distill：Version Log + 索引同步，納入 `skill-family` 路由表。

## 5. Cross-family references（明確父節點）

| Target Family | Explicit Parent | 說明 |
|---|---|---|
| `skill-family` | `skill-family`（上級 unified entry） | 跨家族路由總入口；本 router 是其下 txt 家族 parent |
| `vid-xxx` | `vid-router`（parent） | 影片需求，不屬文件轉換 |
| `viz-xxx` | `viz-router`（parent） | 視覺化／mindmap 需求，不屬文件轉換 |

- 跨家族流程以 parent → hook chain 為序；每個 family 入口標註 parent，避免歧義。

## 6. Evolution — darwin-skill 進化規則

E0–E3／9 維 rubric／keep-revert 棘輪的規則單一來源為 `darwin-skill`。本 router 不重複其實作；需要進化時 hook `darwin-skill`，依它的流程執行。

每次微調更新 Version Log，並同步 `skill-family`／`chain-skill` 索引。

## Version Log

- 1.0.0 — 2026-11-24：新建 txt 家族 parent／入口；整合 `txt-proc`、`pptx-manipulation` 兩活動 child；`text2pptx-pipeline`（及 `txt-genoffice`）標為 deprecated 別名、不 hook。同步 `skill-family` v1.1.5、`chain-skill` Inventory 與 `self-developed.list`。
- 1.1.0 — 2026-11-25：以 `skill-seek` 盤點 `pptx`／`ppt`／`投影片`／文件轉換規則，裁定「僅簡報相關」＋「路由規則進 parent」；新增 10 個特化 child（`ai-slides`、`dev-slides`、`html-slides`、`html-to-ppt`、`md-slides`、`md-to-office`、`ppt-visual`、`nature-paper2ppt`、`office-mcp`、`office-to-md`）的 goal→hook 路由；技術規則仍留 child。

## Notes

- 所有回覆與文件使用繁體中文（正體中文）。
- no worker mechanism（已確認）。
- allow-list 為 SSOT（增刪 skill 先改 allow-list 再同步索引）；本輪只改路由規則，無新增 skill，allow-list 不變（27 筆）。

---
name: distill-router
description: >
  蒸餾／沉澱家族 parent / 單一入口：依目標把 request route 到既有 *-distill 與蒸餾沉澱技能（file-distill 目錄主題沉澱、topic-distill 主題蒸餾 pipeline、sci-research-distill 學術→市場、sci-sediment 成果沉澱、cangjie-skill 拆書、huashu-nuwa 人物蒸餾、topic-viz 視覺化、impl-skill 工作流沉澱），本身不重複 child 的領域規則；chain-skill 六階段閉環 + darwin-skill 進化規則（E0-E3 / 9 維 rubric / keep-revert 棘輪）。Use when the user asks to distill/sediment topics, files, books, a person's thinking, research results, or work experience into reusable docs/skills, or which distill skill to use. 所有回覆／文件使用繁體中文（正體中文）。
version: "1.0.0"
user-invocable: true
---

# Distill Router — 蒸餾／沉澱家族父節點 / 單一入口

> 2026-11-24 重構整合：以 chain-skill 六階段閉環 + darwin-skill 進化規則建立。distill-router **只做「目標 → hook child」決策**，不重複 child 的領域規則；實際蒸餾／沉澱由 hooked child skill 承接。涵蓋 `*-distill` 型式（xxx-distill）與語意相近的蒸餾技能。

## 1. Parent Node — 目標 → hook 決策（need-based predicate）

distill-router 是蒸餾／沉澱家族的 **parent / 單一入口**：使用者提出蒸餾／沉澱需求時先載本 skill，再依目標 hook 既有 child。判定依 **goal，不是 skill 名稱**；parent 不 inline child 步驟。

| Goal | Hook（既有 child） | Skip when |
|---|---|---|
| 雜亂目錄依主題整理／檔案分類／去重／搬移計畫／subtopic 索引（`*-distill` 檔案版） | `file-distill` | 已明確主題→web 充實 → `topic-distill` |
| 特定主題 → 本機找檔 → md5 去重 → subtopics → 蒸餾整合 → web 充實 → 沉澱技能/網站/社群（`*-distill` 通用版） | `topic-distill` (v1.2.0) | 僅檔案整理 → `file-distill`；僅視覺化 → `topic-viz` |
| 學術/技術產品概念 → 市場研究與商業計劃／開發流程沉澱成 skill（`*-distill` 學術版） | `sci-research-distill` | 成果/模型驗證沉澱 → `sci-sediment` |
| 科學/物理成果、模型假設、驗證結論、計算擬合圖表的結構化沉澱 | `sci-sediment` | 產品概念→市場 → `sci-research-distill` |
| 拆書／把一本書蒸餾成可執行 skills | `cangjie-skill`（跨家族，見 §5） | 人物思維蒸餾 → `huashu-nuwa` |
| 人名/主題 → 深度調研 → 思維框架提煉 → 人物 Skill | `huashu-nuwa`（跨家族，見 §5） | 拆書 → `cangjie-skill` |
| 重構/蒸餾技術文件 → 規格 + 視覺化/demo 工具沉澱 | `topic-viz`（master） | 僅文字蒸餾 → `topic-distill` |
| 已完成工作/對話經驗 → 沉澱成可重用 skill（`~/.agents/skills` 條目） | `impl-skill`（跨家族，見 §5） | — |

### Need-based predicate 細則
- 一個 request 命中單一 goal → 只 hook 該 child，不廣播。
- 跨 goal（例：目錄整理 → 主題蒸餾 → 視覺化）→ 依序 hook `file-distill` → `topic-distill` → `topic-viz`，parent 只處理順序與銜接，不重複解釋。
- `*-distill` 型式（xxx-distill）：核心三技能 `file-distill` / `topic-distill` / `sci-research-distill` 為家族主幹；其他蒸餾語意技能標明跨家族父子關係（§5）。
- parent 不自行產出領域內容；children own their rules。

## 2. 既有本機 child 盤點（不另開發）

| Child | 型式 | 位置 | 版本／狀態 | 角色 |
|---|---|---|---|---|
| `file-distill` | `distill-*` | `.agents/skills` | 1.1.0／活動 | 目錄主題沉澱（6-phase classify + move log） |
| `topic-distill` | `*-distill` | `.opencode/skills` | 1.2.0／活動（allow-list） | 主題蒸餾通用 pipeline |
| `sci-research-distill` | `*-distill` | `.agents/skills` | 活動（sci 家族 child） | 學術→市場研究／流程沉澱 |
| `sci-sediment` | 沉澱 | `.agents/skills` | 1.1.1／活動（sci 家族） | 成果/模型驗證沉澱 |
| `topic-viz` | 蒸餾視覺化 | `.opencode/skills`（master） | 活動（viz 家族 child） | 規格 + 視覺化 demo 沉澱 |
| `cangjie-skill` | 蒸餾 | 本機 | 活動（跨家族） | 拆書→skills |
| `huashu-nuwa` | 蒸餾 | 本機 | 活動（跨家族） | 人物思維→skill |
| `impl-skill` | 沉澱 | 本機 | 活動（跨家族） | 工作經驗→skill |

- **不另開發**：以上 child 全部既有本機技能；distill-router 不新建重複蒸餾技能。

## 3. 功能集合（Function Set）

蒸餾家族功能模組映射到 child：

1. **檔案沉澱** — `file-distill`（目錄分類／去重／搬移）。
2. **主題蒸餾** — `topic-distill`（本機→subtopics→web→沉澱）。
3. **學術→市場** — `sci-research-distill`（產品概念→商業計劃）。
4. **成果沉澱** — `sci-sediment`（模型假設／驗證結論／圖表）。
5. **視覺化沉澱** — `topic-viz`（規格 + demo）。
6. **知識蒸餾（跨家族）** — `cangjie-skill`（拆書）、`huashu-nuwa`（人物）、`impl-skill`（工作經驗）。

## 4. 閉環六階段（chain-skill 風格）

1. **Plan** — 本 skill 與 distill 家族盤點對齊（核心 3 `*-distill` + 5 蒸餾沉澱 child）。
2. **Code** — 本 SKILL.md + child skills 既有，不另開發。
3. **Test** — darwin-skill E0 體檢 + chain-skill Logic Consistency Check（goal→hook 無衝突）。
4. **Verify** — allow-list SSOT 同步（distill-router 納入）+ hook 目標存在性驗證。
5. **Review** — whole-branch review（native，no worker mechanism）。
6. **Close** — distill：Version Log + chain-skill Inventory + skill-family 索引同步。

## 5. Cross-family references（明確父節點）

| Target Family | Explicit Parent | 說明 |
|---|---|---|
| `sci-xxx` | `sci-router`（parent）→ `sci-sediment` / `sci-research-distill` | 學術成果/市場研究蒸餾 |
| `topic-xxx` | `topic-distill`（parent，v1.2.0）→ `skill-seek` / `topic-viz` | 主題蒸餾/視覺化（`scenario-router` 已封存） |
| `viz-xxx` | `viz-router`（parent）→ `mindmap-viz` / `topic-viz` | 蒸餾結果視覺化 |
| `file-organizer` | `file-organizer`（parent）→ `file-distill`（child） | 檔案整理觸發蒸餾 |
| `skill-family` | `skill-family`（parent router，unified entry） | 跨家族路由總入口 |

- 跨家族流程以 parent → hook chain 為序；每個 family 入口標註 parent，避免歧義。
- `xxx-distill` 型式：`*-distill` 技能在各家族中做 child（如 `sci-research-distill` 之於 sci），本 router 統一從「蒸餾目標」視角 route。

## 6. Evolution — darwin-skill 進化規則

E0–E3／9 維 rubric／keep-revert 棘輪的規則單一來源為 `darwin-skill`。本 router 不重複其實作；需要進化時 hook `darwin-skill`，依它的流程執行。

## Version Log
- 1.0.0 — 2026-11-24：初始建立。以 chain-skill 六階段 + darwin-skill 進化規則重構 distill 家族（核心 3 `*-distill` + 5 蒸餾沉澱 child，含 xxx-distill 型式）；明確 parent/child、need-based predicate、跨家族父節點表、E0-E3 進化棘輪。

## Notes
- 使用者語言：繁體中文（文件 prose 以繁體中文為主）。
- no worker mechanism（native 執行）。
- allow-list 為 SSOT：distill-router 納入改 allow-list 後同步 chain-skill / skill-family 索引。
- 不另開發：child 全部既有本機技能。

---
name: sssn-router
description: >
  OpenCode session（對話）家族 parent / 單一入口：依目標把 request route 到既有 sssn-* child skill（列舉 session、匯出 Markdown、跨 session 關鍵字檢索、監看/輪詢新訊息），本身不重複 child 的領域規則；chain-skill 六階段閉環 + darwin-skill 進化規則（E0-E3 / 9 維 rubric / keep-revert 棘輪）。Use when the user asks to list sessions, find session id, export/backup a conversation to Markdown, search keyword across sessions, watch/poll sessions for new messages, or which sssn skill to use. 觸發詞：列 session、session id、備份對話、匯出 markdown、compact 前存檔、跨 session 搜尋、關鍵字在哪些對話、輪詢 session、監看 session、sssn-router。所有回覆／文件使用繁體中文（正體中文）。
version: "1.0.0"
user-invocable: true
---

# SSSN Router — Session／對話家族父節點 / 單一入口

> 2026-11-25 建立：以 chain-skill 六階段閉環 + darwin-skill 進化規則建立。sssn-router **只做「目標 → hook child」決策**，不重複 child 的領域規則；實際列舉／匯出／檢索由 hooked child skill 承接。

## 1. Parent Node — 目標 → hook 決策（need-based predicate）

sssn-router 是 session 對話家族的 **parent / 單一入口**：使用者提出 session 列舉、匯出、跨 session 檢索需求時先載本 skill，再依目標 hook 既有 child。判定依 **goal，不是 skill 名稱**；parent 不 inline child 步驟。

| Goal | Hook（既有 child） | Skip when |
|---|---|---|
| 列出 session／找 session id／辨識目前 session／判讀 top vs child | `sssn-seek`（Step 1–2.5） | 要匯出內容 → 同 child Step 3；要關鍵字搜尋 → Step 4 |
| 匯出／備份對話為 Markdown（compact 前快照、人讀交接） | `sssn-seek`（Step 3） | 需要完整逐字備份 → 依 child 指示保留官方 JSON；跨 session 關鍵字 → Step 4 |
| 跨 session 關鍵字／字眼檢索（含上下文、角色分布、彙整報告） | `sssn-seek`（Step 4，`session-search.py`） | 只要單一 session 內容 → Step 3 匯出後閱讀；**不要用 export+grep** |
| 監看/輪詢 session DB 的新訊息或關鍵字命中（watermark 變更報告、排程監看） | `sssn-watch`（`session-watch.py`） | 需要完整布林檢索上下文彙整 → `sssn-seek` Step 4；需要匯出 → Step 3；**不要用來輪詢背景 subagent 完成通知** |

### Need-based predicate 細則

- 一個 request 命中單一 goal → 只 hook 該 child 的對應流程，不廣播。
- 跨 goal（例：先找 session id → 再匯出）→ 依序執行 `sssn-seek` Step 1/2 → Step 3，parent 只處理順序與銜接，不重複 child 規則。
- 關鍵字檢索一律走 `sssn-seek` Step 4（`session-search.py` 查 DB 完整原文）；**禁止 export+grep**（有損匯出會造成假陰性）。
- parent 不自行查 DB、不自行匯出；children own their rules。

## 2. 既有本機 child 盤點（不另開發）

| Child | 位置 | 角色 | 能力邊界 |
|---|---|---|---|
| `sssn-seek` | `.agents/skills/sssn-seek` | Session 列舉／匯出／跨 session 檢索 | `session-export-to-md.py`（list/current/export）、`session-search.py`（布林查詢、上下文、彙整）；DB 唯讀 `mode=ro`，不建 FTS/index，不讀憑證 |
| `sssn-watch` | `.agents/skills/sssn-watch` | Session DB watermark 輪詢／變更報告 | `session-watch.py`（watermark state、關鍵字過濾、JSON/Markdown 報告、排程情境）；DB 唯讀 `mode=ro`，只寫 state-file |

- **不另開發**：sssn-seek/sssn-watch 已涵蓋目前 session 家族需求；sssn-router 不新建重複腳本或流程。

## 3. 功能集合（Function Set）

1. **列舉/定位** — `sssn-seek` Step 1–2.5：列全部 session、辨識 current、判讀 top/child。
2. **匯出備份** — `sssn-seek` Step 3：明確 id 匯出 Markdown；完整備份保留官方 JSON。
3. **跨 session 檢索** — `sssn-seek` Step 4：布林關鍵字、上下文視窗、角色分布、摘要+詳情報告。
4. **監看輪詢** — `sssn-watch`：watermark 偵測新訊息/關鍵字命中、變更報告、排程自動化。

## 4. 閉環六階段（chain-skill 風格）

1. **Plan** — 盤點 session 需求（列舉／匯出／檢索）與既有 `sssn-seek` 能力對齊。
2. **Code** — 本 SKILL.md 建立；child `sssn-seek` 既有，不另開發。
3. **Test** — darwin-skill E0 體檢 + chain-skill Logic Consistency Check（goal→hook 無衝突、child 路徑存在）。
4. **Verify** — allow-list SSOT 同步（sssn-router 納入）+ skill-family 索引更新。
5. **Review** — whole-branch review（native，no worker mechanism）。
6. **Close** — Version Log + chain-skill / skill-family 索引同步。

## 5. Cross-family references（明確父節點）

| Target Family | Explicit Parent | 說明 |
|---|---|---|
| `skill-family` | `skill-family`（parent router，unified entry） | 跨家族路由總入口；本 skill 納入 skill-family 索引 |
| `push-xxx` | `push-router`（parent） | 若需將匯出檔推送/同步，交由 push 家族處理 |
| `topic-xxx` / `obsidian-*` | `topic-router`（parent） | 匯出內容若要沉澱為知識庫/PARA，交由 topic/obsidian 家族 |

- 跨家族流程以 parent → hook chain 為序；每個 family 入口標註 parent，避免歧義。

## 6. Evolution — darwin-skill 進化規則

E0–E3／9 維 rubric／keep-revert 棘輪的規則單一來源為 `darwin-skill`。本 router 不重複其實作；需要進化時 hook `darwin-skill`，依它的流程執行。

## Version Log

- 1.1.0 — 2026-11-25：新增 `sssn-watch` child（DB watermark 輪詢/關鍵字監看/變更報告）；更新 goal→hook、child 盤點、功能集合。
- 1.0.0 — 2026-11-25：初始建立。sssn 家族 parent router；hook `sssn-seek`（列舉/匯出/跨 session 檢索）；chain-skill 六階段 + darwin-skill E0-E3 棘輪。

## Notes

- 使用者語言：繁體中文（文件 prose 以繁體中文為主）。
- no worker mechanism（native 執行）。
- allow-list 為 SSOT：sssn-router/sssn-seek 納入需改 allow-list 後同步 skill-family 索引。
- DB 唯讀原則由 `sssn-seek` child 持有；router 不重複宣告實作細節。
- 不另開發：child `sssn-seek` 已有完整能力。

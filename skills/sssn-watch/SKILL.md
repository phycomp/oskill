---
name: sssn-watch
description: >
  監看 OpenCode session DB 的新增/更新對話與關鍵字命中：以唯讀輪詢（poll）偵測自上次 watermark 後的新 session 或新訊息，輸出變更報告。適合排程/自動化（cron/every）或手動週期檢查。Use when the user wants to watch/poll sessions for new messages, keyword hits, or session activity changes; create a session monitoring report; or schedule periodic session DB checks. 觸發詞：輪詢 session、監看 session、watch sessions、session poll、新訊息監看、關鍵字監看。所有回覆／文件使用繁體中文（正體中文）。
version: "1.0.0"
user-invocable: true
---

# SSSN Watch — Session DB 監看 / 輪詢

> sssn 家族 child：負責「自上次 watermark 後有哪些新 session / 新訊息 / 關鍵字命中」。列舉/匯出交給 `sssn-seek`；路由交給 `sssn-router`。本 skill **只做 DB 唯讀輪詢與變更報告**，不重複 child 規則。

## 適用情境

- **DB 監看關鍵字/新訊息**：定期唯讀查 session DB，偵測新 session 或符合關鍵字/條件的新訊息，輸出變更報告（適合排程/自動化）。
- 例：每小時檢查是否有新對話提到 `openrouter`、`部署失敗`；每日產出 session 活動摘要；排程前後比對 session 變化。

## 不適用 / 邊界

- **不是背景 subagent 輪詢**：不要用本 skill 輪詢背景 subagent/背景指令是否完成；系統會在完成時通知。這裡的「輪詢」指唯讀查詢 OpenCode SQLite DB。
- **不是完整全文檢索替代**：複雜布林查詢/完整上下文彙整請用 `sssn-seek` Step 4（`session-search.py`）。
- **不是匯出替代**：要完整 Markdown 備份請用 `sssn-seek` Step 3。

## Quick Reference

| 需求 | 指令 |
|---|---|
| 首次建立基線（不輸出大量舊資料） | `python3 "$SSSNW" --init --state-file /tmp/opencode/sssn-watch.state.json` |
| 輪詢自上次 watermark 後的變化 | `python3 "$SSSNW" --state-file /tmp/opencode/sssn-watch.state.json` |
| 輪詢 + 關鍵字過濾 | `python3 "$SSSNW" --state-file ... --query 'openrouter and rust'` |
| 只看最近 N 小時（無 state） | `python3 "$SSSNW" --since 24h --query openrouter` |
| JSON 輸出（供自動化處理） | `python3 "$SSSNW" --state-file ... --json` |

```bash
SSSNW=/home/sam/.agents/skills/sssn-watch/scripts/session-watch.py
```

## 工作流程

1. **選定 scope**：全域/特定 project dir/僅 top session；必要時加 `--query`。
2. **建立 watermark**：首次用 `--init --state-file ...` 建立基線，避免把歷史資料當新訊息。
3. **輪詢**：手動執行或用 `automation.create` 建立 `every/cron` 排程；每次執行讀 state、查 DB、輸出 delta 報告、更新 state。
4. **處理結果**：有命中則輸出報告；無變化則安靜結束（exit 0）。需要深入內容時交給 `sssn-seek`。

## automation.create 範例（排程）

> 排程前確認使用者明確要求；action prompt 要有足夠上下文。

```js
// 範例：每小時監看 openrouter 相關新訊息
automation.create({
  name: "sssn-watch-openrouter",
  trigger: { type: "every", every: "1 hour" },
  action: {
    type: "prompt",
    prompt: "執行 SSSNW=/home/sam/.agents/skills/sssn-watch/scripts/session-watch.py；用 --state-file /tmp/opencode/sssn-watch-openrouter.state.json --query 'openrouter' 輪詢。若有新命中，摘要列出 session id/標題/時間/命中片段；若無變化，只回報無新增。"
  }
})
```

## 腳本介面（session-watch.py）

```bash
python3 "$SSSNW" --help
```

主要參數：
- `--state-file PATH`：watermark 狀態檔（JSON）。有 state 時只報告新於 watermark 的變化；執行後更新。
- `--init`：僅建立/更新 watermark 為目前 DB 最新點，不輸出歷史 delta。
- `--since 24h|7d|2026-11-25`：無 state 時的初始時間窗；預設 `24h`。
- `--query 'A and (B or C)'`：可選關鍵字過濾（大小寫不敏感子字串；支援簡單 AND/OR/括號，與 sssn-seek search 語意一致的子集）。
- `--top-only`：只看 top-level session。
- `--limit N`：最多列出 N 筆變更（預設 50）。
- `--json`：輸出 JSON。
- `--outdir DIR`：另存 Markdown 報告。

## 輸出契約

- 報告包含：snapshot 時間、watermark 前後、掃描範圍、新增/更新 session 數、命中訊息數、逐筆摘要（session id、title、kind、time、role、snippet）。
- 無變化時明確輸出 `No new matching messages.`（或 JSON `changes: []`）。
- DB 一律 `file:...?mode=ro` 唯讀；不建 index、不寫 DB。state-file 是本腳本唯一寫入。

## 與 sssn 家族關係

| Skill | 角色 |
|---|---|
| `sssn-router` | parent；依目標 route 到 sssn-watch / sssn-seek |
| `sssn-seek` | 列舉/匯出/跨 session 關鍵字檢索（完整查詢） |
| `sssn-watch` | 本 skill：watermark 輪詢、變更報告、排程監看 |

## Notes

- DB 路徑預設 `/home/sam/.local/share/opencode/opencode.db`（唯讀）；換機器先 `opencode debug paths` 確認。
- 報告輸出前 redact 常見 token 格式，避免憑證落盤。
- Version Log:
  - 1.0.0 — 2026-11-25：初版。DB watermark 輪詢、關鍵字過濾、JSON/Markdown 報告、automation.create 排程情境。

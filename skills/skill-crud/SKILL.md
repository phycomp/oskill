---
name: skill-crud
description: >
  DEPRECATED thin alias（2026-12-09 精煉併入治理四站鏈）。
  Use when 舊觸發詞「skill CRUD」「技能生命週期」命中時轉介，不要在本技能實作。
---

# Skill-CRUD — DEPRECATED thin alias

> 治理鏈已精煉為：`skill-gvnor`（入口）→ `impl-skill`（建立＋沉澱＋退役）＋`rev-skill`（修訂 Gate 0–6）→ `audit-skill`（把關）。本技能原 C/D 規則已併入 `impl-skill`「生命週期與退役」節，原 R/U 路由併入 `rev-skill` §6 與 `skill-gvnor` 路由表。

| 舊觸發 | 現行落點 |
|---|---|
| 建立新技能（一般） | `impl-skill`（輕量沉澱）→ `audit-skill` |
| 退役/刪除技能 | `impl-skill` 退役程序（先改 allow-list） |
| 審查/更新技能 | `rev-skill` Gate 0–6 |
| 不知走哪條 | `skill-gvnor` 入口 |

Logic check: 2026-12-09 — 精煉降 alias；規則 SSOT 已遷移，本檔不複製。

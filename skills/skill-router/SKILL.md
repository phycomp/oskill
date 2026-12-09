---
name: skill-router
description: >
  DEPRECATED thin alias → skill-family（索引/入口）+ push-router（同步）。
  Use when 舊觸發詞命中「skill router」「list my skills」「sync skills to oskill」
  「skill 已更新 push」時，先轉介再行動，不要在本技能實作。
---

# Skill Router — DEPRECATED thin alias

> 2026-12-09 分層重構：本技能原職責已拆分——技能索引與總入口 → `skill-family`（L0）；
> 同步到 repo 的規則 → `push-router` §6（SSOT）；技能治理 → `skill-gvnor`（L1）。
> 本檔只保留舊觸發詞轉介，不再含索引表或同步程序本體。

## 轉介表

| 舊觸發 | 現行落點 |
|---|---|
| list my skills / what skills do I have / skill router | `skill-family`（索引以 `~/.config/skill-timer/self-developed.list` 為準） |
| sync skills to oskill / skill 已更新 push | `push-router` §6（何時/推哪/程序/tally） |
| 建立/審查/修正/改名/退役技能 | `skill-gvnor`（goal→hook）→ `skill-crud`／`rev-skill`／`audit-skill` |

Logic check: 2026-12-09 — 分層重構降為 thin alias；同步 SSOT 全文遷至 push-router §6，索引權威回歸 skill-family＋skill-timer allow-list。

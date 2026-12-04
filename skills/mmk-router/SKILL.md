---
name: mmk-router
allowed-tools: []
description: >
  Use when 呈現成果 or presenting results in the model marketing / 3D模型商城 domain.
  Model Marketing Router (`mmk-router`) routes `model marketing` results to `mindmap-viz`, `graphify`, `toolkit-viz`, and sci-sediment with no fabricated profit.
---

# MMK Router — Model Marketing Router

`mmk-router` = **Model Marketing Router**。領域：`model marketing` / 模型行銷 / 3D模型商城 / cubic-router / 成果呈現。

## Source SSOT

- Source SSOT: `~/oskill/skills/mmk-router` / `/home/sam/oskill/skills/mmk-router`.
- `~/oskill/skills/mmk-router` is `mmk-router` 的唯一來源 SSOT。
- 只使用自行開發技能；不載入外部技能；不修改 allow-list；不修改 router 除非明確授權。
- 不 push；不 commit；不輸出 secret；不讀 `.env`；不讀 `mall.db`。

## Trigger

- `呈現成果`
- `檢視成果`（等同 `呈現成果`：呈現目錄夾實際檔案；app 需啟動＋health check，見 `~/AGENTS.md` 成果觸發規則）
- `model marketing`
- `Model Marketing Router`
- `3D模型商城`
- `cubic-router`
- `no actual profit`

## Route

`mmk-router` 只做 `model marketing` `呈現成果` → hook child 的路由，不自行編造商業成果。

> `沉澱成果` 不屬本 router：沉澱 session 成果到目錄由 `topic-distill` / `sci-sediment` / `task-changelog` 承接。

| Goal | Hook |
|---|---|
| mindmap SVG | `mindmap-viz` |
| codebase / architecture / graphify-out | `graphify` |
| 展示平台 / demo | `toolkit-viz` |
| 科研沉澱 / 結果證據 | `sci-sediment` |
| `viz-router` 父層 routing | `viz-router` 只在目標是視覺化 routing 時使用；避免遞迴 |

## CAUTION AS3 guardrails

`rev-skill` `CAUTION AS3` 已同意 guardrails：

- 只做 skill routing，不讀 secret，不輸出 secret。
- 不讀 peer skill 的敏感內容；不輸出 peer skill 內容；只輸出 hook 決策。
- 不修改 allow-list；不修改 router；不修改 skill 除非明確授權 + `rev-skill` Gate 0–6。
- `~/.agents/skills` / `~/.claude/skills` 非自行開發技能不預設載入。
- `CAUTION` 不變 `APPROVE`；no actual profit；no E2；no holdout；no L2；no push。

## Model marketing rules

- no actual profit；no fabricated GMV/ARR/users/license/creator consent/real payment/real provider。
- no real external 3D API；no real payment；no real provider；`pending_license_review`；`box_listed=false`；`net_profit_usd=null` unless costs_complete。
- no actual profit claim；scenario 不是 actual。
- no `.env` / `mall.db` / secrets；no `.env` read；no secret output。

## Logic check

- `mmk-router` hook target `mindmap-viz` / `graphify` / `toolkit-viz` / `sci-sediment` 以本機 skill 為準；不假裝 `mmk-router` 先前已存在。
- `rev-skill` pre report `/home/sam/skill-reports/viz-router-pre-20261201-170726.md` + `/home/sam/skill-reports/manifests/viz-router-pre.sha256`；`CAUTION AS3`；explicit consent received。

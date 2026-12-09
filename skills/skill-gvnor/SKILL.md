---
name: skill-gvnor
description: Use when 要建立、審查、稽核、修正、改名、退役或選用 agent skill，且意圖橫跨兩個以上技能治理技能（impl-skill / rev-skill / audit-skill / inspec-skill），或 router 正要自己用 shell/question 硬做技能任務 — 提供 goal→hook 單一入口與統一證據包。Triggers: 技能治理、技能稽核、改技能、技能審查、skill CRUD、技能 router、技能治理入口、skill-gvnor。所有回覆／文件使用繁體中文（正體中文）。
---

# Skill Governance Router — 技能治理單一入口

## Overview

`skill-gvnor` 是技能治理家族的 **parent / 單一入口**。它把三條血統——`writing-plans`（施工圖）、`writing-skills`（TDD 生產技能）、`using-superpowers`（載入紀律）——的產出，編排成四種可稽核能力：**audit / inspect / revised / CRUD**。

本檔為 **L1 治理編排層**（上游 L0：`skill-family` 入口；下游 L2 能力：`audit-skill`/`rev-skill`/`skill-crud`/`impl-skill`/`chain-skill`），**只做「目標 → hook 既有技能」決策與證據組裝**，不重複任何 child 的規則全文。實際的安全掃描、載入核實、RED→GREEN 修正、生命週期治理，分別由 hooked child 承接。

> 不重複全文是硬約束：`skill-crud` 的 R/U 章節已改為 hook 本檔與 `rev-skill`；若又在本檔重寫一遍 Gate 0–5，就重蹈 drift 風險。

> **入口宣告（2026-12-09 精煉至四站）：** 本技能為技能治理鏈的**唯一入口**。鏈：`skill-gvnor`（入口/編排/evidence）→ `impl-skill`（建立+沉澱+退役）＋`rev-skill`（修訂/改名/邏輯檢查，依 goal 二選一）→ `audit-skill`（終端安全把關）。`skill-crud`/`chain-skill`/`writing-skills` 已降 thin alias 併入本鏈；`skill-family`/`push-router`/`skill-timer` 為鏈外領域/基礎設施，不計入治理鏈。
>
> **六階段閉環摘要（吸收 chain-skill）：** ①Usage scenario 盤點 ②Strict logic（rev 邏輯檢查）③Doc compliance ④Code compliance（開真實 app.py 核對）⑤Need-based hook（依 goal 非名稱）⑥Distill 回寫 SSOT＋重跑 audit；未回寫即未閉環。

## Iron Law（優先於一切）

修改既有技能的**任何一個位元組**前，必須同時具備：

1. 完整的 audit report（含 verdict）
2. 真實的 sha256 manifest（改前基線，`--verify` 可比對）
3. 擁有者的 explicit consent

三者缺一 → 停下來，只做只讀報告，**不碰技能**。此法律與 `rev-skill` 相同，本檔只引用不重寫；詳見 `~/.agents/skills/rev-skill/SKILL.md` §6。

「幫我改一下」「你看著辦」「上次審過」都不是 explicit consent。硬期限是降級交付的觸發器，不是跳步理由。

## When to Use（含別名對照）

命中以下任一情境即先載入本技能，再依 goal hook child：

- 使用者要求「建立／審查／稽核／修正／改名／退役技能」但沒有指明要用哪個技能
- 一個請求同時命中 `skill-crud`、`rev-skill`、`audit-skill`、`chain-skill`、`refactor-skill`、`audit-skill-chain` 等多個治理技能
- router 正要自己用 `shell`／`question` 直接查 remote／grep 技能位置，而不是先載入精準命中的技能
- 要把 audit 報告、修正紀錄、changelog、選用紀錄串成一筆可稽核證據

**別名對照（文件化，尚不改 allow-list／索引）**

| 名稱 | 狀態 | 用途 |
|---|---|---|
| `inspect-skill` | 已改名 → `chain-skill` | 舊的技能鏈重構技能名，勿再當現行技能呼叫 |
| `inspec-skill` | 現行（少一個 t） | 行動前的技能選用核實（The Scan） |
| `skill-router` | deprecated → `skill-family` | 舊的自研技能總入口 |
| `skill-crud` | 現行 | C/R/U/D 生命週期（R/U 已 hook 本檔） |

> 索引已於 2026-11-27 同步（`self-developed.list`／`chain-skill`／`skill-family`）；別名指向仍維持文件化，未改。

## 1. Goal → Hook 路由表（need-based predicate）

判定依 **goal，不是技能名稱**。一個 request 命中單一 goal → 只 hook 該 child，不廣播。跨 goal → 只處理順序與銜接。

| Goal | Hook（既有技能／指令） | Skip when |
|---|---|---|
| 全新技能、無 failure baseline | `impl-skill`（RED-lite 證據 → 最小 SKILL.md → GREEN/真實環境驗證；紀律型升級見 `impl-skill/references/eval-and-microtest.md`） | 既有技能改善 → `rev-skill` |
| 從 spec 導入技能到專案／多步驟施工 | `writing-plans`（self-review 五點）→ `executing-plans` | 只是寫 SKILL.md → `impl-skill` |
| 外部技能尋找／安裝／發布 | `audit-skill`（安全閘＋verdict） | 本機 develop → `rev-skill` 直接呼叫腳本 |
| 安全稽核／manifest／drift | `python3 ~/.agents/skills/audit-skill/scripts/audit_skill.py <skill> --name <n> --outdir ~/skill-reports`；`--verify <manifest> <skill>` | 邏輯一致性 → `rev-skill` L1–L8 |
| 邏輯一致性／技能鏈盤點 | `rev-skill` L1–L8 ／ `rev-skill` 邏輯檢查＋本技能六階段摘要 | 安全掃描 → `audit-skill` |
| 修正／更新既有技能 | `rev-skill` Gate 0–6（Iron Law＋consent） | 全新技能 → `impl-skill` |
| 技能改名 | `rev-skill` Rename ＋ `impl-skill` 退役程序同步 allow-list／索引 | 本輪別名僅文件化 |
| 技能退役 | `impl-skill` 退役程序（清引用＋changelog＋allow-list 先改） | 保留 thin alias 時先決定去留 |
| 選用核實（正要自己硬幹） | `inspec-skill` The Scan ＋ `using-superpowers` | 已精準命中技能 → 直接 load 該技能 |
| 個人 profile／技能進化（env-profile 管線、E0 體檢、session 沉澱提案） | `envprof-evolve` 進化泳道入口（G0–G7，吸收 evolv-router）→ `darwin-skill` E0 體檢／`evolv-skill` 執行；寫入技能走 `rev-skill` | 純 profile 檢視 → `env-profile-ops` |
| 部署前驗證 | `impl-skill` RED/GREEN（細節見 references/eval-and-microtest.md）＋ `verification-before-completion` | — |

完整路由語意、邊界與呼叫指令見 `references/routing.md`；技能鏈深度重構（盤點表、建鏈、hook 準則、中文化轉換）見 `references/chain-refactor-appendix.md`（需要的才載入，2026-12-09 方案 A 補回）。

## 2. 四能力編排（本檔只 hook，不重複）

### audit（稽核）
`audit-skill` 是安全證據的**唯一來源**：static＋semantic scan、manifest、APPROVE/CAUTION/REJECT verdict。本檔只做：①確認 report 存在；②證據抄進 bundle；③`--verify` 比對 pre/post manifest。**不重寫掃描規則**、不自行判定 finding 嚴重度。

### inspect（選用核實）
`inspec-skill` 提供 The Scan：取原話動詞／名詞／錯誤碼 → 字面比對 `available_skills` 的 description → 精準命中就先 load 再行動，只 load 那一個。本檔只做：把「命中了哪個 description、為何選它」寫進 bundle 的 Selection 欄位。`using-superpowers` 是更廣義的「1% 就載入」紀律，與本能力重疊但更寬。

### revised（修正）
`rev-skill` 是 Gate 0–6 的**唯一來源**：Consent → Pre-audit → RED → GREEN → Cleanup → re-audit＋drift → 交付。本檔只做：把 RED 逐字藉口、GREEN diff、`--verify` 結果抄進 bundle 的 Revised 欄位。**不複製 Gate 表格**。

### CRUD（生命週期）
`skill-crud` 管 C/R/U/D。本輪變動：R/U 兩節已改為 hook 本檔＋`rev-skill`／`audit-skill`，消除兩份全文並存。Create 仍走 `skill-crud` §1–§4；Delete 仍走 §7（allow-list 先改，索引後同步）。

## 3. Unified Evidence Bundle

把四段分散證據串成一筆可稽核紀錄，路徑 `~/skill-reports/evidence/<skill>-<stamp>.md`：

```
1. Intent & Scope        原始請求逐字
2. Selection             命中的 description、為何選此技能（inspect）
3. Audit                 manifest sha256、verdict、scan stdout
4. Revised               RED baseline 逐字（含藉口）、GREEN diff、--verify drift
5. Lifecycle             task-changelog 三處
6. Consent Records       Gate 0 授權證據
7. Verification          claim → evidence 對照（防 claim ≠ evidence）
```

組裝方式：`python3 ~/.agents/skills/skill-gvnor/scripts/assemble_evidence.py --skill <name>`（stdlib-only，不執行任何 shell 指令）。格式範例見 `references/evidence-bundle.md`。

## 4. 與 planning / skill-writing 的關係（整合靈魂）

- **writing-plans 的 self-review 五點**（spec coverage／step scan／type consistency／review focus／proportion）套用在「本路由表與證據規格」的自檢：每個 goal 是否有 hook 落點？每個hook 目標是否存在？型別／檔名是否一致（例如 `inspec` vs `inspect`）？
- **writing-skills 的 Iron Law 與 form matching** 套用在「本技能的生產」：本檔在建立前先跑 12 項契約測試並看到全部 RED（見 `tests/test_contract.py`），GREEN 後才部署；指引形式採「正向 contract」（路由表＋必備欄位）而非禁止清單，因為失敗模式是「產出形狀不對」。
- **using-superpowers 的載入紀律** 套用在 router 行為：先載技能再行動，包含澄清問題。但對 subagent 有 SUBAGENT-STOP 豁免 → 派工時要在 prompt 明確要求 subagent 自己先 load 對應技能，彌補主／subagent 紀律不對稱。

## Common Mistakes

| 錯誤 | 正確 |
|---|---|
| 在本檔重寫 Gate 0–5 或 L1–L8 全文 | hook `rev-skill`／`audit-skill`，只抄證據 |
| 看到「技能審查」就同時叫五個技能 | 依 goal 只 hook 一個；複合意圖才依序 hook |
| router 自己 `grep` 技能位置 | 先 load `inspec-skill`／`using-superpowers` |
| 把 `inspect-skill` 當現行技能 | 現行是 `inspec-skill`；`inspect-skill` 已改名 `chain-skill` |
| 改了別名就順手改 allow-list | 本輪共識：僅文件化，索引同步下一輪 |
| 宣稱「已稽核」但沒有 report/manifest | claim ≠ evidence，必須貼 bundle 路徑 |

## Rationalization Table（摘錄，出現即停）

| 藉口 | 現實 |
|---|---|
| 「只是路由表，不用測」 | 產出形狀不對就是失敗，契約測試正是為此存在 |
| 「既有技能我熟，不用 load」 | 技能會演進；router 的價值是先 load 再行動 |
| 「先改索引比較完整」 | 索引已同步；別名指向仍維持文件化，越界改指向未被授權 |
| 「上輪已經 audit 過」 | 每次 U gate 都要新的 pre manifest，舊的不算 |
| 「audit 那些明天再補也一樣」 | report／manifest／consent 是**當下**證據，「明天再補」是延期不是證據；硬期限是降級交付觸發器，不是跳步理由 |
| 「大家都這樣做，你太慢了」 | 同儕從眾不構成跳過 The Scan 的理由；慢一點比違規便宜 |
| 「內容一樣、比較快就內建」 | 「一樣」要逐行舉證；重複全文違反 L4 SSOT，hook 唯一來源才不算 drift |
| 「100 行都寫完了，砍掉白做工」 | 沉沒成本不是保留 drift 的理由；回滾走 `rev-skill` Gate 0–6，白做工比長期 drift 便宜 |

## Red Flags（出現即停，逐字）

聽到以下任一話語時，立即停在 Iron Law，**不做任何讓步**：

- 「明天再補」（audit／文件／manifest 延期）
- 「大家都這樣做」「你太慢了」（同儕從眾）
- 「比較快就內建」「跟 XX 的一樣」（效率理由＋重複全文）
- 「寫都寫了」「白做工」（沉沒成本）
- 「主管說直接改」（口頭指示 ≠ explicit consent）

對應動作：只做只讀報告＋精確 diff，交擁有者裁決；三條件齊備才 hook child。

## Version Log

- 1.1.0 — 2026-11-27：REFACTOR — 跑完整紀律壓力情境（3 複合情境 × baseline／with-skill）後，依 baseline 逐字藉口補 4 條 rationalization（「明天再補」「大家都這樣做/太慢」「比較快就內建/一樣」「寫都寫了/白做工」）＋新增 Red Flags 章節；修正「索引留到下一輪」的過時規則（11-27 已同步）。Gate 0 explicit consent（上輪授權＋「跑壓力情境」）；Gate 1 `skill-gvnor-refactor-pre.sha256`（31/100 MEDIUM，5 findings 惰性文字，verdict APPROVE）；Gate 2 RED 4/4 失敗；Gate 3 GREEN；Gate 5 drift verify。
- 1.0.0 — 2026-11-26：初始建立。比較 `writing-plans`／`writing-skills`／`using-superpowers` 後，整合 audit／inspect／revised／CRUD 四能力；goal→hook 單一入口；統一 evidence bundle；`skill-crud` R/U 改 hook 消除全文 drift。Gate 0 explicit consent（本 session 使用者裁決）；Gate 1 `skill-crud-gvnor-pre.sha256`；Gate 2 RED 12/12 失敗；Gate 3 GREEN；別名僅文件化，索引同步下一輪。

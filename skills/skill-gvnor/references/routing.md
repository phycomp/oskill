# Routing Reference — goal→hook 完整語意

本檔是 `skill-gvnor` 的 heavy reference，只在需要精確呼叫指令或處理跨 goal 銜接時載入。規則本體在各 hooked child skill，本檔只描述**如何銜接**。

## 0. 命中判定

1. 取使用者原話的動詞／名詞／錯誤症狀（例如「稽核」「CAUTION」「404」「改名」「退役」）。
2. 字面比對本檔路由表的 Goal 欄——**不靠技能名稱猜**。
3. 單一 goal → 只 hook 該 child。複合 goal → 依序 hook，本技能只管順序與證據交接，不重複解釋 child 的規則。
4. 若router自己正要 `shell`／`question` 做技能查找 → 先 hook `inspec-skill` 的 The Scan，命中就 load 精準技能再行動。

## 1. 路由表（完整）

| # | Goal | Hook | 呼叫方式 | Skip when |
|---|---|---|---|---|
| C1 | 全新技能、無 failure baseline | `writing-skills` → `skill-crud` C | 先跑無技能 baseline（RED），逐字記錄違規，再寫最小 SKILL.md | 既有技能改善 → `rev-skill` |
| P1 | 從 spec 導入技能到專案／多步驟施工 | `writing-plans` → `executing-plans` | 施工圖含精介面（Consumes/Produces）；self-review 五點後交接 | 只是寫 SKILL.md → `writing-skills` |
| A1 | 外部技能尋找／安裝／發布 | `audit-skill` | `npx skills find` → 原始檔 → Content Summary → scan → verdict → 明確同意才 add | 本機 develop → `rev-skill` 直接呼叫腳本 |
| A2 | 安全稽核／manifest／drift | `audit-skill/scripts/audit_skill.py` | `python3 ~/.agents/skills/audit-skill/scripts/audit_skill.py "<skill>" --name <n> --outdir ~/skill-reports`；drift 用 `--verify <manifest> <skill>` | 邏輯一致性 → R1 |
| R1 | 邏輯一致性 | `rev-skill` L1–L8 | 逐項給證據，FAIL 寫回 SKILL.md 或交擁有者 | 安全掃描 → A2 |
| R2 | 技能鏈盤點／去重 | `chain-skill` | 六階段：使用情境→嚴格邏輯→文件合規→程式合規→need-based hook→寫回重審 | — |
| U1 | 修正／更新既有技能 | `rev-skill` Gate 0–6 | Consent→Pre-audit→RED→GREEN→Cleanup→re-audit+drift→交付 | 全新技能 → C1 |
| U2 | 改名 | `rev-skill` Rename ＋ `chain-skill` D | 同步 frontmatter／README／父技能引用／allow-list；本輪僅文件化，不改索引 | — |
| D1 | 退役／刪除 | `skill-crud` D | 決定 alias vs 移除 → 先改 allow-list → 同步索引 → `grep -rl` 清引用 → 寫 task-changelog | — |
| I1 | 選用核實（router 正要自己硬幹） | `inspec-skill` ＋ `using-superpowers` | The Scan：動詞／名詞／錯誤碼 → description 字面比對 → 精準命中先 load 再行動 | 已 load 精準技能 → 直接照做 |
| V1 | 部署前驗證 | `writing-skills` ＋ `verification-before-completion` | RED 3+ 複合壓力＋no-guidance 控制組；每變體 5+ reps、手讀命中 | — |

## 2. 邊界語意（避免相鄰技能打架）

- `audit-skill` **明確排除本機 develop／update**（2026-11-26 裁決）→ 本機改技能走 U1（`rev-skill` 直接呼叫腳本），不 hook 安全閘的完整流程。
- `rev-skill` **故意不帶掃描器副本** → 任何 audit 都 A2 呼叫 canonical 腳本，本技能不自帶、不重寫。
- `skill-crud` R/U 已 hook 本檔 → 遇到「技能審查／技能稽核」時，先由本檔判定 goal，不要再同時載 `skill-crud` 全文去比對同一件事。
- `inspec-skill`（現行）vs `chain-skill`（原 `inspect-skill` 改名）→ 選用核實走 I1，技能鏈重構走 R2；別名表見 SKILL.md。
- `inspector` 不存在；若看到 `inspect-skill` 的引用，一律視為指向 `chain-skill` 的舊名。

## 3. 跨 goal 銜接範例

**「幫我審查並修正 skill-crud」**（複合：R1 + U1）
1. 先 I1 確認 description 命中 → load 本技能。
2. U1 Gate 0：確認 explicit consent；無 consent 只做只讀報告。
3. A2 產生 pre report＋manifest（Gate 1）。
4. R1 做 L1–L8 逐項證據，列出的 FAIL 交給 U1。
5. U1 Gate 2 RED → Gate 3 GREEN → Gate 4 Cleanup → Gate 5 re-audit＋`--verify`（DRIFT 預期）。
6. 全部證據抄進 evidence bundle；寫 task-changelog。

**「找個技能來做 X」**（單一 I1）
1. The Scan 比對 description → 命中就 load 那一個，只 load 精準命中那個。
2. 沒命中才用常規工具；不要 load「好像有關」的所有技能。

## 4. 派工 subagent 的補充規則

`using-superpowers` 的 SUBAGENT-STOP 讓 subagent 忽略載入紀律，形成主／subagent 不對稱。因此派工 prompt 必須明確要求 subagent：

- 動手前自己 load 精準命中的技能
- 回報時貼上 evidence bundle 路徑，而非只說「已完成」
- 遇到技能治理任務先 hook 本技能，不要自己用 shell 硬做

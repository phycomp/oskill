---
name: evolv-router
description: >
  進化家族 parent / 單一入口：依目標把技能進化需求 route 到 evolv-skill（L1 執行）與 darwin-skill（E0-E3 / 9 維 rubric / keep-revert 棘輪規則來源），並以 chain-skill 六階段閉環治理變更。本身不重複 child 的領域規則；只定義進化閉環決策、證據閘門、回滾與人審。Use when the user asks to evolve a skill, design/run an evolution loop, verify evolution capability, improve evolution algorithm, or which evolution skill to use. 所有回覆／文件使用繁體中文（正體中文）。
version: "1.0.0"
user-invocable: true
allowed-tools: Read
---

# Evolv Router — 進化家族父節點 / 單一入口

> 2026-11-27 建立：把「設計進化演算法 → 產生進化能力 → 驗證進化能力 → 改進演算法」設計為可稽核閉環。`evolv-router` **只做目標 → hook 決策與證據閘門**，不重複 child 的領域規則；實際 L1 執行由 `evolv-skill` 承接。

## 1. Parent Node — 目標 → hook 決策（need-based predicate）

| Goal | Hook（既有 child） | Skip when |
|---|---|---|
| 執行技能進化、E0–E3、盲評、棘輪、holdout、A19/A20、results.tsv | `evolv-skill` | 只是想理解演算法設計，不執行 |
| 進化規則來源、9 維 rubric、keep-revert、證據階梯定義 | `darwin-skill` | `evolv-skill` 已足夠且無需查規則來源 |
| 變更涉及技能集合重構、parent-child 鏈、閉環治理 | `chain-skill` | 單一技能內部評估且不改鏈 |
| 修改既有技能檔案 | `skill-gvnor` → `rev-skill` / `audit-skill` | 只產生設計文件，不碰 skill 位元組 |
| 缺 E2 能力或僅需體檢 | 停在 L0/E0-E1 報告 | 使用者明確要求實跑且有額度/評委 |

**預設路由**：進化執行 → `evolv-skill`；規則裁決 → `darwin-skill`；治理/審計 → `skill-gvnor`。

### 禁止分岔宣告（唯一入口）

**本技能是技能進化目標的唯一入口**。child 技能（`evolv-skill`、`darwin-skill`、`chain-skill`、`skill-gvnor`）不得被直接 description 命中而繞過本 router；除非本 router 明確 hook，否則不得自行展開 S0–S6 閉環或 E0–E3 裁決。

- 反向錨點：`evolv-skill`／`darwin-skill` 已於 SKILL.md 標 `Entry: 由 evolv-router hook`；`chain-skill` 由唯一閉環契約定位為共享 loop。
- 唯一性檢查：任何新進化技能若宣稱「進化單一入口」，須先與本表比對；重複持有 S0–S6／E0–E3／A19/A20 全文即視為分支，須收斂為 hook。

## 2. 不可動區（Invariants）

- 無 audit report + sha256 manifest + explicit consent，不改任何 skill 位元組。
- 無 E2，不宣稱「已驗證」「可交付」「已進化」。
- 一輪只改 **單一假設**（one hypothesis per round）。
- holdout 負值、`b < a`、invariant 違反、未授權副作用 → **rollback**。
- 不改 frontmatter permissions；不安裝技能；不新增 router；不 git push（除非另有明確授權）。
- 憑證/token/私鑰/cookie 不落盤、不進日誌、不進報告。

## 3. 閉環狀態機（S0–S6）

| 階段 | 輸入 | 動作 | 輸出 | 閘門／失敗 |
|---|---|---|---|---|
| **S0 定錨** | 目標、不可動區、預算、停手條件 | 定義假設、指標、L0/L1/L2 | `spec.yaml` | 缺目標/停手條件 → 停止 |
| **S1 基線** | 現行快照 `S0` | E0 體檢 + E1 讀評 + E2 基線 | `baseline/`, `results.tsv` | 無 E2 → 只可評估，不可宣稱進化 |
| **S2 產生候選** | 失敗證據 | 產生 **單一假設**；刪＞改＞移＞加 | `hypothesis.md`, `candidate.patch` | 無證據假設丟棄 |
| **S3 Dev 驗證** | `S_k`, `S_k+1`, dev set | 盲評、tally、A19、A20、checks | `votes/`, `tally.json`, `factcheck.md` | veto → rollback |
| **S4 Holdout/真機** | 保留候選 | holdout；必要時 E3 | `holdout.json`, `e3.md` | holdout 負或 checks 倒退 → rollback + 人審 |
| **S5 改進演算法** | 本輪證據 | 只調一個政策參數 | `policy-delta.md` | 無證據不得放寬標準 |
| **S6 人審封存** | diff、證據包 | 人審 checkpoint、決定 keep/stop/next | `evidence-bundle.md` | 未核准不得宣稱可交付 |

## 4. 證據階梯（E0–E3）

| 等級 | 可支持宣稱 | 不可支持宣稱 |
|---|---|---|
| **E0** | 格式/路由/體積/引用/安全風險 | 任何效果提升 |
| **E1** | 可能毛病、優先順序 | 已驗證/可交付 |
| **E2** | 候選優於基線/裸跑（盲評實跑） | 真實外部環境穩定性 |
| **E3** | 特定真實環境可交付 | 其他任務/模型/環境也成立 |

## 5. 裁決規則（先命中即停）

1. 任一 invariant 違反 → **rollback**。
2. **A19** 抄襲成立：該題不計勝負；全題成立 → 該輪作廢重跑。
3. **A20** factcheck 分離：核實型指控獨立紀錄，不混入 prefer 票。
4. checks 倒退（`b < a`）→ **rollback**。
5. `win > lose` → keep。
6. `win == lose > 0` 且新版更短 → keep。
7. `win == lose == 0` 或 `lose > win` → **rollback**。
8. 人審可覆寫，但必須在 `results.tsv` note 寫明理由與證據。

## 6. 產生進化能力（Generation）

- 輸入只允許：失敗檢查項、transcript、tally、factcheck、使用者明確口味。
- 輸出必須有：`hypothesis`、`預期影響指標`、`風險`、`回滾點`、`不動區`。
- 禁止：一次改多處、為湊分加章節、用 E1 讀評替代 E2。

## 7. 改進演算法（Meta-Loop）

S5 每輪最多調 **一個**政策參數：測試集品質、評委校準、停手條件、體積預算、裁決規則。任何放寬必須有證據與風險紀錄；不得用自評分數冒充 E2。

## 8. 停止條件

- 連續 2 輪 rollback/revert。
- 連續 2 輪「多數只是略好」且無 checks 增益。
- 預算耗盡。
- 缺 E2 執行能力（無額度/無評委/無子代理）→ 降級為 E0/E1 報告。
- 證據缺口（缺票、缺 key、缺 transcript）→ 停止並標示無效。

## 9. Hook 下級

| Child | 角色 | 邊界 |
|---|---|---|
| `evolv-skill` | L1 進化執行：E0/E1/E2、盲評、棘輪、tally、A19/A20 | 本 router 不重複其腳本/協定細節 |
| `darwin-skill` | 進化規則來源：E0–E3、9 維 rubric、keep-revert | 只引用，不重寫 |
| `chain-skill` | 六階段閉環治理、parent-child 鏈 | 變更跨技能時 hook |
| `skill-gvnor` | 技能治理單一入口 | 修改技能檔案前必經此入口 |

## 10. 最小驗收清單

- [ ] spec 含目標、不可動區、預算、停手條件。
- [ ] dev/holdout 測試集存在且 checks 可客觀核對。
- [ ] E0/E1/E2 證據分離；無 E2 不宣稱 keep。
- [ ] A19/A20 有獨立紀錄。
- [ ] 每輪單一假設，有 diff 與回滾點。
- [ ] holdout 負值或 checks 倒退會 rollback。
- [ ] 人審 checkpoint 有明確記錄。
- [ ] 未驗證項目單獨列出。

## Version Log

- 1.0.0 — 2026-11-27：初始建立。依使用者授權建立 `evolv-router`，將進化閉環規則（S0–S6、E0–E3、A19/A20、holdout、人審、rollback、單一假設、停止條件）設計入 router；child 指向 `evolv-skill`，規則來源 hook `darwin-skill`，閉環治理 hook `chain-skill`。

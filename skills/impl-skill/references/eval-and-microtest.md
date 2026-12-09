# impl-skill references — Eval / Micro-test / 部署檢查（自 skill-crud 全文還原，2026-12-09）

> 來源：oskill git `fd0f7b6:skills/skill-crud/SKILL.md` §3.5、§4（精煉時降 alias 遺失細節，依方案 A 補回）。本檔為 impl-skill 紀律型升級與部署驗證的細節附錄；輕量沉澱仍走 SKILL.md 主流程。

### 3.5 TDD 紀律（Iron Law）

```
NO SKILL WITHOUT A FAILING TEST FIRST
```

新技能與既有技能的編輯都適用。先寫技能再測 → 刪掉重來；沒測就改 → 同樣違規。沒有「簡單新增」「只是加一節」「文件更新」的例外。

**TDD 對應表：**

| TDD 概念 | 技能建立 |
|---|---|
| 測試案例 | subagent 的壓力情境 |
| 生產程式 | SKILL.md |
| RED | 沒有技能時 agent 違規（baseline） |
| GREEN | 有技能時 agent 遵守 |
| Refactor | 補漏洞同時維持遵守 |
| 先寫測試 | 寫技能前先跑 baseline |
| 看它失敗 | 逐字記錄 agent 的合理化話術 |
| 最小程式 | 只針對那些違規寫技能 |

**依技能類型測：**

- **Discipline-enforcing（規則／要求）**：學術題 + 壓力情境（時間、沉沒成本、權威、疲憊）＋多重壓力；成功 = 最大壓力下仍遵守。
- **Technique（how-to）**：應用情境、變化情境、缺資訊測試；成功 = 新情境正確套用。
- **Pattern（心智模型）**：辨識情境、應用情境、反例；成功 = 正確判斷何時用／不用。
- **Reference（文件／API）**：檢索情境、應用情境、缺口測試；成功 = 找到並正確套用。

**Micro-test（我先驗 wording 再跑完整情境）：** fresh context 單一取樣、一定要有 no-guidance 對照組、每變體 5+ 次、手動讀每個命中（模板回顯與引述的反例會假陽性）、variance 本身是指標（五次五種解讀代表 wording 還沒約束力）。micro-test 不取代紀律型技能的完整壓力情境。

**常見合理化（全部都要測過才部署）：**

| 藉口 | 現實 |
|---|---|
| 技能很明顯 | 你清楚 ≠ 其他 agent 清楚 |
| 只是 reference | reference 也會有缺口、不清楚的段落 |
| 測太麻煩 | 測 15 分鐘比上線後除錯便宜 |
| 有問題再說 | 問題 = agent 不會用；上線前測 |
| 我很有信心 | 過度自信保證有問題 |
| 學術審查夠了 | 讀 ≠ 用；測應用情境 |
| 沒時間 | 部署沒測的技能更浪費時間 |

**Anti-patterns：** 敘事型範例、多語言稀釋、流程圖裡放程式碼、通用標籤（helper1、step3）。

## 4. Eval 迴圈與部署

### 4.1 測試案例

寫完草稿後，想 2–3 個真實使用者會說的測試提示，給使用者看過再跑。存到 `evals/evals.json`（先只寫 prompt，不寫 assertions）：

```json
{
  "skill_name": "example-skill",
  "evals": [
    {"id": 1, "prompt": "User's task prompt", "expected_output": "...", "files": []}
  ]
}
```

### 4.2 執行（不中斷的一次連續序列）

在同一個 turn 為每個案例 spawn 兩個 subagent：一個帶技能、一個 baseline。**不要先跑完 with-skill 再回頭跑 baseline**——同時啟動才能同時完成。

- 工作區：技能目錄的同層 `<skill-name>-workspace/`，按 `iteration-N/eval-ID/with_skill/outputs/` 組織；with-skill 與 baseline 皆然。
- 每個案例寫 `eval_metadata.json`（`eval_id`、`eval_name`、`prompt`、`assertions`），名稱用描述性名稱不是 eval-0。
- Baseline：建立新技能 = 完全沒技能（存 `without_skill/outputs/`）；改善既有技能 = 舊版快照（先 `cp -r` 到 `skill-snapshot/`）。

**同時（不要空等）**：起草客觀、可驗證、名字描述清楚的 assertions，更新 `eval_metadata.json` 與 `evals.json`，並向使用者解釋會在 viewer 看到什麼。主觀技能別硬塞 assertions。

**每次 subagent 完成通知**：立刻把 `total_tokens`、`duration_ms` 存到該 run 的 `timing.json`（只有通知當下拿得到）。

**收尾：**

1. 評分：grader 讀 `agents/grader.md`，寫 `grading.json`；expectations 陣列欄位必須是 `text`／`passed`／`evidence`。可程式檢查的用腳本，不要用眼睛。
2. 彙整：`python -m scripts.aggregate_benchmark <workspace>/iteration-N --skill-name <name>` → `benchmark.json` / `benchmark.md`（pass_rate、時間、tokens、mean±stddev、delta）。with_skill 排在 baseline 前。
3. Analyst pass：讀 benchmark，找出總數字藏起來的模式（永遠通過的非區分性 assertion、高變異的 flaky eval、時間／token 取捨）。
4. **把結果給人看之前先產生 viewer**：`nohup python <skill-creator>/eval-viewer/generate_review.py <workspace>/iteration-N --skill-name "<name>" --benchmark <...>/benchmark.json &`（iteration 2+ 加 `--previous-workspace`）。無顯示環境用 `--static <output_path>` 產獨立 HTML。
5. 告訴使用者兩個分頁：Outputs（可逐案例留言）、Benchmark（量化比較）。

**讀回饋**：使用者完成後讀 `feedback.json`（`reviews[].feedback`，空字串代表沒意見）；完成後 kill viewer。

### 4.3 改善與收斂

- 從回饋**一般化**，不要為少數範例做 overfit 的小修補或壓迫式 MUST。
- 精簡 prompt：讀 transcript 而不只是最終輸出，刪掉浪費時間的指令。
- 解釋 why：把所有「為什麼」傳達給模型；發現自己寫全大寫 ALWAYS／NEVER 是警訊，改寫成理解。
- 找重複工作：若每個案例 subagent 都自己寫了類似 helper，就寫一次放 `scripts/`。
- 改善後重跑全部案例到 `iteration-N+1/`（含 baseline），再產 viewer 給人看，反覆到使用者滿意、回饋全空、或不再有實質進步。

### 4.4 Description 優化（技能完成後）

1. 產生 20 個真實測試查詢（8–10 should-trigger、8–10 should-not-trigger）。負面案例要是「near-miss」——共享關鍵字但其實需要別的技能；不要明顯無關。查詢要具體（檔案路徑、欄位名、URL、情境、大小寫/錯字）。
2. 用 `assets/eval_review.html` 取代佔位符、讓使用者編輯、輸出 `eval_set.json`。
3. 背景跑 `python -m scripts.run_loop --eval-set <path> --skill-path <path> --model <目前 session 模型> --max-iterations 5 --verbose`；60/40 train/test，每查詢跑 3 次，最多 5 輪，以 test 分數選 `best_description`（避免 overfit）。
4. 套用 `best_description`，前後對照並報告分數。

### 4.5 部署

部署前 STOP，逐項完成檢查（不要批次建立多個技能、不要在當前技能驗證前往下一個）：

- [ ] 壓力情境（紀律型 3+ 複合壓力）與 WITHOUT-skill baseline 逐字記錄
- [ ] frontmatter `name`／`description` 合法、描述以 `Use when...` 開頭
- [ ] 針對 baseline 違規寫最小技能；引導形式符合失敗類型
- [ ] 行為塑造型已做 micro-test（5+ reps、對照組、手動讀命中）
- [ ] 一個好範例、WITH-skill 情境通過
- [ ] 新合理化已補對策、rationalization 表與 red flags、重測
- [ ] commit／push（若適用）

---

# R — Review（審查／讀取）

R 的目的是**證明**技能可以安全使用，不是「讀過了」。任何「完成／PASS／已驗證」都是宣稱，不是證據。

> 2026-11-26 重構：本節原為 `audit-skill`／`rev-skill`／`chain-skill` 規則的全文轉述，與那些技能形成兩份獨立維護的文字（違反 L4）。現改為 goal→hook：先載 `skill-gvnor` 判定 goal，再由它 hook 對應 child；本節只保留「在哪裡找規則、證據放哪」的索引，不重複規則全文。

| 需求 | Hook（唯一規則來源） | 證據落點 |
|---|---|---|
| 安全閘門（report／verdict／manifest／scan／false-positive／信任錨） | `audit-skill`；`skill-gvnor` §1 A1/A2 | `~/skill-reports/<name>-<stamp>.md`＋`manifests/<name>.sha256` |
| 邏輯一致性 L1–L8、FAIL 寫回 | `rev-skill` Logic Consistency Check；`skill-gvnor` §1 R1 | evidence bundle §4 |
| 盤點去重、allow-list SSOT、索引同步 | `chain-skill`；`skill-gvnor` §1 R2 | `~/.config/skill-timer/self-developed.list`＋索引表 |

統一證據：`python3 ~/.agents/skills/skill-gvnor/scripts/assemble_evidence.py --skill <name>` → `~/skill-reports/evidence/<name>-<stamp>.md`（七個必備欄位）。

---

# U — Update（修改既有技能）

> 2026-11-26 重構：本節原為 `rev-skill` Gate 0–5 的全文轉述，與 `rev-skill` 形成兩份獨立維護的文字。現改為 goal→hook：Iron Law 與完整 Gate 0–6 的**唯一規則來源是 `rev-skill`**，本節只保留入口與證據要求。

## 6. 不可協商的 Iron Law（hook `rev-skill` §6）

> **No report + no sha256 manifest + no explicit consent → 不碰 skill 的任何一個位元組。**

「修一下 skill」**不包含** audit 與 update 的授權。完整判定、擁有者定義、硬期限降級、CAUTION guardrails 具體化、常見合理化表，見 `~/.agents/skills/rev-skill/SKILL.md` §6 與 §6.2——本節不重複。

## 6.1 Gate 0–6（hook `rev-skill`；本節只列順序與證據落點）

| Gate | 動作 | 唯一規則來源 | 證據落點 |
|---|---|---|---|
| 0 Consent | explicit 授權＋精確 diff | `rev-skill` Gate 0 | bundle §6 |
| 1 Pre-audit | audit_skill.py 產生 pre manifest | `rev-skill` Gate 1／`audit-skill` | `manifests/<skill>-pre.sha256` |
| 2 RED | `<skill>/tests/` 寫失敗測試 | `rev-skill` Gate 2 | bundle §4 |
| 3 GREEN | 最小修正＋同步 SKILL.md | `rev-skill` Gate 3 | bundle §4 |
| 4 Cleanup | 清 bytecode／cache | `rev-skill` Gate 4 | bundle §4 |
| 5 Re-audit + drift | `--verify` 對 pre manifest | `rev-skill` Gate 5 | bundle §3/§4 |
| 6 交付 | report＋manifest＋RED→GREEN＋consent＋drift | `rev-skill` Gate 6 | bundle §7 |

**精確 diff 要在 Gate 0 就呈現**；`--verify` 出現非預期檔名要停下來查，不能靜默接受。兩句話在此保留是為了 router 能在不載入 `rev-skill` 全文時也能正確停下來，其餘規則一律 hook。

---

# D — Delete／Deprecate（退役／刪除）

1. **先決定去留**：擁有者明確決定「保留 thin alias」或「整個移除」。alias 是公開介面，留著就要維護並寫進 checklist。
2. **先改 SSOT**：`~/.config/skill-timer/self-developed.list` 刪掉該名，再同步 `chain-skill` 盤點表、`skill-family` 路由索引（原 `skill-router` 已 deprecated thin alias）等索引表；不要留下孤兒技能。
3. **清引用**：`grep -rl "<old-name>" ~/.agents/skills ~/.opencode/skills ~/.claude/skills` 全數更新；確認沒有 hook 指向已移除能力。
4. **歷史日誌保留**：`task-changelog` 的舊事件記錄記載舊路徑屬事實，不修改。
5. **寫一筆變異日誌**：依 `task-changelog`，新增／修改／刪除技能都要在交付前寫 `logs/YYYY-MM-DD-<slug>.md`，並同步 `references/log-index.md` 與 `CHANGELOG.md`（三處契約缺一即未完成）。

---

## 來源與維護

- 合併來源：`skill-creator`（草稿／eval／description 優化）、`writing-skills`（TDD 寫作／frontmatter／discovery／bulletproofing）、`writing-plans`（規格→可驗收任務）。
- 治理來源：`skill-gvnor`（goal→hook 單一入口＋統一 evidence bundle）、`audit-skill`（報告／manifest／verdict）、`rev-skill`（Gate 0–6 與 Logic check）、`chain-skill`（去重／索引／閉環）、`task-changelog`（異動日誌）。
- Logic check: 2026-11-26 — R/U 兩節改為 hook `skill-gvnor`，移除 Gate 0–5 與 L1–L8 全文轉述，消除與 `rev-skill`／`audit-skill` 的漂移風險；別名僅文件化，索引同步下一輪。Gate 0 explicit consent（本 session 使用者裁決）；Gate 1 `skill-crud-gvnor-pre.sha256`；Gate 2 RED 12/12 契約測試失敗；Gate 3 GREEN；Gate 5 drift verify。
- Logic check: 2026-11-25 — 初版；合併三份來源為 C/R/U/D 單一全文，加入衝突裁決、CRUD 對照表、Gate 0–5 與退役同步規則。安裝於 `~/.agents/skills/skill-crud/` 並納入 self-developed allow-list。

## 4. Eval 迴圈與部署

### 4.1 測試案例

寫完草稿後，想 2–3 個真實使用者會說的測試提示，給使用者看過再跑。存到 `evals/evals.json`（先只寫 prompt，不寫 assertions）：

```json
{
  "skill_name": "example-skill",
  "evals": [
    {"id": 1, "prompt": "User's task prompt", "expected_output": "...", "files": []}
  ]
}
```

### 4.2 執行（不中斷的一次連續序列）

在同一個 turn 為每個案例 spawn 兩個 subagent：一個帶技能、一個 baseline。**不要先跑完 with-skill 再回頭跑 baseline**——同時啟動才能同時完成。

- 工作區：技能目錄的同層 `<skill-name>-workspace/`，按 `iteration-N/eval-ID/with_skill/outputs/` 組織；with-skill 與 baseline 皆然。
- 每個案例寫 `eval_metadata.json`（`eval_id`、`eval_name`、`prompt`、`assertions`），名稱用描述性名稱不是 eval-0。
- Baseline：建立新技能 = 完全沒技能（存 `without_skill/outputs/`）；改善既有技能 = 舊版快照（先 `cp -r` 到 `skill-snapshot/`）。

**同時（不要空等）**：起草客觀、可驗證、名字描述清楚的 assertions，更新 `eval_metadata.json` 與 `evals.json`，並向使用者解釋會在 viewer 看到什麼。主觀技能別硬塞 assertions。

**每次 subagent 完成通知**：立刻把 `total_tokens`、`duration_ms` 存到該 run 的 `timing.json`（只有通知當下拿得到）。

**收尾：**

1. 評分：grader 讀 `agents/grader.md`，寫 `grading.json`；expectations 陣列欄位必須是 `text`／`passed`／`evidence`。可程式檢查的用腳本，不要用眼睛。
2. 彙整：`python -m scripts.aggregate_benchmark <workspace>/iteration-N --skill-name <name>` → `benchmark.json` / `benchmark.md`（pass_rate、時間、tokens、mean±stddev、delta）。with_skill 排在 baseline 前。
3. Analyst pass：讀 benchmark，找出總數字藏起來的模式（永遠通過的非區分性 assertion、高變異的 flaky eval、時間／token 取捨）。
4. **把結果給人看之前先產生 viewer**：`nohup python <skill-creator>/eval-viewer/generate_review.py <workspace>/iteration-N --skill-name "<name>" --benchmark <...>/benchmark.json &`（iteration 2+ 加 `--previous-workspace`）。無顯示環境用 `--static <output_path>` 產獨立 HTML。
5. 告訴使用者兩個分頁：Outputs（可逐案例留言）、Benchmark（量化比較）。

**讀回饋**：使用者完成後讀 `feedback.json`（`reviews[].feedback`，空字串代表沒意見）；完成後 kill viewer。

### 4.3 改善與收斂

- 從回饋**一般化**，不要為少數範例做 overfit 的小修補或壓迫式 MUST。
- 精簡 prompt：讀 transcript 而不只是最終輸出，刪掉浪費時間的指令。
- 解釋 why：把所有「為什麼」傳達給模型；發現自己寫全大寫 ALWAYS／NEVER 是警訊，改寫成理解。
- 找重複工作：若每個案例 subagent 都自己寫了類似 helper，就寫一次放 `scripts/`。
- 改善後重跑全部案例到 `iteration-N+1/`（含 baseline），再產 viewer 給人看，反覆到使用者滿意、回饋全空、或不再有實質進步。

### 4.4 Description 優化（技能完成後）

1. 產生 20 個真實測試查詢（8–10 should-trigger、8–10 should-not-trigger）。負面案例要是「near-miss」——共享關鍵字但其實需要別的技能；不要明顯無關。查詢要具體（檔案路徑、欄位名、URL、情境、大小寫/錯字）。
2. 用 `assets/eval_review.html` 取代佔位符、讓使用者編輯、輸出 `eval_set.json`。
3. 背景跑 `python -m scripts.run_loop --eval-set <path> --skill-path <path> --model <目前 session 模型> --max-iterations 5 --verbose`；60/40 train/test，每查詢跑 3 次，最多 5 輪，以 test 分數選 `best_description`（避免 overfit）。
4. 套用 `best_description`，前後對照並報告分數。

### 4.5 部署

部署前 STOP，逐項完成檢查（不要批次建立多個技能、不要在當前技能驗證前往下一個）：

- [ ] 壓力情境（紀律型 3+ 複合壓力）與 WITHOUT-skill baseline 逐字記錄
- [ ] frontmatter `name`／`description` 合法、描述以 `Use when...` 開頭
- [ ] 針對 baseline 違規寫最小技能；引導形式符合失敗類型
- [ ] 行為塑造型已做 micro-test（5+ reps、對照組、手動讀命中）
- [ ] 一個好範例、WITH-skill 情境通過
- [ ] 新合理化已補對策、rationalization 表與 red flags、重測
- [ ] commit／push（若適用）

---

# R — Review（審查／讀取）

R 的目的是**證明**技能可以安全使用，不是「讀過了」。任何「完成／PASS／已驗證」都是宣稱，不是證據。

> 2026-11-26 重構：本節原為 `audit-skill`／`rev-skill`／`chain-skill` 規則的全文轉述，與那些技能形成兩份獨立維護的文字（違反 L4）。現改為 goal→hook：先載 `skill-gvnor` 判定 goal，再由它 hook 對應 child；本節只保留「在哪裡找規則、證據放哪」的索引，不重複規則全文。

| 需求 | Hook（唯一規則來源） | 證據落點 |
|---|---|---|
| 安全閘門（report／verdict／manifest／scan／false-positive／信任錨） | `audit-skill`；`skill-gvnor` §1 A1/A2 | `~/skill-reports/<name>-<stamp>.md`＋`manifests/<name>.sha256` |
| 邏輯一致性 L1–L8、FAIL 寫回 | `rev-skill` Logic Consistency Check；`skill-gvnor` §1 R1 | evidence bundle §4 |
| 盤點去重、allow-list SSOT、索引同步 | `chain-skill`；`skill-gvnor` §1 R2 | `~/.config/skill-timer/self-developed.list`＋索引表 |

統一證據：`python3 ~/.agents/skills/skill-gvnor/scripts/assemble_evidence.py --skill <name>` → `~/skill-reports/evidence/<name>-<stamp>.md`（七個必備欄位）。

---

# U — Update（修改既有技能）

> 2026-11-26 重構：本節原為 `rev-skill` Gate 0–5 的全文轉述，與 `rev-skill` 形成兩份獨立維護的文字。現改為 goal→hook：Iron Law 與完整 Gate 0–6 的**唯一規則來源是 `rev-skill`**，本節只保留入口與證據要求。

## 6. 不可協商的 Iron Law（hook `rev-skill` §6）

> **No report + no sha256 manifest + no explicit consent → 不碰 skill 的任何一個位元組。**

「修一下 skill」**不包含** audit 與 update 的授權。完整判定、擁有者定義、硬期限降級、CAUTION guardrails 具體化、常見合理化表，見 `~/.agents/skills/rev-skill/SKILL.md` §6 與 §6.2——本節不重複。

## 6.1 Gate 0–6（hook `rev-skill`；本節只列順序與證據落點）

| Gate | 動作 | 唯一規則來源 | 證據落點 |
|---|---|---|---|
| 0 Consent | explicit 授權＋精確 diff | `rev-skill` Gate 0 | bundle §6 |
| 1 Pre-audit | audit_skill.py 產生 pre manifest | `rev-skill` Gate 1／`audit-skill` | `manifests/<skill>-pre.sha256` |
| 2 RED | `<skill>/tests/` 寫失敗測試 | `rev-skill` Gate 2 | bundle §4 |
| 3 GREEN | 最小修正＋同步 SKILL.md | `rev-skill` Gate 3 | bundle §4 |
| 4 Cleanup | 清 bytecode／cache | `rev-skill` Gate 4 | bundle §4 |
| 5 Re-audit + drift | `--verify` 對 pre manifest | `rev-skill` Gate 5 | bundle §3/§4 |
| 6 交付 | report＋manifest＋RED→GREEN＋consent＋drift | `rev-skill` Gate 6 | bundle §7 |

**精確 diff 要在 Gate 0 就呈現**；`--verify` 出現非預期檔名要停下來查，不能靜默接受。兩句話在此保留是為了 router 能在不載入 `rev-skill` 全文時也能正確停下來，其餘規則一律 hook。

---

# D — Delete／Deprecate（退役／刪除）

1. **先決定去留**：擁有者明確決定「保留 thin alias」或「整個移除」。alias 是公開介面，留著就要維護並寫進 checklist。
2. **先改 SSOT**：`~/.config/skill-timer/self-developed.list` 刪掉該名，再同步 `chain-skill` 盤點表、`skill-family` 路由索引（原 `skill-router` 已 deprecated thin alias）等索引表；不要留下孤兒技能。
3. **清引用**：`grep -rl "<old-name>" ~/.agents/skills ~/.opencode/skills ~/.claude/skills` 全數更新；確認沒有 hook 指向已移除能力。
4. **歷史日誌保留**：`task-changelog` 的舊事件記錄記載舊路徑屬事實，不修改。
5. **寫一筆變異日誌**：依 `task-changelog`，新增／修改／刪除技能都要在交付前寫 `logs/YYYY-MM-DD-<slug>.md`，並同步 `references/log-index.md` 與 `CHANGELOG.md`（三處契約缺一即未完成）。

---

## 來源與維護

- 合併來源：`skill-creator`（草稿／eval／description 優化）、`writing-skills`（TDD 寫作／frontmatter／discovery／bulletproofing）、`writing-plans`（規格→可驗收任務）。
- 治理來源：`skill-gvnor`（goal→hook 單一入口＋統一 evidence bundle）、`audit-skill`（報告／manifest／verdict）、`rev-skill`（Gate 0–6 與 Logic check）、`chain-skill`（去重／索引／閉環）、`task-changelog`（異動日誌）。
- Logic check: 2026-11-26 — R/U 兩節改為 hook `skill-gvnor`，移除 Gate 0–5 與 L1–L8 全文轉述，消除與 `rev-skill`／`audit-skill` 的漂移風險；別名僅文件化，索引同步下一輪。Gate 0 explicit consent（本 session 使用者裁決）；Gate 1 `skill-crud-gvnor-pre.sha256`；Gate 2 RED 12/12 契約測試失敗；Gate 3 GREEN；Gate 5 drift verify。
- Logic check: 2026-11-25 — 初版；合併三份來源為 C/R/U/D 單一全文，加入衝突裁決、CRUD 對照表、Gate 0–5 與退役同步規則。安裝於 `~/.agents/skills/skill-crud/` 並納入 self-developed allow-list。
# Evidence Bundle Reference — 統一證據格式

路徑：`~/skill-reports/evidence/<skill>-<stamp>.md`。目的：把 audit／inspect／revised／CRUD 四段分散證據串成一筆可稽核紀錄，杜絕「claim ≠ evidence」。

## 1. 欄位契約（必備，缺一即未完成）

| # | 欄位 | 內容來源 | 失敗訊號 |
|---|---|---|---|
| 1 | Intent & Scope | 使用者原始請求逐字 | 只寫摘要、改寫語氣 |
| 2 | Selection | `inspec-skill` The Scan：命中的 description、為何選它 | 沒寫命中字詞、load 了多個技能 |
| 3 | Audit | `audit-skill` report 路徑、verdict、manifest sha256、scan stdout | 只有分數沒有 verdict、無 manifest |
| 4 | Revised | `rev-skill` RED baseline 逐字（含藉口）、GREEN diff、`--verify` drift | RED 沒逐字、drift 沒比對 pre manifest |
| 5 | Lifecycle | `task-changelog` 三處：`logs/`／`references/log-index.md`／`CHANGELOG.md` | 少一處 |
| 6 | Consent Records | Gate 0 explicit 授權證據（誰、何時、授權範圍） | 「你看著辦」當授權 |
| 7 | Verification | claim → evidence 對照表 | 只寫「已驗證」沒有路徑／行號 |

## 2. 範本

```markdown
# Evidence Bundle — <skill> — <YYYYMMDD-HHMMSS>

## 1. Intent & Scope
<使用者原話逐字貼上，不改寫>

## 2. Selection
- 命中動詞/名詞/症狀：<逐字>
- 命中的 description：<技能名> — <description 逐字片段>
- 為何選它：<一句話>
- 不選其它技能的理由：<一句話>

## 3. Audit
- Report: ~/skill-reports/<name>-<stamp>.md
- Verdict: APPROVE / CAUTION / REJECT
- Risk: Low / Medium / High / Critical
- Manifest: ~/skill-reports/manifests/<name>.sha256
- sha256: <值>
- Scan stdout: <貼上>
- Findings 逐行判定：<每筆列 file:line 與降級理由>

## 4. Revised
- Gate 0 Consent: <證據>
- RED baseline（無技能，逐字）：
  - 做了什麼選擇：<...>
  - 用了哪些藉口：<逐字>
  - 哪些壓力觸發：<...>
- GREEN diff: <精確 diff 或路徑>
- Cleanup: <清掉的 bytecode/cache>
- Gate 5 `--verify` 結果：<DRIFT DETECTED 預期；變更清單>

## 5. Lifecycle
- logs/YYYY-MM-DD-<slug>.md：<路徑>
- references/log-index.md：<行號>
- CHANGELOG.md：<行號>

## 6. Consent Records
- 授權者：<人名／角色>
- 時間：<ISO>
- 範圍：<授權修改哪些技能、哪些動作>

## 7. Verification（claim → evidence）
| Claim | Evidence | 結果 |
|---|---|---|
| 已做 pre-audit | <report 路徑> | PASS |
| 已改 R/U 為 hook | <SKILL.md 行號> | PASS |
| 索引未動 | <grep 輸出> | PASS |
```

## 3. 組裝方式

```bash
python3 ~/.agents/skills/skill-gvnor/scripts/assemble_evidence.py \
  --skill skill-crud \
  --consent "router session 2026-11-26：授權修改既有技能" \
  --scope "R/U 改 hook；別名僅文件化；索引同步下一輪"
```

腳本特點：
- stdlib-only，不執行任何 shell 指令、不改任何技能檔
- 自動找 `~/skill-reports/` 下最新的 report 與 `manifests/` 下符合 skill 名的 manifest
- 只組裝既有證據；`--verify`／diff／changelog 的實際內容由呼叫者在對應欄位補上並貼路徑
- 輸出路徑印到 stdout，供 SKILL.md 的 Verification 欄位引用

## 4. 常見錯誤

- 把 bundle 當成「再寫一次報告」→ 應是引用既有 report/manifest 的路徑與值，不重複內容。
- 沒有 manifest 就寫「已稽核」→ 停，先 A2 產生 pre manifest。
- drift verify 出現非預期檔名仍靜默接受 → 停下查，不能含蓄過關。
- bundle 完成但沒貼給使用者 → claim ≠ evidence，等於沒做。

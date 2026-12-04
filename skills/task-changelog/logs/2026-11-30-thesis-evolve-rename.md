# 2026-11-30 — thesis-writing 改名為 thesis-evolve

## 技能改名：thesis-writing → thesis-evolve（移除舊名，無 alias）

- **日期**：2026-11-30
- **類型**：refactor + docs
- **涉及技能/檔案**：
  - `~/.agents/skills/thesis-writing/` → `~/.agents/skills/thesis-evolve/`（目錄改名，6 檔）
  - `~/.agents/skills/thesis-evolve/SKILL.md` — frontmatter `name`／內文舊名更新
  - `~/.agents/skills/thesis-evolve/evals/evals.json`、`tests/baseline-notes.md` — 舊名更新
  - `~/.agents/skills/thesis-evolve/tests/test_rename.py` — 新建（改名契約測試）
  - `~/.agents/skills/meta-evolve/SKILL.md`、`evals/evals.json`、`tests/baseline-notes.md` — 舊名引用同步
  - `~/.config/skill-timer/self-developed.list` — SSOT：`thesis-writing` → `thesis-evolve`
  - `~/skill-reports/thesis-writing-pre-rename-20261130-140502.md` + `manifests/thesis-writing-pre-rename.sha256` — Gate 1 改前基線
  - `~/skill-reports/thesis-evolve-post-20261130-140607.md` + `manifests/thesis-evolve-post.sha256` — Gate 5 改後稽核

### 變更摘要
1. 依使用者指令，將 `thesis-writing` 改名為 `thesis-evolve`；依 `skill-gvnor` goal→hook 走 `rev-skill` Rename 完整 Gate 0–6。
2. Gate 0：呈現精確 diff 並取得 explicit consent；擁有者裁決移除舊名、保留 thin alias＝否、不發布 GitHub。
3. Gate 1：重新稽核建立 5 檔 pre manifest（舊 manifest 因新增 test-prompts.json 已過期）。
4. Gate 2 RED：`tests/test_rename.py` 在改動前失敗（missing new skill dir，exit 1）。
5. Gate 3 GREEN：目錄改名、frontmatter 與所有引用同步；rename contract test PASS。
6. Gate 5：post audit 19/100 LOW APPROVE；drift 對 pre manifest 僅 3 CHANGED + 1 NEW，無非預期檔名；新 manifest self-check 6/6 OK。
7. 歷史日誌保留舊名為事實，不修改；新增本日誌並同步索引與 CHANGELOG。

### 驗證結果
- 新名未佔用：PASS（三個 skill root 皆 free）
- RED → GREEN：PASS（exit 1 → RENAME CONTRACT PASS）
- allow-list SSOT：PASS（`thesis-evolve` 在、`thesis-writing` 不在）
- OpenCode 已重载：PASS（available-skills 顯示 thesis-evolve；thesis-writing 不再可用）
- 舊名殘留：僅 rename 測試中的否定檢查（預期）

### 待辦／已知限制
- 無 thin alias；任何仍寫 `thesis-writing` 的舊 session 需改用新名。
- 未 commit／push。

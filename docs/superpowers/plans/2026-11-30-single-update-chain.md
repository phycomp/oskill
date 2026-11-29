# 單一更新鏈整合實作計畫

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把本機 19 條 skill git 更新鏈收斂到 `~/oskill-work` 單一上游，三個 skill 目錄改為 symlink，讓規則更新一次生效、處處一致。

**Architecture:** 先把 19 個舊 repo（含 `.git`）與三個 skill 目錄完整備份；再把 agents 的 100 個 oskill 沒有的 skill 複製進 oskill、裁決 7 個內容衝突；接著把 `~/.agents/skills`、`~/.opencode/skills`、`~/.claude/skills` 的 skill 改成指向 oskill 的 symlink（並在 agents 新增必要的 `toolkit-viz`）；最後移除 19 個 `.git`、更新規則文件並驗證。所有 git 操作只在 oskill 進行。

**Tech Stack:** git、bash、symlink、Python 3.14（校驗腳本）、Streamlit AppTest（demo 驗證）

**Spec:** `docs/superpowers/specs/2026-11-30-single-update-chain-design.md`

## Global Constraints

- **hard rule 2**：修改任何 skill 內容前必須載入 `writing-skills`，走 RED-GREEN-REFACTOR 與部署檢查清單。
- **hard rule 3**：skill 的 update／re-review 必須先跑 `audit-skill` 並取得 APPROVE／CAUTION；不得安裝任何新套件。
- **hard rule 6**：Streamlit SSOT 是 `~/oskill-work/skills/toolkit-viz/SKILL.md` §Streamlit 規則，必須是唯一副本且可被 skill 搜尋找到。
- 不改動非 skill repo（env-profile、模型商城、room-kit、reinforcement-learning 等）。
- 目標 union = **149** 個 skill（agents 118 ∪ oskill 43 = 143，再加上 6 個 claude-only）；opencode 的 1 項在 agents 118 中，claude 的 7 項中只有 `paperclip` 在 agents/oskill 有對應，其餘 6 個（`complain`、`paperclip-board`、`paperclip-converting-plans-to-tasks`、`paperclip-create-agent`、`para-memory-files`、`suggestion-box`）在 agents 118／oskill 43／Task 1 baseline 都沒有，已複製進 oskill（origin 保留在 archive `claude-skills-original/` 與 `~/.paperclip` store；使用者 2026-11-30 裁決）。
- symlink 預期數：`~/.agents/skills` = **119**（118 + toolkit-viz）、`~/.opencode/skills` = **1**、`~/.claude/skills` = **7**。
- 補進上述 6 個 claude-only skill 不改變 symlink 預期數（agents 119、opencode 1、claude 7，總 127）：Task 4 只把已存在的項目改為 symlink，不在 opencode/claude 新增原本沒有的 skill。
- `audit-skill` 今日新增的 **+40 行**（output contract／π 路由矩陣）必須完整保留。
- 19 個舊 repo 連 `.git` 完整備份後才可移除；回滾路徑見 spec 第 7 節。
- 所有 commit 都在 `~/oskill-work` 單一 repo；commit 訊息用 Conventional Commits。

## Review Focus

| 風險 | 期望行為 | 驗證所在 |
|---|---|---|
| `audit-skill` +40 行成果遺失 | 合併後仍含 output contract／π 路由矩陣 | Task 3 Step 5 |
| `viz-dboard` 舊 expander 殘留 | 本機 skill 中 `st.expander` 歸零，只剩 deprecated stub | Task 3 Step 5 |
| `toolkit-viz` symlink 沒建或建錯目錄 | 只在 agents 新增；opencode/claude 不得新增 | Task 4 Step 3 |
| `paperclip` claude 版靜默丟失 | agents 版進 oskill，claude 版進 archive | Task 2 Step 3 |
| symlink 指向不存在目標（union 漏算） | 所有 symlink 的 `readlink -e` 成功 | Task 4 Step 3 |

---

### Task 1: 建立備份與基準快照

**Files:**
- Create: `~/skill-repos-archive/2026-11-30/`
- Create: `/tmp/opencode/skill-repos-backup-20261130.tar.gz`
- Create: `docs/superpowers/plans/2026-11-30-single-update-chain.md`（本檔）

**Interfaces:**
- Produces: `ARCHIVE=~/skill-repos-archive/2026-11-30`、`BACKUP=/tmp/opencode/skill-repos-backup-20261130.tar.gz`、`BASELINE=~/skill-repos-archive/2026-11-30/baseline-sha256.txt`

- [ ] **Step 1: 建立 archive 並完整複製 19 個 repo（含 `.git`）與三個 skill 目錄**

Run: `mkdir -p ~/skill-repos-archive/2026-11-30 && cd ~/.agents/skills && for d in assign-mcp audit-skill chain-skill deploy-rakazo file-distill file-distillation paperclip-launch publish-to-github push-hf push-kaggle qbit-gate qbit-viz quant-algo-auto quant-risk-bt rev-skill search-repo skill-timer viz-dboard yt-vid; do cp -a "$d" ~/skill-repos-archive/2026-11-30/; done && cp -a ~/.agents/skills ~/skill-repos-archive/2026-11-30/agents-skills-original && cp -a ~/.opencode/skills ~/skill-repos-archive/2026-11-30/opencode-skills-original && cp -a ~/.claude/skills ~/skill-repos-archive/2026-11-30/claude-skills-original`

Expected: archive 下有 19 個含 `.git` 的目錄與 3 個 original 目錄。

- [ ] **Step 2: 打包 tar 供離機回溯**

Run: `tar czf /tmp/opencode/skill-repos-backup-20261130.tar.gz -C ~/skill-repos-archive 2026-11-30`

Expected: 檔案存在且 `tar tzf ... | head` 列出 19 個 repo 名稱。

- [ ] **Step 3: 驗證備份可用且成果存在**

Run: `tar tzf $BACKUP | grep -c '/\.git/'` 與 `grep -c 'INSUFFICIENT' $ARCHIVE/audit-skill/SKILL.md`

Expected: 前者 ≥ 19；後者 > 0（+40 行成果在備份中）。若失敗，停止，不得進入 Task 2。

- [ ] **Step 4: 產生基準 manifest**

Run: `cd ~/.agents/skills && find . -mindepth 2 -maxdepth 2 -name SKILL.md -exec sha256sum {} + | sort > $BASELINE`

Expected: manifest 有 118 行。

- [ ] **Step 5: Commit 設計文件與計畫**

```bash
git -C ~/oskill-work add docs/superpowers/specs/2026-11-30-single-update-chain-design.md docs/superpowers/plans/2026-11-30-single-update-chain.md
git -C ~/oskill-work commit -m "docs: 記錄單一更新鏈整合設計與實作計畫"
```

Expected: `git -C ~/oskill-work status --porcelain` 為空。

---

### Task 2: 合併 agents-only skill 進 oskill

**Files:**
- Create: `~/oskill-work/skills/<name>/`（100 個 agents-only skill）
- Create: `~/skill-repos-archive/2026-11-30/paperclip.claude-backup.md`

**Interfaces:**
- Consumes: `ARCHIVE` from Task 1
- Produces: `~/oskill-work/skills` 含 143 個 `SKILL.md`

- [ ] **Step 1: 複製 100 個 agents-only skill 進 oskill**

Run: Python 腳本：`agents=~/.agents/skills`、`osk=~/oskill-work/skills`；對每個 `d in agents` 若 `d.is_dir()` 且 `(d/"SKILL.md").exists()` 且 `not (osk/d.name).exists()`，則 `shutil.copytree(d, osk/d.name)`。

Expected: 複製 100 個；`find ~/oskill-work/skills -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l` = 143。

- [ ] **Step 2: 載入 writing-skills 並跑 audit-skill 基準（hard rule 2/3）**

Run: invoke `writing-skills`（記錄 RED：合併前 agent 可能讀到舊副本），再 invoke `audit-skill` 對 `~/oskill-work/skills` 取得基準判決。

Expected: 得到 APPROVE／CAUTION 判決；未取得則停止。

- [ ] **Step 3: 保存 paperclip 的 claude 版到 archive**

Run: `cp ~/.claude/skills/paperclip/SKILL.md ~/skill-repos-archive/2026-11-30/paperclip.claude-backup.md`

Expected: 檔案存在，sha256 前 10 碼為 `275c7506ff`（agents 版為 `94c32785d6`）。

- [ ] **Step 4: Commit**

```bash
git -C ~/oskill-work add skills/
git -C ~/oskill-work commit -m "feat(skills): 彙入 100 個 agents-only skill 並保留 paperclip claude 備份"
```

Expected: status 為空。

---

### Task 3: 裁決 7 個內容衝突

**Files:**
- Modify: `~/oskill-work/skills/audit-skill/SKILL.md`、`rev-skill/SKILL.md`、`social/SKILL.md`（用 agents 版覆蓋）
- Modify: `~/oskill-work/skills/viz-dboard/SKILL.md`、`publish-to-github/SKILL.md`、`quant-algo-auto/SKILL.md`（保持 oskill 版，驗證即可）
- Create: `~/skill-repos-archive/2026-11-30/social-publisher.agents-backup.md`

**Interfaces:**
- Consumes: Task 2 的 143 skill 目錄
- Produces: 7 個衝突已裁決的 oskill skills

- [ ] **Step 1: 用 agents 版覆蓋 3 個勝出 skill**

Run: `for n in audit-skill rev-skill social; do cp ~/.agents/skills/$n/SKILL.md ~/oskill-work/skills/$n/SKILL.md; done`

Expected: 3 個檔案的 sha256 與 agents 版相同。

- [ ] **Step 2: 保存 social-publisher 的 agents 版**

Run: `cp ~/.agents/skills/social-publisher/SKILL.md ~/skill-repos-archive/2026-11-30/social-publisher.agents-backup.md`

Expected: 檔案存在（oskill 版 511 行、agents 版 144 行，保留兩版）。

- [ ] **Step 3: 比對 3 個未列衝突的 repo**

Run: 對 `assign-mcp`、`deploy-rakazo`、`paperclip-launch` 比對 agents 與 oskill 的 `SKILL.md` sha256；不同者以 oskill 為基底、agents 版存 archive 為 `<name>.agents-backup.md`。

Expected: 三者要嘛全同，要嘛有對應 backup 檔。

- [ ] **Step 4: 確認 oskill 勝出的 4 個未被覆蓋**

Run: `grep -c 'deprecated: true' ~/oskill-work/skills/viz-dboard/SKILL.md` 與 `sha256sum` 比對 publish-to-github、quant-algo-auto、social-publisher 與 oskill 原版。

Expected: viz-dboard 回 1；其餘 3 個 sha256 與備份中的 oskill 版相同。

- [ ] **Step 5: 驗證 Review Focus 的關鍵行為**

Run:
```
grep -r 'st.expander' ~/oskill-work/skills | wc -l      # 0
grep -c 'INSUFFICIENT' ~/oskill-work/skills/audit-skill/SKILL.md   # >0
grep -c 'version: 2.6.1' ~/oskill-work/skills/social/SKILL.md      # 1
```

Expected: 三項皆符合。任一不符則停止，不得進入 Task 4。

- [ ] **Step 6: 取得最終 audit-skill 判決（hard rule 3）**

Run: invoke `audit-skill` 對合併後的 `~/oskill-work/skills`，報告存入 `~/skill-reports/`。

Expected: APPROVE／CAUTION；REJECT 則停止並向使用者報告。

- [ ] **Step 7: Commit**

```bash
git -C ~/oskill-work add skills/ ~/skill-reports/
git -C ~/oskill-work commit -m "fix(skills): 裁決 7 個衝衝突並保留所有版本"
```

Expected: status 為空。

---

### Task 4: symlink 化三個 skill 目錄

**Files:**
- Modify: `~/.agents/skills/*`、`~/.opencode/skills/*`、`~/.claude/skills/*`
- Create: `~/oskill-work/docs/single-update-chain-symlinks.txt`

**Interfaces:**
- Consumes: Task 3 的 143 個 oskill skills
- Produces: 119／1／8 個 symlink

- [ ] **Step 1: 把存在的 skill 項目改為 symlink**

Run: Python 腳本：對三個目錄中每个 `d`（含 `SKILL.md`），若 `~/oskill-work/skills/<name>` 存在，先將非 symlink 的原目錄移到 `$ARCHIVE/replaced/<base>/<name>`，再 `os.symlink(osk/name, d)`。

Expected: 原有 118 + 1 + 7 = 126 個項目全部為 symlink，且 archive/replaced 下有被替換的原檔。

- [ ] **Step 2: 在 agents 新增必要的 toolkit-viz symlink**

Run: `ln -s ~/oskill-work/skills/toolkit-viz ~/.agents/skills/toolkit-viz`

Expected: `readlink -f ~/.agents/skills/toolkit-viz` 指向 `~/oskill-work/skills/toolkit-viz`。

- [ ] **Step 3: 驗證 symlink 數量與指向（Review Focus）**

Run:
```
find ~/.agents/skills -maxdepth 1 -type l | wc -l                  # 119
find ~/.opencode/skills ~/.claude/skills -maxdepth 1 -type l | wc -l # 8
find ~/.agents/skills -maxdepth 1 -type l -exec test -e {} \; -print | wc -l  # 119
test ! -e ~/.opencode/skills/toolkit-viz && test ! -e ~/.claude/skills/toolkit-viz && echo OK
```

Expected: 依序 119、8、119、`OK`。任一不符則停止。

- [ ] **Step 4: 寫 symlink manifest 並 commit**

Run: `find ~/.agents/skills ~/.opencode/skills ~/.claude/skills -maxdepth 1 -type l -printf '%p -> %l\n' | sort > ~/oskill-work/docs/single-update-chain-symlinks.txt`，然後 commit。

Expected: manifest 有 127 行（119 + 1 + 7）；`git -C ~/oskill-work status --porcelain` 為空。

---

### Task 5: 移除舊 .git、更新規則文件與最終驗證

**Files:**
- Modify: `~/AGENTS.md`（hard rule 6）
- Modify: `~/oskill-work/README.md`

**Interfaces:**
- Consumes: Task 1 的 ARCHIVE、Task 4 的 symlink manifest
- Produces: 單一更新鏈的最終狀態

- [ ] **Step 1: 移除 19 個舊 `.git`**

Run: `for n in assign-mcp audit-skill chain-skill deploy-rakazo file-distill file-distillation paperclip-launch publish-to-github push-hf push-kaggle qbit-gate qbit-viz quant-algo-auto quant-risk-bt rev-skill search-repo skill-timer viz-dboard yt-vid; do test -d "$ARCHIVE/$n/.git" || echo "MISSING $n"; done`

Expected: 沒有任何 `MISSING` 輸出（19 個 `.git` 都已備份）。因 Task 4 已把原目錄移到 archive 並改為 symlink，`~/.agents/skills` 下自然不再有 `.git`；下一步檢查確認。

- [ ] **Step 2: 更新 AGENTS.md hard rule 6**

Run: edit `~/AGENTS.md`，在 hard rule 6 加入「`~/oskill-work` 為 skill 唯一更新鏈；skill 目錄為 symlink，`~/.agents/skills/toolkit-viz` 為必要入口」。

Expected: `grep -c '唯一更新鏈' ~/AGENTS.md` ≥ 1。

- [ ] **Step 3: 更新 oskill README**

Run: edit `~/oskill-work/README.md`，加入「單一更新鏈」章節（19 個舊 repo 已 archive、三個 skill 目錄為 symlink、更新只在 oskill）。

Expected: `grep -c '單一更新鏈' ~/oskill-work/README.md` ≥ 1。

- [ ] **Step 4: 最終驗證**

Run:
```
git -C ~/oskill-work status --porcelain        # 空（commit 後）
find ~/.agents/skills -maxdepth 2 -name .git | wc -l   # 0
grep -r 'st.expander' ~/oskill-work/skills | wc -l     # 0
python3 -m py_compile ~/高科技/app.py                  # OK
curl -fsS http://localhost:8501/_stcore/health        # ok
```

Expected: 全部符合。

- [ ] **Step 5: Commit 並產出回滾說明**

```bash
git -C ~/oskill-work add AGENTS.md 2>/dev/null || true
git -C ~/oskill-work add README.md docs/single-update-chain-symlinks.txt
git -C ~/oskill-work commit -m "chore: 完成 skill 單一更新鏈並更新規則"
```

Expected: `git -C ~/oskill-work status --porcelain` 為空；回滾步驟見 spec 第 7 節與 `$BACKUP`。

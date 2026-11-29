# 單一更新鏈整合設計（2026-11-30）

## 意圖與為什麼

本機 skill／規則更新目前分裂在多條 git 鏈：
`~/oskill-work`（phycomp/oskill.git，含 `toolkit-viz` SSOT 與 `viz-router`）是一條；
`~/.agents/skills` 下有 19 個 skill 各自是獨立 git repo（多為 phycomp/<name>.git）是另外 19 條；
`~/.opencode/skills`、`~/.claude/skills` 又是一般目錄副本。

直接後果：oskill 在 2026-11-27 以 commit `1b7e115` 把 `viz-dboard` 改為 deprecated stub，但
`~/.agents/skills/viz-dboard` 來自另一個上游 `phycomp/viz-dboard.git`（HEAD 停在 2026-11-22），
fetch 後兩邊都沒有 behind，卻永遠不會同步。agent 讀到舊的完整版，因此誤用已棄用的
`st.expander` 轉換範例，而不是 `toolkit-viz` §Streamlit B2 的 `st.tabs` 規則。

目的：讓本機 skill 更新**只有一個上游**，規則更新一次生效、處處一致。

## 目標

1. 本機只有 `~/oskill-work` 一個 skill git 鏈（`git status` 只看到一條）。
2. `~/.agents/skills`、`~/.opencode/skills`、`~/.claude/skills` 的 skill 全部是指向
   `~/oskill-work/skills/<name>` 的 symlink，不再有內容副本。
   例外：`toolkit-viz` 原先只在 oskill，必須在 `~/.agents/skills` **新增** symlink，
   讓 skill 搜尋找得到 SSOT；`~/.opencode/skills`、`~/.claude/skills` 不新增原本沒有的 skill。
   （此為依 hard rule 6「SSOT 唯一副本且可被找到」所做的設計判斷。）
3. 既有成果不遺失：`audit-skill` 今日新增的 40 行 output contract／π 路由矩陣完整保留；
   19 個舊 repo 的 git history 完整備份可回溯。
4. `viz-dboard` 最終只有 oskill 的 deprecated stub，`st.expander` 在本機 skill 中歸零。

## 非目標

- 不改動非 skill repo（env-profile、模型商城、room-kit、reinforcement-learning 等）。
- 不安裝新套件（因此不觸發 hard rule 3 的套件稽核；但 skill 本身的更新仍依 hard rule 3 走 audit-skill）。
- 不改寫 git history、不新建 remote repo。

## 反目標（做了就算失敗）

- 直接刪除 19 個 `.git` 而沒有先備份。
- 用 symlink 覆蓋一個已有實際檔案的目錄，造成檔案無預警消失。
- 把 `audit-skill` 的未提交修改當成「髒檔案」丟掉。
- 合併後 `~/.agents/skills` 仍殘留任何有內容的 skill 目錄（非 symlink）。

## 約束（本機 hard rules）

- **hard rule 2**：修改任何 skill 內容前必須載入 `writing-skills`，走 RED-GREEN-REFACTOR。
- **hard rule 3**：skill 的 update／re-review 必須先跑 `audit-skill` 並取得 APPROVE／CAUTION。
- **hard rule 6**：Streamlit SSOT 是 `~/oskill-work/skills/toolkit-viz/SKILL.md` §Streamlit 規則；
  整合後它必須是唯一副本，不能再有 `viz-dboard` 舊版與之衝突。

## 盤點事實

| 項目 | 數量／內容 |
|---|---|
| 獨立 skill repo | 19 個（`~/.agents/skills/*/.git`） |
| 唯一有未提交修改的 repo | `audit-skill`：`M SKILL.md`，+40 行（output contract／π 路由矩陣） |
| `~/.agents/skills` skills | 118 |
| `~/oskill-work/skills` skills | 43 |
| 兩邊重複 | 18，其中 7 個內容不同 |
| 目標 union | 149 個 skill（118 ∪ 43 = 143，再加上 6 個 claude-only：`complain`、`paperclip-board`、`paperclip-converting-plans-to-tasks`、`paperclip-create-agent`、`para-memory-files`、`suggestion-box`；使用者 2026-11-30 裁決） |
| `~/.opencode/skills` | 1 項（`local-blender-3d`），且是**斷鏈**：`../.agents/skills/...` 指向不存在的 `~/.opencode/.agents/skills/...` |
| `~/.claude/skills` | 7 項，全是 symlink → `~/.paperclip/instances/default/skills/.../__versions__/...`；`~/.paperclip` 不是 git repo，是版本化 skill store |
| 三個 skill 目錄 | 都是一般目錄，都不是 symlink |
| `toolkit-viz` | 只在 `~/oskill-work/skills`；三個 skill 目錄都沒有 → 整合後必須在 `~/.agents/skills` 新增 symlink |

19 個 repo 中，8 個在 oskill 已有同名（`assign-mcp`、`audit-skill`、`deploy-rakazo`、
`paperclip-launch`、`publish-to-github`、`quant-algo-auto`、`rev-skill`、`viz-dboard`），
11 個 oskill 沒有（`chain-skill`、`file-distill`、`file-distillation`、`push-hf`、`push-kaggle`、
`qbit-gate`、`qbit-viz`、`quant-risk-bt`、`search-repo`、`skill-timer`、`yt-vid`）。
另有 100 個 agents-only skill 完全沒有 git history。
`~/.opencode/skills` 的 1 項（`local-blender-3d`）在 agents 的 118 個裡。
`~/.claude/skills` 的 7 項中只有 `paperclip` 在 agents/oskill 有對應；
其餘 6 項（`complain`、`paperclip-board`、`paperclip-converting-plans-to-tasks`、
`paperclip-create-agent`、`para-memory-files`、`suggestion-box`）在 agents 118、oskill 43
與 Task 1 baseline（118 行）中**都不存在**，原先只存在於 `~/.claude/skills/<n>` →
`~/.paperclip/instances/.../__versions__/...`（非 git 的版本化 store）。
依使用者 2026-11-30 裁決，這 6 個已以 `cp -aL` 解參考複製進 oskill（byte-identical），
origin 保留在 archive `claude-skills-original/` 與 `~/.paperclip` store；union 由 143 改為 149。
`paperclip` 的 claude 版與 agents 版不同
（agents `94c32785d6`、claude `275c7506ff`）：以 agents 版為基底複製進 oskill，
claude 版另存 archive 為 `paperclip.claude-backup.md`，不覆蓋、不舍棄。
（此為避免靜默丟失版本的設計判斷。）

## Approaches（已裁決）

| 做法 | 取捨 | 結果 |
|---|---|---|
| **A. oskill 唯一上游 + symlink 統一視圖** | 要裁決 7 個衝突；symlink 依賴 Linux/WSL（本機可用） | **使用者選這個** |
| B. git subtree 聚合 | 保留 19 條 history，但仍有 19 個 remote、更新要逐個 pull，不是單一鏈 | 淘汰 |
| C. 新建 mono-repo + filter-repo | 真正單一 history，但需裝工具、改寫所有 commit hash、遠端引用失效 | 淘汰 |

## 設計（A 的具體做法）

### 1. 先備份，再動任何檔案

- 建立 `~/skill-repos-archive/2026-11-30/`。
- 把 19 個 repo 完整複製（**含 `.git`）進 archive，並打包
  `/tmp/opencode/skill-repos-backup-20261130.tar.gz`。
- 另外把 `~/.agents/skills`、`~/.opencode/skills`、`~/.claude/skills` 的完整目錄結構
  （不含 `.git` 內容也可，但需含所有 skill 檔案）備份到 archive。
- 驗證備份可解開、且 `audit-skill` 的 +40 行存在於備份中，之後才繼續。

### 2. 合併矩陣（`~/.agents/skills/*` → `~/oskill-work/skills/*`）

衝突裁決（依最後修改時間與語意，已在本設計中定案，builder 不必再問）：

| skill | agents | oskill | 勝出 | 理由 |
|---|---|---|---|---|
| `audit-skill` | 2026-11-22 + 今日 +40 行未提交 | 2026-11-15 | **agents** | output contract／π 路由成果必須保留 |
| `viz-dboard` | 2026-11-22 | 2026-11-27 | **oskill** | deprecation 是 SSOT 決策，expander 需歸零 |
| `rev-skill` | 2026-11-29 | 2026-11-21 | **agents** | 較新 |
| `publish-to-github` | 2026-11-22 | 2026-11-25 | **oskill** | 較新 |
| `quant-algo-auto` | 2026-11-21 | 2026-11-27 | **oskill** | 較新 |
| `social` | v2.6.1（469 行） | v2.4.1（457 行） | **agents** | 較新，且含 brand file／chinese-platforms／ship-post 章節 |
| `social-publisher` | 144 行 | 511 行 | **oskill 為主** | 兩版差異過大（601 行 diff）；agents 版另存 archive 為 `social-publisher.agents-backup.md`，不覆蓋、不舍棄 |

其餘情況：

- 8 個 repo 中未列入上表的（`assign-mcp`、`deploy-rakazo`、`paperclip-launch`）先比對 SHA256，
  相同則直接保留 oskill 版，不同則以 oskill 為基底、agents 版進 archive。
- 11 個 oskill 沒有的 repo：複製現行內容進 `~/oskill-work/skills/<name>`（history 留在 archive）。
- 100 個 agents-only 無 git 的 skill：直接複製現行內容進 oskill。
- `paperclip` 以 agents 版為基底（oskill 原來沒有），claude 版進 archive（見盤點事實）。

6 個 claude-only skill 的來源與裁決（使用者 2026-11-30 裁決，原先誤記為「已包含在 agents 118」）：

| skill | 來源 | agents 118 | oskill 43／Task 1 baseline | 裁決 |
|---|---|---|---|---|
| `complain` | `~/.claude/skills/complain` → `~/.paperclip/instances/.../__versions__/...` | 無 | 無 | `cp -aL` 複製進 oskill，origin 留 archive／store |
| `paperclip-board` | 同上（claude → paperclip store） | 無 | 無 | 同上 |
| `paperclip-converting-plans-to-tasks` | 同上 | 無 | 無 | 同上 |
| `paperclip-create-agent` | 同上 | 無 | 無 | 同上 |
| `para-memory-files` | 同上 | 無 | 無 | 同上 |
| `suggestion-box` | 同上 | 無 | 無 | 同上 |

不在 oskill 建立 symlink、不改動 `~/.paperclip` store 本體；6 個 `SKILL.md` 與來源 byte-identical。
- 最終 `~/oskill-work/skills` 應有 149 個含 `SKILL.md` 的目錄（143 + 6 個 claude-only）。

### 3. symlink 化

- 對 union 的 149 個 skill：把 `~/.agents/skills/<name>`、`~/.opencode/skills/<name>`、
  `~/.claude/skills/<name>` 中存在的項目改為 symlink → `~/oskill-work/skills/<name>`
  （6 個 claude-only 已先補進 oskill；此步驟只改三個目錄中已存在的 126 項，不新增 opencode/claude 原本沒有的 skill）。
- 若目標路徑已有非 symlink 的檔案，先移到 archive 再建立 symlink（不可直接覆蓋）。
- 只新增一個必要的 symlink：`~/.agents/skills/toolkit-viz` →
  `~/oskill-work/skills/toolkit-viz`（讓 skill 搜尋能找到 SSOT）。
  `~/.opencode/skills`、`~/.claude/skills` **不新增**任何原本沒有的 skill。
- 預期 symlink 數：`~/.agents/skills` = 119（118 + toolkit-viz）、
  `~/.opencode/skills` = 1、`~/.claude/skills` = 7。

### 4. 移除舊 .git

- 只在 archive 驗證通過後，移除 `~/.agents/skills/*/.git`（19 個）。
- `~/.agents/skills` 本身不再是 git repo 容器；所有 git 操作只在 oskill 進行。

### 5. 規則文件調整

- `~/AGENTS.md` hard rule 6 的 SSOT 路徑改為 symlink 後的唯一副本
  `~/oskill-work/skills/toolkit-viz/SKILL.md`（路徑不變，但加上「唯一副本」說明）。
- `~/oskill-work/README.md` 增加「單一更新鏈」章節：說明 19 個舊 repo 已 archive、
  技能目錄為 symlink、更新只在 oskill 進行。

### 6. 驗證（全部要通過才算完成）

```
git -C ~/oskill-work status --porcelain        # 只有一條鏈
find ~/.agents/skills -maxdepth 1 -type l | wc -l        # 119（含新增 toolkit-viz）
find ~/.opencode/skills ~/.claude/skills -maxdepth 1 -type l | wc -l   # 8
readlink -f ~/.agents/skills/toolkit-viz       # 指向 oskill-work/skills/toolkit-viz
test ! -e ~/.opencode/skills/toolkit-viz && test ! -e ~/.claude/skills/toolkit-viz  # 不新增
grep -r 'st.expander' ~/oskill-work/skills     # 0
grep -c 'INSUFFICIENT' ~/oskill-work/skills/audit-skill/SKILL.md  # >0（成果還在）
python3 -m py_compile ~/高科技/app.py
AppTest 15 頁 → exceptions=0
curl http://localhost:8501/_stcore/health      # ok
```

另需跑 `audit-skill` 對整合併後的 oskill skill 集取得 APPROVE／CAUTION，並留下報告。

### 7. 回滾

- 移除所有 symlink，從 `~/skill-repos-archive/2026-11-30/` 還原 19 個 repo（含 `.git`）與
  原本三個 skill 目錄的內容。
- 驗證 `git -C ~/.agents/skills/viz-dboard status` 回到原本 HEAD。

## 留給 builder 的決定

- 具體 shell/git 指令順序與暫存檔命名。
- 比對 `assign-mcp`／`deploy-rakazo`／`paperclip-launch` 的 SHA256 時，若不同的實際合併方式
  （以 oskill 為基底、agents 差異進 archive）。
- 提交時機：設計文件可先 commit；實際整合的多個檔案可依邏輯分成數個 commit，但必須在同一 repo。
- audit-skill 報告的檔案名稱與存放位置（沿用 `~/skill-reports/` 慣例）。

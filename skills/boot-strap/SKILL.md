---
name: boot-strap
description: Use when 要在主機上掛載技能集合 repo(如 phycomp/oskill)或排查技能沒出現:clone／更新 repo、執行 bootstrap.sh 建立 symlink、用 --check 與 check-governance.sh 驗證、修 broken symlink 或 oskill-work 殘留。Triggers on "bootstrap skills", "mount skills", "掛載技能", "clone oskill", "pull oskill", "skill 沒出現", "symlink 壞掉".
version: 1.0.0
---

# Boot-Strap

把一個技能集合 repo 掛載到本機,讓 `~/.agents/skills`、`~/.opencode/skills`、`~/.claude/skills` 都指向同一份 SSOT(預設 `~/oskill`)。整個流程是冪等的:重跑只補缺,不覆蓋。

## Inputs

- `REPO_URL`:預設 `https://github.com/phycomp/oskill.git`
- `DEST`:預設 `~/oskill`

## 1. Clone 或更新

```bash
DEST="${DEST:-$HOME/oskill}"
REPO_URL="${REPO_URL:-https://github.com/phycomp/oskill.git}"
if [ -d "$DEST/.git" ]; then
  git -C "$DEST" pull --ff-only
else
  git clone "$REPO_URL" "$DEST"
fi
```

Done when: exit 0,且 `git -C "$DEST" status` 乾淨(有本地修改先 commit/stash,pull 才不會失敗)。

## 2. 先讀 bootstrap.sh(信任邊界)

`bootstrap.sh` 會在家目錄建立 symlink。執行前先讀,確認:

- 它讀的清單(`self-developed.list`)
- 它寫入的目標目錄
- 是否會覆蓋既有檔案(好的實作只建新連結;已存在的目錄／連結一律 skip)

## 3. 唯讀預檢

```bash
cd "$DEST" && bash bootstrap.sh --check
```

解讀:`WOULD-LINK` 是預計建立的連結;結尾必須 `missing=0 failed=0`。`missing` > 0 代表清單裡的技能在 repo 中沒有 `SKILL.md`,先修 repo 再掛。

## 4. 掛載

```bash
cd "$DEST" && bash bootstrap.sh
```

冪等:已存在且指向本 repo 的連結計入 `skipped`,不會重建;已存在的真實目錄或指向別處的連結也會被 skip(不覆蓋),需要人工裁決,不要貿然刪除。

## 5. 驗證(必要,不可跳過)

```bash
cd "$DEST" && bash bootstrap.sh --check          # 應為 linked=0 missing=0 failed=0
cd "$DEST" && bash scripts/check-governance.sh   # 應為 GOVERNANCE_OK failures=0
```

- 第二次 `--check` 應全部 `skipped`,代表沒有缺漏。
- `check-governance.sh` 另驗:母本清單與鏡像一致、`SKILLS.md` 列數、三個目錄的 symlink 都指向 `$DEST`、broken symlink=0、無 `~/oskill-work` 殘留、無憑證入庫。
- 新技能要在 OpenCode 生效:開新 session 或 `/reload`。
- 非本機環境(fresh host)沒有 `~/.config/skill-timer/self-developed.list` 時,治理檢查只會 WARN,不影響掛載。

## 6. 之後新增技能(治理順序)

1. 在 `$DEST/skills/<name>/` 建立 `SKILL.md`
2. 先改母本 `~/.config/skill-timer/self-developed.list`,再同步鏡像 `$DEST/self-developed.list`(同名同序)
3. `python3 scripts/gen-skills-table.py` 重生成 `SKILLS.md`
4. `bash bootstrap.sh` 補掛 symlink
5. `bash scripts/check-governance.sh` 驗證
6. commit(scoped message);**push 前需取得當次明確同意**

## Common mistakes

- **在 `~/.agents/skills/<name>` 改內容**:那是 symlink;唯一可編輯上游是 `$DEST`。
- **跳過 `--check`**:會把「清單有名字但 repo 缺檔案」混進掛載結果。
- **期待 bootstrap 覆蓋既有目錄**:它刻意不覆蓋;先人工處理衝突。
- **只掛一個目錄**:三個目錄都要指向同一 SSOT,否則不同 runtime 看到不同版本。
- **pull 前有本地修改**:`--ff-only` 會失敗;先 commit/stash。
- **沒驗證就說完成**:必須看到 `GOVERNANCE_OK failures=0`。

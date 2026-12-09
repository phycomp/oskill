# 2026-12-08 — 技能更名 flatpak-chrome → arch-chrome

## 更名 flatpak-chrome → arch-chrome（舊名完全移除，無 alias）

- **日期**：2026-12-08
- **類型**：refactor + docs
- **涉及技能/檔案**：
  - `skills/flatpak-chrome/` → `skills/arch-chrome/`（SKILL.md frontmatter `name` 同步）
  - `self-developed.list`（母本與鏡像） — 第 71 行更名
  - `SKILLS.md` — 重生（74 列）
  - 三個安裝目錄的舊 symlink `flatpak-chrome` 已移除

### 變更摘要
1. 依使用者指示更名：`flatpak-chrome` → `arch-chrome`（內容不變：Flatpak／原生雙路徑、`chrome` wrapper、啟動驗證、雙實例分辨）。
2. frontmatter `name` 與 description 尾端觸發詞同步為 `arch-chrome`。
3. 舊名完全移除：母本清單原位更名、鏡像同步、`SKILLS.md` 重生、`.agents`／`.opencode`／`.claude` 三處舊 symlink 刪除後由 `bootstrap.sh` 建立新名 symlink。
4. 交叉引用掃描：`skills/` 內非歷史檔已無 `flatpak-chrome` 字串（task-changelog 歷史紀錄依慣例不改）。

### 驗證結果
- `bash ~/oskill/bootstrap.sh`：`arch-chrome` 三目錄 LINKED
- `bash ~/oskill/scripts/check-governance.sh`：`GOVERNANCE_OK failures=0`
- 母本與鏡像同名同序；`SKILLS.md` 74 列
- 系統已回報：`arch-chrome` 可用、`flatpak-chrome` 不再可用

### 上下級鏈影響
- 與 `chrome-install`、`flatpak-install` 的 hook 關係不變（僅名稱改變）。

### 待辦／已知限制
- google-chrome AUR 安裝尚未完成（aur.archlinux.org 連線失敗；稍後可重試）。
- 未 commit／未 push（未經明確要求）。

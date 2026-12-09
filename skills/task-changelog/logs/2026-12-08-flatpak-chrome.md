# 2026-12-08 — flatpak-chrome 技能沉澱

## 沉澱 flatpak-chrome：Flatpak Chrome 啟動、指令與除錯

- **日期**：2026-12-08
- **類型**：feature + docs
- **涉及技能/檔案**：
  - `skills/flatpak-chrome/SKILL.md` — 新建 v1.0.0
  - `self-developed.list`（母本與鏡像） — 新增 `flatpak-chrome`（同時把母本已有的 `gnome-term` 同步進鏡像）
  - `SKILLS.md` — 重生（71 列）

### 變更摘要
1. 由「chrome無法啟動」實查沉澱：flatpak `com.google.Chrome` 已裝且能開窗，真正缺口是沒有任何 `chrome` 指令（本機只有原生 `chromium`）。
2. 內容：三層問題分流（安裝→`chrome-install`、通用 flatpak→`flatpak-install`、啟動/指令→本技能）、`~/.local/bin/chrome` wrapper 建立、`timeout`＋`wmctrl` 開窗驗證（exit=124 視為成功）、常見坑（`pkill -f` 自傷、雙實例混淆、timeout 只殺 wrapper、測試殘留清理）。
3. 不重複 `chrome-install` 的安裝規則與 `flatpak-install` 的通用故障表，只以 Related hook。

### 驗證結果
- `bash ~/oskill/bootstrap.sh`：`flatpak-chrome` 三目錄 LINKED（linked 合計 5，含同期 gnome-term 的補掛）
- `bash ~/oskill/scripts/check-governance.sh`：`GOVERNANCE_OK failures=0`
- 母本與鏡像已同步（差異前為 `gnome-term` 只在母本）；`SKILLS.md` 71 列
- 系統已回報 `flatpak-chrome` 可載入

### 上下級鏈影響
- 上級參照：`chrome-install`（安裝）、`flatpak-install`（通用 flatpak）；本技能只負責啟動與指令層。
- `skill-family` 索引為精選子集，未新增列。

### 待辦／已知限制
- 未 commit／未 push（未經明確要求）。

# 2026-12-08 — flatpak-install 技能沉澱

## 沉澱 flatpak-install：Flatpak／Flathub 安裝與修復 SOP

- **日期**：2026-12-08
- **類型**：feature + docs
- **涉及技能/檔案**：
  - `skills/flatpak-install/SKILL.md` — 新建 v1.0.0
  - `self-developed.list`（母本與鏡像） — 新增 `flatpak-install`
  - `SKILLS.md` — 重生（68 列）

### 變更摘要
1. 由安裝 Zoom（`us.zoom.Zoom`，user 安裝面）與 Chrome 的經驗沉澱 Flatpak 通用 SOP。
2. 核心不變式：多安裝面（system＋user）各自有 remote 與 app，未指名安裝面即歧義失敗；「裝完找不到 app」先問裝到哪個面。
3. 內容涵蓋：基準診斷（remotes／list 的 installation 欄）、搜尋與安裝（沿用既有安裝面、`--noninteractive`、背景下載 log 放 `~/temp`）、驗證（`flatpak run` 實測）、故障表（多面 flathub 歧義、進度卡住、選單缺席、沙箱權限、更新／移除／repair）。

### 驗證結果
- `bash ~/oskill/bootstrap.sh`：`flatpak-install` 於三個安裝目錄 LINKED（linked=3）
- `bash ~/oskill/scripts/check-governance.sh`：`GOVERNANCE_OK failures=0`
- 母本與鏡像同名同序：OK（各 68 行）；`SKILLS.md` 68 列

### 上下級鏈影響
- 獨立技能（非家族 parent／child）；與 `chrome-install` 為同類但互補：本技能管通用 Flatpak 流程，`chrome-install` 管 Chrome 特例。
- `skill-family` 索引為精選子集，未新增列。

### 待辦／已知限制
- Zoom（`us.zoom.Zoom` 7.2.5.6661，user 面）已安裝：選單項 `us.zoom.Zoom.desktop` 存在、`flatpak run` 實測可啟動（10 秒 timeout 結束，無錯誤輸出）。
- 未 commit／未 push（未經明確要求）。

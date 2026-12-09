# 2026-12-08 — icewm-mngr 技能沉澱

## 沉澱 icewm-mngr：IceWM 設定、主題與重啟管理

- **日期**：2026-12-08
- **類型**：feature + docs
- **涉及技能/檔案**：
  - `skills/icewm-mngr/SKILL.md` — 新建 v1.0.0
  - `self-developed.list`（母本與鏡像） — 新增 `icewm-mngr`
  - `SKILLS.md` — 重生（75 列）

### 變更摘要
1. 由本日 IceWM 操作沉澱：`~/.icewm/toolbar` 加入 google-chrome（`prog <名稱> <圖示絕對路徑> <指令>`，舊行註解保留）、`~/.icewm/theme` 設為 `Theme="CrystalBlue/default.theme"`、`icewm --restart` 套用。
2. 內容：設定檔對照表（preferences／prefoverride／toolbar／menu／theme／startup）、toolbar 格式、主題切換、安全重啟（soft restart 保持 PID）、常見坑（prefoverride 覆寫、theme 路徑格式、圖示解析、DISPLAY）、防護規則（備份、只註解不刪）。

### 驗證結果
- `bash ~/oskill/bootstrap.sh`：`icewm-mngr` 三目錄 LINKED
- `bash ~/oskill/scripts/check-governance.sh`：`GOVERNANCE_OK failures=0`
- 母本與鏡像同名同序（75 行）；`SKILLS.md` 75 列
- 系統已回報 `icewm-mngr` 可載入
- 實作驗證（技能內容來源）：toolbar 新行指令與圖示存在；CrystalBlue 已套用；`icewm --restart` 後 PID 不變

### 上下級鏈影響
- 獨立技能；無 parent／child。
- `skill-family` 索引為精選子集，未新增列。

### 待辦／已知限制
- 未 commit／未 push（未經明確要求）。

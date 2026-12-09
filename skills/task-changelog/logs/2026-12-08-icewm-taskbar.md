# 2026-12-08 — icewm-mngr 新增 taskbar 列數設定

## icewm-mngr v1.2.0：Taskbar 列數與元件（TaskBarDoubleHeight）

- **日期**：2026-12-08
- **類型**：docs + fix
- **涉及技能/檔案**：
  - `skills/icewm-mngr/SKILL.md` — v1.1.0 → v1.2.0
  - `SKILLS.md` — 重生（75 列，版本欄 1.2.0）
  - `~/.icewm/preferences`（本機設定，非 repo）：`TaskBarDoubleHeight` 1 → 0

### 變更摘要
1. 使用者症狀「taskbar 合併成一個」：實測 TaskBar 幾何 1366x58（雙列），`~/.icewm/preferences:312` 為 `TaskBarDoubleHeight=1`。
2. 修正：改為 `TaskBarDoubleHeight=0`，以 `icewm-apply` 重啟後幾何變 1366x30（單列）。
3. 技能新增 §4「Taskbar 列數與元件」：以 `xdotool` 幾何高度作硬證據（兩列 ≈58px、單列 ≈30px）、`TaskBarDoubleHeight` 設定法、相關 TaskBar 選項；後續章節順延（§5 重啟、§6 常見坑、§7 自動化、§8 防護）；常見坑新增「先量幾何再判定」。

### 驗證結果
- 修正前：TaskBar 1366x58；修正後：TaskBar 1366x30（`xdotool getwindowgeometry`）
- `icewm-apply`：IceWM 已重啟（PID 1467 不變）
- `bash scripts/check-governance.sh`：`GOVERNANCE_OK failures=0`
- `SKILLS.md`：#75 `icewm-mngr` 1.2.0
- 系統已回報 v1.2.0 可載入

### 上下級鏈影響
- 獨立技能；`icewm-apply` 腳本（`scripts/icewm-apply.sh`）為本技能內唯一副本。

### 待辦／已知限制
- 未 commit／未 push（未經明確要求）。

# 2026-12-08 — icewm-mngr 新增自動套用腳本

## icewm-mngr v1.1.0：icewm-apply 自動化腳本

- **日期**：2026-12-08
- **類型**：feature + docs
- **涉及技能/檔案**：
  - `skills/icewm-mngr/scripts/icewm-apply.sh` — 新建（symlink 至 `~/.local/bin/icewm-apply`）
  - `skills/icewm-mngr/SKILL.md` — v1.0.0 → v1.1.0
  - `SKILLS.md` — 重生（75 列）

### 變更摘要
1. 依使用者要求「設定選項後自動重新啟動」：`icewm-apply [主題名]` 寫入 `~/.icewm/theme` 後自動 `icewm --restart` 並驗證程序存活；無參數時只重啟（套用手動改過的 toolbar／menu／preferences）。
2. 附加能力：`--list` 列主題、`--help`、`--theme` 顯式寫法；`DISPLAY` 未設自動補 `:0`；`set -euo pipefail`，主題不存在／IceWM 未執行／重啟失敗皆非零 exit。
3. 安裝：`~/.local/bin/icewm-apply` → 技能內 `scripts/icewm-apply.sh`（單一副本）。

### 驗證結果
- `icewm-apply --list`：列出 9 個主題
- `icewm-apply no-such-theme`：正確報錯 exit=1
- `icewm-apply`：只重啟，PID 1467 不變
- `icewm-apply CrystalBlue`：主題檔寫入正確、重啟成功
- `bash scripts/check-governance.sh`：`GOVERNANCE_OK failures=0`；`SKILLS.md` 75 列
- 系統已回報 v1.1.0 可載入

### 上下級鏈影響
- 獨立技能；腳本為技能內 `scripts/` 的唯一副本，`~/.local/bin` 僅 symlink。

### 待辦／已知限制
- 未 commit／未 push（未經明確要求）。

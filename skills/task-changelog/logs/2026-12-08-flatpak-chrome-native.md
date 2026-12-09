# 2026-12-08 — flatpak-chrome 擴充為原生／Flatpak 雙路徑

## 更新 flatpak-chrome：pacman 原生 chromium 與 flatpak Chrome 雙路徑

- **日期**：2026-12-08
- **類型**：docs + refactor
- **涉及技能/檔案**：
  - `skills/flatpak-chrome/SKILL.md` — v1.0.0 → v1.1.0
  - `SKILLS.md` — 重生（73 列，版本欄 1.1.0）

### 變更摘要
1. 依使用者指示「改成 pacman 原生安裝 chrome」：查證 Arch 官方 repo 無 `google-chrome`（僅 AUR），原生可裝者為 `chromium`（本機已安裝 158.0.8127.107-1）。
2. `~/.local/bin/chrome` wrapper 改指向 `/usr/bin/chromium`（原指向 flatpak `com.google.Chrome`）；flatpak Chrome 保留未卸載（其 profile `~/.var/app/com.google.Chrome/` 含書籤／密碼，移除需另行確認）。
3. SKILL.md 擴充：層級表加入原生安裝列、診斷加入 `pacman -Q`、wrapper 二選一、`exit=0`＋「既有工作階段」亦視為成功、雙實例以二進位路徑分辨；名稱依使用者指定維持 `flatpak-chrome`。

### 驗證結果
- `timeout 12 chrome`：exit=0，log「正於現有瀏覽器工作階段中開啟」（既有 chromium 實例接收）→ 啟動成功
- `bash scripts/check-governance.sh`：`GOVERNANCE_OK failures=0`
- `SKILLS.md`：#71 `flatpak-chrome` 1.1.0

### 上下級鏈影響
- 與 `chrome-install`（flatpak 安裝）、`flatpak-install`（通用故障）維持 hook 關係，不重複規則。
- 系統已回報新版本可載入。

### 待辦／已知限制
- flatpak Chrome 尚未移除（待使用者確認 profile 資料處置）。
- 未 commit／未 push（未經明確要求）。

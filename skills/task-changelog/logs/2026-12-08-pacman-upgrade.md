# 2026-12-08 — 沉澱 pacman-upgrade：Arch pacman 升級受阻診斷與修復 SOP

## 沉澱 pacman-upgrade：Arch pacman 升級受阻診斷與修復 SOP

- **日期**：2026-12-08
- **類型**：feature + docs
- **涉及技能/檔案**：
  - `/home/josh/oskill/skills/pacman-upgrade/SKILL.md` — 新建
  - `/home/josh/oskill/skills/task-changelog/` — 本日誌

### 變更摘要
1. 背景：本機 Arch Linux 的 `sudo pacman -Syu` 無法完成升級，尋求協助。
2. 根因（逐層排查）：
   - `lib32-audit`、`lib32-libcap`、`lib32-libpcap` 等舊 multilib 套件早已從倉庫移除，卻以精確版本（`audit=4.0.5`、`libcap=2.76`、`libpcap=1.10.5`）釘死 64 位元套件 → `無法準備事務處理 (無法滿足依賴關係)`。
   - `archlinux-keyring` 停在 2025-08，系統落後逾一年。
   - 升級途中 `geocode-glib-common` 與新版 `geocode-glib` 檔案衝突，`--noconfirm` 對「刪除衝突套件？」自動答否。
3. 處理：更新 keyring → 先升 `lib32-systemd`（新版已不依賴 `lib32-libcap`）→ 單一交易移除 4 個無主 `lib32-*` → `-Rdd` 移除 `geocode-glib-common` → 完整 `pacman -Syu`。
4. 沉澱：把「先診斷（`-Su --print`）→ 分類錯誤 → 修根因（不降級、不 IgnorePkg）→ 驗證」寫成技能 `pacman-upgrade`，含錯誤分類表、版本釘死判別、`--noconfirm` 陷阱與常見合理化表。

### 驗證結果
- `sudo pacman -Syu` → `已無事可做`
- `sudo pacman -Dk` → `沒有找到資料庫錯誤`
- 升級後：`linux 7.3.7.arch1-1`、`systemd 262.2-1`、`pacman 7.1.0`
- 治理：`bootstrap linked=3 skipped=171 missing=0 failed=0`、`GOVERNANCE_OK failures=0`
- commit：`9ce80a7`（本機，未 push）

### 上下級鏈影響（若適用）
- 上級 ← Arch Linux 系統維護
- 下級 → 無

### 待辦／已知限制
- 需重新開機載入新核心 7.3.7。
- push 至 `github.com/phycomp/oskill` 需使用者當次明確同意。

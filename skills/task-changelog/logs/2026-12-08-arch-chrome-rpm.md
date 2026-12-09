# 2026-12-08 — arch-chrome 新增官方 rpm 自建路徑

## arch-chrome v1.2.0：AUR 不通時以 Google 官方 rpm 自建安裝

- **日期**：2026-12-08
- **類型**：docs + feature
- **涉及技能/檔案**：
  - `skills/arch-chrome/SKILL.md` — v1.1.0 → v1.2.0
  - `SKILLS.md` — 重生（74 列，版本欄 1.2.0）

### 變更摘要
1. 新增 §2「原生安裝 google-chrome」：正常走 AUR helper（yay/paru）；AUR 主機不通時的完整替代流程。
2. 實測 AUR 不通原因：`aur.archlinux.org` DNS 只回 IPv6、IPv6 不通（TLS EOF）；以 DoH 取得 IPv4（209.126.35.78）後仍 TLS 失敗。
3. 自建流程：下載 Google 官方 rpm（dl.google.com 可達）→ sha256 → PKGBUILD（bsdtar 解 rpm、移除 `etc/cron.daily/google-chrome` 避免與 pacman 衝突、`chrome-sandbox` setuid 4755）→ `makepkg -si`。
4. wrapper 增列 `google-chrome-stable` 選項（三選一）；章節重新編號（§4 驗證、§5 常見坑、§6 防護）。

### 驗證結果
- `pacman -Q google-chrome`：159.0.8154.58-1
- `/usr/bin/google-chrome-stable` symlink 存在；啟動實測 exit=124（存活）無錯誤
- `ldd /opt/google/chrome/chrome | grep 'not found'`：空（依賴已滿足）
- `bash scripts/check-governance.sh`：`GOVERNANCE_OK failures=0`
- `SKILLS.md`：#71 `arch-chrome` 1.2.0
- 系統已回報新版本可載入

### 上下級鏈影響
- 與 `chrome-install`（flatpak 安裝）、`flatpak-install`（通用 flatpak）維持 hook 關係；本技能新增原生 AUR／自建路徑，不重複兩者規則。

### 待辦／已知限制
- `pkgver` 需隨 Google "current" rpm 更新手動遞增（PKGBUILD 已註記）。
- 未 commit／未 push（未經明確要求）。

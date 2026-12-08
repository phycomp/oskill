---
name: flatpak-install
version: 1.0.0
description: >
  Use when installing, updating, repairing or removing a GUI app on Linux via
  Flatpak/Flathub (Zoom、Chrome、Spotify、Discord 等), or when a flatpak install
  fails: 「在多份安裝中找到 flathub 遠端」/「沒有為多份安裝中都存在的 flathub
  遠端選擇解決方式」、下載進度卡住、裝完 app 沒出現在選單、權限不足（檔案／麥克風／
  相機打不開）。Triggers: 安裝 flatpak、flatpak install、flathub、com.google.Chrome、
  us.zoom.Zoom、flatpak 進度卡住、flatpak 沒出現在選單、flatpak 權限、
  flatpak override、Flatseal、flatpak update、flatpak uninstall.
---

# Flatpak Install

在 Linux 上用 Flatpak／Flathub 安裝、驗證、修復 GUI 應用。

**核心不變式（core invariant）：** 一台機器可以有**多個 flatpak 安裝面**（system＋user），每個面各有自己的 remote 與 app。任何指令若沒指明安裝面，遇到多個面同時有 `flathub` 就會歧義失敗；任何「裝完找不到 app」也先回來問「裝到哪個面了」。

## 1. 基準診斷（下任何安裝指令前）

```bash
flatpak --version
flatpak remotes --columns=name,url,options      # 有哪些 remote、在哪個安裝面
flatpak list --app --columns=application,version,installation
```

判讀：

- `installation` 欄只有 `system`、`user` 或兩者都有。
- 已有 app（如 `com.google.Chrome user`）→ **沿用同一個安裝面**，不要混裝。
- 兩個面都有 `flathub` → 每次指令都必須帶 `--user` 或 `--system`。

## 2. 搜尋與安裝

```bash
flatpak search zoom                          # 確認 app id（如 us.zoom.Zoom）
flatpak install --user --noninteractive flathub us.zoom.Zoom
```

- `--user` 不需 sudo、與 `~/.local/share/flatpak` 對應；`--system` 需 sudo。
- `--noninteractive`：不問 Y/n，適合 agent／腳本。
- 大檔下載（數百 MB～GB）用背景下載並留 log（本機鐵律：暫存放 `~/temp`，不放 `/tmp`）：
  ```bash
  flatpak install --user --noninteractive flathub <app-id> 2>&1 | tee ~/temp/flatpak-<app>.log
  ```
- 進度停在同一百分比很久是常態（flatpak 按壓縮後位元組計），先確認網路與磁碟再判斷卡死：
  ```bash
  df -h ~ /var/lib/flatpak 2>/dev/null
  ```

## 3. 驗證（不可只看指令 exit code）

```bash
flatpak list --app --columns=application,version,installation | grep <app-id>
flatpak info <app-id> | head -15
flatpak run <app-id>          # 實際啟動一次
```

裝完要能：出現在 app 選單、能啟動、需要檔案／裝置時能拿到權限。

## 4. 常見故障 → 對策

| 症狀 | 原因 | 對策 |
|---|---|---|
| 「在多份安裝中找到 flathub 遠端」/「沒有為多份安裝中都存在的 flathub 遠端選擇解決方式」 | system 與 user 都有 flathub | 指令加 `--user` 或 `--system`，二選一 |
| 下載看起來卡住 | 大 runtime 下載、無細進度條 | 看 log 尾端、確認網路與磁碟、耐心等或重跑（可續傳） |
| 裝完選單找不到 app | 安裝面的 exports 不在 `XDG_DATA_DIRS`／桌面資料庫未更新 | `ls ~/.local/share/flatpak/exports/share/applications`；重新登入或 `update-desktop-database`；直接 `flatpak run <app-id>` |
| app 開不了檔案／麥克風／相機 | sandbox 權限 | `flatpak override --user --show <app-id>`；`flatpak override --user --filesystem=home <app-id>` 或用 Flatseal 圖形調整；裝置權限如 `--device=all` |
| 需要更新 | 舊版 | `flatpak update --user`（或 `-y`） |
| 要移除 | — | `flatpak uninstall --user <app-id>`；`flatpak uninstall --unused` 清孤兒 runtime |
| remote 壞了 | repo 在但 metadata 失效 | `flatpak repair --user` 後再試 |

## 5. 防護規則

- 不混裝同一 app 在兩個安裝面；先 `flatpak list` 再決定。
- 不把 token／密碼寫進指令或 log；log 只留進度與錯誤。
- 安裝後一定 `flatpak run` 實測一次，不以「安裝成功」字樣交付。
- 移除前先確認沒有依賴該 runtime 的其它 app（`flatpak uninstall` 會列出）。

## Version Log

- **v1.0.0（2026-12-08）**：初版。由 2026-12-08 安裝 Zoom（`us.zoom.Zoom`，user 面）與 Chrome 的經驗沉澱：多安裝面 flathub 歧義、背景下載留 log、驗證與權限修復。

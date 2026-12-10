---
name: line-install
description: >
  Use when 在 Linux 安裝/啟動 LINE 桌面版：以 Flatpak Bottles 管理 Wine 酒瓶安裝 Windows 版 LINE。
  Triggers: 安裝 LINE、LINE-install、Flatpak Bottles LINE、Bottles 酒瓶、com.usebottles.bottles。
  鐵律：啟動 LINE 一律經 Flatpak（Bottles），不要直接用系統 wine 啟動任何 LINE 條目。
---

# Line-Install — Flatpak Bottles 安裝/啟動 LINE（Windows 版）

> **鐵律（2026-12-10 使用者裁決）：使用 Flatpak 啟動 LINE，而不是直接使用 WINE。**
> 系統 `wine` 直跑 `LINE.exe`/installer 的舊條目一律退役（toolbar 與桌面捷徑皆同）；LINE 一律經 Flatpak Bottles（`com.usebottles.bottles`）酒瓶啟動。
> 關係：Waydroid 路線見 `line-config`（Android 版，雙裝置限制）；本技能是 Windows 版經 Bottles 的路線，兩者分工。

## 安裝 Bottles

```bash
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
flatpak install --user -y flathub com.usebottles.bottles
# 權限（桌面捷徑與讀 installer 用）
flatpak override --user --filesystem=xdg-data/applications com.usebottles.bottles
flatpak override --user --filesystem=xdg-download com.usebottles.bottles
```

## 在 Bottles 建 Line 酒瓶並安裝

1. 開 Bottles → 新增酒瓶，命名 `Line`，環境選「遊戲」（或依版本調整執行器）。
2. 依賴至少裝：`cjkfonts`（中文字型，缺了顯示方塊）、`vcredist*`、`d3dcompiler_47`（依 Bottles 版本與 LINE 版本增減）。
3. 用 Bottles「執行可執行檔」選 installer（如 `~/Downloads/line-*-installer*.exe`）安裝；LINE 9 系在部分環境曾回報登入後崩潰，8 系較穩（版本相容性以實測為準，勿升級未驗證版本）。
4. 登入畫面出現且聊天室可開即完成；字體太小→Bottles 顯示設定調 DPI 或 LINE 內 Screen Scaling。

## 啟動（Flatpak 為準，禁止直連 wine）

```bash
# CLI 啟動（觀測用）
flatpak run --command=bottles-cli com.usebottles.bottles run -b Line -p LineLauncher
# 或 GUI：flatpak run com.usebottles.bottles 後由酒瓶啟動 LineLauncher
```

桌面/工具列捷徑的 Exec 用同一 flatpak 指令（見下方 toolbar 範例）。

## IceWM toolbar 條目（2026-12-10）

```ini
prog LINE /usr/share/icons/hicolor/scalable/apps/wine.svg flatpak run --command=bottles-cli com.usebottles.bottles run -b Line -p LineLauncher
prog LINE-install /usr/share/icons/hicolor/scalable/apps/wine.svg flatpak run com.usebottles.bottles
```

- `LINE`：直接啟動酒瓶內的 LINE（需先完成上方安裝）。
- `LINE-install`：開 Bottles 管理介面（建立酒瓶/安裝/修復用）；舊 wine 直跑行註解保留於 toolbar 備份之外，不刪程序本身以外之一切。

## 疑難

- 找不到酒瓶/程式名不符：以 Bottles GUI 的酒瓶名與程式名為準修訂 `-b/-p` 參數，勿改走 wine。
- 中文方塊：缺 cjkfonts 或 Bottle 字型未裝。
- 開啟即閃退：先確認 Bottles 執行器與 LINE 版本相容（9 系崩潰回報多），再談其他層。
## 本機實測（2026-12-10）

- Bottles 67.11 已裝；`Line` 酒瓶已建（application/win64，soda runner，預設依賴 arial32/times32/courie32/mono/gecko）。
- installer 以 host 路徑直跑時無視窗（沙箱路徑問題）；**必須**先把 exe 複製進酒瓶 `drive_c/users/steamuser/Downloads/`，再用 Windows 路徑 `C:\users\steamuser\Downloads\<exe>` 啟動，語言對話框才會出現。
- 已補：手動靜默安裝 vc_redist.x64、複製 uming/ukai 至 `windows/Fonts`；重跑後仍在語言選擇後跳 `Setup has detected configuration problems and must exit`。
- 未解下一步：經 Bottles GUI 裝依賴 `cjkfonts`/`allfonts`、`d3dcompiler_47`（CLI 無 deps 子命令時以 GUI 為準），或換 caffe runner 後重試；9 系 installer 在部分環境已知登入後崩潰，必要時改用 8 系 installer 並於技能註明版本。
- 停止酒瓶：`bottles-cli stop -b Line`（勿直接 kill wineserver 後遺留 LOCK）。

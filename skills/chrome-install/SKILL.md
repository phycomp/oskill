---
name: chrome-install
description: >
  Use when installing, reinstalling, repairing or verifying Google Chrome on Linux,
  especially as a Flatpak: `flatpak install flathub com.google.Chrome` aborts with
  「在多份安裝中找到 flathub 遠端」/「沒有為多份安裝中都存在的 flathub 遠端選擇解決方式」,
  a download looks frozen at a fixed percentage, Chrome never appears in the app menu,
  or the network is too slow to finish the ~1 GB runtime download and a lighter
  install path is needed.
  Triggers: 安裝 chrome、安裝 Chrome、flatpak chrome、com.google.Chrome、flathub 多份安裝、
  flatpak 進度卡住、flatpak 沒有進度、Chrome 沒出現在選單、Google Chrome 安裝、
  chrome flatpak 驗證、chrome 重裝、移除 chrome flatpak.
---

# Chrome Install (Flatpak on Linux)

安裝 Google Chrome 的完整流程：**決定範圍 → 明確安裝 → 監控 → 驗證 → 排錯**。
重點在於這台機器（及同類設定）的兩個實際坑：flathub 同時存在 system／user 兩份，
以及 flatpak 進度條在大物件慢速下載時「看起來像卡住」。

## 0. 先決策：Flatpak / AUR / 發行版套件

| 情境 | 選擇 | 理由 |
|---|---|---|
| 要 Google 官方 Chrome、不想動系統套件、要沙箱 | **Flatpak**（本技能主線） | 官方 flathub 打包，權限可稽核 |
| 網速很慢、只想省頻寬 | **AUR `google-chrome`**（約 110 MB）或發行版 `chromium` | Flatpak 需連 runtime 一起抓，常破 1 GB |
| 要與系統字型／印表機／憑證完全整合 | 發行版原生套件 | Flatpak 需額外 portal 權限 |

Arch 上 `chromium` 通常已存在（`/usr/bin/chromium`）；Chrome 專屬功能（如 `google-chrome --version`
的官方 channel）才需要另外安裝。先確認現況，避免重複下載：

```bash
which google-chrome google-chrome-stable chromium 2>/dev/null
flatpak list --app --columns=application,version,branch 2>/dev/null | grep -i chrome
```

## 1. 安裝：一定要明講 scope

`flatpak remotes -d` 會列出**所有** scope 的 remote。若 `flathub` 同時出現在
system 與 user（很常見：某次 `sudo flatpak remote-add` 留下的），
`flatpak install flathub com.google.Chrome` 會停下來問「您想要使用哪一個」；
加上 `-y` 則直接失敗：

```
在多份安裝中找到「flathub」遠端：
   1) system
   2) user
錯誤： 沒有為多份安裝中都存在的「flathub」遠端選擇解決方式
```

**正解：把 scope 寫進指令。** 個人使用一律 `--user`（不需 sudo，移除也不影響系統）：

```bash
flatpak remotes -d                                   # 先確認 flathub 出現幾份
flatpak install --user -y flathub com.google.Chrome # 使用者範圍安裝
# 只有明確要裝給全機時才用：
# sudo flatpak install --system -y flathub com.google.Chrome
```

**不要混用 scope**：同一個 app 在兩個 scope 各裝一份，runtime 會重複下載
（`org.freedesktop.Platform` 每個約 260 MB，加 GL/codecs/locale 可到 1 GB），
選單也可能出現兩個圖示。要用哪個 scope，從頭到尾一致。

安裝會拉 7 個物件（runtime + locale + codecs + 主程式），主程式本身約 162 MB。

## 2. 監控：慢 ≠ 卡住

flatpak 的進度是**單一物件**的百分比與 ETA，大物件以低速下載時，同一行可能
十幾分鐘才動 1%。曾實測 64 kB/s 下 41% → 46% 花 16 分鐘，但全程有進展。

背景安裝並用檔案時間戳判斷：

```bash
mkdir -p ~/temp
flatpak install --user -y flathub com.google.Chrome > ~/temp/chrome-install.log 2>&1 &
PID=$!

# 進度條用 \r 覆寫同一行，直接 cat 只會看到一堆殘影；要先轉成換行
tr '\r' '\n' < ~/temp/chrome-install.log | tail -3

ps -p $PID -o pid,etime,stat          # 進程還活著（Sl/R）= 還在跑
stat -c '%y %s' ~/temp/chrome-install.log   # mtime 持續更新 = 仍有寫入
```

判準：**進程存活 + log mtime 在動 = 繼續等**。不要因為 bar 不動就 Ctrl-C 重跑
（重跑會走同一條慢線，還可能撞上 flatpak 鎖）。只有同時滿足「進程已消失」
與「log mtime 停超過 10 分鐘」才當作真的斷線，處置是 `flatpak repair --user`
後重跑同一條指令。

log 一律放 `~/temp/`（本機政策；不要用 `/var/tmp` 或 `/tmp` 存中間產物）。

若整條網路都慢（不只 flathub），先量測再決定是否換路徑：

```bash
curl -o /dev/null -s -w '速度: %{speed_download} bytes/s\n' \
  'https://speed.cloudflare.com/__down?bytes=5000000'
ping -c 3 -W 2 1.1.1.1 | tail -2      # 延遲正常但頻寬低 = 線路限速，不是 flatpak 問題
```

## 3. 驗證：三個指令，缺一不算完成

```bash
# ① 已安裝（有版本、scope 正確）
flatpak list --app --columns=application,version,branch,origin | grep -i chrome
# com.google.Chrome  158.x.y.z-1  stable  flathub

# ② 真的能執行
flatpak run com.google.Chrome --version
# Google Chrome 158.0.8127.107     ← 版本號以實際安裝為準，不要寫死舊版

# ③ 應用程式選單有捷徑
ls ~/.local/share/flatpak/exports/share/applications/ | grep -i chrome
# com.google.Chrome.desktop       （system 範圍則在 /var/lib/flatpak/exports/...）
```

`flatpak info com.google.Chrome` 可補看 `安裝： user`、授權條款 `LicenseRef-proprietary`。
啟動方式：選單點選，或 `flatpak run com.google.Chrome`。

## 4. 疑難排解

| 症狀 | 原因 | 處理 |
|---|---|---|
| 「在多份安裝中找到 flathub 遠端」+ Exit 1 | system/user 兩份 remote | 指令加 `--user` 或 `--system`，或 `flatpak remote-delete --user flathub` 移除多的 |
| 進度條停在整數百分比很久 | 大物件低頻寬；ETA 只算當前物件 | 用 §2 的 log／ps 判斷，繼續等，不要 kill 重跑 |
| `bsdtar: Failed to set default locale` | bsdtar 解壓時的 locale 警告 | 無害，忽略（`安裝完成。` 才是判準） |
| `Failed to load module "canberra-gtk-module"` | 缺 GTK 音效模組 | 無害，不影響瀏覽器功能 |
| 安裝「完成」但選單找不到 | desktop export 未刷新／session 未重登 | 確認 §3 ③ 的 .desktop 存在；登出再登入，或先用指令啟動 |
| 想重裝／修復 | 快取或版本壞掉 | `flatpak uninstall --user com.google.Chrome` 後重跑 §1；必要時 `flatpak repair --user` |
| 佔用空間太大 | runtime 與 locale 一起裝 | `flatpak uninstall --user --unused` 清掉沒用的 runtime |
| 需要檔案存取（下載目錄以外） | 沙箱限制 | `flatpak override --user --filesystem=~/<路徑> com.google.Chrome`，或用 Flatseal |

## 5. 常見誤判（出現即修正）

| 想法 | 現實 |
|---|---|
| 「進度條 20 分鐘沒動，一定卡住了」 | flatpak 進度是 per-object；用 mtime + pid 判斷，不看 bar |
| 「`-y` 就是非互動」 | `-y` 只回答 yes/no，scope 選擇題仍需明確參數才會通過 |
| 「先 `--system` 裝，失敗再 `--user`」 | 會抓兩份 1 GB runtime；先決定 scope |
| 「Chrome 裝好就等於可用」 | 必須跑 `--version` 與確認 .desktop，否則只是「流程跑完」 |
| 「網速慢是 flatpak 的問題」 | 用 curl/ping 分開量測；整條線慢就改走 AUR 或 chromium |

## Version Log

- 1.0.0 — 2026-12-09：初始建立。來源為實際安裝 `com.google.Chrome` 158.0.8127.107（user scope）：
  flathub 雙 scope 導致 `-y` 直接失敗、64 kB/s 下載 41%→46% 花 16 分鐘被誤判為卡住、
  完成後以 `flatpak run --version` 與 exports 下的 .desktop 驗證。

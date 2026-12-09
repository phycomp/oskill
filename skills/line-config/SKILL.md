---
name: line-config
description: >
  Use when setting up or configuring LINE (the messaging app,
  jp.naver.line.android) on Linux through Waydroid/Android-on-Linux, or when
  the setup is stuck: Waydroid image download hash mismatch、GAPPS vs VANILLA
  映像、LINE 閃退或無法安裝（ARM 原生庫）、adb unauthorized、Waydroid
  container FROZEN 導致 adb shell 卡住、APKM bundle 安裝、Weston 視窗顯示舊畫面.
  Triggers: 安裝 LINE、LINE on Linux、waydroid LINE、jp.naver.line.android、
  adb install-multiple、libndk、waydroid init -s GAPPS、line.apk、line-config.
---

# 在 Linux（Waydroid）安裝與設定 LINE

LINE 沒有 Linux 桌面版；可行方式是 Waydroid（Android 容器）＋ ARM 轉譯。
以下流程在 Arch Linux、X11、Waydroid 1.6.3、LINE 26.19.2 上驗證過。

## 前置條件檢查

1. 核心需內建 binderfs（`grep binder /proc/filesystems` → `nodev binder`）。
2. 沒有 Wayland session 時，用 nested Weston 提供 Wayland：

   ```bash
   export XDG_RUNTIME_DIR=/run/user/$(id -u)
   weston --backend=x11-backend.so --socket=wayland-1 --width=1280 --height=800 &
   ```

3. 安裝套件：

   ```bash
   sudo pacman -S --needed waydroid weston android-tools
   sudo systemctl enable --now waydroid-container
   ```

## 1. 初始化 Waydroid（GAPPS 映像）

用 **GAPPS** 映像（含 Play Store／GMS）；LINE 本身不需 Google 帳號，但 GMS
能避免部分功能問題。

```bash
sudo waydroid init -s GAPPS
```

> **一定要明確加 `-s GAPPS`**。不加時預設 VANILLA，而且之後 `waydroid init`
> 或 `upgrade` 會把已解壓的 GAPPS system.img 覆蓋成 VANILLA。

### 若映像下載 hash 驗證失敗

`waydroid` 內建下載器遇不穩定網路會下載不完整，導致
`Downloaded system image hash doesn't match`。解法：自己下載並驗證。

1. 從 OTA JSON 取得檔名、sha256（`id`）與 URL：

   ```bash
   curl -s https://ota.waydro.id/system/lineage/waydroid_x86_64/GAPPS.json | head -c 1500
   ```

2. 用 `wget -c`（可續傳）下載，並 `sha256sum` 比對 `id`。
3. 解壓到映像目錄，並把 cfg 的時間戳設成該 build：

   ```bash
   sudo unzip -o ~/temp/gapps-system.zip -d /var/lib/waydroid/images/
   sudo sed -i 's|^system_ota = .*|system_ota = https://ota.waydro.id/system/lineage/waydroid_x86_64/GAPPS.json|' /var/lib/waydroid/waydroid.cfg
   sudo sed -i 's|^system_datetime = .*|system_datetime = <build datetime>|' /var/lib/waydroid/waydroid.cfg
   sudo waydroid init -s GAPPS   # 跳過 system 下載，只下載 vendor
   ```

## 2. ARM 轉譯（libndk）

LINE 的原生庫只有 ARM（arm64-v8a／armeabi-v7a），x86_64 的 Waydroid 必須先
加 ARM 轉譯，否則 Play Store 可能拒裝、或裝了閃退。

```bash
git clone --depth 1 https://github.com/casualsnek/waydroid_script ~/temp/waydroid_script
sudo python3 -m pip install --break-system-packages InquirerPy  # 腳本依賴
cd ~/temp/waydroid_script
sudo python3 main.py -a 13 install libndk     # Android 13 = Lineage 20
```

驗證：`adb shell getprop ro.product.cpu.abilist` 需包含
`arm64-v8a,armeabi-v7a,armeabi`。

> Intel CPU 可用 `libhoudini`；AMD 用 `libndk`。

## 3. 取得 LINE APK

- 官方來源：Google Play（需登入，於 Waydroid 內建 Play Store 操作）。
- 免登入：APKMirror `https://www.apkmirror.com/apk/line-corporation/line/`，
  選最新版 variant（arm64-v8a），下載得到的是 **APKM bundle**
  （zip 內含 `base.apk`＋`split_config.*.apk`）。
- APKPure 等鏡像常被反爬擋住，`apkeep -d apk-pure` 也可能拿到空版本列表。

## 4. 透過 adb 安裝

1. 啟動 session 與 UI（見下節），然後：

   ```bash
   adb connect 192.168.240.112:5555
   ```

2. 首次連線是 `unauthorized`：把 adb 公鑰寫入 Android，再重啟 adbd：

   ```bash
   sudo waydroid shell -- mkdir -p /data/misc/adb
   cat ~/.android/adbkey.pub | sudo waydroid shell -- sh -c 'cat > /data/misc/adb/adb_keys'
   sudo waydroid shell -- chmod 640 /data/misc/adb/adb_keys
   sudo waydroid shell -- setprop ctl.restart adbd
   adb kill-server && adb connect 192.168.240.112:5555
   ```

   > `waydroid shell` 的參數會被 argparse 吃掉，指令前要加 `--`。

3. 解開 APKM 後安裝所有 split：

   ```bash
   mkdir -p ~/temp/line-splits && cd ~/temp/line-splits
   unzip -o ../line-*.apk '*.apk'
   adb install-multiple -r base.apk split_config.arm64_v8a.apk split_config.xxhdpi.apk split_config.xxxhdpi.apk
   ```

4. 若 install 卡很久：先確認容器不是 FROZEN（見下方陷阱），並降低 dexopt：

   ```bash
   adb shell "setprop pm.dexopt.install verify"
   ```

5. 啟動：

   ```bash
   adb shell am start -n jp.naver.line.android/.activity.SplashActivity
   ```

   （`monkey` 有時回報 no activities，直接 `am start` 最可靠。）

## 5. UI 的持久啟動

`waydroid show-full-ui` 必須常駐；由 shell 背景啟動會被回收、若 session
已由別的行程啟動則會報 `Already tracking a session`。用 systemd user unit：

```bash
export XDG_RUNTIME_DIR=/run/user/1000 WAYLAND_DISPLAY=wayland-1
systemd-run --user --unit=waydroid-ui \
  --setenv=XDG_RUNTIME_DIR=/run/user/1000 \
  --setenv=WAYLAND_DISPLAY=wayland-1 \
  waydroid show-full-ui
```

## 6. 啟動、登入與重啟

### 重啟 LINE（搭配 adb）

```bash
adb shell am force-stop jp.naver.line.android
adb shell am start -n jp.naver.line.android/.activity.SplashActivity
```

### 登入頁可用的方式（LINE 26.x）

首次登入會停在註冊／登入頁，可選：

- **電話號碼登入**：選國碼（例如 +886 台灣）、輸入號碼 →「繼續」→ 簡訊驗證碼
- **電子郵件登入**：「使用電子郵件登入」→ 帳號＋密碼
- **QR 碼登入**：「使用QR碼登入」，用手機版 LINE 掃描
- **Google 帳號登入**：透過內建 GMS 的登入流程

> 登入憑證（電話號碼、密碼、驗證碼、Google 帳號）屬於使用者本人，
> **不得寫入技能或任何檔案**；需要輸入時請使用者在 Weston 視窗中自行操作。

登入成功後前景 Activity 會變成 `jp.naver.line.android/.activity.main.MainActivity`，
可用以下指令確認：

```bash
adb shell "dumpsys activity activities 2>/dev/null | grep topResumedActivity | head -1"
```

### 視窗看不到 LINE 時

1. 先確認 Android 內部目前是 LINE：
   `adb shell "dumpsys activity activities | grep topResumedActivity"`。
2. 若 Activity 已是 LINE 但 Weston 視窗顯示舊畫面 → 重啟 weston 與
   `waydroid-ui` unit（見 §5）。
3. 若 Weston 根本不在執行 → 重新啟動 weston（見前置條件）。
4. 直接截取 Android 畫面驗證：
   `adb exec-out screencap -p > ~/temp/line.png`。

## 7. 輸入中文（fcitx5 主機端）

Weston 視窗不支援 XIM，主機的 fcitx5 無法直接送字進 Android；改用
**ADBKeyboard**（接受 adb 廣播的 IME）作為橋樑：

1. 安裝 ADBKeyboard（來源 `https://github.com/senzhk/ADBKeyBoard`）並啟用：

   ```bash
   adb install -r ADBKeyboard.apk
   adb shell "ime enable com.android.adbkeyboard/.AdbIME; ime set com.android.adbkeyboard/.AdbIME"
   ```

   若 adb install 被擋（`INSTALL_FAILED_VERIFICATION_FAILURE`）：

   ```bash
   adb shell "settings put global verifier_verify_adb_installs 0; settings put global package_verifier_enable 0"
   ```

2. 主機端用 fcitx5 在任意視窗打出中文 → 複製 → 執行 `and-paste`
   （`~/.local/bin/and-paste`，讀取主機剪貼簿並以 base64 廣播進 Android
   焦點欄位；`and-paste --clear` 清空欄位）。

3. 注意：ADBKeyboard 設為預設 IME 時不會顯示螢幕鍵盤，適合實體鍵盤
   流程；若要用滑鼠點螢幕鍵盤（注音等），需另裝 LIME 等 Android IME。

### 自動送入（and-auto，免手動執行 and-paste）

`~/.local/bin/and-auto` 是常駐監看程式（systemd user unit
`and-auto.service`，開機自動啟動）：每 0.4 秒讀主機剪貼簿，內容連續
兩次不變（約 0.8 秒穩定）且含有 CJK 字元、且未送過時，自動用
`ADB_INPUT_B64` 廣播送入 Android 焦點欄位；純英文內容只記錄不送。
日誌在 `~/temp/and-auto.log`。

```bash
and-auto start     # 啟動（建立 ~/.config/systemd/user/and-auto.service）
and-auto stop      # 停止並停用
and-auto status    # 查看狀態
```

使用流程：在 LINE 點開對話並點輸入框取得焦點 → 主機用 fcitx5 打好
中文、複製（剪貼簿有 CJK）→ 約 1 秒後自動出現在 LINE 輸入框 →
在 LINE 按送出。送入只負責輸入文字，不會自動送出訊息。

> 安全：剪貼簿含密碼等敏感中文時也會被送至當時 Android 焦點欄位；
> 不用時請 `and-auto stop`。同內容不會重複送，要重送先換剪貼簿內容。

腳本本體副本見 `references/and-auto.sh`（安裝：`cp references/and-auto.sh
~/.local/bin/and-auto && chmod +x ~/.local/bin/and-auto`，再 `and-auto start`）。

#### 先行測試（重跑驗證自動送入）

1. 前置檢查：`and-auto status` 為 active、`waydroid status` 為 RUNNING、
   Weston 在執行（`pgrep -x weston`）。`adb exec-out screencap` 若回
   0-byte／`device offline`，先依陷阱表重啟 Weston＋`waydroid-ui`。
2. 開 LINE 並聚焦輸入欄位（對話輸入框或搜尋欄），先
   `adb shell "am broadcast -a ADB_CLEAR_TEXT"` 清空。
3. 只在主機放測試文字入剪貼簿（**不要**手動跑 `and-paste`，否則測不到自動化）：

   ```bash
   printf 'LINE中文輸入測試' | xclip -selection clipboard
   ```

4. 等約 3–6 秒，看 `tail ~/temp/and-auto.log` 出現 `sent: <測試文字>`，
   再 `adb exec-out screencap -p > ~/temp/line-input.png` 確認文字在欄位內。
   注意：log 的 `sent` 只代表廣播已執行，欄位是否真有字以截圖為準
   （無焦點時廣播執行了也不會入字）。
5. `adb shell "am broadcast -a ADB_CLEAR_TEXT"` 清除草稿，**不要按 Send**，
   確認空輸入框截圖後返回列表，結束測試不留訊息。

## 常見陷阱

| 症狀 | 原因 | 解法 |
|---|---|---|
| `adb shell` 卡住無回應 | UI client 不在時容器被 FROZEN（`suspend_action=freeze`） | 先開 `show-full-ui`（可用 `sudo lxc-info -P /var/lib/waydroid/lxc -n waydroid -sH` 確認狀態） |
| Weston 視窗顯示舊畫面／桌面，但 Android 內部已是別的 App | 舊 UI client 被殺、surface 未更新 | 重啟 weston 與 waydroid-ui unit |
| `waydroid net.sh` 失敗 `Unknown device type` | 核心模組未載入（bridge 等） | 確認核心與 `/lib/modules` 相符（升級後要重開機） |
| `Downloaded ... hash doesn't match` | 官方下載器網路中斷 | 見 §1 自行下載驗證 |
| GAPPS 被覆蓋回 VANILLA | `waydroid init` 未帶 `-s GAPPS` | 永遠明確指定 |
| `pkill -f 'weston --backend'` 殺到自己的 shell | `-f` 會匹配呼叫端的命令列 | 改用 `pkill -x weston` |
| `waydroid shell` 參數錯誤 | argparse 吃掉 `-p`/`-c` 等 | 指令前加 `--` |
| `adb exec-out screencap` 0 bytes／`device offline` | Weston 已停止、UI client 不在（screencap 掛住） | 重啟 Weston＋`waydroid-ui` unit（§5）後 `adb connect 192.168.240.112:5555` 再截圖；`and-auto` 的 adb 呼叫須包 `timeout 15` 防卡死 |
| install-multiple 極慢 | ARM 轉譯下 dexopt 慢 | 耐心等或降低 dexopt；不要頻繁重啟 |

## 本機現況（2026-12-09）

- Waydroid 1.6.3＋GAPPS（Lineage 20 / Android 13）＋libndk。
- LINE 26.19.2 已安裝（`jp.naver.line.android`）並已登入
  （前景 `MainActivity`，Chats 列表正常）。
- UI 啟動腳本：`~/.local/bin/waydroid-ui`。
- 中文輸入自動橋接：`and-auto`（systemd user unit `and-auto.service`
  已 enable/active）監看主機剪貼簿，含 CJK 時自動送入 Android 焦點欄位；
  手動橋接仍有 `and-paste`。

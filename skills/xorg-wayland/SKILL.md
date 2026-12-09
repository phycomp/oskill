---
name: xorg-wayland
description: >
  Use when 本機要把顯示從 Xorg 切到 Wayland、或要確認顯卡/面板能用的最高解析度，
  包含 xrandr/EDID 原生模式判定、Hyprland 0.57 Lua 設定、Weston 巢狀測試、
  以及原生 Wayland 啟動與回滾。Triggers: xorg 高解析度、wayland 切換、
  原生 wayland、Hyprland 啟動、weston nested、1366x768 上限、xorg-wayland.
---

# Xorg → Wayland 切換與解析度判定

核心原則：**先查 EDID 物理上限，再談設定**。面板原生模式之外的「高解析度」
只能靠縮放（模糊）或平移，Wayland 與 Xorg 都一樣，不存在軟體突破。

## 何時用

- 使用者說「Xorg 顯卡設高解析度」「改用 Wayland」「直接切換原生 Wayland」
- 需要判定某台機器「最高能到多少解析度」才動手設定
- Hyprland/Weston/GNOME Wayland 啟動失敗要判因

**不適用：** 外接多螢幕佈局、遊戲全螢幕除錯、Wayland 桌面美化（那是各 compositor 桌面環境技能的範疇）。

## 快速判定（本機實測基準，2026-12-09）

| 項目 | 實測值 |
|---|---|
| 機器 | ASUS 筆電，Intel Sandy Bridge i915 + NVIDIA GT 540M（Fermi，未載入） |
| 面板 | LP156WH4-TLA1（LVDS-1），EDID 唯一模式 **1366×768@60** |
| Xorg 驅動 | intel/modesetting，DRI3 正常，無 display-manager，tty1 手動啟動 |
| Wayland 可用 | Hyprland 0.57.2、Weston 15、GNOME；Mesa `crocus_dri.so`（gen4–7） |

## 步驟

### 1. 查物理上限（不准跳過）

```bash
lspci -k | grep -A3 -iE 'vga|3d|display'          # 顯卡與在用驅動
for f in /sys/class/drm/card*/status; do echo "$f: $(cat $f)"; done
cat /sys/class/drm/card*-LVDS-*/modes             # 面板 mode 清單
xrandr | head -20                                  # 目前 Xorg 模式與 *+ 標記
lsmod | grep -iE 'nouveau|i915|nvidia'             # 哪張卡真的有載入
```

- `modes` 只有一至數個模式、且包含原生解析度 → 那就是上限，直接鎖定它。
- 只有使用者明說要「虛擬高解析」才用 `xrandr --output LVDS1 --scale-from 1920x1080`
  或 `--newmode`+panning，並先警告畫面會被縮小/模糊。

### 2. Xorg 鎖原生模式（不切 Wayland 時）

```bash
# /etc/X11/xorg.conf.d/10-monitor.conf（需 root）或使用者層級以 xrandr 指令固定
xrandr --output LVDS1 --mode 1366x768 --rate 60
```

### 3. Hyprland 設定：0.57 起是 Lua，不是 .conf

舊式 hyprlang（`monitor = ...`、註解 `#`）在 0.57 會直接報
`unexpected symbol near '#'`。改用 `~/.config/hypr/hyprland.lua`：

```lua
hl.monitor({ output = "LVDS-1", mode = "1366x768@60", position = "0x0", scale = 1 })
hl.monitor({ output = "", mode = "preferred", position = "auto", scale = 1 })
hl.env("MOZ_ENABLE_WAYLAND", "1")
hl.env("QT_QPA_PLATFORM", "wayland")
hl.on("hyprland.start", function() hl.exec_cmd("fcitx5 -d --replace") end)
hl.config({ animations = { enabled = false }, decoration = { rounding = 0 } })
local mainMod = "SUPER"
hl.bind(mainMod .. " + Q", hl.dsp.window.close())
hl.bind(mainMod .. " + M", hl.dsp.exec_cmd("hyprctl dispatch 'hl.dsp.exit()'"))
```

驗證：`Hyprland --verify-config -c ~/.config/hypr/hyprland.lua` → `config ok`。
輸出名稱不確定時（LVDS-1 vs LVDS1）保留 `""` preferred 保底一行。

### 4. 先巢狀測，再原生切（順序不可反）

```bash
# Weston 巢狀在 Xorg 裡: 不動現有 session 即可證明 Wayland 堆疊可用
WAYLAND_DISPLAY=weston-test DISPLAY=:0 timeout 20 weston --backend=x11 \
  --width=1366 --height=768 --socket=weston-test \
  --log=/home/josh/temp/weston-nested.log &   # 注意: --log 路徑不可用 ~, 要絕對路徑
```

後台測試用 bracket trick 收尾，避免 `pkill -f` 自匹配殺掉自己的 shell：

```bash
pgrep -af '[w]eston --backend=x11'
pkill -TERM -f '[w]eston --backend=x11 --width=1366'
```

### 5. 原生切換

從 tty（已結束 Xorg）執行 `scripts/start-hyprland-local.sh`，或：

```bash
XDG_SESSION_TYPE=wayland exec start-hyprland -c ~/.config/hypr/hyprland.lua
```

切換前置作業（由 agent 代切時）：先把技能/設定沉澱並本機 commit、警告使用者
先存檔、再用脫離 session 的延遲腳本結束 Xorg 並啟動 Hyprland（見下方「代切換」）。

## 驗證

- `Hyprland --verify-config` → `config ok`
- Weston 巢狀：log 出現 `Output 'screen0' enabled`、`x11 output 1366x768`、socket 存在
- 原生：`hyprctl monitors` 顯示解析度與重新整理率；`loginctl` 的 session Type 為 wayland
- 回滾可用：結束 Hyprland 後用原本方式（如 `startx`）回 Xorg

## 常見錯誤

- **Hyprland 巢狀在 Weston 裡崩潰** `wl_compositor version 6 > expected 5`：
  aquamarine 不吃 Weston 15 的新版協議，這是巢狀限制、非原生故障；改走原生或 Weston 單獨驗證，不要據此斷定 Hyprland 不可用。
- **設定檔路徑寫 `~/temp/...`**：weston `--log` 不展開 `~`，直接 `Failed to open`；一律用絕對路徑。
- **`pkill -f weston` 把自己殺掉**：`-f` 比對完整 command line 會自匹配，用 bracket trick（見步驟 4）。
- **以為 Wayland 能突破面板解析度**：不能。EDID 沒給的模式不存在；超過原生只能 scale/panning 且畫面劣化。
- **雙顯卡誤判**：`lspci` 看得到 NVIDIA 不代表有在用；以 `lsmod` 與 Xorg log 的實際驅動為準。
- **新版 Hyprland 還在寫 `.conf`**：0.57 已遷移 Lua（`hl.monitor/hl.env/hl.bind/hl.dsp.*`），先 `--version` 再決定格式。

## 代切換（agent 在 Xorg session 內執行原生切換）

1. 先沉澱技能並在本機 repo commit（scoped stage 白名單，不 push）。
2. 寫延遲腳本到 `~/temp/`（不用 `/tmp`）：`sleep` 後以 bracket trick 結束 Xorg/IceWM，
   再 `setsid` 脫離啟動 `start-hyprland`（需有 seat/logind 或 seatd 授權），log 寫 `~/temp/`。
3. 啟動後以 `pgrep -af '[H]yprland'` 與 `hyprctl monitors` 驗證；失敗則看 log 並回滾 Xorg。

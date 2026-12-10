---
name: icewm-mngr
version: 1.2.0
description: >
  Use when configuring or troubleshooting IceWM on Linux: editing the toolbar
  (adding an app like google-chrome), switching themes, merging the taskbar into
  one row (TaskBarDoubleHeight), restarting the window manager safely, or
  checking which config file actually controls what (~/.icewm/preferences,
  toolbar, menu, theme, startup)。Triggers: icewm 設定、icewm toolbar、
  icewm theme、icewm 主題、icewm 重啟、icewm --restart、~/.icewm、工具列按鈕、
  taskbar 合併、taskbar 太高、TaskBarDoubleHeight、雙列工具列、
  window manager 重啟、icewm-apply、自動重啟、icewm-mngr。
---

# IceWM 管理

設定與除錯 IceWM 視窗管理員。設定目錄：`~/.icewm/`（使用者）優先於 `/etc/icewm/`、`/usr/share/icewm/`。

**核心不變式：** 每個外觀／行為由**特定一個檔案**控制；改錯檔案不會有錯誤訊息，只會「看起來沒生效」。先確認是哪個檔案，再改，改完 `icewm --restart`。

## 1. 檔案對照表

| 檔案 | 控制 | 格式重點 |
|---|---|---|
| `~/.icewm/preferences` | 行為／外觀選項 | `Key=value`；`#` 註解；選項極多，改前先 grep |
| `~/.icewm/toolbar` | 工具列按鈕 | 每行一個按鈕（見 §2） |
| `~/.icewm/menu` | 開始選單 | `menu`／`prog` 樹狀結構 |
| `~/.icewm/theme` | **目前主題** | 單行 `Theme="<主題目錄>/<檔案>.theme"` |
| `~/.icewm/startup` | 登入自動啟動程式 | shell 腳本 |
| `~/.icewm/keys` | 全域快捷鍵 | `key "組合鍵" 指令 [參數...]`；改完 `icesh keys` 即時重載（或 `icewm --restart`）；同一組合鍵只留一行，重複會使該鍵失效 |
| `~/.icewm/prefoverride` | 強制覆寫 preferences | 同 preferences 格式；除錯「改了没效」時查 |

診斷順序：先 `grep <關鍵字> ~/.icewm/preferences ~/.icewm/prefoverride`，再查對應檔案。

## 2. 工具列（toolbar）

格式：`prog <名稱> <圖示路徑> <指令> [參數...]`；`#` 開頭為註解。

```
prog chrome /opt/google/chrome/product_logo_256.png /usr/bin/google-chrome-stable
```

- `<名稱>` 是內部識別，可重複出現但同一時間只有一行應生效。
- 圖示給**絕對路徑**最可靠（主題圖示名在 IceWM 不一定解析）。
- 更新既有按鈕：**舊行註解保留**、下面加新行，不直接刪（可回溯）。
- 也可用 `menu <名稱> <圖示> { ... }` 在工具列放子選單。
- **指令可帶參數**：`prog` 行最後是完整指令，參數直接加在程式名後，如最大化終端機：
  ```
  prog gnome /usr/share/help/zh_CN/gnome-terminal/figures/gnome-terminal.png gnome-terminal --maximize
  ```
  （2026-12-10 實測沉澱；舊行註解保留於上方。`gnome-terminal --help-all` 可查 `--maximize`/`--full-screen`。）
- **檔名是 `toolbar` 不是 `toolbox`**：使用者口頭說 toolbox 時先查 `~/.icewm/toolbar` 是否存在，不要新建 toolbox 檔（不會生效）。
- **最大化驗證**：以相同指令啟動後量幾何 — 全寬且頂部偏移等於工作列高度即為最大化，如 1366×712 @ (0,22)（xwininfo/xdotool getwindowgeometry）；驗證完關閉測試窗。


驗證：`test -x <指令路徑>`、`test -f <圖示>`，再 restart。

## 3. 主題（theme）

```bash
ls /usr/share/icewm/themes/                 # 系統主題（每目錄含 *.theme）
ls ~/.icewm/themes/ 2>/dev/null             # 使用者主題（可自放）
printf 'Theme="CrystalBlue/default.theme"\n' > ~/.icewm/theme
icewm --restart
```

- 格式固定為 `Theme="<目錄名>/<檔名>.theme"`（相對於 themes 根目錄）。
- 沒有 `~/.icewm/theme` 檔＝使用內建 default。
- 想改單一元素（顏色、字型）可另放 `preferences` 選項或 `~/.icewm/theme` 對應 override，但先確認主題檔本身的值。

## 4. Taskbar 列數與元件（TaskBarDoubleHeight）

Taskbar 是底部整條工作列（工作區按鈕＋視窗任務＋系統匣＋時鐘）。

```bash
# 看目前列數（幾何高度是硬證據）
for w in $(DISPLAY=:0 xdotool search --name '^TaskBar$'); do
  DISPLAY=:0 xdotool getwindowgeometry "$w" | head -3
done
# 兩列 ≈ 58px、單列 ≈ 30px（1366 寬、預設字型）
```

- **列數**由 `preferences` 的 `TaskBarDoubleHeight` 控制：`1`＝雙列、`0`＝單列。
  ```bash
  grep -n 'TaskBarDoubleHeight' ~/.icewm/preferences
  sed -i 's/^  TaskBarDoubleHeight=1/  TaskBarDoubleHeight=0/' ~/.icewm/preferences
  icewm-apply          # 或 icewm --restart
  ```
- 常見相關選項（皆在 preferences，註解行即預設值）：`TaskBarAtTop`、`TaskBarShowClock`、`TaskBarShowWorkspaces`、`TaskBarShowTasks`、`TaskBarShowTray`、`TaskBarShowWindowIcons`、`TaskBarJustify`。
- 驗證：restart 後重跑上面的幾何檢查，高度應減半（58 → 30）。

## 5. 重啟（安全套用）

```bash
pgrep -a -x icewm        # 先確認在跑、記下 PID
DISPLAY=:0 icewm --restart
pgrep -a -x icewm        # soft restart 會保持同一 PID（原位重啟）
```

- `--restart`：soft restart，不關掉已開的應用視窗（實測 PID 不變）。
- `--replace`：硬替換，用於有第二個 icewm 實例卡住時。
- 非桌面 session 的 shell 要顯式 `DISPLAY=:0`。
- 修改 toolbar／theme／menu／preferences 後都需 restart 才生效。

## 6. 常見坑

1. 改 `preferences` 沒效 → 有 `prefoverride` 覆寫，或有另一個設定檔優先。
2. 主題沒變 → `~/.icewm/theme` 路徑寫錯（缺目錄名或 `.theme` 副檔名）。
3. toolbar 按鈕没圖示 → 圖示名不被解析，改絕對路徑。
4. `icewm --restart` 没反應 → 沒有 `DISPLAY` 或 icewm 不在跑。
5. 直接刪 toolbar 舊行 → 失去回溯能力，改為註解。
6. taskbar 看起來「兩層」 → 先量幾何高度再判定，`TaskBarDoubleHeight` 是最常見原因。

## 7. 自動化腳本（設定後自動重啟）

`scripts/icewm-apply.sh`（安裝到 `~/.local/bin/icewm-apply`）：

| 指令 | 作用 |
|---|---|
| `icewm-apply` | 只重啟（套用手動改過的 toolbar／menu／preferences） |
| `icewm-apply <主題名>` | 寫入 `~/.icewm/theme` 後重啟 |
| `icewm-apply --theme <主題名>` | 同上（顯式寫法） |
| `icewm-apply --list` | 列出可用主題 |
| `icewm-apply --help` | 用法 |

特性：`DISPLAY` 未設時自動補 `:0`；主題不存在／IceWM 未執行／重啟失敗都以非零 exit 回報（`set -euo pipefail`）；soft restart 保持 PID。

## 8. 防護規則

- 改設定前備份：`cp -n ~/.icewm/toolbar{,.bak}`（`-n` 不覆蓋既有備份）。
- 不刪使用者既有設定行，只註解。
- restart 前確認已開應用可承受（soft restart 一般不會關窗，但仍在使用者桌面動作，先說明）。
- 改 `preferences` 只動目標行，不整檔重寫（保留使用者其它設定）。

## Version Log

- **v1.3.0（2026-12-10）**：§2 新增 toolbar 帶參數例（gnome-terminal --maximize 最大化）、toolbox 誤名判因（實際檔為 toolbar）、最大化幾何驗證法（1366×712 @ (0,22)）；由當日實作沉澱。
- **v1.2.0（2026-12-08）**：新增 §4 Taskbar 列數與元件：`TaskBarDoubleHeight`（1＝雙列／0＝單列）、以 `xdotool` 幾何高度（58px vs 30px）為硬證據驗證、相關 TaskBar 選項；後續章節順延（重啟 §5、常見坑 §6、自動化 §7、防護 §8）；常見坑新增第 6 條。
- **v1.1.0（2026-12-08）**：新增 §6 自動化腳本 `scripts/icewm-apply.sh`（設定主題或純重啟，自動 `icewm --restart` 並驗證）；原防護規則順延為 §7；description 增 `icewm-apply`、`自動重啟` 觸發詞。
- **v1.0.0（2026-12-08）**：初版。由 2026-12-08 實作沉澱：toolbar 加入 google-chrome（舊行註解）、theme 設為 CrystalBlue、`icewm --restart` 套用驗證。

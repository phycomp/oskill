---
name: scrn-shot
description: Use when 需要在 Linux X11 桌面擷取螢幕畫面、截圖、抓視窗或區域畫面、複製圖片到剪貼簿、設定截圖快捷鍵（IceWM Alt+Shift+S），或排查截圖失敗（黑圖、空檔、抓錯視窗、熱鍵無反應）：screenshot, capture screen, 截圖, 螢幕擷取, 視窗截圖, 區域截圖, clipboard, xclip, import, xdotool, ImageMagick, keybinding。Use when a task needs a screenshot as evidence (UI 驗證、錯誤畫面、視覺回歸) or when deciding between ImageMagick import、scrot、maim、grim。
---

# scrn-shot（X11 截圖）

## Overview
在本機 X11 環境用一個腳本完成全螢幕／視窗／區域／作用中視窗截圖，可選延遲與剪貼簿。核心原則：這台機器只裝了 ImageMagick（`import`）+ `xdotool` + `xclip`，沒有 scrot／maim／flameshot／gnome-screenshot，不要為此再裝 GUI 工具。

## When to Use
- 需要截圖作為證據：UI 驗證、錯誤畫面、視覺回歸、圖表輸出檢查
- 要抓特定視窗（Chrome、LINE、terminal）或螢幕某區域
- 要把截圖放進剪貼簿直接貼到其他程式
- 截圖相關故障排查：空檔、黑圖、抓不到視窗、DISPLAY 相關錯誤

**Not for:** Wayland session（本工具不支援；Wayland 需 grim/slurp 等）、影片錄製（用 ffmpeg）、網頁 DOM 截圖（用瀏覽器自動化工具）。

## Quick Reference

| 項目 | 值 |
|---|---|
| 腳本 | `~/oskill/skills/scrn-shot/scripts/scrn-shot.sh` |
| 預設輸出 | `~/Pictures/Screenshots/shot-<YYYYmmdd-HHMMSS>.png` |
| 顯示環境 | X11，`DISPLAY=:0`（XDG_SESSION_TYPE=x11） |
| 已裝工具 | `import`/`identify`/`convert`（ImageMagick）、`xdotool`、`xclip` |
| 未裝工具 | scrot、maim、flameshot、gnome-screenshot、spectacle、grim |

### 常用指令
```bash
S=~/oskill/skills/scrn-shot/scripts/scrn-shot.sh
"$S"                          # 全螢幕
"$S" active -o ~/temp/win.png  # 作用中視窗
"$S" window 0x1a00007          # 指定視窗 ID
"$S" window LINE              # 依標題找第一個符合視窗
"$S" region 400,300,800,600    # 指定區域 X,Y,W,H
"$S" region                   # 互動框選（需終端＋滑鼠）
"$S" region --mouse           # 互動框選（無終端時，例如 WM 快捷鍵）
"$S" -d 3 -c                  # 延遲 3 秒、全螢幕並複製到剪貼簿
"$S" list                     # 列出可擷取視窗（ID 標題）
```

### 桌面快捷鍵（IceWM，Alt+Shift+S 與 PrtSc 系列）
`~/.icewm/keys`（修改後 `icesh keys` 即時重載，或 `icewm --restart`）：
```
key "Alt+Shift+s" /home/josh/.local/bin/scrn-shot region --mouse -c
key "Print"       /home/josh/.local/bin/scrn-shot region --mouse -c
key "Shift+Print" /home/josh/.local/bin/scrn-shot region --mouse -c
key "Ctrl+Print"  /home/josh/.local/bin/scrn-shot region --mouse -c
```
- 同一功能可綁多個組合鍵（每行一個）；但**同一組合鍵只能出現一行**，重複會讓該鍵失效。
- 按下後出現全螢幕十字準心 overlay，拖曳框選、放開即截圖；Esc 或右鍵取消。
- 截圖存到 `~/Pictures/Screenshots/shot-<時間>.png`，同時複製到剪貼簿。
- `--mouse`：WM 觸發時沒有終端，需此旗標才允許互動框選。
- 框選由 `scripts/select-region.py`（Tk overlay）實作，輸出 `X,Y,W,H` 給腳本裁切。

## Procedure
1. 決定模式：
   - 不確定視窗 → 先 `"$S" list` 找 ID／標題
   - 要抓使用者正在看的畫面 → `active`
   - 只要畫面一部分 → `region X,Y,W,H`（座標為整個螢幕的絕對座標）
   - 延遲／剪貼簿需求 → 加 `-d 秒`、`-c`
2. 執行；腳本會印出輸出路徑並以 `identify` 顯示尺寸。
3. 成果如需檢視，OpenCode 的 `read` 工具可直接讀 PNG。
4. 若輸出為空或失敗，腳本以非零狀態結束，看 stderr 訊息。

## Verification
- 成功輸出特徵：一行輸出路徑 + `identify` 幾何資訊（例如 `PNG 1366x768 ...`）。
- 檢查檔案非空：`identify ~/Pictures/Screenshots/<file>.png`。
- 剪貼簿：同一 shell session 內可 `xclip -selection clipboard -t image/png -o | identify -` 驗證。

## Common Mistakes
- **`import: unable to open X display`**：`DISPLAY` 未設或不在 X session；本機應為 `:0`。
- **互動框選卡住**：`import`（無座標）需要滑鼠與終端；代理人情境一律給 `X,Y,W,H` 座標，或在非互動終端由腳本直接擋下。
- **熱鍵按了沒反應（IceWM）**：`~/.icewm/keys` 中同一組合鍵若有**重複行**，IceWM 可能整個組合鍵失效；只保留一行，改完 `icesh keys` 重載。
- **熱鍵觸發但框選器秒退**：IceWM 環境的 `python3` 可能是 `/usr/bin/python3`，其 `_tkinter` 連結不存在的 `libtk8.6.so`。腳本會自動改挑 `~/.venv/bin/python3` 或 `~/.local/bin/python3.14`；除錯時先確認 `python3 -c "import tkinter"`。
- **剪貼簿貼不上**：`xclip` 要持續執行才能提供選取內容；若持有行程被結束，剪貼簿即失效。貼上前不要關閉來源 session。
- **抓錯視窗**：`window <名稱>` 只取第一個符合者。先 `list` 看清 ID，再用數字 ID。
- **圓角窗口出現黑邊**：`import -window` 只抓視窗內容（client area），不含視窗裝飾；需要含邊框時改用 `region` 依實際位置裁切。
- **多螢幕座標混淆**：`region` 座標以整個 X screen 為準；多螢幕時用 `xrandr` 確認各螢幕位移。
- **Wayland 上照用**：`import` 在純 Wayland 下抓不到畫面，會得到黑圖或失敗；先確認 `XDG_SESSION_TYPE=x11`。

---
name: chn-ime
version: 1.3.2
description: >
  在 Linux 安裝與除錯中文輸入法（fcitx5 框架 + Rime 自定義碼表輸入法）：
  套件安裝、X11/Wayland 環境變數、自訂 schema 與字典、重新部署，以及
  「Rime addon 靜默不載入」的判因流程（profile 結構、OnDemand addon、DBUS session bus）。
  Use when installing or fixing a Chinese input method on Linux: fcitx5, fcitx5-rime,
  custom Rime schema/dictionary, IME cannot switch, no Chinese output, GTK_IM_MODULE /
  QT_IM_MODULE / XMODIFIERS, fcitx5 profile, rime deployment, import .cin table
  (gcin / OpenVanilla) into Rime.
  Triggers: 安裝中文輸入法、中文輸入法、輸入法無法切換、打不出中文、fcitx5、fcitx5-rime、
  rime、中州韻、自定義輸入法、碼表輸入法、注音、倉頡、~/.xprofile、GTK_IM_MODULE、
  XMODIFIERS、fcitx5 profile、rime 重新部署、匯入 .cin、gcin 碼表、cin 轉 rime、chn-ime.
allowed-tools: Read Write Bash
---

# Chn-Ime — fcitx5 + 自定義 Rime 輸入法

把「裝好一套中文輸入法」變成可驗證的流程：**框架（fcitx5）→ 引擎（fcitx5-rime）→ 方案（自訂 schema）** 三層都要到位，缺一層的症狀都是「打了字沒反應」，但成因完全不同。

## 核心不變式

1. **三層齊備才算裝好**：`fcitx5`（框架／前端）＋ `fcitx5-rime`（引擎 addon）＋ `*.schema.yaml`（方案）。只裝框架＝只有英文鍵盤。
2. **`~/.config/fcitx5/profile` 是唯一決定「哪些輸入法存在」的檔**。結構不完整、或 `DefaultIM` 沒指向 rime，fcitx5 會**靜默重建**成只含 `keyboard-us` 的群組 → Rime 永遠不被請求載入。
3. **fcitx5 執行中會以記憶體狀態覆寫 profile**。手改 profile 必須在 fcitx5 **已停止**時進行，否則退出時被存檔蓋掉。
4. **`fcitx5-remote -s` 只切 fcitx5 的 IM（`keyboard-us`／`rime`），不能選 Rime 方案**；方案由 Rime 內部的 `schema_list` 決定，第一項就是預設，切換用 `Ctrl+\`` 或 `F4`。且 `-s rime` 回傳 0 不代表 addon 真的載入，必須看 log／`fcitx5-diagnose`。
5. **Rime 是 `OnDemand=True` addon**：只有在「有輸入法實例被使用」時才載入，所以 profile 沒列 rime 時，它的 log 一行都不會出現。

## 架構分層（先分清，才不會修錯層）

| 層 | 元件 | 失效症狀 | 檢查點 |
|---|---|---|---|
| 框架 | `fcitx5`、`fcitx5-gtk`／`-qt` | 應用程式完全沒有輸入法候選窗 | `pgrep -x fcitx5`、`fcitx5-remote` |
| 整合 | `GTK_IM_MODULE`／`QT_IM_MODULE`／`XMODIFIERS` | 只有部分 app 打不出中文（GTK 可以、Qt 不行） | `~/.xprofile`、app 是否重開 |
| 引擎 | `fcitx5-rime`（`librime.so`） | 候選清單只有 `keyboard-us` | log `Loaded addon rime` |
| 方案 | `custom_ime.schema.yaml` + `.dict.yaml` | 引擎有載入但選單沒有方案／編譯失敗 | `rime/build/*.bin`、`schema_list` |

## 1. 安裝（Arch）

```bash
sudo pacman -S --needed fcitx5 fcitx5-configtool fcitx5-gtk fcitx5-qt fcitx5-rime
```

- `fcitx5-configtool`：GUI 設定；`fcitx5-gtk`／`fcitx5-qt`：GTK／Qt 應用程式的 im module。
- 其他發行版對照：Debian/Ubuntu `fcitx5 fcitx5-frontend-gtk3 fcitx5-frontend-qt5 fcitx5-rime`；Fedora `fcitx5 fcitx5-gtk fcitx5-qt fcitx5-rime`。
- **不要**為了裝 fcitx5 而移除既有輸入法（如 `gcin`）；移除與否由使用者決定，本技能不動。

## 2. 環境變數與自動啟動

先看 §2.1 判別你的 session 類型，再決定寫哪個檔。下面以 display manager（讀 `~/.xprofile`）為例；`startx` 體系請改寫進 `~/.xinitrc`：

```bash
export GTK_IM_MODULE=fcitx
export QT_IM_MODULE=fcitx
export XMODIFIERS=@im=fcitx
export SDL_IM_MODULE=fcitx
export GLFW_IM_MODULE=ibus
```

- Wayland 另外需要 `QT_IM_MODULE=fcitx` 與 compositor 的 text-input 支援；`XMODIFIERS` 在純 Wayland 無效。
- 環境變數只影響「之後新開的程式」；既有 app 必須重開，否則仍走舊 im module。

### 2.1 先判別「誰會讀你的環境設定」（最常白做的一步）

| session 啟動方式 | 會被讀的檔 | `~/.xprofile` |
|---|---|---|
| display manager（GDM／SDDM／LightDM） | `~/.xprofile`、`~/.xsessionrc` | ✅ 有效 |
| `startx` + `~/.xinitrc` | **`~/.xinitrc`** | ❌ **完全不會被讀** |
| Wayland compositor | `~/.config/environment.d/*.conf`、桌面設定 | ❌ |

判別方法：

```bash
ls ~/.xinitrc ~/.xprofile 2>/dev/null
tr '\0' '\n' < /proc/$(pgrep -x icewm | head -1)/environ | grep -E "IM_MODULE|XMODIFIERS"
```

最後一行讀的是**視窗管理員行程實際帶的環境變數**——那才是所有 app 會繼承的值。若顯示舊輸入法（如 `GTK_IM_MODULE=gcin`），代表你的設定寫錯檔或還沒重新登入。

### 2.2 自動啟動：不要假設 `/etc/xdg/autostart` 一定生效

- GNOME／KDE 會處理 XDG autostart；**icewm／純 WM 不會**。
- `startx` 體系要在 dbus session 內啟動 fcitx5。建議用技能內的自我修復啟動器 `scripts/start-fcitx5.sh`(安裝為 `~/.local/bin/chn-ime-start`),由 `~/.icewm/startup`(或等效 WM startup)呼叫:

```bash
# 一次性安裝
chmod +x ~/oskill/skills/chn-ime/scripts/start-fcitx5.sh
ln -sfn ~/oskill/skills/chn-ime/scripts/start-fcitx5.sh ~/.local/bin/chn-ime-start

# ~/.icewm/startup 內
if ! pgrep -x fcitx5 >/dev/null 2>&1; then
  ~/.local/bin/chn-ime-start
fi
```

  啟動器會:讀 WM 行程的 session bus → 若 profile 缺 `DefaultIM=rime`/`rime` 項目就先停 fcitx5 並重寫(舊檔備份為 `profile.bak-<time>`)→ 啟動 fcitx5 → `fcitx5-remote -s rime` + `-o`;健康時不重啟。實測三情境(健康不重啟、profile 破壞自動修復、未執行自動啟動)皆通過。

- **`startup` 必須有執行權限**（`chmod +x ~/.icewm/startup`）。沒有 `x` 時 `icewm-session` 會**靜默跳過**整個腳本，登入後 fcitx5（以及腳本內其他程式）都不會啟動，且沒有任何錯誤訊息。判別法見 troubleshooting T16。

- **可靠備援：D-Bus activation**。套件提供 `/usr/share/dbus-1/services/org.fcitx.Fcitx5.service`，任何透過 D-Bus 連 fcitx 的 GTK／Qt app 都會把它叫起來。所以「登入後沒看到 fcitx5」不一定是壞的，第一次使用就會自動啟動。
- 不要用 systemd user unit 取代上述機制（會拿不到 `DISPLAY`／session bus）。

### 2.3 換掉既有輸入法（如 gcin）

- 舊輸入法通常同時設了 env **和** 自動啟動，兩者都要停：本例是 `~/.xinitrc` 的 `gcin &` 與 `GTK_IM_MODULE=gcin`／`XMODIFIERS=@im=gcin_zh`。
- 只註解、不刪除，並先備份（`~/temp/backup-<date>/`），方便還原。
- 停用後要**重新登入**才會全面切換；在那之前新開的 app 仍繼承舊 env。
- gcin 會佔住 XIM：`xprop -root XIM_SERVERS` 若顯示 `@server=gcin_zh`，fcitx5 的 xim 就開不起來（log 會出現 `Failed to open xim, retrying`）。

## 3. 自定義 Rime 方案（碼表式，可自由改字典）

三份檔案放 `~/.local/share/fcitx5/rime/`：

**`custom_ime.schema.yaml`** — 方案定義（最長 4 碼、`table_translator`、允許使用者詞頻）

```yaml
schema:
  schema_id: custom_ime
  name: 自定義輸入法
  version: "1.0"
  author:
    - josh
  description: |
    自訂碼表輸入法。碼表格式：字<TAB>碼<TAB>權重。

engine:
  processors:
    - ascii_composer
    - key_binder
    - speller
    - punctuator
    - selector
    - navigator
    - express_editor
  segmentors:
    - ascii_segmentor
    - abc_segmentor
    - punct_segmentor
    - fallback_segmentor
  translators:
    - table_translator
  filters:
    - uniquifier

speller:
  alphabet: zyxwvutsrqponmlkjihgfedcba
  max_code_length: 4
  auto_select: false

translator:
  dictionary: custom_ime
  enable_charset_filter: false
  enable_completion: true
  enable_sentence: false
  enable_user_dict: true

punctuator:
  import_preset: default

key_binder:
  import_preset: default
```

> 上面 `key_binder: import_preset: default` 只在「碼表不含 `,` `.` `-` `=` `[` `]`」時安全；若你的碼表把這些字元當碼，見 §3A 的 T14 說明。

**`custom_ime.dict.yaml`** — 碼表（`字<TAB>碼<TAB>權重`，權重可省略）

```yaml
---
name: custom_ime
version: "1.0"
sort: by_weight
...

中	zh	100
文	wen	100
輸	shu	100
入	ru	100
法	fa	100
```

**`default.custom.yaml`** — 只啟用這個方案

```yaml
patch:
  schema_list:
    - schema: custom_ime
```

> 要換成注音／倉頡／拼音：把 `schema_list` 指向對應方案（如 `bopomofo_tw`、`cangjie5`、`luna_pinyin`），或另建 `*.schema.yaml`。本技能不綁定特定方案。

## 3A. 匯入既有碼表（gcin／OpenVanilla 的 `.cin`）

使用者手上已有的 `.cin` 不必手抄，用 `scripts/cin2rime.py` 一次轉成 dict + schema：

```bash
python3 ~/oskill/skills/chn-ime/scripts/cin2rime.py ~/.gcin/XiangJingSheng.cin --dry-run   # 先看摘要
python3 ~/oskill/skills/chn-ime/scripts/cin2rime.py ~/.gcin/XiangJingSheng.cin            # 實際寫檔
```

- 輸出路徑：`~/.local/share/fcitx5/rime/<schema_id>.{dict,schema}.yaml`；`schema_id` 預設取檔名小寫。
- 解析 `%ename`／`%cname`／`%selkey` 與 `%chardef` 區塊；跳過空行、`%` 指令與欄位不足的行，`(碼, 字)` 去重。
- 權重＝`總筆數 − 檔內序號`（`.cin` 慣例：越前面越優先），配合 `sort: by_weight`。
- `speller.max_code_length` 自動取碼表最長碼；`alphabet` 自動由碼字元收集。
- **不改** `default.custom.yaml`，只印出建議的 patch，避免覆蓋使用者既有設定。

轉完把方案加進 `schema_list`（可多個並存，**第一項就是預設方案**）：

```yaml
# ~/.local/share/fcitx5/rime/default.custom.yaml
patch:
  schema_list:
    - schema: xiangjingsheng
    - schema: custom_ime
```

> `fcitx5-remote -s <schema_id>` **不會**切換 Rime 方案（它的參數是 fcitx5 的 IM 名）。臨時切換用 `Ctrl+\`` 或 `F4`。

**部署**：`fcitx5-remote -r` 只會重載設定，**不會**觸發 Rime 重新編譯；要重啟 fcitx5（見 §6 T6）。成功的判準是 `build/` 下出現 `<schema_id>.table.bin`／`.prism.bin`／`.reverse.bin`，且 `build/default.yaml` 的 `schema_list` 含該方案。

> ⚠️ 常見陷阱：Rime 預設把 `,` `.` `-` `=` `[` `]` 綁成翻頁鍵。若碼表把這些字元當碼（本例 `,` `.` `;` `'` `/` `\` `#` 都是碼），打 `z.` 會變成「下一頁」而不是查碼。轉換器會偵測 alphabet 並自動移除衝突的 `key_binder` 條目，詳見 troubleshooting T14。

格式細節（區塊、分隔、編碼、多字條目）見 `references/cin-format.md`。§3B 可讓上述手動流程全自動化。

## 3B. 自動同步：`.cin` 一變動就自動匯入 fcitx5

機制：systemd user 的 **path unit** 監看原始 `.cin`，變動時觸發 `scripts/sync-cin.sh`。腳本依序做：等待寫入穩定（2 秒×3 輪，避免讀到寫一半的檔）→ 嚴格 UTF-8 檢查（Big5 檔拒絕同步、只記錄，不弄壞已安裝版）→ 轉換到暫存目錄 → 與已安裝的 dict/schema **內容比對**，無變更直接結束；有變更才安裝（舊版備份到 `~/temp/chn-ime-backup/`）並重啟 fcitx5 觸發 Rime 重新部署。全程記錄在 `~/temp/chn-ime-sync.log`。

安裝（範本在 `scripts/systemd/`，安裝時複製到 user 單位目錄）：

```bash
cp ~/oskill/skills/chn-ime/scripts/systemd/chn-ime-sync.{path,service} ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now chn-ime-sync.path
```

關鍵設計（皆為本機實測踩過的坑）：

- **bus 來源**：本機是 startx＋`dbus-launch` 體系，桌面 session bus 是 WM 行程 environ 裡的 `/tmp/dbus-*`，**不是** systemd user manager 環境的 `/run/user/<uid>/bus`。腳本一律從 WM 行程讀 bus，讀不到才退回環境變數；若用錯 bus 重啟，app 會連不到新的 fcitx5。
- **`KillMode=process`**：service 是 oneshot，預設 `control-group` 會把背景啟動的 fcitx5 一併殺掉；設 `process` 後 fcitx5 在 unit 結束後存活（實測 PID 於同步後持續存在）。
- **不自動改 `schema_list`**：新方案不在 `default.custom.yaml` 時只記錄 WARN，不擅改使用者設定。
- **停用**：`systemctl --user disable --now chn-ime-sync.path`（腳本本身也可手動單次執行）。

擴充監看其他 `.cin`：在 `.path` 加 `PathChanged=` 行、`.service` 的 `ExecStart` 加上檔案引數即可（腳本接受多個檔案）。

實測（2026-12-09）：插入測試碼 `zzzq → 測試碼` 後約 6 秒自動同步並重啟、實打輸出正確；移除後自動還原，原始檔 sha256 與備份一致。

## 4. profile（最容易出錯的一步）

**先停 fcitx5，再寫檔，最後啟動**：

```bash
pkill -x fcitx5        # 注意：不要用 pkill -f "fcitx5 -d"，會誤殺自己的 shell
sleep 2
cat > ~/.config/fcitx5/profile <<'EOF'
[Groups/0]
Name=預設
Default Layout=us
DefaultIM=rime

[Groups/0/Items/0]
Name=keyboard-us
Layout=

[Groups/0/Items/1]
Name=rime
Layout=

[GroupOrder]
0=預設
EOF
```

結構三要件（缺一就被重建）：

1. `[Groups/0]` 必須有 `Name`、`Default Layout`、`DefaultIM`（且 `DefaultIM` 要指向想預設的輸入法）。
2. `[Groups/0/Items/N]` 每個項目都要有 `Name` 與 `Layout`（`Layout=` 留空可）。
3. `[GroupOrder]` 要列出所有群組名。

細節與失敗模式見 [`references/fcitx5-profile.md`](references/fcitx5-profile.md)。

## 5. 驗證門檻（缺一不可）

```bash
bash scripts/verify-ime.sh          # 唯讀，一次檢查下面全部
```

| 檢查 | 必要結果 |
|---|---|
| 套件 | `fcitx5`、`fcitx5-rime` 已安裝，`/usr/lib/fcitx5/librime.so` 存在 |
| 行程 | `pgrep -x fcitx5` 有 PID；`fcitx5-remote` 回 `0` |
| profile | 含 `[Groups/0]`／`DefaultIM=rime`／`[GroupOrder]`，且 `Items` 內有 `rime` |
| addon | log 有 `Loaded addon rime`；`fcitx5-diagnose` 的 addon 清單含 `Rime` |
| 部署 | `~/.local/share/fcitx5/rime/build/` 內 `schema_list` 的每個方案都有 `<schema>.table.bin`、`prism.bin`、`reverse.bin`（本機：`xiangjingsheng`＋`custom_ime`） |
| 方案 | `build/default.yaml` 的 `schema_list` 非空，**第一項＝預設方案**（本機為 `xiangjingsheng`） |
| 編譯 | log 無 `[error]`／schema 相關 `[warn]` |
| 狀態 | `fcitx5-remote` = `2`（啟用）；`1` = 英文模式、按鍵原樣送出 |
| XIM | `xprop -root XIM_SERVERS` 為 `@server=fcitx`（不是舊輸入法） |
| 端到端 | 在 GTK 或 XIM 視窗用**字典內的碼**實打（見下） |

實測基準（本次安裝）：profile 修好後 log 出現 **253 行** rime 記錄與 `generated installation id`，`fcitx5-remote` 回 `0`，`build/` 三件產物齊備。

### 5.1 端到端打字測試（唯一能證明「真的能打中文」的方法）

前置：`fcitx5-remote -s rime`（切到 Rime 這個 fcitx5 IM）＋ `fcitx5-remote -o`（啟用，狀態須為 `2`）。
要換 Rime **方案**：`schema_list` 第一項即預設；臨時切換用 `Ctrl+\``／`F4`（`fcitx5-remote -s <schema_id>` 無效）。

```bash
# GTK 視窗（走 im module）
python3 - <<'PY' &
import gi; gi.require_version("Gtk","3.0")
from gi.repository import Gtk, GLib
w=Gtk.Window(); e=Gtk.Entry(); w.add(e); w.set_default_size(400,80)
e.connect("activate", lambda x: (print(repr(x.get_text()), flush=True), Gtk.main_quit()))
w.show_all(); e.grab_focus(); GLib.timeout_add(60000, Gtk.main_quit); Gtk.main()
PY
```

用 `xdotool` 點進視窗後打 **字典內 ≤ `max_code_length` 的碼**（本例 `zh`），按空白選字，再按 Enter → 應印出 `'中'`。

> 打 `zhong`（5 碼）**不會**出中文：超過 `max_code_length: 4` 的碼 Rime 直接放行成英文。這是「部分碼可以、較長的碼變英文」的唯一原因，見 troubleshooting T12。

## 6. 除錯（症狀 → 判因 → 修法）

先看 [`references/troubleshooting.md`](references/troubleshooting.md) 的完整對照表。最常見三種：

- **log 完全沒有 `rime` 字樣** → profile 沒列 rime，或寫入時 fcitx5 還在跑被覆寫 → §4 重寫。
- **`profile` 每次啟動都被改回只剩 `keyboard-us`** → 結構不完整（缺 `GroupOrder`／`DefaultIM` 指錯），或 rime addon 載入失敗被剔除 → 先看 log 有無 `Loaded addon rime`。
- **Rime 有載入但選單沒有方案** → 部署失敗 → `rm -f ~/.local/share/fcitx5/rime/build/default.yaml` 後**重啟 fcitx5**（`fcitx5-remote -r` 不會重編，見 T6），或按 Ctrl+` →「重新部署」。
- **verify 全綠、`state=2`，但按鍵原樣透傳、無候選窗** → Rime session 楔住 → 重啟 fcitx5（見 T15）。
- **設定全綠但叫不出祥景聲、state 卡 1** → T17（啟用層問題，非 profile/schema）：先真實點擊 app 測試，再重新登入讓 startup 的 `chn-ime-start` 以正確 session 啟動，最後開 Debug log 抓 session 建立錯誤。

## 7. 日常使用

| 操作 | 按鍵／指令 |
|---|---|
| 中／英切換 | `Ctrl+Space` |
| 方案選單／重新部署 | `Ctrl+\``（反引號）或 `F4` |
| 改字典 | 編輯 `custom_ime.dict.yaml` → 選單「重新部署」 |
| 強制重新部署 | `pkill -x fcitx5; sleep 2; fcitx5 -d > ~/temp/fcitx5.log 2>&1 &`（`fcitx5-remote -r` **不會**重編 schema） |
| 匯入 .cin 碼表 | `python3 ~/oskill/skills/chn-ime/scripts/cin2rime.py <file.cin>` → 加入 `schema_list` → 重新部署 |
| 看引擎 log | `grep -i rime ~/temp/fcitx5.log`（啟動時以 `> log 2>&1` 導向） |

## 邊界

- 不做：移除使用者既有輸入法、修改系統級 `/etc/` 設定、安裝第三方未經驗證的碼表。
- 匯入 `.cin` 只做格式轉換（dict＋schema），不改動來源檔，也不覆寫使用者既有 `default.custom.yaml`。
- 不假設桌面環境：GNOME/KDE 的「輸入法」面板設定可能覆寫環境變數，遇到先確認 `XDG_CURRENT_DESKTOP`。
- 若使用者在 Wayland，`xim` 相關錯誤可忽略，但 `wayland` addon 必須載入成功。

## Logic check

- 每個症狀都對應一個可觀測檢查點（log／profile／build 產物），沒有「試試看」型步驟。
- 三層架構（框架／引擎／方案）與驗證表逐項對齊，無遺漏層級。
- `references/` 只放格式細節與對照表，主檔不重複；`scripts/verify-ime.sh` 只讀不寫，`scripts/cin2rime.py` 只寫入指定輸出目錄。
- 不 hook 其他技能；若未來出現「Linux 桌面設定」router，再掛為 child。

# 症狀 → 判因 → 修法對照表

依「觀測成本」排序：先做不需要重啟的檢查，再做需要重啟的。

## 0. 三十秒分流

```bash
pgrep -x fcitx5                       # 有 PID？
fcitx5-remote                         # 0 = 活著
grep -i rime ~/temp/fcitx5.log | head # 有 rime 字樣？
grep DefaultIM ~/.config/fcitx5/profile
ls ~/.local/share/fcitx5/rime/build/ 2>/dev/null
```

| 四項結果 | 判因 | 跳到 |
|---|---|---|
| 無 PID | 沒啟動／崩潰 | T1 |
| 有 PID、log 無 rime | profile 沒列 rime，或被覆寫 | T3、T4 |
| 有 rime、build 空 | 部署失敗 | T6 |
| 都正常、仍打不出中文 | 整合層（im module）或切換鍵 | T7、T10 |

## 1. 症狀對照表

### T1 完全沒有輸入法反應（連英文候選都沒有）

**判因**：fcitx5 沒跑，或 app 沒接上 im module。
**檢查**：`pgrep -x fcitx5`；`fcitx5-remote`（非 0 = 沒在跑）。
**修法**：

```bash
DISPLAY=:0 fcitx5 -d > ~/temp/fcitx5.log 2>&1 &
sleep 4; fcitx5-remote
```

若啟動即退出，讀 `~/temp/fcitx5.log` 的 `E` 行。

### T2 只有 `keyboard-us`，輸入法選單找不到 Rime

**判因**：`fcitx5-rime` 沒裝、`librime.so` 缺、或 profile 沒列。
**檢查**：

```bash
pacman -Q fcitx5-rime
ls -l /usr/lib/fcitx5/librime.so
ldd /usr/lib/fcitx5/librime.so | grep "not found"   # 應無輸出
cat /usr/share/fcitx5/inputmethod/rime.conf          # Addon=rime 必須存在
```

**修法**：缺套件就 `sudo pacman -S --needed fcitx5-rime`；檔案都在但 profile 沒列 → 依 `fcitx5-profile.md` §4 重寫（**先停 fcitx5**）。

### T3 log 完全沒有 `rime` 字樣

**判因**：Rime 是 `OnDemand=True` addon——沒有任何輸入法實例用到它，它就**不會被載入**，也不會留 log。所以「log 沒有 rime」通常不是引擎壞了，而是 **profile 沒把 rime 放進群組**。
**修法**：確認 profile 的 `Items` 有 `rime`、`DefaultIM=rime`，重啟後再 grep。修好後的基準是數十～數百行 rime 記錄（本次實測 253 行）。

### T4 profile 每次啟動都被改回只剩 `keyboard-us`

**判因**（依機率排序）：

1. 修改時 fcitx5 還在跑 → 退出時存檔覆寫（F4）。
2. `[GroupOrder]` 缺漏或名稱不一致（F1）。
3. `DefaultIM` 指向不存在的輸入法（F2）。
4. `Items` 列的輸入法 addon 載入失敗被剔除（F3）。

**修法**：`pkill -x fcitx5` → 確認 `pgrep -x fcitx5` 無輸出 → 重寫 profile → 啟動 → 看 log。若仍被重建，改查 `Loaded addon rime` 是否存在。

### T5 加了 `--enable rime` 也沒用／addon 清單看不到 Rime

**判因**：`DBUS_SESSION_BUS_ADDRESS` 指到非桌面 session bus（例如 shell 內的 `unix:path=/tmp/dbus-xxxx`）。fcitx5 會啟動、`fcitx5-remote` 也回 0，但輸入法註冊與 addon 溝通異常。
**檢查**：

```bash
echo "$DBUS_SESSION_BUS_ADDRESS"
ls /run/user/$(id -u)/bus
```

**修法**：用桌面的 bus 啟動：

```bash
DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$(id -u)/bus" \
  fcitx5 -d > ~/temp/fcitx5.log 2>&1 &
```

（從 SSH／非桌面 shell 操作時必做；桌面登入後由 autostart 啟動的情況通常不受影響。）

### T6 Rime 有載入，但方案選單空白或編譯失敗

**判因**：YAML 語法錯、`dictionary:` 名稱與 dict 檔 `name:` 不一致、`schema_list` 沒指向方案。
**檢查**：

```bash
ls ~/.local/share/fcitx5/rime/build/
grep -A3 "schema_list" ~/.local/share/fcitx5/rime/build/default.yaml
grep -iE "\[error\]|schema" ~/temp/fcitx5.log | head -20
```

**修法**：

```bash
rm -f ~/.local/share/fcitx5/rime/build/default.yaml
pkill -x fcitx5; sleep 2
fcitx5 -d > ~/temp/fcitx5.log 2>&1 &   # 重啟才會重新部署
sleep 12; ls -1 ~/.local/share/fcitx5/rime/build/
```

或 GUI：`Ctrl+\`` →「重新部署」。成功後 `build/` 會出現 `<schema>.table.bin`、`<schema>.prism.bin`、`<schema>.reverse.bin`。

> **`fcitx5-remote -r` 不會觸發 Rime 重新部署**（本機 fcitx5-rime 5.1.17 實測：回 0 但 `build/` 不變、`schema_list` 仍是舊的）。改 schema／dict 後一律重啟 fcitx5，或從 Rime 選單按「重新部署」。

> `schema.yaml` 的 `translator.dictionary` 必須等於 `dict.yaml` 的 `name`（本技能兩者都是 `custom_ime`）。

### T7 只有部分應用程式打不出中文（GTK 可以、Qt 不行，或反過來）

**判因**：該 app 的 im module 沒載入，或環境變數在 app 啟動後才設定。
**修法**：

1. 確認 `fcitx5-gtk`／`fcitx5-qt` 已裝。
2. 完全關閉該 app 再開（環境變數只在啟動時讀取）。
3. 確認登入流程真的有讀到設定檔：display manager 讀 `~/.xprofile`（某些只讀 `~/.xsessionrc`）；`startx` 體系讀 `~/.xinitrc` 而**不讀** `~/.xprofile`（見 SKILL.md §2.1）。
4. 讀視窗管理員行程的實際 env 驗證（那才是 app 繼承的值）：`tr '\0' '\n' < /proc/$(pgrep -x icewm | head -1)/environ | grep -E "IM_MODULE|XMODIFIERS"`。

### T8 log 出現 `Failed to open wayland connection` 或 `Failed to open xim, retrying`

**判因**：`Failed to open wayland connection` 在 X11 session 是**正常噪音**（fcitx5 會嘗試所有前端）。`Failed to open xim, retrying` 表示 XIM 埠被佔用（常有另一個輸入法框架在跑，如 gcin／ibus）。
**修法**：先跑 `xprop -root XIM_SERVERS` 看是誰佔住（`@server=gcin_zh` 之類），再確認 `pgrep -a gcin`、`pgrep -a ibus-daemon`；要並存就只保留一個 XIM 提供者（停用另一套的自啟與 env，見 T11），或改用 GTK/Qt im module（不經 XIM）。

### T9 執行指令後 shell 自己掛掉（exit 143）

**判因**：用了 `pkill -f "fcitx5 -d"`，把包含該字串的自身 shell 一起殺掉。
**修法**：一律 `pkill -x fcitx5`（精準比對 process name）。

### T10 `Ctrl+Space` 沒反應

**判因**：桌面環境或其他程式佔用該組合鍵；或 fcitx5 的觸發鍵被改。
**檢查／修法**：`fcitx5-configtool` →「全域選項」看觸發鍵；GNOME 需在「鍵盤快速鍵」釋放 `Ctrl+Space`。臨時替代：滑鼠點托盤圖示，或 `fcitx5-remote -t` 切換。

### T11 與既有輸入法（gcin／ibus）衝突

**判因**：兩套框架同時搶 `XMODIFIERS`／XIM。
**修法**：二選一。env 與自啟兩處都要停：display manager 改 `~/.xprofile` 只留一套的 `XMODIFIERS`；`startx` 體系改 `~/.xinitrc`（註解舊輸入法的 env 與 `gcin &` 等自啟行，改設 fcitx 的 env），純 WM 另在 `~/.icewm/startup` 之類的啟動檔啟 fcitx5（見 SKILL.md §2.2）。改前先備份到 `~/temp/backup-<date>/`，改完**重新登入**才會全面切換；但**不要未經使用者同意移除套件**。

### T12 有些碼打得出來、較長的碼卻變成英文

**判因**：`schema.yaml` 的 `speller.max_code_length` 小於你打的碼長。超過上限的碼 Rime 不攔截，直接放行成英文字母——**不是壞掉，是設定**。
**檢查**：

```bash
grep -n "max_code_length" ~/.local/share/fcitx5/rime/custom_ime.schema.yaml
```

**修法**：把上限調到你要的長度（例如拼音要 6 以上）：

```yaml
speller:
  max_code_length: 6
```

存檔後重新部署（T6 的指令）。本例是自訂 4 碼碼表，所以 `zhong`（5 碼）不會出中文、`zh` 會。

### T13 `fcitx5-remote` 回 `1`，按鍵都是英文

**判因**：`1` = 輸入法**未啟用**（英文模式）；`0` = 關閉；`2` = 啟用中。未啟用時按鍵原樣送出，看起來就像「輸入法沒作用」。
**修法**：

```bash
fcitx5-remote -s rime   # 切到 Rime 這個 fcitx5 IM（不是選 Rime 方案）
fcitx5-remote -o        # 啟用（切到中文）
fcitx5-remote           # 應回 2
```

桌面托盤圖示點一下也可切換；`Ctrl+Space` 無效時見 T10。

> **選 Rime 方案 ≠ 選 fcitx5 IM**：`fcitx5-remote -s` 的參數是 fcitx5 的 IM 名（`keyboard-us`／`rime`），不是 `schema_id`。方案由 `default.custom.yaml` 的 `schema_list` 決定，**第一項就是預設**；臨時切換按 `Ctrl+\`` 或 `F4`。

### T14 打某個碼卻變成「換下一頁候選」

**判因**：`key_binder` 的預設綁定把該字元當翻頁鍵——`/usr/share/rime-data/key_bindings.yaml` 的 `paging_with_comma_period` 綁 `comma`→`Page_Up`、`period`→`Page_Down`，`paging_with_minus_equal` 綁 `minus`/`equal`，`paging_with_brackets` 綁 `[`/`]`。若碼表本身用這些字元當碼（`.cin` 很常見），`schema.yaml` 的 `key_binder: import_preset: default` 就會讓打碼變成翻頁。

**判別**：打第一碼出現候選，再打 `.` 後候選**整組換掉且碼長沒增加** → 就是翻頁，不是查碼。

**修法**：不要 `import_preset: default`，改成只保留不衝突的綁定：

```yaml
key_binder:
  bindings:
    - { when: has_menu, accept: minus, send: Page_Up }      # 僅當 - 不在 alphabet
    - { when: has_menu, accept: equal, send: Page_Down }    # 僅當 = 不在 alphabet
    - { when: always, accept: Control+Shift+1, select: .next }
    - { when: always, accept: Control+Shift+2, toggle: ascii_mode }
```

`Page_Up`／`Page_Down` 實體鍵由 librime 的 pager 直接處理，不需要綁定，所以拿掉 comma/period 不會失去翻頁能力。`cin2rime.py` 會依 alphabet 自動產生這段。

改完要**重啟 fcitx5**（`fcitx5-remote -r` 不會重編 schema），見 T6。

### T15 `state=2`、IM=rime，但按鍵原樣透傳、無候選窗

**判因**：長期執行的 fcitx5 其 Rime session 楔住（engine 沉默失效）。特徵是**所有可觀測檢查點都正常**：`verify-ime.sh` 全綠、`fcitx5-remote` 回 `2`、`fcitx5-remote -n` 回 `rime`、log 無 `[error]`；但實際打字時按鍵直接透傳成英文字母、連 preedit 都沒有。`-c`/`-o` 切換救不回來，重新部署也無效。

**實例**：04:15 啟動的 fcitx5 instance 在同日稍晚開始對所有前端（GTK dbus、XIM）透傳；新開的 GTK 視窗實測 `j`、`zh` 都原樣輸出。`pkill -x fcitx5` 重啟後立刻恢復（`j`→丁、`zh`→皿、`z.`→。．）。

**修法**：重啟 fcitx5（要用桌面 session bus，不要用非桌面 shell 的 bus）：

```bash
BUS=$(tr '\0' '\n' < /proc/$(pgrep -x icewm | head -1)/environ | sed -n 's/^DBUS_SESSION_BUS_ADDRESS=//p')
pkill -x fcitx5; sleep 2
DBUS_SESSION_BUS_ADDRESS="$BUS" fcitx5 -d > ~/temp/fcitx5.log 2>&1 &
sleep 10; fcitx5-remote -s rime; fcitx5-remote -o
```

已開啟的 app 若重啟後仍無候選窗，重開該 app 即可。不需要為了本條登出登入。

> 注意：`verify-ime.sh` **無法**偵測本條（它只能驗證設定與行程狀態，楔住的 session 設定全都正確）。判別法就是「verify 全綠＋state=2＋實打透傳」三者同時成立。

### T16 startx 重登後 fcitx5 完全沒在跑（startup 腳本無執行權限）

**判因**：`~/.icewm/startup`（或等效的 WM startup）**沒有執行權限**時，`icewm-session` 會**靜默跳過**它，不會報錯。症狀是每次 startx 重登後 `pgrep -x fcitx5` 都是空的、`~/temp/fcitx5.log` 沒有被本次 session 覆寫（內容還停在舊 session），但 `~/.xinitrc` 的 IM 環境變數完全正確。

**判別**（三項同時成立）：

```bash
ls -la ~/.icewm/startup                  # -rw-r--r-- → 沒有 x 權限
pgrep -a thunar; pgrep -a geeqie         # startup 裡的其他程式也都沒跑
stat -c '%y' ~/temp/fcitx5.log           # log 時間停在舊 session
```

**修法**：

```bash
chmod +x ~/.icewm/startup
# 本次 session 立即補救（自我修復啟動器:沿用 WM 的 session bus,profile 壞也一併修）
~/.local/bin/chn-ime-start
```

之後再跑 `scripts/verify-ime.sh` 確認 `CHN_IME_OK`。下次 startx 起就會自動啟動。

**防復發**：`~/.icewm/startup` 呼叫 `chn-ime-start`（canonical:`scripts/start-fcitx5.sh`）。它每次登入都會檢查 profile 是否仍有 `DefaultIM=rime` 與 rime 項目，壞了（例如 fcitx5 退出時把 profile 重建回只剩 `keyboard-us`）就自動修好再啟動，並把修復記錄寫入 `~/temp/fcitx5.log`。

## T17. 設定全綠但祥景聲（xiangjingsheng）叫不出來：啟用層卡住（state=1）

**實測症狀（2026-12-09）**：使用者反映打不出祥景聲。逐層核實結果——**設定層全數正確**：`default.custom.yaml` 與 `build/default.yaml` 的 `schema_list` 第一項皆為 `xiangjingsheng`；`build/` 三件產物（table/prism/reverse）齊備且為當日重編；`user.yaml` 的 `previously_selected_schema: xiangjingsheng`；profile 含 `DefaultIM=rime`＋rime 項目；`scripts/verify-ime.sh` 回 `CHN_IME_OK failures=0`（僅 WARN state=1）。

但啟用層異常：`fcitx5-remote -s rime` 後 IM 為 rime，`fcitx5-remote -o`、`-t`、滑鼠點擊 gnome-terminal 後 `Ctrl+Space`、在 Gtk Entry 測試窗輸入字典內碼 `zi`，**state 恆為 1**、按鍵原樣透傳；log 僅 `Loaded addon rime` 一行，無任何 Rime session 紀錄（對照正常時 log 有大量 rime 行）。多次重啟 fcitx5（agent shell 啟動＋canonical `~/.local/bin/chn-ime-start`）結果相同。

**判別**：設定全綠＋verify OK 卻叫不出來、且 `-o` 無效 → 不是 profile/schema/部署問題，屬 T15 的啟用層 session 鏈問題，但重啟未解（與 T15 不同）。

**下一步（未驗證，依序）**：

1. 在真實桌面點擊目標 app 視窗，按 `Ctrl+Space` 觀察候選窗（合成事件測試可能因焦點/worktree 環境不準確，不可據此定案）。
2. 重新登入（經 icewm-session 的 `~/.icewm/startup` → `chn-ime-start` 在正確 session bus/context 啟動），再實測。
3. 仍失敗時：`FCITX_LOG_LEVEL=Debug fcitx5 -d > ~/temp/fcitx5-debug.log 2>&1 &` 啟動一次，於真實 app 內按 `Ctrl+Space` 並打碼，檢視 debug log 是否有 rime session 建立/錯誤行，依錯誤行再對症（候選：userdb 損壞 → 停用 fcitx5 後備份並移除 `xiangjingsheng.userdb` 讓 Rime 重建；觸發鍵遭覆寫 → `fcitx5-configtool` 檢查 Hotkey/TriggerKeys）。


## 2. log 怎麼看

```bash
fcitx5 -d > ~/temp/fcitx5.log 2>&1      # 啟動時導向
grep -E "Loaded addon" ~/temp/fcitx5.log
grep -c rime ~/temp/fcitx5.log
grep -iE "\[error\]|failed" ~/temp/fcitx5.log
```

判讀順序：**addon 有沒有載入 → 有沒有 rime 記錄 → 部署有沒有錯**。這三關過了，剩下都是整合層（T7／T10）問題。

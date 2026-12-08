# fcitx5 `profile` 格式與失敗模式

`~/.config/fcitx5/profile` 是 fcitx5 的 **輸入法群組設定**，決定「哪些輸入法存在、預設哪一個」。
它不是快取、不是可選項——這份檔不成立，Rime 就不會被載入，而且 **fcitx5 不會報錯**。

## 1. 對應的設定結構（fcitx5 原始碼）

`InputMethodConfig`：

| INI 區段 | 欄位 | 型別 | 說明 |
|---|---|---|---|
| `[Groups]` | 向量 | 每個群組一個 `[Groups/N]` |
| `[GroupOrder]` | `0=群組名` | 字串向量 | 群組顯示順序；**空 = 群組被丟棄** |

`InputMethodGroupConfig`（`[Groups/N]`）：

| 鍵 | 說明 |
|---|---|
| `Name` | 群組名稱（要與 `GroupOrder` 的值一致） |
| `Default Layout` | 群組預設鍵盤佈局（通常 `us`） |
| `DefaultIM` | 群組預設輸入法（要填 **input method 的 Name**，如 `rime`） |
| `Items` | 向量，每個 `[Groups/N/Items/M]` |

`InputMethodGroupItemConfig`（`[Groups/N/Items/M]`）：

| 鍵 | 說明 |
|---|---|
| `Name` | 輸入法名稱（`keyboard-us`、`rime`、`pinyin`…） |
| `Layout` | 該項目的佈局，留空可（`Layout=`） |

## 2. 可用的最小正確檔

```ini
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
```

要「預設英文、按 Ctrl+Space 才切中文」，把 `DefaultIM` 改成 `keyboard-us`，`Items` 順序不變即可。

## 3. 五種失敗模式（全部靜默）

| # | 失敗模式 | 觀察到的現象 | 原因 |
|---|---|---|---|
| F1 | `[GroupOrder]` 缺漏或群組名不一致 | 啟動後 profile 只剩 `keyboard-us` | 群組順序為空 → 群組被視為無效而丟棄 |
| F2 | `DefaultIM` 指向不存在的輸入法 | 同上，且預設變成第一個 item | 預設值驗證失敗 → 回退並重寫 |
| F3 | `Items` 內列了 addon 載入失敗的輸入法 | 該 item 被剔除（其他 item 保留） | 輸入法註冊表裡沒有它，`checkEntry` 不通過 |
| F4 | **在 fcitx5 執行中改 profile** | 改完看起來正確，重啟後又變回去 | fcitx5 結束時把記憶體狀態存回 profile，覆蓋手改內容 |
| F5 | 用 `fcitx5-remote -s rime` 當驗證 | 回傳 `0`，誤判成功 | 該指令不檢查 addon 是否真的載入；且它只切 fcitx5 IM，不選 Rime 方案 |

> 註解行（`# Group Name`）**不會**造成失敗——fcitx5 自己寫出的 profile 也帶註解。別把註解當病因。

## 4. 正確的修改程序

```bash
# 1) 先停（-x 精準比對，不要用 -f，會誤殺含 "fcitx5 -d" 的 shell）
pkill -x fcitx5
sleep 2
pgrep -x fcitx5 && echo "還在跑，再等一下"

# 2) 備份後再寫
cp -n ~/.config/fcitx5/profile ~/.config/fcitx5/profile.bak 2>/dev/null
$EDITOR ~/.config/fcitx5/profile

# 3) 啟動並立刻驗證（用正確的 session bus，見 troubleshooting T5）
DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$(id -u)/bus" \
  fcitx5 -d > ~/temp/fcitx5.log 2>&1
sleep 5
grep -c rime ~/temp/fcitx5.log      # 期望 > 0
```

## 5. 判讀「profile 是否被重建」

fcitx5 重寫後檔案 mtime 會更新，且內容只剩：

```ini
[Groups/0]
Name=預設
Default Layout=us
DefaultIM=keyboard-us

[Groups/0/Items/0]
Name=keyboard-us
Layout=

[GroupOrder]
0=預設
```

看到這個形狀 = 你寫的群組被判定無效。此時**不要繼續改 profile**，先確認 `Loaded addon rime` 是否出現在 log；addon 沒載入時，寫幾次都會被剔除。

## 6. 若不想手寫：用 GUI

`fcitx5-configtool` →「輸入法」分頁 → 新增 `Rime` → 套用。GUI 產生的 profile 一定合法，可作為對照樣本：

```bash
fcitx5-configtool &
# 套用後對照
cat ~/.config/fcitx5/profile
```

---
name: wifi-menu
version: "1.3.0"
description: >
  Use when configuring or switching wireless networks on this Arch Linux machine from
  wpa_supplicant-style `~/<name>.conf` profiles (redmi.conf、asusNopass.conf、TPE-Free.conf),
  when 「找不到 Wi-Fi 網路」、「wpa_supplicant does not support WEP encryption」、
  `802.1X 認證失敗`、wpa_supplicant 進程重複造成間歇斷線，
  or when TPE-Free 時常斷線／像被封鎖而需要判因。
  Triggers: wifi-menu、無線網路切換、wifi 設定、wpa_supplicant、wpa_supplicant -B、
  nmcli 連線、redmi.conf、asusNopass.conf、TPE-Free、找不到 Wi-Fi 網路、
  WEP encryption、只有一個 wpa_supplicant、wifi 一直斷、captive portal、校園網路上不了。
---

# wifi-menu — 由 wpa_supplicant conf 切換無線網路

把 `~/xxx.conf`（wpa_supplicant 格式）轉成 **NetworkManager 連線**，並由 NM 唯一的
global supplicant 管理。適用於這台 Arch（NM + dhcpcd；`netctl` 未安裝，
本技能的 `wifi-menu` 不是 netctl 的同名指令）。

自動化腳本：`~/.local/bin/wifi-menu`（技能內備份 `scripts/wifi-menu`）。

```bash
wifi-menu                 # 列出 ~/ *.conf 可切換的設定檔
wifi-menu redmi           # Redmi5G（WPA2，~/redmi.conf）
wifi-menu asusNopass      # ASUS_28mh98968（開放網路）
wifi-menu TPE-Free        # 開放網路，需 captive portal 登入
wifi-menu auto            # 依優先順序自動切換（asusNopass → TPE-Free → redmi）
wifi-menu --wait=30 redmi # 最多等 30 秒讓 Redmi5G 出現再切
wifi-menu --status        # 顯示連線狀態與 supplicant 進程數
```

優先順序可用 `WIFI_PRIORITY="asusNopass TPE-Free redmi"` 覆寫。
`auto` 只選「掃描得到」的 AP；全都看不到時**維持原連線**，不把使用者斷網。

## 1. 鐵律：只能有一個 wpa_supplicant

NM 自己會跑一個 global supplicant（特徵 `-u -s -O`）。
使用者手動 `sudo wpa_supplicant -B -iwlp3s0 -Dnl80211,wext -c xxx.conf` 每跑一次就多一個；
實測同時存在 3 個手動 + 1 個 NM，結果是互相 deauth、間歇斷線、`wpa_state=INACTIVE`
但還留著舊 IP。

```bash
pgrep -af '[w]pa_supplicant'                    # 盤點
sudo pkill -f '[w]pa_supplicant -B -i'          # 只清手動實例，保留 NM 的 -u -s
```

**bracket trick 是硬規則**：`pkill -f 'wpa_supplicant -B ...'` 會比對到承載該指令的
shell 自己，實測把自己 SIGTERM（exit 143）。一律寫成 `'[w]pa_supplicant ...'`。

清除後若殘留 dhcpcd manager（`dhcpcd: [manager]`），也要一併清掉，
否則 NM 與 dhcpcd 各發一個 IP（實測 `10.130.28.215` + `10.130.76.100` 兩個 inet）。
確認 NM 在跑、裝置由 NM 管理：

```bash
systemctl is-active NetworkManager
sudo nmcli dev set wlp3s0 managed yes
```

## 2. 從 .conf 建立 NM 連線

解析 `ssid`／`psk`（64 位 hex 或明文）／`key_mgmt`，再交給 `nmcli`：

| conf 類型 | 建立方式 |
|---|---|
| WPA2（`psk=`） | `nmcli con add type wifi ifname wlp3s0 con-name NAME ssid SSID wifi-sec.key-mgmt wpa-psk wifi-sec.psk "$PSK"` |
| 開放（`key_mgmt=NONE`） | `nmcli con add type wifi ifname wlp3s0 con-name NAME ssid SSID`（**不要**加任何 wifi-sec 参数） |

切換：`sudo nmcli con up NAME`，失敗時 NM 會留在原連線（可安全重試）。

### 自動切換（AP 暫時不在範圍時）

`wifi-menu auto` 對優先清單逐个做 `nmcli -t -f SSID dev wifi list --rescan yes`：
看不到就跳過、不中斷目前連線；看得到才建立／修正剖面並 `con up`，
最後以 204 連通性當成功判準。單一設定檔可用 `--wait=N`  polling（每 3 秒重掃）
等待手機熱點開啟，逾時就明確退出。

「找不到 Wi-Fi 網路」優先當成 **AP 不在範圍**（手機熱點關閉／訊號太弱），
不要誤判成密碼錯而改剖面：先用 `nmcli -t -f SSID,SIGNAL dev wifi list --rescan yes`
確認，再用 `nmcli -t -f 802-11-wireless.ssid con show NAME` 驗證剖面本身。

### 開放網路的陷阱（實測踩過）

對既有開放剖面執行 `nmcli con modify NAME wifi-sec.key-mgmt none` 會帶入
`wep-key0..3` 空值，接著 `nmcli con up` 報：

```
Connection 'TPE-Free' is not available on device wlp3s0 because profile is not
compatible with device (wpa_supplicant does not support WEP encryption)
```

正解是**砍掉重建**：`nmcli con delete NAME` 再 `nmcli con add ...`（不加 wifi-sec）。
判斷依據：`nmcli con show NAME | grep -c '^802-11-wireless-security\.'` > 0 就重建。

既有同名但設定不同（例如 ASUS 的 802.1X剖面）不要覆寫，改用 `NAME-wifi-menu`。

## 3. 驗證（缺一不算完成）

```bash
nmcli -t -f DEVICE,STATE,CONNECTION dev status | grep wlp3s0   # connected:NAME
ip -4 addr show wlp3s0 | grep 'inet '                          # 應只有一個 inet
timeout 8 curl -s -o /dev/null -w '%{http_code}\n' \
  http://connectivitycheck.gstatic.com/generate_204           # 204 = 已通過
pgrep -af '[w]pa_supplicant'                                  # 只看到 -u -s -O 那一支
```

若 SSID 不在範圍：`nmcli -t -f SSID,SIGNAL dev wifi list --rescan yes`；
`nmcli con up` 會報「找不到 Wi-Fi 網路」，這是 AP 消失（例如手機熱點關掉），
不是剖面錯；剖面本身可用 `nmcli -t -f 802-11-wireless.ssid,... con show NAME` 驗證。

## 4. TPE-Free 為什麼「時常斷／像被封鎖」

`~/TPE-Free.conf` 是 `key_mgmt=NONE` 的**開放網路**，`priority=-999`：

| 現象 | 原因 |
|---|---|
| 連上但網頁打不開、HTTPS 失敗 | captive portal 尚未登入，HTTP 被攔截（先用瀏覽器開任一 HTTP 頁完成登入） |
| 一下子就跳到別的網路 | `priority=-999` + NM autoconnect，看到較強已知 AP 就切走 |
| 一直「連上又斷」 | 同名 SSID 有大量 BSSID，反覆漫遊／重關聯；再加上重複 supplicant 互 deauth |
| 顯示已連但沒有網路 | 舊 DHCP 租約殘留（ip addr  there 但路由／DNS 失效）→ 重新 `nmcli con up` |

**改善**：把 TPE-Free 當備用（不要用 `--autoconnect` 常駐），或直接用有加密的
Redmi5G／ASUS； café/校園網路的 IDLE timeout 也會踢除長時間無流量的 client。

## 5. 常見誤判

| 想法 | 現實 |
|---|---|
| 「wpa_supplicant 多開幾個沒關係」 | 會互搶 nl80211、互 deauth，是間歇斷線首因 |
| 「直接用 `pkill -f wpa_supplicant`」 | 會砍到 NM 的 global supplicant，compare 也要 bracket trick 避免自殺 |
| 「開放網路就加 `key-mgmt none`」 | 會帶入空 WEP key，NM 直接拒絕啟用；砍掉重建 |
| 「找不到 Wi-Fi 網路 = 密碼錯」 | 先掃描確認 AP 在不在；不在時剖面仍是對的 |
| 「有 IP=有網路」 | 一定要跑 204 連通性檢查，殘留租約會騙人 |

## Version Log

- 1.3.0 — 2026-12-09：`auto` 預設優先順序改為 **asusNopass → TPE-Free → redmi**（TPE-Free 提前到 redmi 之前）。
- 1.2.0 — 2026-12-09：`auto` 預設優先順序改為 **asusNopass → redmi → TPE-Free**（原先 redmi 優先）。
- 1.1.0 — 2026-12-09：新增 `auto` 優先順序自動切換與 `--wait=N` 等待 AP；
  補「看不到 AP 時維持原連線」與「不要誤判為密碼錯」的判因。
- 1.0.0 — 2026-12-09：初始建立。來源為本機從 `~/redmi.conf`／`~/asusNopass.conf`／
  `~/TPE-Free.conf` 切換的實測：清除 3 個重複手動 supplicant、NM 與 dhcpcd 雙 IP、
  `key-mgmt=none` 導致 WEP 不相容、Redmi5G 熱點不在範圍時的正確判因。

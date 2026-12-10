---
name: assign-box
version: 1.2.0
description: >
  Use when assigning coding / research / browser tasks to the Simular "box" — a
  cloud Linux desktop with Chrome and a shell that an agent drives over MCP — or
  when setting up / troubleshooting the box MCP connection in OpenCode or other
  clients, or when transferring files between this machine and a box. Covers the
  box CLI (connect / doctor / login / ls / wake / sleep / exec / offload / back /
  watch / fill / exit), the offload-and-back hand-over flow, bringing results
  back into the local repo, and verified file transfer (tunnel + curl preferred;
  base64 push only with md5 verification). Triggers on "assign task to box",
  "box", "simular", "offload task to box", "box 任務", "用 box 處理任務",
  "上傳到 box", "box file transfer", "Version negotiation probe timed out",
  "assign-box reboot recovery", "box MCP connected".
---

# Assign Box — 把任務指派到 Simular box

把開發 / 研究 / 網路調查任務交給 **Simular box**(雲端 Linux 桌面 + Chrome + shell,agent 透過 MCP 駕駛),box 內 agent 接手執行,完成後把成果帶回本地 repo(`back`)。

## 定位

- box(https://box.simular.ai)= agent 專屬的雲端電腦,agent 透過 MCP server(`https://mcp.box.simular.ai/mcp`)在 box 裡跑 shell、瀏覽器(含登入後的網站)。
- 本技能 = task assignment 流程:`ls / wake` → `offload` → 監控 → `back`。

## When to Use

- 要把 coding task / bug fix / feature 交給雲端 agent 處理(例如「把這個交給 box 修」)
- 要用 box 瀏覽器做需要登入的網路調查 / 自動填表
- 要把本地 git repo 的 task 搬進 box 讓 agent 繼續

## Prerequisites

- box account + box 存在:`simular-box ls`,或未安裝時 `npx -y @simular-ai/box ls`,能看到 box
- 對應 agent 已連上 box MCP(server 名 `box`,OAuth)
- OpenCode 環境:`opencode mcp list` 有 box;`opencode mcp auth box`(或 TUI `/mcps` → box → sign in)完成 OAuth

## Setup(以 OpenCode 為入口)

1. 連線 / 註 MCP:`npx -y @simular-ai/box connect --client opencode`
   或等效指令:`opencode mcp add box --global --url https://mcp.box.simular.ai/mcp`
2. 驗證:`opencode mcp list`、`npx -y @simular-ai/box doctor --client opencode`
3. OAuth:在 app 自己的 browser 流程 sign in;OpenCode `box` MCP credentials 由 OpenCode 存在 project configuration 之外,不要把 secret 寫入 repo。若改用 `@simular-ai/box` CLI,另外執行 `npx -y @simular-ai/box login`;CLI token / 個人金鑰(`BOX_TOKEN=cb_...`,或 `login --token -`)不等於 OpenCode MCP OAuth。

> ⚠️ 注意:`@simular-ai/opencode-box` npm package(0.1.1)的 plugin export 格式與 OpenCode 2.x 目前 schema(`Plugin.define({id, setup})`)不符,會載入失敗。目前採用 MCP server 直接註冊(`opencode mcp add ...`)的解法,`box` server 即可正常出現在 `opencode mcp list`。

## Core Workflow

### 1. 找 / 喚醒 box

```
simular-box ls              # 列出 boxes
simular-box wake [BOX]      # wake(或 start)box 並等到就緒
```

### 2. Offload 任務進入 box

```
simular-box offload --kind claude|codex|cursor    # 把 repo(git tracked + history + uncommitted)+ 交給 box agent 繼續
simular-box offload inbox                          # box agent 留下的 hand-over 內容
simular-box offload send "text"                   # 回應 / 補充 box agent 的 hand-over
```

- offload 需要 git repo、git 與 rsync;`back`/`offload` 在 Windows 不支援(exit 3)。
- offload 只帶 git tracked 內容(含 uncommitted)+ 歷史;untracked / git-ignored 檔留在本機 — stage(`git add`)才會被帶進去,`offload secrets add` 可 opt secret 進入。

### 3. 監控 box agent 進度

```
simular-box watch                # 即時跟隨 box agent 的變更
simular-box exec -- uname -a     # 在 box 裡跑指令
simular-box exec -t -- bash      # box 內 terminal
simular-box fill --origin <url> --u <user> --submit   # box 瀏覽器填表(密碼/驗證碼從隱藏 prompt 讀)
```

### 4. Back:把成果帶回本地

```
simular-box back   # 等 hand-over 完成,把 box 的 commits 帶回本機 repo
```

- back 行為:本機 repo 未變 → fast-forward merge;有 uncommitted 變更 → clean merge 套用;否則 → 在 `box/back-<time>` branch 上,本機 work tree 不動。

## 檔案傳輸(本機 ↔ box)

### 首選:本機 HTTP 服務 + SSH 隧道 + box 拉取

box 的 egress 政策常封鎖你家裡/公司對外 IP(`egress denied: <你的IP>`),所以「box 直接 curl 本機」多半失敗;但 box 可正常上網。做法:

1. 本機開服務(暫存檔放 `~/temp`,不要 `/tmp`):
   ```bash
   mkdir -p ~/temp/boxup && cd ~/temp/boxup
   python3 -m http.server 8123 --bind 0.0.0.0
   ```
2. 用 localhost.run 建公開隧道(ssh 即可,免裝工具):
   ```bash
   ssh -o StrictHostKeyChecking=accept-new -R 80:localhost:8123 nokey@localhost.run
   # 輸出 https://<隨機>.lhr.life
   ```
3. 在 box 裡下載並驗證:
   ```bash
   cd /workspace/<目標目錄>
   curl -sSL --max-time 120 -o <file> https://<隨機>.lhr.life/<file>
   md5sum <file>
   ```
4. 兩端 `md5sum` 必須一致;完成後關閉隧道與 HTTP 服務。

- 免費隧道會被限速:大檔(>200KB)分批傳,單檔傳輸,失敗重試或加 `--max-time`。
- 檔名用 ASCII;中文檔名要 URL-encode。

### 備援:base64 推送(必須逐段驗證)

當無法建立隧道時,用 box 的 `write_file` / `shell` 推 base64:

- **長 base64 字串不可單次信任**:實測 6.8KB 的 base64 會在固定位置掉 16 字元(重試兩次結果相同)。任何一次性長字串傳輸都必須用 `md5sum` 比對兩端。
- 失敗就分塊(每塊 ≤1KB),每塊獨立檔案 + 每塊 md5 驗證;壞塊二分法再切小重送。
- 組合後 `base64 -d` 再驗最終 md5,一致才算成功。

### box 內工具注意

- box 有 `md5sum`、`od`,**沒有 `xxd`**(用 `od -An -tx1` 取代)。
- 相對路徑解析在 `/workspace`;shell 是持續性的單一 bash session。

## Reboot / `Version negotiation probe timed out after 5000ms`

### 本機已驗證的症狀與原因

Symptom:

```text
✗ box     failed: Version negotiation probe timed out after 5000ms
✓ sculta  connected
```

- `sculta` 或其他 MCP server connected，不代表 `box` 已連線；也不能用其他 server 的狀態推斷 box OAuth。
- 已核實 `mcp.servers.box` 存在,`type=remote`,URL=`https://mcp.box.simular.ai/mcp`,`disabled=false`;不是 `box` 設定被刪除。
- **OAuth 未遺失**:`mcp oauth request started operation=refresh` 之後 `mcp oauth request succeeded status=200`,並出現 `mcp connected server=box tools=36`。OAuth credentials 由 app 保存在 project configuration 之外;不要先 `mcp logout`。
- 重開機初始 log 可先出現 `getaddrinfo EAI_AGAIN mcp.box.simular.ai` 與 `ECONNRESET`,再出現 version negotiation timeout。它們是連線層線索,不能單獨證明 OAuth 過期或 Simular server 已停服。
- `npx -y @simular-ai/box doctor --client opencode` 顯示 endpoint up、`401 + sign-in metadata`,authorization server=`https://mcp.box.simular.ai`,代表 endpoint / sign-in metadata 可取得;unauthenticated `401` probe 不代表已授權。Doctor 若印 `box is not configured`,要和 `opencode mcp list` 的實際狀態分開;其輸出也說明 app 自己的 OAuth sign-ins 對 doctor 不一定可見。
- `box_status state=hibernated` 不是 MCP 未連線;`hibernated` 只是 cloud box 休眠。實際 `shell` / browser 工具會喚醒它。本機 reboot test 中 `state` 從 `hibernated` 變 `running` 也不代表先前 MCP 沒連上。

### 即時恢復

```bash
opencode service restart
opencode mcp list
```

成功輸出:

```text
✓ box     connected
✓ sculta  connected
```

- `opencode service restart` 是已驗證的即時修復;若只是網路 / DNS 尚未就緒,等 network-online / DNS 可用後再試,不要無限 restart。
- 只有 `mcp list` 真的顯示 `needs authentication`,或 OAuth `operation=refresh` 被 rejected / `status=401`,才重新 auth:OpenCode TUI `/mcps` → `box` → sign in,或在 OpenCode 對應版本支援時用 `opencode mcp auth box`;不要只因 version negotiation timeout 就重新登入。
- 若 OpenCode 根本沒啟動,任何 MCP 都無法 connected;先確認 OpenCode process、Xorg / session 與 autostart。本機已檢查:沒有 OpenCode systemd-user service、XDG autostart、IceWM `startup`,或 `.bash_profile` / `.xinitrc` 中的 OpenCode autostart;`.bashrc` 只把 OpenCode 加入 `PATH`。這是獨立於 MCP protocol 的啟動層。

### Verified persistent fix: `protocol: "legacy"`

對**確定錯誤是 version negotiation probe timed out** 的 `mcp.servers.box`,在現有 `box` object 中加入 `"protocol": "legacy"`;不要覆蓋既有 URL / OAuth 等欄位:

```json
{
  "mcp": {
    "servers": {
      "box": {
        "type": "remote",
        "url": "https://mcp.box.simular.ai/mcp",
        "protocol": "legacy"
      }
    }
  }
}
```

Global config 位置:`~/.config/opencode/opencode.json`(或 `opencode.jsonc`);也可由 `npx -y @simular-ai/box connect --client opencode` 建立基本註冊,再手動加此欄位。

OpenCode V2 `auto` 會先 probe `server/discover`(2026-07-28),再 fallback 到 legacy `initialize`;`protocol: "legacy"` **跳過 version discovery probe**,使用 legacy protocol revisions。它不是 OAuth bypass,不修 `EAI_AGAIN`,不修 `ECONNRESET`,也不把 remote server 變快;只針對已觀察到的 version negotiation failure。若 endpoint 根本不可達或登入失效,仍須處理 network / auth。

### Actual reboot verification(2026-12-10)

在本機 `mcp.servers.box.protocol="legacy"` 下實際 reboot;Xorg / IceWM 與 OpenCode session 已啟動;**第一個 OpenCode 操作**是 `opencode mcp list`,沒有先 `opencode service restart`:

```text
✓ box     connected
✓ sculta  connected
```

- `mcp connected server=box tools=36`
- `tools.box.box_status({})`:`name=main`;狀態可為 `hibernated`,使用後 `running`
- `tools.box.shell({ command: "printf 'reboot_box_connection_ok\\n'", timeout_s: 30 })`:`reboot_box_connection_ok`,`exit status 0`
- `tools.box.shell` 實際 output 驗證,不是只看 `mcp list`;`box_status` 另驗 `name=main`
- reboot 後 `Version negotiation probe timed out after 5000ms` 計數=`0`
- `mcp oauth request operation=refresh status=200`(若本次需要 refresh)
- **不能把單次對照完全歸因於 `legacy` 一個變因**,因為兩次 reboot 之間網路時機不同;但 `legacy + reboot + first mcp list + actual box tool` 驗收已通過。未用 `protocol="2026-07-28"`,也未改 timeout。

### Optional warning: `resources/templates/list`

```text
failed to list MCP resource templates server=box
method not found: resources/templates/list
```

這表示 box 未實作 optional resource templates listing;**不阻斷 36 個 tools**,已用 `tools.box.box_status` 與 `tools.box.shell` 證明實際呼叫可通。不要把它誤判成 version negotiation / OAuth 失敗。

### 另一層:OpenCode `box` MCP vs `@simular-ai/box` CLI

- `opencode mcp list` + `tools.box.*` 驗證 OpenCode `box` MCP。
- `simular-box offload/back/exec/wake/ls` 或 `npx -y @simular-ai/box ...` 是另一個 CLI;本機 `simular-box` binary 不在 `PATH`,用 `npx`。
- OpenCode MCP connected **不保證** `@simular-ai/box` CLI 已登入。已驗證 `npx -y @simular-ai/box ls` 回 `not signed in`;此時另行 `npx -y @simular-ai/box login`,完成 browser / personal key sign-in 後再 `npx -y @simular-ai/box ls`。個人金鑰走 `BOX_TOKEN` / `--token`,不把 `cb_...` secret 寫進 repo / logs / notes。
- `npx -y @simular-ai/box connect --client opencode` 是 MCP registration / setup;不要把 `npx @simular-ai/box doctor` 的 `box not configured` 當成 OpenCode `box` MCP 已失敗的唯一證據。

## Gotchas

- **create_task / 指派 ≠ 觸發**:box agent 只在收到 hand-over / prompt 後才開始工作;`offload` 本身是搬移 + 觸發的 hand-over 機制。
- **offload/back 前置條件**:要 offload 的目標必須是 git repo(`offload needs a git repo, git and rsync`);`back` 等待 box agent 的 hand-over 完成。
- **OAuth vs 個人金鑰**:box 的 sign-in 以 OAuth(browser)為主;`--auth key` / `BOX_TOKEN` 適用 CI / server(個人金鑰 `cb_...`)。
- **免費額度**:新帳號有免費 credit。
- **doctor**:檢查 box 設定、endpoint 是否回應、sign-in metadata、個人金鑰有效性;`doctor` 會印出需要修復的項目,失敗(exit 1)時照修復清單處理。

## Example:把任務指派給 box 並收回成果

```
# 1. 確認 box
simular-box ls
simular-box wake

# 2. 指派(offload)
simular-box offload --kind claude   # 或依 agent 情況調整;OpenCode 則以 MCP box tools 直接駕駛

# 3. 監控 / 必要時在 box 內互動
simular-box watch
simular-box exec -c 'ls ~/'

# 4. 收回成果
simular-box back
```

## References

- box 官網 / docs:`https://box.simular.ai`、`https://box.simular.ai/docs/mcp`
- box CLI(npm):`https://www.npmjs.com/package/@simular-ai/box`
- box-plugin(repo):`https://github.com/simular-ai/box-plugin`
- Logic check: 2026-12-10 — reboot diagnosis、`protocol="legacy"` verified scope、OAuth vs CLI auth、MCP vs CLI、optional warning、autostart 邊界由上至下檢查;修正舊 `Setup` 認證混淆、`Prerequisites` `npx` fallback 與 tool 名稱;no stale contradictions found after correction。

## 版本紀錄

- 1.2.0(2026-12-10):沉澱 actual reboot 驗證的 `Version negotiation probe timed out after 5000ms` 根因分層、`opencode service restart`,OpenCode V2 `mcp.servers.box.protocol="legacy"`,OAuth `operation=refresh status=200`,`EAI_AGAIN` / `ECONNRESET`,`network-online`,autostart 邊界、`box_status` + `shell`,optional `resources/templates/list`,OpenCode MCP vs `@simular-ai/box` CLI 登入;修正 `Setup` OAuth 混淆。Reboot test `mcp list connected` + actual `tools.box.shell`,36 tools,no version-negotiation recurrence。
- 1.1.0(2026-12-08):新增「檔案傳輸(本機 ↔ box)」:隧道 + curl 首選路徑(egress 封鎖本機 IP 時的解法)、base64 推送必須逐段 md5 驗證、box 無 `xxd`。
- 1.0.0(2026-12-08):初版。

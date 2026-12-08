---
name: bkup-archive
description: Use when 要備份或還原家目錄到 Google Drive、安裝或調整每月備份排程、排查備份失敗（gws 認證或 keyring 錯誤、403 accessNotConfigured、雲端配額不足、postgres uid 70 打包失敗、gws JSON 輸出解析失敗）、執行雲端備份輪替、決定是否將 .config/{gws,ytauto}（OAuth 憑證）一併備份，或需要 home-backup-* 的還原步驟。關鍵詞：備份 backup tar.gz gws Google Drive crontab 排程 輪替 rotate MANIFEST sha256 還原 restore 配額 quota postgres pg_dumpall OAuth 憑證 .config/gws .config/ytauto。
---

# bkup-archive — 家目錄分類備份 → Google Drive

**核心原則：任何時刻雲端都保有一份完整且已驗證的備份。** 順序固定為：打包 → 上傳 → 逐檔驗證（名稱 + 位元組數）→ 才刪舊檔。任何一步失敗即中止，遠端舊資料不動。

## 腳本總覽

一律以 `bash scripts/<name>.sh` 執行（部分環境會剝除執行位元）。

| 腳本 | 職責 |
|---|---|
| `scripts/bkup-all.sh` | 總管入口（cron 進入點）：OAuth 憑證決策（提醒/旗標/環境）→ flock 防重疊 → 打包 → 上傳 → 輪替 → 本地輪替；參數 `--catch-up` / `--dry-run` / `--include-oauth` |
| `scripts/bkup.sh` | 分類打包：自動發現 $HOME 頂層目錄、拒備清單、postgres 一致性、OAuth 憑證依 `BKUP_INCLUDE_OAUTH` 納入/排除、MANIFEST/INFO |
| `scripts/selftest.sh` | 自檢回歸測試：驗證 OAuth 決策與參數解析（t1/t2 各完整打包一次，約 3 分鐘；可指定測試 ID） |
| `scripts/drive-upload.sh` | gws 認證預檢（含 headless 後備）→ 配額守門 → 建時間戳資料夾 → 上傳（退避重試）→ 遠端驗證 |
| `scripts/drive-rotate.sh` | 只刪名稱完全符合 `home-backup-<8位數字>(-<6位數字>)?` 的資料夾，保留最新 KEEP_REMOTE 份；現行資料夾以 ID 識別絕不刪 |

## 執行

```bash
bash scripts/bkup-all.sh               # 立即完整備份（打包+上傳+輪替）
bash scripts/bkup-all.sh --catch-up    # 補跑：27 天內成功過就跳過
bash scripts/bkup-all.sh --include-oauth   # 將 .config/{gws,ytauto}（此帳號 OAuth 憑證）一併備份
bash scripts/bkup-all.sh --dry-run     # 只顯示計畫（含 OAuth 狀態），零副作用
```

退出碼：`0` 成功 · `1` 打包或上傳失敗（遠端未動）· `2` 參數錯誤（未知參數一律拒絕，絕不靜默跑完整備份）· `3` 備份成功但輪替需人工清理

**⚠ OAuth 憑證決策點（每次執行前提醒用戶）**：`.config/gws`、`.config/ytauto` 是此 Google 帳號的活體 OAuth 憑證，**預設不備份**。agent 依此技能為用戶執行備份時，若用戶未曾表態，先問一次：「是否將 .config/{gws,ytauto} 一併備份進雲端？」（預設否）。互動終端直接跑腳本時，腳本本身會顯示安全警告並詢問 `[y/N]`（2 分鐘逾時預設否）；排程（無終端）一律採預設排除。決策優先序：`--include-oauth` 旗標 > `BKUP_INCLUDE_OAUTH` 環境變數 > 互動詢問 > 預設排除。

## 備份範圍（固定決策，勿擅自擴大）

**納入**：$HOME 頂層全部目錄（自動發現，含 skill-reports）、`.agents/`、dotfiles（含 `.ssh`、`.credentials`、`.config`）、Windows 個人檔夾（/mnt/c/Users/win 的 Desktop/Downloads/Documents）。

**排除**（皆有原因）：
- `flex/`（venv）、`AppData`/`Desktop`/`Documents`/`Downloads`（Windows 符號連結）、`home-backup-*`（**備份輸出，防遞迴膨脹**）、`bkupUleam/`（暫存根目錄；舊版為 `.backup-work/`）
- `.venv node_modules __pycache__ *.pyc .pytest_cache .ruff_cache .mypy_cache target`（可再生）
- `.config/gws`、`.config/ytauto`：**備份目的地帳號的活體 OAuth 憑證 — 預設排除**。gws 目錄內 `credentials.enc`（密文）與 `.encryption_key`（金鑰）同目錄存放，取得備份即可還原出可用憑證；備進同一雲端帳號形同明文存放。遺失時重新 `gws auth login -s drive`（ytauto 重新 OAuth）即可重取。**如需納入**：`--include-oauth` 或 `BKUP_INCLUDE_OAUTH=1`（見「執行」段）
- 各種 Cache/GPUCache/compile-cache 目錄

**postgres**（uid 70 讀取權限 + 一致性）：
- 運行中 → `sudo -n -u postgres pg_dumpall | gzip` 快照，並排除活體 PGDATA（`agent/data/postgres`）
- 停機 → PGDATA 隨分類打包；tar exit 2 時 `tar_one` 自動 sudo 重試 + chown 回原使用者

## 排程（systemd user timer）

此機器**沒有 `crontab` 指令**（cron 套件未安裝），排程一律用 systemd user timer：

`~/.config/systemd/user/bkup-archive.service`：
```ini
[Unit]
Description=家目錄分類備份 → Google Drive (bkup-archive)

[Service]
Type=oneshot
# 排程環境無桌面 session，須以 file backend 解密 gws 憑證
Environment=GOOGLE_WORKSPACE_CLI_KEYRING_BACKEND=file
# 排程將 .config/{gws,ytauto}（此帳號 OAuth 憑證）一併備份（用戶 2026-11-10 決定）
Environment=BKUP_INCLUDE_OAUTH=1
ExecStart=/bin/bash /home/sam/.agents/skills/bkup-archive/scripts/bkup-all.sh
Nice=10
IOSchedulingClass=idle
TimeoutStartSec=6h
```

`~/.config/systemd/user/bkup-archive.timer`：
```ini
[Unit]
Description=每月 1 日 03:00 家目錄備份

[Timer]
OnCalendar=*-*-01 03:00:00
Persistent=true
RandomizedDelaySec=15m
Unit=bkup-archive.service

[Install]
WantedBy=timers.target
```

安裝與驗證：
```bash
sudo loginctl enable-linger sam          # 關鍵：無人登入時 user timer 才會跑（Linger=no 時必須開）
systemctl --user daemon-reload
systemctl --user enable --now bkup-archive.timer
systemctl --user list-timers | grep bkup     # 確認下次觸發時間
journalctl --user -u bkup-archive.service -n 50   # 執行紀錄
```

- 變更頻率＝改 `OnCalendar`（目前每月 1 日 03:00；每季＝`*-01,04,07,10-01 03:00:00`）後 `daemon-reload` + `restart` timer
- `Persistent=true`：關機錯過排程後開機補跑；腳本另有 `--catch-up` 模式（27 天內成功過就跳過）供手動補跑防重複
- **本機排程已納入 OAuth 憑證**（2026-11-10 用戶決定）：`bkup-archive.service` 已設 `Environment=BKUP_INCLUDE_OAUTH=1`。若要改回排除，移除該行並 `systemctl --user daemon-reload` 即可；未設定的環境則一律採預設排除
- 日誌：`~/bkupUleam/logs/`（pack/upload/rotate-<TS>.log）；journal 另存 systemd 端輸出
- 狀態：`~/bkupUleam/last-success.txt`（上次成功時間戳）、`current-folder-id.txt`（現行雲端資料夾 ID）

## 還原

```bash
# 1) 取得備份：本地層 ~/bkupUleam/home-backup-<TS>/（保留 2 份）或 Drive 網頁下載
# 2) 完整性驗證（MANIFEST 為 sha256sum 相容格式）
cd ~/bkupUleam/home-backup-<TS> && sha256sum -c MANIFEST.txt
# 3) 全量還原（各 tar.gz 內含原頂層路徑前綴）
tar xzf 量傳線.tar.gz -C /home/sam
# 4) 單一檔案
mkdir -p /tmp/restore && tar xzf 量傳線.tar.gz -C /tmp/restore --wildcards '量傳線/三視圖/*'
# 5) Windows 個人檔（封存內為相對路徑 Desktop/Downloads/Documents）
tar xzf windows-personal.tar.gz -C /mnt/c/Users/win
# 6) postgres DB（僅當時運行中）
gunzip -c postgres-db.dump.gz | sudo -u postgres psql
# 7) OAuth 憑證（gws/ytauto）— 僅在備份時以 --include-oauth 納入才有；否則重新認證即可
tar tzf dotfiles.tar.gz | grep -q '.config/gws/'   # 確認該份備份是否包含
gws auth login -s drive                            # 未包含時：重新認證
```

## 錯誤對策表

| 症狀 | 對策 |
|---|---|
| cron 中 gws keyring/解密失敗 | 排程環境需 `GOOGLE_WORKSPACE_CLI_KEYRING_BACKEND=file`（timer unit 已設 Environment；腳本另有自動後備）；憑證遺失時在互動環境重跑 `gws auth login -s drive` |
| `crontab: command not found` | 本機無 cron 套件 — 排程一律用 systemd user timer（見「排程」段），並確認 `loginctl enable-linger` 已開 |
| timer 排程時間到了沒跑 | 依序查：`systemctl --user list-timers`（觸發時間）→ `loginctl show-user sam -p Linger`（須為 yes）→ `journalctl --user -u bkup-archive.service`（錯誤訊息） |
| `Invalid client_secret.json format: missing field project_id` | client_secret 舊格式缺欄位：補 `project_id`（填專案編號字串即可，OAuth 實際用 client_id/secret） |
| 403 `accessNotConfigured` | Drive API 未啟用：開啟回應中的 enable_url 到 GCP console 點啟用，等數分鐘重試 |
| 同日重跑資料夾撞名 | 資料夾名用 `YYYYMMDD-HHMMSS`；輪替以 folder ID 識別現行，同名不誤刪 |
| JSON 解析失敗 | gws 輸出首行有 `Using keyring backend: ...` 污染 — 一律從第一個 `{` 擷取（腳本 gwj() 已處理） |
| tar exit 2 Permission denied（uid 70 postgres） | `tar_one` 自動 sudo 重試 + chown；運行中 DB 走 pg_dumpall 不做檔案級拷貝 |
| `hostname: command not found` | 極簡 PATH 下不存在，用 `uname -n` |
| 雲端空間不足 | 配額守門先擋（FREE < NEW 即中止且遠端不變動）；輪替維持 `KEEP_REMOTE=1` 份；必要時清理非備份檔案或升級方案 |
| 備份把雲端帳號憑證也備上去 | 手動預設排除；本機排程已設 `Environment=BKUP_INCLUDE_OAUTH=1` 納入（用戶 2026-11-10 決定）。INFO.txt 會記錄當次狀態；改回排除見「排程」段 |
| 備份把備份輸出再備份 | 頂層 `home-backup-*` 一律拒備 |

## 設定覆寫（環境變數）

| 變數 | 預設 | 說明 |
|---|---|---|
| `KEEP_REMOTE` | 1 | 雲端保留份數（帳號僅 16G，勿調大） |
| `KEEP_LOCAL` | 2 | `~/bkupUleam` 本地保留份數 |
| `BKUP_STAGE` | `~/bkupUleam` | 暫存根目錄 |
| `BKUP_INCLUDE_OAUTH` | 0（排除） | 設 1 將 .config/gws、.config/ytauto（OAuth 憑證）一併備份；排程可由此或 unit `Environment=` 控制 |

## 自檢（回歸測試）

```bash
bash scripts/selftest.sh          # 全部測試（t1/t2 各完整打包一次，約 3 分鐘）
bash scripts/selftest.sh t3 t4    # 只跑指定測試（秒級）
```

- **t1/t2**（打包層）：預設排除 / `BKUP_INCLUDE_OAUTH=1` 納入，且 INFO.txt 記錄狀態
- **t3–t6**（參數層）：dry-run 零副作用、`--include-oauth` 生效、未知參數拒絕（exit 2）、環境變數 0 排除
- 注意：t1/t2 會把活體 OAuth 憑證打包進 `/tmp` 暫存（t2），測試結束自動銷毀；**不會上傳、不碰雲端**

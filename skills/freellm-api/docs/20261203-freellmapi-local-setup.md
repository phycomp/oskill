# 2026-12-03 FreeLLMAPI 本機安裝與 OpenCode 串接沉澱

## 目標與需求

- 使用者要求「安裝 freeLLMAPI.co/models」後釐清為：安裝自架 FreeLLMAPI 路由器（`tashfeenahmed/freellmapi`）。
- 後續要求：用 npx 設定、授權實作、設定登入、採用「上游 Provider keys + 常駐化 + 串接 OpenCode」、搜尋本機 OpenRouter API、將 OpenRouter key 設定至 FreeLLMAPI、檢視並驗證測試 OpenCode 對接、沉澱成果。

## 決策與理由

| 決策 | 理由 |
|---|---|
| 以原始碼方式安裝（非 Docker） | 本機有 Docker CLI，但 Docker daemon 未執行；Node v26/npm 12 可用，故採 `git clone + npm install + npm run build`。 |
| 路由器執行方式改為 systemd user service | 使用者要求常駐化；`Linger=yes`，user service 可在未登入桌面時持續執行。 |
| 用 `npx freellmapi setup-opencode` 串接 OpenCode | 官方 CLI 支援 OpenCode 設定；自動寫入 OpenCode 設定與 auth。 |
| OpenRouter key 由本機檔案讀取後透過本機 API 寫入 | 使用者指定 `~/.openrouterAPI`；讀取與寫入過程未回顯金鑰值。 |
| 不在沉澱檔記錄任何 secret/token/key 明文 | 遵守憑證與沉澱規則；僅記錄路徑存在與遮罩結果。 |

## 已完成事項

1. **釐清目標**：確認 `freellmapi.co/models` 為模型目錄頁；實際安裝對象為 FreeLLMAPI 自架路由器。
2. **安裝路由器**：
   - `git clone --depth 1 https://github.com/tashfeenahmed/freellmapi.git ~/freellmapi`
   - 建立 `~/freellmapi/.env`（含 `ENCRYPTION_KEY`、`PORT=3001`；值未記錄）
   - `npm install` 完成
   - `npm run build` 完成，`server/dist/index.js` 存在
3. **啟動與常駐化**：
   - 先前以 `nohup` 啟動驗證，後改為 systemd user service
   - 建立 `~/.config/systemd/user/freellmapi.service`
   - `systemctl --user daemon-reload && systemctl --user enable --now freellmapi.service`
   - 服務狀態：`active (running), enabled`
4. **OpenCode 串接**：
   - 執行 `npx --yes freellmapi setup-opencode --url http://localhost:3001/v1 --api-key <REDACTED>`
   - `~/.config/opencode/opencode.json` 設為 `model: freellmapi/auto`，含 `freellmapi` provider
   - `~/.local/share/opencode/auth.json` 已寫入 FreeLLMAPI 認證（路徑存在：是）
5. **OpenRouter key 設定**：
   - 搜尋本機：`~/.openrouterAPI` 存在（是）；OpenCode session DB 中偵測到 `sk-or-v1` pattern（是，未擷取值）
   - 依使用者指示讀取 `~/.openrouterAPI` 並透過本機 `POST /api/keys` 加入 FreeLLMAPI
   - API 回應：`platform=openrouter, label=local-openrouter, enabled=true, status=unknown, modelsAvailable=8, maskedKey=sk-o...8950`
6. **驗證測試**：
   - `systemctl --user is-active freellmapi.service` => `active`
   - `GET http://127.0.0.1:3001/api/ping` => `200`
   - 直連 `POST /v1/chat/completions`（`model=auto`, `Reply with exactly: OK`）=> `200`，`X-Routed-Via: ovh/Mistral-Small-3.2-24B-Instruct-2506`，內容 `OK`
   - `opencode run --model freellmapi/auto --format json "Reply with exactly: OK"` => 成功，回應 `OK`，`step_finish reason=stop`

## 未完成／阻塞項

- **上游 provider keys 仍有限**：目前僅確認加入 OpenRouter（masked `sk-o...8950`）。FreeLLMAPI 可再新增 Groq/Google AI Studio/Cloudflare Workers AI 等免費 key 以提高可用性與 fallback。
- **Dashboard 登入憑證**：使用者曾要求設定登入/OAuth2；目前未完成 OIDC 設定（需使用者提供 IdP issuer/client id/secret/callback 註冊）。密碼重設碼曾出現在 `~/temp/freellmapi.log`（不記錄值）。
- **自動啟動驗證未做 reboot 測試**：systemd user service 已 enable 且 `Linger=yes`，但未實際重開機驗證。
- **Node 版本相容性警告**：本機 Node `v26.13.1`，專案宣告 `>=20.18.0 <25.0.0`；目前安裝/建置/執行測試通過，但仍有長期相容性風險。

## 關鍵檔案路徑

| 路徑 | 說明 | 敏感性 |
|---|---|---|
| `~/freellmapi/` | FreeLLMAPI 原始碼與建置產物 | 含本機設定與資料 |
| `~/freellmapi/.env` | FreeLLMAPI 環境設定（含 ENCRYPTION_KEY） | 路徑存在：是；含憑證/金鑰，未記錄值 |
| `~/freellmapi/server/data/freeapi.db` | FreeLLMAPI SQLite 資料庫 | 路徑存在：是；含加密後 provider key 等資料 |
| `~/freellmapi/docs/20261203-freellmapi-local-setup.md` | 本次沉澱文件 | 無敏感值 |
| `~/.config/systemd/user/freellmapi.service` | systemd user service | 無敏感值 |
| `~/.config/opencode/opencode.json` | OpenCode 設定（含 freellmapi provider） | 路徑存在：是；含憑證，未記錄值 |
| `~/.local/share/opencode/auth.json` | OpenCode auth | 路徑存在：是；含憑證，未記錄值 |
| `~/.openrouterAPI` | 本機 OpenRouter key 來源檔 | 路徑存在：是；含憑證，未記錄值 |
| `~/temp/freellmapi.log` | nohup 啟動期間 log（後續 systemd 用 journal） | 可能含敏感操作紀錄，未複製內容 |

## 驗證證據

```bash
# 安裝/建置
git clone --depth 1 https://github.com/tashfeenahmed/freellmapi.git ~/freellmapi
npm install
npm run build
# 結果：build 完成，server/dist/index.js 存在

# 常駐化
systemctl --user daemon-reload && systemctl --user enable --now freellmapi.service
systemctl --user is-active freellmapi.service
# 結果：active

# 連線/路由驗證
curl -s http://127.0.0.1:3001/api/ping
# 結果：{"status":"ok", ...}

# /v1/chat/completions 測試（model=auto, Reply with exactly: OK）
# 結果：HTTP 200, X-Routed-Via=ovh/Mistral-Small-3.2-24B-Instruct-2506, content="OK"

# OpenCode CLI 測試
opencode run --model freellmapi/auto --format json "Reply with exactly: OK"
# 結果：text="OK", step_finish reason="stop"
```

## 後續步驟

1. 在 FreeLLMAPI dashboard **Keys** 補充其他上游 provider keys（建議至少再加 1-2 個免費 provider 作 fallback）。
2. 若要 dashboard OIDC 登入，提供 IdP 的 `OIDC_ISSUER_URL`、`OIDC_CLIENT_ID`、`OIDC_CLIENT_SECRET`（如需）、允許 email，並在 IdP 註冊 `http://localhost:3001/api/auth/oidc/callback`。
3. 觀察 Node v26 相容性；若出現 runtime 問題，改用 Node 20/22/24 或 Docker 部署。
4. 視需要做一次重開機後驗證：`systemctl --user status freellmapi.service` 與 `/api/ping`。
5. 依「每日六點下班」鐵律，若此沉澱檔要版控，需確認 `~/freellmapi` 的 remote/授權/機密 gate 後再 commit/push；目前 `~/freellmapi` 為上游 clone，未經使用者明確授權不得推送。

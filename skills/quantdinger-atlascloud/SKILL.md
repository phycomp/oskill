---
name: quantdinger-atlascloud
description: Use when deploying or using QuantDinger for quantitative trading and the user wants Atlas Cloud as the LLM/AI inference backend, needs OpenAI-compatible provider setup in QuantDinger, or is troubleshooting QuantDinger + Atlas Cloud configuration (API key, base URL, model selection, paper/live safety).
---

# QuantDinger + Atlas Cloud 量化交易整合

## Overview

把 **QuantDinger**（自架式 AI 量化交易平台）與 **Atlas Cloud**（OpenAI 相容的 AI API 聚合平台）接起來：Atlas Cloud 提供 LLM 推理，QuantDinger 負責研究、策略、回測、模擬/實盤與監控。核心原則：**先紙上交易、再小額實盤；金鑰與交易權限最小化**。

## When to Use

- 使用者要在本機/伺服器部署 QuantDinger 做量化交易（crypto/股票/外匯）。
- 使用者要把 QuantDinger 的 AI/LLM 後端改成 Atlas Cloud（或任何 OpenAI 相容端點）。
- 需要確認 Atlas Cloud 的 base URL、API key、模型名稱怎麼填進 QuantDinger（UI 或 `.env`）。
- 需要 QuantDinger + Atlas Cloud 的最小可用驗證流程（health check / smoke test）。
- 排查「模型呼叫失敗、key 無效、餘額不足、誤開實盤」等設定問題。

**不適用：** 純策略/風控/回測方法論（用 `quant-risk-bt`）；頻道選題（`quant-channel`）；技術圖表（`quant-viz`）；非 QuantDinger 的通用 Atlas Cloud 接入（直接參考 Atlas Cloud 文件即可）。

## Quick Reference

| 項目 | 值 / 做法 |
|---|---|
| QuantDinger 定位 | 自架式 AI Trading OS（Docker stack），非 pip 單一函式庫 |
| Atlas Cloud 定位 | AI API 聚合；LLM 端點 **OpenAI 相容** |
| Atlas Cloud Base URL | `https://api.atlascloud.ai/v1`（OpenAI 相容，**必須含 `/v1`**） |
| Atlas Cloud API Key | [Console → API Keys](https://www.atlascloud.ai/console/api-keys) 建立，`Authorization: Bearer <key>` |
| QuantDinger 設定位置（UI） | Web UI：**System Settings → AI / LLM** |
| QuantDinger 設定位置（Docker/.env） | 專案根目錄 `.env`（SSOT）；改後重建受影響容器 |
| 具名 provider（推薦） | `LLM_PROVIDER=atlascloud` + `ATLASCLOUD_API_KEY` + `ATLASCLOUD_MODEL` + `ATLASCLOUD_BASE_URL=https://api.atlascloud.ai/v1` |
| 通用相容 provider（備選） | `LLM_PROVIDER=custom` + `CUSTOM_API_URL=https://api.atlascloud.ai/v1` + `CUSTOM_API_KEY` + `CUSTOM_MODEL` |
| LLM 呼叫形態 | 同步：`POST /v1/chat/completions`（OpenAI SDK 可直接用） |
| 模型 ID | 以 Atlas Cloud Model Library 實際 ID 為準（例：`deepseek-v3`）；不可臆測 |
| QuantDinger 預設入口 | Web `http://127.0.0.1:8888`、API health `http://127.0.0.1:5000/api/health` |
| 安全預設 | 模擬交易優先；實盤需顯式啟用且風險自負 |

## Implementation

### 1) 部署 QuantDinger（本機最小路徑）

前提：Docker + Compose v2。預設埠只綁 loopback。

```bash
# Linux/macOS 一鍵安裝（官方腳本，會產生必要密鑰）
curl -fsSL https://raw.githubusercontent.com/OpenByteInc/QuantDinger/main/install.sh | bash

# 或原始碼部署
git clone https://github.com/OpenByteInc/QuantDinger.git
cd QuantDinger
python scripts/bootstrap_env.py   # 產生/補齊 .env 與必要密鑰（不印出密鑰）
# 編輯 .env：設定 ADMIN_USER / ADMIN_PASSWORD / ADMIN_EMAIL 與 LLM 相關值
docker compose up -d --build
docker compose ps
```

驗證：

```bash
curl -s http://127.0.0.1:5000/api/health
```

> 管理員密碼：首次啟動由 `.env` 的 `ADMIN_USER/ADMIN_PASSWORD/ADMIN_EMAIL` 決定；勿在公開網路使用預設弱密碼。`.env` 含密鑰，權限應維持嚴格（不要 `chmod 777`）。

### 2) 取得 Atlas Cloud API Key 並確認餘額

1. 註冊/登入 Atlas Cloud Console。
2. 建立 API Key（只顯示一次，妥善保存；不要寫入 repo/日誌）。
3. 確認帳戶有餘額（Console 可能有最低儲值門檻；以實際顯示為準）。

Smoke test（不經 QuantDinger，先證明 key + 模型可用）：

```bash
export ATLAS_API_KEY="your-atlas-cloud-api-key"   # 僅示意；勿提交
curl https://api.atlascloud.ai/v1/chat/completions \
  -H "Authorization: Bearer $ATLAS_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "deepseek-v3",
    "messages": [{"role":"user","content":"回覆 OK"}],
    "max_tokens": 16
  }'
```

預期：回傳 JSON 含 `choices[0].message.content`。失敗時先看 HTTP 狀態碼（401 key 錯、402/餘額不足、404 模型名錯、429 限流）。

### 3) 在 QuantDinger 設定 Atlas Cloud

#### 方式 A：Web UI（推薦給已啟動實例）

登入 QuantDinger Web → **System Settings → AI / LLM**：

- Provider：選 **AtlasCloud**（若 UI 有具名選項）或 **OpenAI-compatible / custom endpoint**。
- Base URL：`https://api.atlascloud.ai/v1`
- API Key：貼上 Atlas Cloud key。
- Model：填 Atlas Cloud 模型 ID（如 `deepseek-v3`；以 [Model Library](https://www.atlascloud.ai/models) 實際可用 ID 為準）。
- 儲存後用 UI 的測試/分析功能做一次實際呼叫確認。

#### 方式 B：`.env`（推薦給 Docker/首次部署）

在 QuantDinger 專案根目錄 `.env` 設定（具名 provider，與 `.env.example` 一致）：

```dotenv
# AtlasCloud (set LLM_PROVIDER=atlascloud)
LLM_PROVIDER=atlascloud
ATLASCLOUD_API_KEY=your-atlas-cloud-api-key
ATLASCLOUD_MODEL=deepseek-v3
ATLASCLOUD_BASE_URL=https://api.atlascloud.ai/v1
```

備選（通用 OpenAI 相容）：

```dotenv
LLM_PROVIDER=custom
CUSTOM_API_URL=https://api.atlascloud.ai/v1
CUSTOM_API_KEY=your-atlas-cloud-api-key
CUSTOM_MODEL=deepseek-v3
```

套用：重建受影響服務（例如 `docker compose up -d --build backend` / 依實際 compose 服務名）。若用 hardened production overlay 且 `.env` 唯讀掛載，需在 host 改檔後重建容器。

可選：`AI_CODE_GEN_MODEL=` 可指定程式碼生成專用模型（空白則回退 provider 預設）。

對應關係（心智模型）：

```text
QuantDinger (策略/回測/執行/風控)
        |
        | OpenAI-compatible chat completions
        v
Atlas Cloud  https://api.atlascloud.ai/v1  (Bearer key)
        |
        v
實際模型供應商（DeepSeek / Qwen / ...）
```

### 4) 量化交易工作流（安全順序）

1. **研究**：用 QuantDinger 的 AI 分析/策略草稿能力產生假說（AI 輸出僅供研究，不是投資建議）。
2. **策略**：在 Strategy/Indicator 編輯器寫 Python 策略（Strategy API V2）。
3. **回測**：用歷史資料回測，記錄成本/滑價假設；看報告而非單一報酬。
4. **模擬交易（paper）**：先跑 paper trading / signal-only virtual account，確認訊號、風控、執行鏈路。
5. **小額實盤（可選）**：僅在使用者明確要求時；使用受限交易所 API key（關閉提幣）、設定限額，並確認司法轄區合規。

```python
# QuantDinger 內策略為 Python（示意結構，實際以 Strategy API V2 為準）
class MyStrategy:
    def on_bar(self, ctx, bar):
        # 產生 intent / signal；風控由平台與策略共同約束
        pass
```

（實際策略撰寫請依 QuantDinger `docs/STRATEGY_DEV_GUIDE` / `library/strategies/` 範例。）

## Common Mistakes

- **把 Atlas Cloud 當交易所/券商**：Atlas Cloud 只提供 AI 推理 API；交易執行由 QuantDinger 接交易所/券商（Binance/IBKR 等）。
- **Base URL 漏 `/v1`**：OpenAI 相容端點是 `https://api.atlascloud.ai/v1`，不是根網域。
- **模型 ID 亂填**：以 Atlas Cloud Model Library/Console 顯示的 model id 為準；先用 curl smoke test 驗證。
- **用錯 provider 模式**：有具名 `atlascloud` 就用具名；否則用 `custom` + `CUSTOM_API_URL`。不要把 key 填到錯的 provider 欄位。
- **跳過 paper 直接 live**：QuantDinger 可送真實訂單；未驗證前禁止開實盤。
- **把 key/密碼提交到 git**：`.env`、API key、交易所憑證一律視為祕密；只存本機/祕密管理器。
- **把回測當保證**：回測/AI 輸出不保證未來績效；需含成本、out-of-sample、風險揭露（對齊 `quant-risk-bt` 守則）。
- **公開暴露服務**：QuantDinger 預設 loopback；若要遠端存取，放在 TLS 反向代理/VPN 後，不要直接裸露 DB/Redis。

## Red Flags - STOP

- 「先開實盤試試」「幫我把 live 打開」但未完成 paper 驗證 → 先拒絕/降級到 paper。
- 要求把 API key 寫入程式碼、commit、issue → 拒絕，改用環境變數/本機設定。
- 回測績效被拿來宣稱保證獲利 → 明確否定，補充風險揭露。

## References

- QuantDinger repo: https://github.com/OpenByteInc/QuantDinger
- QuantDinger docs: `docs/`（STRATEGY_DEV_GUIDE / LIVE_TRADING_SAFETY / CONFIGURATION_REFERENCE）
- QuantDinger `.env.example`（LLM/AtlasCloud 欄位）：https://raw.githubusercontent.com/OpenByteInc/QuantDinger/main/.env.example
- Atlas Cloud docs: https://www.atlascloud.ai/docs
- Atlas Cloud Quick Start: https://www.atlascloud.ai/docs/get-started
- Atlas Cloud LLM (OpenAI-compatible): https://www.atlascloud.ai/docs/models/llm
- Atlas Cloud Models: https://www.atlascloud.ai/models

## Version Log

- 1.0.0 (2026-12-05)：初版。沉澱 QuantDinger（自架 AI 量化交易 OS）+ Atlas Cloud（OpenAI 相容 LLM 後端）整合流程、最小 smoke test、安全順序與常見誤區。
- 1.0.1 (2026-12-06)：補強設定細節。依 QuantDinger `.env.example` 補上具名 `atlascloud` provider 與 `custom` OpenAI 相容兩種設定路徑（UI/.env 欄位對照）、AI code-gen 可選欄位與部署後重建提示。

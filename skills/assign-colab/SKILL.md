---
name: assign-colab
description: Use when connecting to Google Colab, deploying an LLM runtime on a Colab GPU, exposing it through a tunnel, and assigning inference tasks from another host. Triggers on "Colab LLM", "deploy LLM on Colab", "connect to Colab", "assign-colab", "Colab Ollama", "Colab ngrok", or when using Colab as a remote LLM worker.
---

# Assign Colab

把 Google Colab 當成臨時 LLM worker：在 Colab GPU 上部署 LLM runtime，透過 tunnel 暴露 endpoint，再從其它主機用 OpenAI-compatible 或 Ollama API 指派推論任務。

## When to Use

- 需要臨時 GPU 跑 LLM，但本機沒有足夠 VRAM/GPU
- 想從另一台主機連到 Colab 上的 LLM endpoint
- 要把 Colab LLM 部署流程沉澱成可重複執行的步驟
- 需要一個可攜的連線設定（endpoint、token、模型、健康檢查）

## Do NOT Use

- 需要長期穩定、SLA 等級的 production LLM 服務（Colab 會 idle 回收/斷線）
- 需要處理敏感資料且無法接受第三方託管環境風險
- 只是本機已有足夠 GPU/CPU 可跑模型

## Prerequisites

- Google 帳號與可用 Colab runtime（建議 T4/L4/A100 視模型大小）
- ngrok 帳號與 authtoken，或 Cloudflare Tunnel（擇一）
- 本機有 `curl`、`python3` 或任何 OpenAI-compatible client
- **憑證規則**：`NGROK_AUTHTOKEN`、API key、token 只放環境變數或本機 secret 檔，不寫入 notebook、repo、commit、log

## Quick Reference

| 項目 | 值 |
|---|---|
| Runtime | Google Colab GPU |
| 預設 LLM runtime | Ollama |
| 預設本地埠 | `11434` |
| Tunnel | ngrok 或 Cloudflare quick/named tunnel |
| 健康檢查 | `GET /api/tags`（Ollama）或 `GET /v1/models`（OpenAI-compatible） |
| 連線設定檔 | `colab-llm.env`（本機，不入 repo） |

## Workflow

### 1. 建立 Colab Notebook

在 Colab 新建 notebook，Runtime → Change runtime type → 選 GPU。

### 2. 在 Colab 安裝並啟動 Ollama

```python
# Colab cell 1 — install
!curl -fsSL https://ollama.com/install.sh | sh
!pip -q install pyngrok
```

```python
# Colab cell 2 — start Ollama
import subprocess, time, os, requests
from pyngrok import ngrok

os.environ["OLLAMA_HOST"] = "0.0.0.0:11434"
subprocess.Popen(["ollama", "serve"])
time.sleep(5)
r = requests.get("http://127.0.0.1:11434/api/tags", timeout=10)
r.raise_for_status()
print("Ollama ready")
```

### 3. 拉模型並驗證

```python
# Colab cell 3 — pull model (example: small model for T4)
!ollama pull qwen2.5:7b-instruct
!ollama list
```

模型選擇依 GPU：

| GPU | 建議模型起點 | 備註 |
|---|---|---|
| T4 16GB | 7B/8B quantized | 先用小模型驗證流程 |
| L4 24GB | 7B-14B quantized | 視 VRAM 調整 |
| A100 40GB | 更大模型 | 注意 Colab 配額/成本 |

### 4. 開 Tunnel 並取得公開 endpoint

**ngrok（簡單，免費版 URL 會輪換）：**

```python
# Colab cell 4 — ngrok tunnel
from pyngrok import ngrok
import os

NGROK_AUTHTOKEN = os.environ.get("NGROK_AUTHTOKEN") or userdata.get("NGROK_AUTHTOKEN")
assert NGROK_AUTHTOKEN, "Set NGROK_AUTHTOKEN in Colab Secrets or env"
ngrok.set_auth_token(NGROK_AUTHTOKEN)
tunnel = ngrok.connect(11434, "http")
public_url = tunnel.public_url
print("PUBLIC_URL=", public_url)
```

**Cloudflare named tunnel（需自有 domain/token，較穩定）：**

```bash
# Colab shell/cell
cloudflared tunnel --url http://127.0.0.1:11434
```

把 `PUBLIC_URL` 記下來；不要 commit。免費 ngrok URL 每次重啟會變。

### 5. 在其它主機建立連線設定

在本機建立 `colab-llm.env`（chmod 600，不入 repo）：

```bash
# colab-llm.env — DO NOT COMMIT
COLAB_LLM_BASE_URL=https://xxxx-xx-xx.ngrok-free.app
COLAB_LLM_PROVIDER=ollama
COLAB_LLM_MODEL=qwen2.5:7b-instruct
COLAB_LLM_TIMEOUT=120
# Optional: if you fronted with auth proxy
# COLAB_LLM_API_KEY=...
```

載入：

```bash
set -a; source ./colab-llm.env; set +a
```

### 6. 健康檢查

```bash
curl -fsS "$COLAB_LLM_BASE_URL/api/tags" | head
```

OpenAI-compatible 代理則檢查：

```bash
curl -fsS "$COLAB_LLM_BASE_URL/v1/models" | head
```

### 7. 指派推論任務

**Ollama native API：**

```bash
curl -fsS "$COLAB_LLM_BASE_URL/api/generate" \
  -H "Content-Type: application/json" \
  -d "{
    \"model\": \"$COLAB_LLM_MODEL\",
    \"prompt\": \"用繁體中文摘要：Colab LLM worker 已連線。\",
    \"stream\": false
  }"
```

**OpenAI-compatible client（若用 LiteLLM/vLLM/OpenWebUI 代理）：**

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url=os.environ["COLAB_LLM_BASE_URL"].rstrip("/") + "/v1",
    api_key=os.environ.get("COLAB_LLM_API_KEY", "colab-local"),
)
resp = client.chat.completions.create(
    model=os.environ["COLAB_LLM_MODEL"],
    messages=[{"role": "user", "content": "用繁體中文回覆：連線成功"}],
    timeout=float(os.environ.get("COLAB_LLM_TIMEOUT", "120")),
)
print(resp.choices[0].message.content)
```

### 8. 任務指派封裝（可攜腳本模式）

最小可攜介面：讀 `colab-llm.env`，做 health check，再送 prompt。

```bash
#!/usr/bin/env bash
set -euo pipefail
ENV_FILE="${1:-./colab-llm.env}"
PROMPT="${2:?usage: assign-colab-task.sh <env> <prompt>}"
set -a; source "$ENV_FILE"; set +a

curl -fsS "$COLAB_LLM_BASE_URL/api/tags" >/dev/null
curl -fsS "$COLAB_LLM_BASE_URL/api/generate" \
  -H "Content-Type: application/json" \
  -d "$(python3 - <<'PY' "$COLAB_LLM_MODEL" "$PROMPT"
import json,sys
print(json.dumps({"model":sys.argv[1],"prompt":sys.argv[2],"stream":False}))
PY
)"
```

## Verification Checklist

- [ ] Colab runtime 是 GPU，`nvidia-smi` 可見顯卡
- [ ] `ollama serve` 啟動且 `/api/tags` 回 200
- [ ] 模型已 pull，`ollama list` 可見
- [ ] Tunnel URL 可從本機存取
- [ ] 本機 `colab-llm.env` 已建立且權限 600
- [ ] 健康檢查通過
- [ ] 最小推論請求回傳非空結果

## Common Mistakes

| 錯誤 | 後果 | 修正 |
|---|---|---|
| 把 ngrok token 寫進 notebook/repo | 憑證洩漏 | 用 Colab Secrets 或 env var；不要 commit |
| 沒做健康檢查就送任務 | 失敗原因不明 | 先打 `/api/tags` 或 `/v1/models` |
| 用太大的模型塞 T4 | OOM / 超慢 | 先從 7B quantized 起步 |
| 把免費 ngrok URL 當永久 endpoint | 重啟後失效 | 每次重連更新 `colab-llm.env` |
| Colab idle 被回收還以為服務掛了 | 誤判 | 檢查 Colab runtime 狀態；必要時重跑啟動 cell |
| 送敏感資料到公開 tunnel | 資料外洩風險 | 加 auth proxy/限制來源；敏感資料不要上 Colab |

## Security Notes

- Tunnel 公開 URL 等同暴露服務入口；至少用隨機 URL、短時有效、必要時 basic auth。
- 不要在 notebook 輸出中印出 token。
- `colab-llm.env` 放本機，加入 `.gitignore`。
- Colab 不是受控私有基礎設施；不要部署機密模型權重或敏感資料。

## Handoff / Portable Config

交給其它主機時，只交：

1. `colab-llm.env.example`（無秘密值）
2. 本 skill
3. 當前有效 `PUBLIC_URL` 的更新方式（由 Colab notebook 擁有者提供）

`colab-llm.env.example`：

```bash
COLAB_LLM_BASE_URL=https://replace-me.example
COLAB_LLM_PROVIDER=ollama
COLAB_LLM_MODEL=qwen2.5:7b-instruct
COLAB_LLM_TIMEOUT=120
# COLAB_LLM_API_KEY=
```

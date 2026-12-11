---
name: muse-bridge
description: Use when 要在 OpenCode 與 Muse Code（`muse` CLI）之間互相調用、設定 muse 使用 OpenCode provider、排查 muse 連線錯誤（401/400/429、Model is unavailable、FreeUsageLimitError、Meta bearer withheld）、或選用 muse 模型：muse-oc, endpoint_transport, META_API_KEY, muse-ember, muse-spark, muse-wonder, opencode gateway, inference/openai/v1。Use when a task needs Muse as a coding agent from an OpenCode session or OpenCode models inside Muse.
---

# muse-bridge（OpenCode ↔ Muse 互呼）

## Overview
在 OpenCode 與 Muse Code（Meta 的終端編碼代理人，指令 `muse`）之間建立雙向橋接。核心原則：兩者都是「代理人」而非模型 API，不能互當 provider；可行的接法是 **(1) 模型層**（OpenCode 原生內建 muse 模型）與 **(2) 呼叫層**（`muse-oc` 包裝 + shell 互呼）。

## When to Use
- 要讓 Muse Code 使用 OpenCode 的模型（OpenCode Zen gateway）
- 要從 OpenCode session 呼叫 Muse Code（`muse-oc exec`）
- Muse 連線錯誤排查：`401 authentication_error`、`400 Model is unavailable`、`429 FreeUsageLimitError`、`Meta bearer withheld`
- 選擇 muse 模型（哪個 id 在 gateway 真的可用）

**Not for:** 把 Muse 當成 OpenCode 的 model provider（Muse 不是 OpenAI 相容伺服器）；把 OpenCode 當成 Muse 的 provider 設定（Muse 的 auth 只認 meta，靠 base_url override 達成）。

## Quick Reference

| 項目 | 值 |
|---|---|
| Muse 執行檔 | `~/.local/bin/muse`（launcher）→ `muse-bin-<版本>` |
| OpenCode 包裝 | `~/.local/bin/muse-oc`（本技能提供） |
| Muse settings | `~/.config/muse/settings.json`（備份：`settings.json.bak-20261210`） |
| Muse 憑證 | `~/.config/muse/auth.json`（meta OAuth，勿覆寫） |
| OpenCode gateway | `https://opencode.ai/inference/openai/v1`（OpenAI 相容） |
| OpenCode token 來源 | `opencode auth export` → `value.access`（不落地） |
| OpenCode 內建 muse 模型 | `opencode/muse-*`、`opencode-go/muse-*`（`opencode models` 查） |

### 模型可用性（2026-12-10 實測）
| 模型 | Gateway 狀態 |
|---|---|
| `muse-ember-1.0`、`muse-wonder-1.0` | ✅ 可用（付費） |
| `muse-ember-1.1-free` | ⚠️ 免費款，額度用完時 HTTP 429 |
| `muse-ember-1.1`（無 -free） | ❌ 400 Model is unavailable |
| `muse-spark-1.3`、`muse-spark-1.3-contributor`、`muse-spark-1.2`、`muse-spark-1.2-contributor` | ❌ 400 Model is unavailable |

## Procedure

### A. Muse Code 使用 OpenCode 模型
1. `settings.json`：
   ```json
   {
     "schema_version": 1,
     "provider": "meta",
     "model": "muse-ember-1.0",
     "endpoint_transport": {
       "base_url": "https://opencode.ai/inference/openai/v1",
       "auth": "bearer"
     }
   }
   ```
   - 只給 `--base-url` 旗標不夠：Muse 會拒絕送 bearer（「Meta bearer withheld」），必須寫在 settings 的 `endpoint_transport` 並釘住 `auth="bearer"`。
2. 取得 OpenCode token（官方介面，勿直接挖資料庫 - DB 內是 JSON 字串，整段當 bearer 會 401）：
   ```bash
   tok=$(opencode auth export 2>/dev/null | python3 -c "import json,sys; d=json.load(sys.stdin); print([e['value']['access'] for e in d if e['integrationID']=='opencode'][0])")
   ```
3. 執行：`printf '%s' "$tok" | muse exec --api-key-stdin --model muse-ember-1.0 '問題'`
   或直接用包裝：`muse-oc exec '問題'`、`muse-oc`（TUI）。
4. 驗證端點：`muse-oc exec --list-models`；或 `curl https://opencode.ai/inference/openai/v1/models -H "Authorization: Bearer $tok"`。

### B. 從 OpenCode 呼叫 Muse Code
- 在 session 內以 shell 執行 `muse-oc exec '<任務>'`（需要 headless）或 `muse-oc exec --yolo '<任務>'`（工作區工具）。
- 需要互動 TUI 時另開終端執行 `muse-oc`。

### C. OpenCode 直接使用 Muse 模型（原生）
- 不需要任何橋接：OpenCode 模型目錄本來就有 `opencode/muse-*`、`opencode-go/muse-*`，在 OpenCode 選模型即可。
- 查詢：`opencode models | grep -i muse`。

### D. Muse Code 使用本機 ollama 模型（免費，備援路線）
> Muse 內建 `local` provider 只支援 Glimmer 30B（17 GB GGUF，HuggingFace 下載）→ 15 GB RAM／無 GPU 的機器不實用。改用 `endpoint_transport` 指向 ollama。

1. 安裝與啟動 ollama（Arch）：
   ```bash
   sudo pacman -S ollama
   sudo systemctl enable --now ollama
   ```
   服務以 `ollama` 使用者執行，模型在 `/var/lib/ollama`（`OLLAMA_MODELS`）。
2. 下載模型（網路不穩時可重跑，ollama 自動續傳）：
   ```bash
   ollama pull qwen2.5-coder:1.5b
   ```
3. **加大 context**：ollama 預設 4096 tokens，但 Muse 的系統提示約 24k tokens，會在送出前就被 400 拒絕。設 systemd drop-in：
   ```bash
   sudo mkdir -p /etc/systemd/system/ollama.service.d
   printf '[Service]\nEnvironment="OLLAMA_CONTEXT_LENGTH=32768"\n' | sudo tee /etc/systemd/system/ollama.service.d/context.conf
   sudo systemctl daemon-reload && sudo systemctl restart ollama
   ```
4. `settings.json` 的 `endpoint_transport.base_url` 改為 `http://127.0.0.1:11434/v1`（auth 保持 bearer；ollama 不驗證 key，任意非空值即可）。
5. 執行：`printf 'ollama' | muse exec --api-key-stdin --model qwen2.5-coder:1.5b '問題'`
- CPU 推論處理 24k tokens 提示需要數分鐘；1.5B 模型在 8 核 CPU 上可用但較慢。
- 若要切回 OpenCode gateway：把 `base_url` 改回 `https://opencode.ai/inference/openai/v1` 並用 `muse-oc`。

## Verification
- `muse-oc exec 'Reply with exactly: OK'` → 回覆 `OK`。
- `muse-oc exec --yolo 'Read <file> and reply with its second line.'` → 工具呼叫正常。
- `opencode models | grep -i muse` → 列出原生 muse 模型。

## 執行時間上限與 work-around
Muse 有內部上限：**首個模型事件 300 秒**內未回應即重試（`no first model event within 300000ms`），重試次數有限。長任務或慢速本機模型容易觸頂。

| 對策 | 做法 |
|---|---|
| 縮小提示（最有效） | `--preset empty`（實測提示 24.4k → 約 4.6k tokens）、`--no-foreign-personal-context`、`--disable-web-tools`、`--disable-reminders` |
| 續跑 | 固定 `--session-id <UUID>` 分段 exec；TUI 用 `muse resume --last`／`muse resume <UUID>`；**勿用 `--no-session-log`**（resume 依賴 session log） |
| 背景化 | `tmux new -d -s muse '...'`、`systemd-run --user --unit=muse-job ...`，或 harness 的 `automation` 排程 |
| 降低單次工作量 | `--max-model-steps N`、`--max-tool-output-bytes N`、換更小模型 |
| 換 provider | 本機 ollama（無 provider 時限）、OpenCode gateway（`muse-oc`） |
| 保存 | `muse export --last --out <file>.json`（可 `--redacted`）、`muse sessions --json` |
| 實驗性恢復 | `MUSE_EXPERIMENTAL_RESUME_AUTO_RECOVER`、`MUSE_EXPERIMENTAL_DAMAGED_LOG_RESUME`（先小規模驗證） |

## 本機最小模型選型
- 前提：Muse 提示（預設 preset）約 24.4k tokens → 模型 context 需 ≥ 32k。
- 可用最小（純對話）：`gemma3:270m`（291 MB，32k）＋ `--preset empty`（提示約 4.6k）**實測回覆 OK**；但預設（含工具）模式會被 gateway 拒絕：`does not support tools`。
- 含工具／編碼代理：`qwen2.5-coder:1.5b`（986 MB，支援 tools）；但 8 核 CPU 上含工具的提示實測仍觸 **300 秒首事件上限**（`no first model event within 300000ms`）→ 工具模式需 GPU 或更快的硬體。
- 不適用：`smollm2:135m/360m`（8k context，塞不下 Muse 提示）。
- FreeLLMAPI（`http://127.0.0.1:3001/v1`）是雲端免費 provider 聚合器，不是本機模型；其目錄中的超小模型（如 `pythia-70m`）只是雲端端點。

## Common Mistakes
- **401 Invalid credential**：把 OpenCode DB 裡的整段 JSON 當 bearer。要用 `auth export` 的 `value.access`。
- **400 Model is unavailable**：選到 gateway 未供應的 id（尤其 `muse-spark-*`、無 `-free` 的 `muse-ember-1.1`）。
- **429 FreeUsageLimitError**：免費額度用完；Muse 會 60 秒退避重試 10 次。換付費模型或等額度重置。
- **Meta bearer withheld**：base_url 沒有寫進 settings `endpoint_transport`（旗標不算數）。
- **直接跑 `muse`**：settings 是全域的，會把請求導到 OpenCode 端點卻帶 Meta 金鑰 → 一律用 `muse-oc`。
- **token 過期**（約 2027-01-07）：重新登入 OpenCode；`muse-oc` 每次執行會自動取新 token。

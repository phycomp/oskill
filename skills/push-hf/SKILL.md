---
name: push-hf
description: Use when deploying to Hugging Face Spaces — hf CLI setup, Space creation/upload, build troubleshooting, and limitations (free tier cannot run Streamlit). Triggers on "Hugging Face", "HF Spaces", "huggingface deploy", "hf.space", "hf upload", or when the user wants to deploy to Hugging Face.
---

# Push HF — Hugging Face Spaces 部署技能

HF Spaces 用 Python SDK 跑真正的伺服器，是 Streamlit Cloud 之外的公開站選項。

## When to Use

- 部署到 Hugging Face Spaces
- hf CLI 設定與使用
- Space 建立/上傳/除錯
- 免費層限制與繞法

## Prerequisites

- `pip install -U huggingface_hub`（提供 `hf` CLI）
- `hf auth login`（token 需 write 權限：https://huggingface.co/settings/tokens）
- HF CLI 路徑：`/usr/sbin/hf`（huggingface_hub 1.x）

## 基本流程

```bash
pip install -U huggingface_hub
hf auth login
bash scripts/push_hf_space.sh [space名稱] [--private] [--wait] [--dry-run]
```

## 腳本行為

1. `whoami` — 驗證登入
2. 打包 staging（`app.py` `src/` `data/` `assets/` `streamlit_stl/` `requirements.txt` `.streamlit/`；**不含** `tests/ docs/ scripts/ __pycache__/ __init__.py`）
3. 產生帶 frontmatter（`sdk: streamlit`、`sdk_version`、`app_file: app.py`）的 `README.md`
4. `hf upload --type space`（repo 不存在會自動建立）
5. 印出 Space 頁面與執行網址

## 執行網址格式

`https://<owner>-<space>.hf.space`（owner/space 一律小寫、底線轉連字號）

## 驗證

```bash
curl -s -o /dev/null -w "%{http_code}" https://<owner>-<space>.hf.space/_stcore/health
# 應為 200（首次 build 需數分鐘）
```

- `--wait` 會 `hf spaces wait` + 輪詢 health
- 失敗排查：`hf spaces logs <owner>/<space>`（BUILD_ERROR/RUNTIME_ERROR）
- `hf spaces info` 看 stage；`hf spaces restart` 重啟

## 純驗證打包

```bash
bash scripts/push_hf_space.sh [space名稱] --dry-run   # 無需登入
# 可 cd /tmp/opencode/hf-space && streamlit run app.py 先本機確認
```

## ⚠️ 免費層硬限制（2026-11-12 實測）

- `/api/repos/create` 的 `sdk` 只接受 `gradio|docker|static`；傳 `streamlit` → **HTTP 400**
- 傳 `docker`（或任何非 static）→ **HTTP 402**：Static Spaces 免費，Gradio/Docker on cpu-basic 需 PRO
- 繞法（先 `sdk=static` 建 repo、再上傳含 `sdk: streamlit` 的 README）**能寫入 card_data**，但 runtime 停在 `PAUSED`，`errorMessage: Quota exceeded`
- **結論：免費帳號無法運行 Streamlit Space**
  - 要嘛升 PRO（升級後 `hf spaces restart` 即可上線）
  - 要嘛改用 Streamlit Cloud（免費、互動網站）＋ Kaggle Dataset（資料層）
- 免費 Static Space 仍可用 → 適合放「文檔鏡像」（純 HTML），但**跑不了 Streamlit**

## 常見問題

- **HF Spaces build 失敗**：`hf spaces logs` 看日誌；常見為 requirements.txt 缺依賴、README.md frontmatter sdk_version 過舊、上傳路徑不對（`app_file` 必須是相對路徑 `app.py`）
- **HF `hf.space` 打不開**：部分網路環境封鎖 `hf.space`（不影響 `huggingface.co`）；先用 curl 確認服務端
- **Large file**：>100MB 檔案需 Git LFS

## References

- `push-streamlit` skill — 完整推送流程（含 GitHub/Kaggle/HF）
- `scripts/push_hf_space.sh` — HF Space 部署腳本
- `scripts/push_hf_static.sh` — HF Static Space 部署腳本

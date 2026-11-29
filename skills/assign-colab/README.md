# assign-colab

將 Google Colab 當成臨時 LLM worker：部署 Ollama/LLM runtime、開 tunnel、從其它主機指派推論任務。

## 內容

- `SKILL.md` — Colab 部署、tunnel、連線設定、任務指派流程

## 使用時機

- 「連線到 Colab」「在 Colab 部署 LLM」「assign-colab」「Colab Ollama/ngrok」

## 安全

- 不提交 `NGROK_AUTHTOKEN`、API key、token
- `colab-llm.env` 僅放本機，`chmod 600`

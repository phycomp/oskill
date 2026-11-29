#!/usr/bin/env bash
set -euo pipefail

ENV_FILE="${1:-./colab-llm.env}"
PROMPT="${2:-}"
if [[ -z "$PROMPT" ]]; then
  echo "usage: $0 <env-file> <prompt>" >&2
  exit 2
fi
if [[ ! -f "$ENV_FILE" ]]; then
  echo "env file not found: $ENV_FILE" >&2
  exit 2
fi

# shellcheck disable=SC1090
set -a; source "$ENV_FILE"; set +a

: "${COLAB_LLM_BASE_URL:?COLAB_LLM_BASE_URL required}"
: "${COLAB_LLM_MODEL:?COLAB_LLM_MODEL required}"
COLAB_LLM_TIMEOUT="${COLAB_LLM_TIMEOUT:-120}"

curl -fsS --max-time "$COLAB_LLM_TIMEOUT" "$COLAB_LLM_BASE_URL/api/tags" >/dev/null

payload=$(python3 - "$COLAB_LLM_MODEL" "$PROMPT" <<'PY'
import json, sys
print(json.dumps({"model": sys.argv[1], "prompt": sys.argv[2], "stream": False}, ensure_ascii=False))
PY
)

curl -fsS --max-time "$COLAB_LLM_TIMEOUT" "$COLAB_LLM_BASE_URL/api/generate" \
  -H "Content-Type: application/json" \
  -d "$payload"

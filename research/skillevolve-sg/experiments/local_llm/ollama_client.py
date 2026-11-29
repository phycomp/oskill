"""Minimal Ollama HTTP client. Standard library only.

No API key needed: the endpoint is local. The model used here (qwen2.5:3b on
CPU) is NOT comparable to the paper's frozen Gemma-4 31B — numbers from this
harness are mechanism evidence on a self-built set, never benchmark results.
"""

from __future__ import annotations

import json
import os
import urllib.request

BASE_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
DEFAULT_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:3b")


def available() -> bool:
    try:
        with urllib.request.urlopen(f"{BASE_URL}/api/tags", timeout=3) as r:
            return bool(json.loads(r.read()).get("models"))
    except Exception:
        return False


def generate(
    prompt: str,
    *,
    model: str = DEFAULT_MODEL,
    seed: int | None = None,
    num_predict: int = 48,
    temperature: float = 0.0,
    timeout: int = 180,
) -> str:
    options: dict[str, object] = {"temperature": temperature, "num_predict": num_predict}
    if seed is not None:
        options["seed"] = seed
    body = json.dumps({
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": options,
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{BASE_URL}/api/generate",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        payload = json.loads(r.read())
    return str(payload.get("response", ""))


def mock_generate(prompt: str, *, seed: int | None = None, **kwargs) -> str:
    """Deterministic stand-in used by --dry-run; never counted as real data."""
    if "只輸出最終答案" in prompt and "問題：" in prompt:
        question = prompt.split("問題：", 1)[1].split("\n", 1)[0]
        if "+" in question:
            a, b = question.replace("?", "").split("+")
            try:
                return str(int(a.strip()) + int(b.strip()))
            except ValueError:
                return "0"
        return "42"
    return "回答時只輸出最終答案，不要解釋。"

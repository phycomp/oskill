"""Deterministic scoring of a task skill with a REAL local model.

The model answer is normalized (last non-empty line, strip trailing punctuation)
then compared by exact match. No LLM judge enters U / ΔU.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable

Gen = Callable[..., str]


def load_dataset(path: str | Path | None = None) -> list[dict[str, Any]]:
    p = Path(path) if path else Path(__file__).resolve().parent / "dataset.json"
    payload = json.loads(p.read_text(encoding="utf-8"))
    return list(payload["cases"])


def normalize(text: str) -> str:
    lines = [line.strip() for line in (text or "").splitlines() if line.strip()]
    if not lines:
        return ""
    return lines[-1].strip("。.,，！!？? 　").casefold()


def matches(response: str, expected: str) -> bool:
    return normalize(response) == normalize(expected)


def measure_skill(
    skill: str,
    cases: list[dict[str, Any]],
    generate: Gen,
    *,
    seed: int = 0,
    num_predict: int = 32,
) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for i, case in enumerate(cases):
        prompt = f"{skill}\n\n問題：{case['question']}\n只輸出最終答案。"
        response = generate(prompt, seed=seed + i, num_predict=num_predict)
        rows.append({
            "case_id": case["case_id"],
            "layer": case["layer"],
            "expected": case["answer"],
            "response": response.strip(),
            "pass": matches(response, case["answer"]),
        })
    passed = sum(int(r["pass"]) for r in rows)
    layers: dict[str, dict[str, int]] = {}
    for row in rows:
        bucket = layers.setdefault(row["layer"], {"pass": 0, "total": 0})
        bucket["total"] += 1
        bucket["pass"] += int(row["pass"])
    return {
        "U": round(passed / len(rows), 6) if rows else 0.0,
        "passed": passed,
        "total": len(rows),
        "layers": {k: round(v["pass"] / v["total"], 6) for k, v in sorted(layers.items())},
        "rows": rows,
    }


def evolve_skill(
    skill: str,
    worst: dict[str, Any],
    generate: Gen,
    *,
    seed: int,
    inspirations: list[str] | None = None,
    num_predict: int = 96,
) -> str:
    extra = ""
    if inspirations:
        extra = "\n其它分支的失敗經驗（只可借鏡，勿複製）：\n" + "\n".join(
            f"- {s}" for s in inspirations
        )
    prompt = (
        f"目前的操作說明：{skill}\n\n"
        f"它在這個例子上失敗：問題：{worst['question']}\n"
        f"正確答案：{worst['answer']}\n模型回答：{worst['response']}\n"
        f"{extra}\n\n"
        "請寫出改進後的操作說明：一段話、不超過 60 字，只描述模型該怎麼回答。"
        "不要解釋你的改動，不要加標題。"
    )
    return generate(prompt, seed=seed, num_predict=num_predict).strip()

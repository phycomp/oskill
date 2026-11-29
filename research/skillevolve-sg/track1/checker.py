"""Deterministic checker for track-1 skill iteration (U / ΔU).

Contract (shared by both tracks, see plan line 13):
  U     = pass rate on a FIXED, STRATIFIED validation case set.
  ΔU    = child_U - parent_U on that same validation set.
  judge = emits diagnostic tags only; it never enters U or ΔU.

Two disjoint batches are required by §3.4:
  diagnosis batch -> pick the single worst case (high signal, hedged per case)
  validation batch -> compute ΔU (independent, decides keep/discard)

Assertion kinds (all deterministic, no LLM):
  contains       {"kind":"contains","text":"..."}
  not_contains   {"kind":"not_contains","text":"..."}
  exact          {"kind":"exact","text":"..."}      # whole response, stripped
  regex          {"kind":"regex","pattern":"..."}
  all_of         {"kind":"all_of","items":[...]}
  any_of         {"kind":"any_of","items":[...]}
  min_hits       {"kind":"min_hits","patterns":[...],"n":2}
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


@dataclass(frozen=True)
class Case:
    case_id: str
    layer: str
    prompt: str
    assertions: list[dict[str, Any]]

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "Case":
        missing = {"case_id", "layer", "prompt", "assertions"} - set(raw)
        if missing:
            raise ValueError(f"case missing fields: {sorted(missing)}")
        return cls(
            case_id=str(raw["case_id"]),
            layer=str(raw["layer"]),
            prompt=str(raw["prompt"]),
            assertions=list(raw["assertions"]),
        )


def load_cases(path: str | Path) -> list[Case]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(payload, dict):
        payload = payload.get("cases", [])
    cases = [Case.from_dict(raw) for raw in payload]
    ids = [c.case_id for c in cases]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate case_id in case set")
    return cases


def check_assertion(assertion: dict[str, Any], response: str) -> bool:
    kind = assertion.get("kind")
    text = response or ""
    lowered = text.casefold()

    if kind == "contains":
        return assertion["text"].casefold() in lowered
    if kind == "not_contains":
        return assertion["text"].casefold() not in lowered
    if kind == "exact":
        return text.strip().casefold() == assertion["text"].casefold()
    if kind == "regex":
        return re.search(assertion["pattern"], text, re.IGNORECASE | re.DOTALL) is not None
    if kind == "all_of":
        return all(check_assertion(a, text) for a in assertion["items"])
    if kind == "any_of":
        return any(check_assertion(a, text) for a in assertion["items"])
    if kind == "min_hits":
        hits = sum(
            1
            for p in assertion["patterns"]
            if re.search(p, text, re.IGNORECASE | re.DOTALL) is not None
        )
        return hits >= int(assertion["n"])
    raise ValueError(f"unknown assertion kind: {kind!r}")


def check_case(case: Case, response: str) -> dict[str, Any]:
    results = [check_assertion(a, response) for a in case.assertions]
    return {
        "case_id": case.case_id,
        "layer": case.layer,
        "pass": all(results),
        "assertions": results,
    }


def score_batch(cases: Iterable[Case], responses: dict[str, str]) -> dict[str, Any]:
    """U = passing cases / total cases; also reports per-layer pass rate.

    A case with no recorded response counts as FAIL (missing != skipped).
    """
    rows = [check_case(c, responses.get(c.case_id, "")) for c in cases]
    if not rows:
        raise ValueError("empty case set: U undefined")
    by_layer: dict[str, dict[str, int]] = {}
    for row in rows:
        bucket = by_layer.setdefault(row["layer"], {"pass": 0, "total": 0})
        bucket["total"] += 1
        bucket["pass"] += int(row["pass"])
    passed = sum(int(r["pass"]) for r in rows)
    return {
        "U": round(passed / len(rows), 6),
        "passed": passed,
        "total": len(rows),
        "layers": {
            layer: round(v["pass"] / v["total"], 6) for layer, v in sorted(by_layer.items())
        },
        "details": rows,
    }


def load_responses(path: str | Path) -> dict[str, str]:
    """Responses JSON/JSONL: [{"case_id":..., "response":...}, ...]."""
    text = Path(path).read_text(encoding="utf-8").strip()
    items: list[dict[str, Any]]
    if text.startswith("["):
        items = json.loads(text)
    else:
        items = [json.loads(line) for line in text.splitlines() if line.strip()]
    out: dict[str, str] = {}
    for item in items:
        cid = str(item["case_id"])
        if cid in out:
            raise ValueError(f"duplicate response for case_id {cid}")
        out[cid] = str(item.get("response", ""))
    return out


def delta_u(parent_u: float, child_u: float) -> float:
    return round(child_u - parent_u, 6)


def main() -> None:
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cases")
    ap.add_argument("responses")
    args = ap.parse_args()
    print(json.dumps(score_batch(load_cases(args.cases), load_responses(args.responses)),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

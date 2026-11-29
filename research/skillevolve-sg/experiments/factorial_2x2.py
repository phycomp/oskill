"""2×2 factorial design for the Single-Level confound (task T2.7).

The paper's Single-Level baseline changed TWO knobs at once: cross-branch
sharing off AND K_max capped at 1. To attribute gains cleanly, cross them:

                 K_max = 1      K_max = normal
  cross ON       A              B
  cross OFF      C (= paper)    D

Only C vs D isolates cross-branch; only A vs C isolates K_max at low budget;
A vs B isolates K_max at full budget. Without API keys, this script emits the
design matrix and checker contract, not numbers.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from itertools import product
from pathlib import Path

from main import MockConfig


@dataclass(frozen=True)
class Condition:
    name: str
    cross_branch: bool
    k_max: int | None
    changed_knob: str


def design_matrix() -> list[Condition]:
    return [
        Condition("A", True, 1, "both at constrained budget"),
        Condition("B", True, None, "K_max only (cross ON)"),
        Condition("C", False, 1, "both constrained (= paper Single-Level)"),
        Condition("D", False, None, "cross-branch only (K_max normal)"),
    ]


def contrasts() -> dict[str, tuple[str, str, str]]:
    """(comparison, what it isolates) keyed by contrast name."""
    return {
        "cross_at_low_budget": ("C", "D", "cross-branch sharing"),
        "cross_at_full_budget": ("A", "B", "cross-branch sharing"),
        "budget_when_cross_on": ("A", "B", "K_max budget"),
        "budget_when_cross_off": ("C", "D", "K_max budget"),
        "paper_vs_full": ("C", "B", "both knobs (confounded — do not attribute)"),
    }


def to_config(condition: Condition, **overrides) -> MockConfig:
    fields = asdict(condition)
    kwargs = {
        "cross_branch": fields["cross_branch"],
        "k_max": fields["k_max"],
    }
    kwargs.update(overrides)
    return MockConfig(**kwargs)


def emit_design(path: Path) -> None:
    payload = {
        "note": (
            "Design matrix only. No API key available; numbers intentionally "
            "left empty rather than fabricated."
        ),
        "conditions": [asdict(c) for c in design_matrix()],
        "contrasts": {
            name: {
                "from": pair[0],
                "to": pair[1],
                "isolates": pair[2],
            }
            for name, pair in contrasts().items()
        },
        "metrics": {
            "U": "pass rate on fixed stratified validation set (deterministic checker)",
            "delta_U": "child_U - parent_U on the same validation set",
            "judge_role": "diagnostic tags only — never enters U or ΔU",
        },
        "seeds": "to be set when a model endpoint is available",
        "error_bars": "mean ± std across seeds; not computed without endpoint",
        "results": {},
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "design-2x2.json"
    emit_design(out)
    print(f"wrote {out}")
    for cond in design_matrix():
        cfg = to_config(cond)
        print(f"  {cond.name}: cross={cfg.cross_branch}, k_max={cfg.k_max}")

"""T2.8 · H and η sensitivity sweep on the toy prototype.

NOT a benchmark result. The paper gives only qualitative reasons for H=2 and
η=(1.0,0.5,0.25); no numeric derivation exists in public material. This sweep
produces a sensitivity table to show the knobs matter, and is deliberately
labelled as mechanism verification, never as evidence of benchmark gain.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

from frontier import Weights
from main import MockConfig, run


H_VALUES = (1, 2, 4, 8)
ETA_SETTINGS = {
    "paper_default": Weights(1.0, 0.5, 0.25),
    "pure_utility": Weights(1.0, 0.0, 0.0),
    "pure_productivity": Weights(0.0, 1.0, 0.0),
    "pure_cooling": Weights(0.0, 0.0, 1.0),
    "productivity_heavy": Weights(0.2, 1.0, 0.5),
}

STEPS = 8


def summarize(config: MockConfig) -> dict:
    started = time.perf_counter()
    dag = run(config)
    elapsed = time.perf_counter() - started
    nodes = dag.all_nodes()
    archived = [n for n in nodes if n.in_archive]
    payload = {
        "nodes": len(nodes),
        "archived": len(archived),
        "negative_kept": sum(1 for n in nodes if n.delta_U <= 0),
        "lineage_edges": dag.count_edges("lineage"),
        "inspiration_edges": dag.count_edges("inspiration"),
        "max_U": max((n.U for n in nodes), default=0.0),
        "wall_seconds_mock": round(elapsed, 6),
    }
    dag.close()
    return payload


def sweep_h() -> list[dict]:
    out = []
    for h in H_VALUES:
        row = summarize(MockConfig(steps=STEPS, h=h, k_m=2))
        row["h"] = h
        row["slow_fires"] = row["nodes"] - (STEPS + 1)  # fast children minus root
        out.append(row)
    return out


def sweep_eta() -> list[dict]:
    out = []
    for name, weights in ETA_SETTINGS.items():
        row = summarize(MockConfig(steps=STEPS, h=2, k_m=2, eta=weights))
        row["eta_setting"] = name
        row["eta"] = [weights.eta1, weights.eta2, weights.eta3]
        out.append(row)
    return out


def main() -> None:
    payload = {
        "note": (
            "Sensitivity on deterministic mock, NOT benchmark gain. "
            "The paper gives no numeric derivation for H=2 or η=(1.0,0.5,0.25). "
            "Use as design input only; recalibrate on real tasks."
        ),
        "metric_contract": {
            "U": "pass rate on fixed stratified validation set (deterministic checker)",
            "delta_U": "child_U - parent_U on the same validation set",
            "judge_role": "diagnostic tags only — never enters U or ΔU",
        },
        "h_sweep": sweep_h(),
        "eta_sweep": sweep_eta(),
    }
    out = Path(__file__).resolve().parent / "sensitivity.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {out}")
    for row in payload["h_sweep"]:
        print(f"  H={row['h']}: nodes={row['nodes']} archived={row['archived']}")
    for row in payload["eta_sweep"]:
        print(f"  η={row['eta_setting']}: nodes={row['nodes']} archived={row['archived']}")


if __name__ == "__main__":
    main()

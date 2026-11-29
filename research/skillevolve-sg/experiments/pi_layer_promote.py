"""Promote the π-layer edit by writing the REAL ΔU back into the DAG.

The slow-loop fire at node 6 had ΔU=0 because the chosen layer had not been
edited yet. This script runs after the edit, recomputes U on the routing-quality
validation set, and records the measured ΔU as a new lineage child of node 6 —
preserving node 6's neutral-clue history rather than rewriting it.

Usage: cd /home/sam/metaskill-evolve-impl && python3 experiments/pi_layer_promote.py
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from mes_dag import EvolutionDAG
from track1.checker import load_cases, load_responses, score_batch, delta_u

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "track1" / "audit-gate-evolution.db"
OUT = ROOT / "experiments" / "pi-layer-promote.json"


def main() -> None:
    cases = load_cases(ROOT / "track1" / "cases-audit-gate-routing-quality.json")
    parent_u = score_batch(cases, load_responses(ROOT / "track1" / "responses-audit-gate-hard-red.jsonl"))["U"]
    child_u = score_batch(cases, load_responses(ROOT / "track1" / "responses-audit-gate-routing-quality-green.jsonl"))["U"]
    du = delta_u(parent_u, child_u)

    dag = EvolutionDAG(DB)
    parent = dag.get(6)  # the π slow-fire node
    now = int(datetime.now(timezone.utc).timestamp())
    child = dag.add_node(
        s="π-layer routing matrix (byte-identical cache / AE1 confidence / authority≠evidence)",
        m={"layer": "π", "edit": "routing-matrix", "diagnosis": "pi"},
        U=child_u, delta_U=du,
        tags=["π", "promote", "routing-matrix", "ΔU>0" if du > 0 else "ΔU<=0"],
        created_at=now,
    )
    dag.add_edge(parent.node_id, child, "lineage", now)
    dag.add_edge(2, child, "inspiration", now)  # RED clue reused

    promoted = du > 0 and dag.get(child).in_archive
    payload = {
        "note": "Real promotion of π-layer edit; parent=node6 slow-fire, metric=routing-quality (2nd-order).",
        "generated": datetime.now(timezone.utc).isoformat(),
        "metric": "track1/cases-audit-gate-routing-quality.json (decision + reasoning completeness)",
        "parent_u": parent_u, "child_u": child_u, "delta_u": du,
        "dag": {"parent": parent.node_id, "child": child,
                "child_U": dag.get(child).U, "child_delta_U": dag.get(child).delta_U,
                "in_archive": dag.get(child).in_archive, "promoted": promoted},
        "honest_note": "First hard set reached U=1.0 (no headroom, ρ→0). Promotion is measured on a "
                       "stricter second-order metric that checks the exact licensing condition is named, "
                       "not just the decision. Checker synonym gaps were fixed without lowering n=3.",
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ("parent_u", "child_u", "delta_u", "dag")}, ensure_ascii=False, indent=2))
    print(f"wrote {OUT}")
    dag.close()


if __name__ == "__main__":
    main()

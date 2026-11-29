"""One REAL slow-loop fire driven by the audit/inspect evolution DAG.

Unlike main.py's toy checker, this uses the actual audit-gate validation cases
and the actual DAG built from the 2026-11-30 red/green/refactor run. It folds
the existing lineage into a synthetic meta-failure trace (slow_loop.fold_trace),
runs the AHME router/adaptive stop on real rho values, and records every hop —
including non-improving ones — back into the DAG as an inspiration clue.

Usage:
    cd /home/sam/metaskill-evolve-impl
    python3 experiments/audit_gate_slow_fire.py
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from adaptive_hop import (
    HopStats,
    adaptive_horizon,
    hop_efficiency,
    objective,
    optimistic_value,
    record_hop,
    should_stop,
    ucb_select,
)
from slow_loop import analyze_component, fold_trace
from track1.checker import Case, load_cases, load_responses, score_batch

# slow_loop uses ASCII component names; adaptive_hop uses Greek glyphs.
# This mapping is a real interface gap found on 2026-11-30, recorded below.
COMPONENT_TO_LAYER = {"psi": "ψ", "sigma": "σ", "alpha": "α", "pi": "π", "epsilon": "ε"}

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "track1" / "audit-gate-evolution.db"
OUT = ROOT / "experiments" / "audit-gate-slow-fire.json"


def main() -> None:
    from mes_dag import EvolutionDAG

    dag = EvolutionDAG(DB)
    cases = [c for c in load_cases(ROOT / "track1" / "cases-audit-gate.json")
             if c.layer == "validation"]
    green = load_responses(ROOT / "track1" / "responses-audit-gate-green.jsonl")
    red = load_responses(ROOT / "track1" / "responses-audit-gate-red.jsonl")

    u_parent = score_batch(cases, green)["U"]
    u_red = score_batch(cases, red)["U"]
    # fold the whole lineage (root..REFACTOR) into one trace, as spec §3.5
    window = dag.all_nodes()
    p_hat = sum(max(0.0, n.delta_U) for n in window) / max(1, len(window))
    trace = fold_trace(window, p_hat)
    target, used_fallback = analyze_component(trace, cursor=0)

    stats = HopStats()
    rewards: list[float] = []
    # observe one real hop: RED -> GREEN, rho normalized by headroom
    rho = hop_efficiency(delta_u=u_parent - u_red, u=u_red)
    mapped_layer = COMPONENT_TO_LAYER.get(target, target)
    diagnosis = trace.diagnoses[0] if trace.diagnoses else "null"
    stats.observe(
        layer=mapped_layer,
        diagnosis=COMPONENT_TO_LAYER.get(diagnosis, diagnosis),
        rho=rho,
    )
    rewards.append(rho)

    chosen, scores = ucb_select(stats, t=len(rewards) - 1)
    v = optimistic_value(stats, t=len(rewards) - 1)
    stop = should_stop(
        u=u_parent, t=len(rewards), v=v, hop=len(rewards), budget=6,
        cost=1.0, cost_budget=6.0, lam=0.05, eps_u=0.02,
    )
    horizon = adaptive_horizon(v, h0=3.0, h_min=1, h_max=6)

    now = int(datetime.now(timezone.utc).timestamp())
    parent_id = max(n.node_id for n in window)
    new_id = record_hop(
        dag, parent=parent_id, layer=chosen,
        u_before=u_parent, u_after=u_parent,  # no edited skill yet -> ΔU=0, kept as clue
        trace=[f"folded:{len(window)}nodes", f"target:{target}"], created_at=now,
    )
    # the failure/neutral node is deliberately an inspiration source for later use
    dag.add_edge(2, new_id, "inspiration", now)

    payload = {
        "note": "REAL slow-loop fire on audit/inspect lineage; mock router params, real U/ΔU and DAG.",
        "generated": datetime.now(timezone.utc).isoformat(),
        "u_red": u_red,
        "u_green": u_parent,
        "delta_u": u_parent - u_red,
        "rho": rho,
        "p_hat": p_hat,
        "trace": {"tags": list(trace.tags), "diagnoses": list(trace.diagnoses),
                  "outcomes": list(trace.outcomes), "rendered": trace.render()},
        "diagnosis": {"component": target, "mapped_layer": mapped_layer,
                      "used_fallback": used_fallback,
                      "interface_gap": "slow_loop emits ASCII pi; adaptive_hop expects π — "
                                       "mapped explicitly; unify in a future refactor"},
        "ucb": {"chosen_layer": chosen, "scores": scores, "V": v},
        "stop": {"reason": stop, "adaptive_horizon": horizon,
                 "objective_J": objective(rewards, gamma=1.0)},
        "dag": {"parent": parent_id, "new_node": new_id,
                "delta_U": dag.get(new_id).delta_U, "in_archive": dag.get(new_id).in_archive},
        "honest_note": "ΔU=0 because the chosen layer has not been edited into a new skill yet; "
                       "per spec a neutral hop stays in G as a clue, never promotes on its own.",
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ("u_red", "u_green", "delta_u", "rho", "diagnosis", "ucb", "stop", "dag")},
                     ensure_ascii=False, indent=2))
    print(f"wrote {OUT}")
    dag.close()


if __name__ == "__main__":
    main()

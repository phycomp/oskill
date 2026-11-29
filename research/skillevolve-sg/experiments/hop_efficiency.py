"""AHME vs fixed-π₀ baseline on a deterministic mock (spec §6.3, §5.9).

NOT a benchmark. No real model, no paper score reproduction. All numbers are
from a synthetic oracle over the shared U/ΔU contract; hyperparameters are
this study's extension, not derived from the source paper.

Run: python3 experiments/hop_efficiency.py
Out: experiments/hop_efficiency.json
"""

from __future__ import annotations

import json
import math
import random
import statistics
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from adaptive_hop import (  # noqa: E402
    LAYERS,
    HopStats,
    hop_efficiency,
    k_delta,
    objective,
    optimistic_value,
    record_hop,
    should_stop,
    ucb_select,
)
from mes_dag import EvolutionDAG  # noqa: E402

U0 = 0.5
U_MAX = 0.95
REQUIRED_PER_STAGE = 2
STAGES = 3
TARGET_DELTA = 0.05


@dataclass(frozen=True)
class Config:
    beta: float = 1.2
    lam: float = 0.05
    w0: float = 0.25
    eps: float = 1e-6
    eps_u: float = 0.02
    gamma: float = 1.0
    budget: int = 12
    cost_limit: float = 100.0
    p_diag: float = 0.8
    warmup: int = 6
    seeds: int = 40


def _stage_of(progress: list[int]) -> int:
    for i, count in enumerate(progress):
        if count < REQUIRED_PER_STAGE:
            return i
    return STAGES - 1


def _u_of(progress: list[int]) -> float:
    done = sum(min(p, REQUIRED_PER_STAGE) for p in progress)
    return U0 + (U_MAX - U0) * done / (STAGES * REQUIRED_PER_STAGE)


def run_one(mode: str, seed: int, cfg: Config) -> dict:
    rng = random.Random(seed)
    bottlenecks = [rng.choice(LAYERS) for _ in range(STAGES)]
    stats = HopStats(w0=cfg.w0, beta=cfg.beta)
    dag = EvolutionDAG()
    parent = dag.add_node(s="base", m={}, U=U0, delta_U=0.0, tags=["base"], created_at=0)

    progress = [0] * STAGES
    u = U0
    traj: list[float] = []
    rewards: list[float] = []
    cost = 0.0
    stop_reason = "budget"
    layer_counts: dict[str, int] = {k: 0 for k in LAYERS}

    for t in range(cfg.budget):
        stage = _stage_of(progress)
        d_star = bottlenecks[stage]
        # (7) diagnosis is a noisy label of the true bottleneck only.
        d_t = d_star if rng.random() < cfg.p_diag else rng.choice(LAYERS)

        if mode == "ahme":
            layer, _ = ucb_select(stats, t=t)
        else:
            layer = "s"  # fixed π₀ baseline, spec §5.9.2

        layer_counts[layer] += 1
        cost += 1.0 if layer == "s" else 2.0

        if layer == d_star:
            progress[stage] += 1
        u_new = _u_of(progress)
        rho = hop_efficiency(u_new - u, u, eps=cfg.eps)
        v = optimistic_value(stats, t=t)

        # Warmup: (12a) must not fire before UCB has samples.
        stop = None if t < cfg.warmup else should_stop(
            u=u_new, t=t, v=v, hop=t + 1, budget=cfg.budget,
            cost=cost, cost_budget=cfg.cost_limit,
            lam=cfg.lam, eps_u=cfg.eps_u,
        )
        record_hop(dag, parent=parent, layer=layer, u_before=u, u_after=u_new,
                   trace=[f"d={d_t}", f"d*={d_star}", f"stage={stage}"], created_at=t + 1)
        stats.observe(layer, d_t, rho)

        traj.append(u_new)
        rewards.append((cfg.gamma ** t) * rho)
        u = u_new
        if stop is not None:
            stop_reason = stop
            break

    k = k_delta(traj, u_star=U_MAX, delta=TARGET_DELTA)
    result = {
        "mode": mode,
        "seed": seed,
        "bottlenecks": bottlenecks,
        "final_U": round(u, 6),
        "K_target": k,
        "hops": len(traj),
        "J": round(objective(rewards, cfg.gamma), 6),
        "stop_reason": stop_reason,
        "cost": cost,
        "layer_counts": layer_counts,
        "dag_nodes": len(dag.all_nodes()),
        "dag_edges": dag.count_edges("lineage"),
        "trajectory": [round(x, 6) for x in traj],
    }
    dag.close()
    return result


def mean_std(values: list[float]) -> dict:
    if not values:
        return {"mean": None, "std": None}
    return {
        "mean": round(statistics.mean(values), 6),
        "std": round(statistics.pstdev(values), 6),
    }


def aggregate(runs: list[dict]) -> dict:
    return {
        "final_U": mean_std([r["final_U"] for r in runs]),
        "K_target": mean_std([float(r["K_target"]) for r in runs]),
        "hops": mean_std([float(r["hops"]) for r in runs]),
        "J": mean_std([r["J"] for r in runs]),
        "cost": mean_std([r["cost"] for r in runs]),
        "stop_reasons": {
            reason: sum(1 for r in runs if r["stop_reason"] == reason)
            for reason in sorted({r["stop_reason"] for r in runs})
        },
    }


def main() -> None:
    cfg = Config()
    runs = {
        mode: [run_one(mode, seed, cfg) for seed in range(cfg.seeds)]
        for mode in ("ahme", "fixed_s")
    }
    agg = {mode: aggregate(items) for mode, items in runs.items()}
    k_diff = (agg["fixed_s"]["K_target"]["mean"] or 0) - (agg["ahme"]["K_target"]["mean"] or 0)
    payload = {
        "disclaimer": (
            "deterministic synthetic oracle; NOT a benchmark; no real model; "
            "hyperparameters are this study's extension, not paper-derived; "
            "40 seeds reported as mean±std, no significance claim"
        ),
        "config": asdict(cfg),
        "formula_map": "(5) rho, (6) J, (7) prior, (10) UCB, (11) V, (12) stop, (15) K_D",
        "aggregate": agg,
        "verdict": {
            "K_target_saved_by_ahme": round(k_diff, 6),
            "ahme_saved_hops": k_diff > 0,
            "honest_note": (
                "If saving is non-positive, report the negative result; do not "
                "tune until it looks good."
            ),
        },
        "runs": runs,
    }
    out = Path(__file__).with_name("hop_efficiency.json")
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {out}")
    for mode in ("ahme", "fixed_s"):
        a = agg[mode]
        print(f"{mode:8s} final_U={a['final_U']} K={a['K_target']} hops={a['hops']} J={a['J']}")
    print(f"K saved by AHME: {k_diff:+.3f}")


if __name__ == "__main__":
    main()

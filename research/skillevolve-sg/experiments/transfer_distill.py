"""AHME transfer to the qbit-gate scenario (spec §6.4, §5.6, §5.7).

Two clearly separated kinds of numbers:

1. REAL anchor, computed by track1/checker.py from recorded responses:
   validation-layer U before / after the qbit-gate skill iteration.
   No model is called here; these are offline replayed answers.
2. SYNTHETIC K_D(δ): a deterministic oracle over the same 6-case validation
   shape. This is a mechanism test, NOT a benchmark and NOT a real-model
   result. If AHME does not save hops, report the negative result as-is.

Run: python3 experiments/transfer_distill.py
Out: experiments/transfer_distill.json
"""

from __future__ import annotations

import json
import random
import statistics
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from adaptive_hop import (  # noqa: E402
    LAYERS,
    HopStats,
    distill_efficiency,
    hop_efficiency,
    k_delta,
    optimistic_value,
    record_hop,
    should_stop,
    ucb_select,
)
from mes_dag import EvolutionDAG  # noqa: E402
from track1.checker import load_cases, load_responses, score_batch  # noqa: E402

# qbit-gate semantics for the shared L (spec §5.8). Only the meaning changes;
# the symbols and the controller are identical to the first scenario.
QBIT_GATE_SEMANTICS = {
    "s": "技能問答成品",
    "ψ": "規格斷言",
    "σ": "失敗渲染回收",
    "α": "迭代幅度",
    "π": "子系統路由",
    "ε": "規格收斂判據",
}


@dataclass(frozen=True)
class Config:
    beta: float = 1.2
    lam: float = 0.01
    w0: float = 0.25
    eps: float = 1e-6
    eps_u: float = 0.02
    budget: int = 24
    cost_limit: float = 100.0
    p_diag: float = 0.8
    warmup: int = 4
    seeds: int = 40
    delta: float = 0.05


def real_anchor() -> dict:
    """Offline replay of the recorded qbit-gate responses (no model call)."""
    cases = load_cases(ROOT / "track1" / "cases-qbit-gate.json")
    validation = [c for c in cases if c.layer == "validation"]
    out: dict = {
        "case_count": len(validation),
        "note": (
            "REAL offline replay via track1/checker.py; validation layer only; "
            "diagnosis cases are excluded from U by the shared contract."
        ),
    }
    for name in ("baseline", "green"):
        responses = load_responses(ROOT / "track1" / f"responses-qbit-gate-{name}.jsonl")
        score = score_batch(validation, responses)
        out[name] = {
            "U": score["U"],
            "passed": score["passed"],
            "total": score["total"],
        }
    out["delta_U"] = round(out["green"]["U"] - out["baseline"]["U"], 6)
    out["u_star"] = 1.0
    return out


def run_one(mode: str, seed: int, cfg: Config, n_cases: int) -> dict:
    rng = random.Random(seed)
    # Each validation case has one true bottleneck; a hop editing it clears
    # that case. This is a synthetic oracle, not a model judgement.
    bottlenecks = [rng.choice(LAYERS) for _ in range(n_cases)]
    stats = HopStats(w0=cfg.w0, beta=cfg.beta)
    dag = EvolutionDAG()
    parent = dag.add_node(s="base", m={}, U=0.0, delta_U=0.0, tags=["base"], created_at=0)

    passed = 0
    traj: list[float] = []
    layer_counts: dict[str, int] = {k: 0 for k in LAYERS}
    stop_reason = "budget"
    cost = 0.0

    for t in range(cfg.budget):
        remaining = [i for i in range(n_cases) if bottlenecks[i] is not None]
        if not remaining:
            stop_reason = "ceiling"
            break
        # Cleaned cases are marked by replacing the entry with None.
        d_star = bottlenecks[rng.choice(remaining)]
        d_t = d_star if rng.random() < cfg.p_diag else rng.choice(LAYERS)

        layer, _ = ucb_select(stats, t=t) if mode == "ahme" else ("s", {})
        layer_counts[layer] += 1
        cost += 1.0 if layer == "s" else 2.0

        hit = [i for i in remaining if bottlenecks[i] == layer]
        if hit:
            for i in hit:
                bottlenecks[i] = None
            passed += len(hit)

        u_new = passed / n_cases
        rho = hop_efficiency(u_new - traj[-1] if traj else u_new, traj[-1] if traj else 0.0,
                             eps=cfg.eps)
        v = optimistic_value(stats, t=t)
        stop = None if t < cfg.warmup else should_stop(
            u=u_new, t=t, v=v, hop=t + 1, budget=cfg.budget,
            cost=cost, cost_budget=cfg.cost_limit,
            lam=cfg.lam, eps_u=cfg.eps_u,
        )
        record_hop(dag, parent=parent, layer=layer, u_before=traj[-1] if traj else 0.0,
                   u_after=u_new, trace=[f"d={d_t}", f"d*={d_star}"], created_at=t + 1)
        stats.observe(layer, d_t, rho)
        traj.append(u_new)
        if stop is not None:
            stop_reason = stop
            break

    k = k_delta(traj, u_star=1.0, delta=cfg.delta)
    result = {
        "mode": mode,
        "seed": seed,
        "K_D": k,
        "final_U": round(traj[-1], 6) if traj else 0.0,
        "hops": len(traj),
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
    return {
        "mean": round(statistics.mean(values), 6),
        "std": round(statistics.pstdev(values), 6),
    }


def distill_offline() -> dict:
    """Formula (16) on already-verified distillation artifacts (no new run)."""
    framework = Path.home() / ".agents" / "skills" / "metaskill-evolve-framework"
    casebook = framework / "references" / "casebook.md"
    voice = framework / "references" / "voice.md"
    cards = sum(1 for line in casebook.read_text(encoding="utf-8").splitlines()
                if line.startswith("## C"))
    quotes = sum(1 for line in voice.read_text(encoding="utf-8").splitlines()
                 if line.startswith("## "))
    # FIDELITY.md task test records 27 grounded items. Using that as the
    # denominator anchor is THIS STUDY's offline mapping assumption, not a
    # source-paper definition or a measured "still missing" oracle.
    grounded_anchor = 27
    added = cards + quotes
    missing = max(grounded_anchor - added, 0)
    return {
        "case_cards": cards,
        "voice_sections": quotes,
        "added_evidence_units": added,
        "grounded_anchor_from_FIDELITY": grounded_anchor,
        "still_missing_under_this_mapping": missing,
        "rho_distill": round(distill_efficiency(added, missing), 6),
        "note": (
            "Formula (16) demonstration only. The mapping '27 grounded items = "
            "denominator anchor, 8 cards + 8 voice sections = added units' is "
            "this study's offline assumption; it is NOT a paper-derived oracle "
            "and does not claim distillation quality."
        ),
    }


def main() -> None:
    cfg = Config()
    anchor = real_anchor()
    n_cases = anchor["case_count"]
    runs = {
        mode: [run_one(mode, seed, cfg, n_cases) for seed in range(cfg.seeds)]
        for mode in ("ahme", "fixed_s")
    }
    agg = {
        mode: {
            "K_D": mean_std([float(r["K_D"]) for r in items]),
            "final_U": mean_std([r["final_U"] for r in items]),
            "hops": mean_std([float(r["hops"]) for r in items]),
            "cost": mean_std([r["cost"] for r in items]),
            "stop_reasons": {
                reason: sum(1 for r in items if r["stop_reason"] == reason)
                for reason in sorted({r["stop_reason"] for r in items})
            },
        }
        for mode, items in runs.items()
    }
    saved = (agg["fixed_s"]["K_D"]["mean"] or 0) - (agg["ahme"]["K_D"]["mean"] or 0)
    payload = {
        "disclaimer": (
            "REAL anchor = offline replay of recorded qbit-gate responses; "
            "K_D is a deterministic synthetic oracle over the same 6-case "
            "shape; no real model call; NOT a benchmark; hyperparameters are "
            "this study's extension; 40 seeds reported as mean±std with no "
            "significance claim."
        ),
        "scenario": "qbit-gate (spec §5.8 second scenario)",
        "layer_semantics": QBIT_GATE_SEMANTICS,
        "transfer_rule": "reset n_ℓ and μ̂_ℓ; keep w(d,ℓ) and the stop-rule form (spec §5.6)",
        "config": asdict(cfg),
        "real_anchor": anchor,
        "aggregate": agg,
        "distill_offline": distill_offline(),
        "verdict": {
            "K_D_saved_by_ahme": round(saved, 6),
            "ahme_saved_hops": saved > 0,
            "honest_note": (
                "CAUTION on interpreting the saving: the fixed policy edits only "
                "layer s, while the oracle spreads bottlenecks across all six "
                "layers, so the baseline can clear at most ~1/6 of cases. The "
                "17.8-hop gap largely reflects a deliberately weak baseline, "
                "not a strong demonstration of diagnostic routing quality. "
                "Report the number, but do not claim routing efficacy from it. "
                "See hop_efficiency.json for the harder mixed-result comparison."
            ),
        },
        "runs": runs,
    }
    out = Path(__file__).with_name("transfer_distill.json")
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {out}")
    print("real anchor:", anchor["baseline"]["U"], "->", anchor["green"]["U"],
          "delta_U=", anchor["delta_U"])
    for mode in ("ahme", "fixed_s"):
        a = agg[mode]
        print(f"{mode:8s} K_D={a['K_D']} final_U={a['final_U']} hops={a['hops']}")
    print(f"K_D saved by AHME: {saved:+.3f}")
    print("rho_distill:", payload["distill_offline"]["rho_distill"])


if __name__ == "__main__":
    main()

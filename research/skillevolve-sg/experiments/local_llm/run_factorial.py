"""Real-model 2×2 factorial on the SELF-BUILT local set.

NOT a benchmark result. Backbone = local Ollama qwen2.5:3b on CPU, which is not
comparable to the paper's frozen Gemma-4 31B. The set is our own 12 deterministic
cases, not a public QA benchmark. Numbers here are mechanism evidence only.

Operationalization (differs from the paper — disclosed, not hidden):
  cross_branch = proposal may borrow failure traces from OTHER branches
  k_max        = max number of failure traces borrowed per proposal (1 or 3)
  The paper's K_max is a child budget cap; here it is a retrieval quota. The
  2×2 still separates the two knobs, but do NOT compare these numbers to Table 1.
"""

from __future__ import annotations

import argparse
import json
import statistics
import time
from pathlib import Path

from ollama_client import generate, mock_generate
from runner import evolve_skill, load_dataset, measure_skill


HERE = Path(__file__).resolve().parent
CONDITIONS = [
    ("A", True, 1),
    ("B", True, 3),
    ("C", False, 1),
    ("D", False, 3),
]
TRAINING_IDS = {"a01", "s01"}
VALIDATION_IDS = {"a02", "a04", "s02", "s04", "r01", "r03"}
INITIAL_SKILL = "請回答問題。"


def split(cases):
    training = [c for c in cases if c["case_id"] in TRAINING_IDS]
    validation = [c for c in cases if c["case_id"] in VALIDATION_IDS]
    if len(training) != 2 or len(validation) != 6:
        raise ValueError("dataset split mismatch")
    return training, validation


def run_one(name, cross, k_max, seed, gen, steps, training, validation):
    skill = INITIAL_SKILL
    rejected: list[dict] = []
    base = measure_skill(skill, validation, gen, seed=seed * 1000 + 1)
    parent_U = base["U"]
    lineage = 0
    started = time.perf_counter()
    trace = []

    for step in range(steps):
        train = measure_skill(
            skill, training, gen, seed=seed * 1000 + 100 + step * 10
        )
        worst = min(train["rows"], key=lambda r: (int(r["pass"]), r["case_id"]))
        worst_case = next(c for c in training if c["case_id"] == worst["case_id"])
        worst = {**worst_case, "response": worst["response"]}

        pool = rejected if cross else [r for r in rejected if r["lineage"] == lineage]
        inspirations = [r["skill"] for r in pool[:k_max]]
        child = evolve_skill(
            skill, worst, gen, seed=seed * 1000 + 500 + step, inspirations=inspirations
        )
        child_eval = measure_skill(
            child, validation, gen, seed=seed * 1000 + 700 + step * 10
        )
        du = round(child_eval["U"] - parent_U, 6)
        trace.append({
            "step": step,
            "worst_case": worst["case_id"],
            "borrowed": len(inspirations),
            "child_skill": child,
            "child_U": child_eval["U"],
            "delta_U": du,
        })
        if du <= 0:
            rejected.append({"skill": child, "lineage": lineage, "delta_U": du})
        else:
            skill = child
            parent_U = child_eval["U"]
            lineage += 1

    return {
        "condition": name,
        "cross_branch": cross,
        "k_max": k_max,
        "seed": seed,
        "parent_U": base["U"],
        "final_U": parent_U,
        "delta_U": round(parent_U - base["U"], 6),
        "rejected_kept": len(rejected),
        "wall_seconds": round(time.perf_counter() - started, 3),
        "trace": trace,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seeds", type=int, default=2)
    ap.add_argument("--steps", type=int, default=2)
    ap.add_argument("--dry-run", action="store_true", help="use mock generator; results are NOT data")
    args = ap.parse_args()

    gen = mock_generate if args.dry_run else generate
    cases = load_dataset()
    training, validation = split(cases)
    runs = []
    for name, cross, k_max in CONDITIONS:
        for seed in range(1, args.seeds + 1):
            print(f"running {name} seed={seed} ...", flush=True)
            runs.append(run_one(name, cross, k_max, seed, gen, args.steps,
                                training, validation))

    by_condition = {}
    for name, _, _ in CONDITIONS:
        rows = [r for r in runs if r["condition"] == name]
        final = [r["final_U"] for r in rows]
        du = [r["delta_U"] for r in rows]
        by_condition[name] = {
            "n_seeds": len(rows),
            "final_U_mean": round(statistics.mean(final), 6),
            "final_U_std": round(statistics.stdev(final), 6) if len(final) > 1 else None,
            "delta_U_mean": round(statistics.mean(du), 6),
            "delta_U_std": round(statistics.stdev(du), 6) if len(du) > 1 else None,
        }

    payload = {
        "status": "DRY_RUN_MOCK — not real model data" if args.dry_run else "REAL_MODEL_LOCAL_OLLAMA",
        "warning": (
            "Self-built 12-case set, local qwen2.5:3b on CPU. NOT a public benchmark, "
            "NOT comparable to the paper's Gemma-4 31B results. k_max here is a "
            "retrieval quota, not the paper's child budget cap."
        ),
        "model": "mock" if args.dry_run else "qwen2.5:3b",
        "seeds": args.seeds,
        "steps": args.steps,
        "metric_contract": {
            "U": "exact-match pass rate on fixed stratified validation set",
            "delta_U": "child_U - parent_U on the same set",
            "judge_role": "none — deterministic checker only",
        },
        "conditions": by_condition,
        "runs": runs,
    }
    out = HERE / ("factorial-2x2-dryrun.json" if args.dry_run else "factorial-2x2-local.json")
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {out}")
    for name, summary in by_condition.items():
        print(f"  {name}: U={summary['final_U_mean']:.3f}±{summary['final_U_std']} "
              f"ΔU={summary['delta_U_mean']:+.3f}±{summary['delta_U_std']}")


if __name__ == "__main__":
    main()

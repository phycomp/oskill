"""Phase-2 skeleton for SkillEvolve-SG.

Importing this module only defines constants and functions: no experiment is
run and nothing is written to stdout. All experiment logic lives in ``run()``
and is reached only via ``python -m experiments.skillevolve_sg_phase2`` (or an
explicit call to ``run()``). Nothing here executes during import.
"""

import argparse
import json

MIN_LINEAGES = 3
MIN_SEEDS = 5
REQUIRED_CONFIG = {"real_model_endpoint", "harder_validation_set", "violation_rate_log"}


def run(argv=None) -> None:
    """Dry-run readiness gate for the phase-2 experiment (no model calls).

    This is a skeleton: it checks the phase-2 criteria and prints a checklist.
    It does not train, sample, call a model endpoint, or write result files.
    Phase-1 functions are imported here, not at module scope, so importing the
    module stays side-effect free.

    Args:
        argv: Optional argument list; ``None`` uses ``sys.argv[1:]``.
    """
    parser = argparse.ArgumentParser(
        description="SkillEvolve-SG phase-2 readiness check (skeleton only)"
    )
    parser.add_argument("--config", help="optional JSON file with phase-2 config keys")
    parser.add_argument("--lineages", type=int, default=MIN_LINEAGES)
    parser.add_argument("--seeds", type=int, default=MIN_SEEDS)
    args = parser.parse_args(argv)

    from skillevolve_sg import cross_domain_reuse, gate_decision

    config = {}
    if args.config:
        with open(args.config, encoding="utf-8") as fh:
            config = json.load(fh)

    missing = sorted(REQUIRED_CONFIG - set(config))
    reasons = []
    if missing:
        reasons.append("missing config: " + ", ".join(missing))
    if args.lineages < MIN_LINEAGES:
        reasons.append(f"lineages {args.lineages} < {MIN_LINEAGES}")
    if args.seeds < MIN_SEEDS:
        reasons.append(f"seeds {args.seeds} < {MIN_SEEDS}")

    print("SkillEvolve-SG phase-2 readiness check (skeleton; no experiment executed)")
    if reasons:
        decision = gate_decision(static_score=0, source_reviewed=False, verdict="BLOCK")
        print(f"decision: {decision}")
        for reason in reasons:
            print(f"  - {reason}")
        return

    decision = gate_decision(static_score=100, source_reviewed=True, verdict="READY")
    print(f"decision: {decision}")
    print("checklist: harder validation set, >=3 lineages, >=5 seeds,")
    print("           real model endpoint, violation-rate log")
    reuse = cross_domain_reuse(
        {
            "reset_stats": True,
            "keep_kernel": True,
            "keep_stop_rule": True,
            "taxonomy_prior": True,
        }
    )
    print(f"phase-1 controller keys retained: {sorted(reuse)}")
    print("taxonomy prior is phase-2 work; phase-1 controller drops it by design.")


if __name__ == "__main__":
    run()

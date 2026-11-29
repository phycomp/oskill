"""T1.4 · H calibration on the toy prototype.

This is NOT a benchmark result. It records qualitative H=2 vs H=4 behaviour
on the deterministic mock, to be used as a starting hypothesis for real
tasks — not a universal optimum (the paper gives no numeric derivation).
"""

from __future__ import annotations

import json
from pathlib import Path

from main import MockConfig, run


def summarize(h: int) -> dict:
    dag = run(MockConfig(steps=8, h=h, k_m=2))
    nodes = dag.all_nodes()
    slow = [n for n in nodes if "slow" in n.tags]
    archived = [n for n in nodes if n.in_archive]
    payload = {
        "h": h,
        "slow_fires": len(slow) // 2,
        "nodes": len(nodes),
        "archived_nodes": len(archived),
        "negative_nodes_kept": sum(1 for n in nodes if n.delta_U <= 0),
        "max_U": max(n.U for n in nodes),
        "final_U": nodes[-1].U,
    }
    dag.close()
    return payload


def main() -> None:
    results = [summarize(2), summarize(4)]
    out = Path(__file__).resolve().parent / "calibration-H.json"
    out.write_text(
        json.dumps(
            {
                "note": (
                    "Toy mock, not benchmark. Paper gives only qualitative "
                    "reason for H=2; no numeric derivation exists."
                ),
                "results": results,
                "conclusion": (
                    "H=2 fires the slow loop more often; on this mock that "
                    "keeps m closer to the drifting s but with noisier P̂. "
                    "H=4 halves the fires. Recalibrate on your own task."
                ),
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"wrote {out}")
    for row in results:
        print(row)


if __name__ == "__main__":
    main()

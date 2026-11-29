"""Frontier selection: η1·U + η2·P̂ + η3·N (arXiv:2607.05297 §3.3).

N = 1/(1+times_selected) is the visitation cooling term. Setting any weight
to zero reproduces one of the three greedy failure modes.
"""

from __future__ import annotations

from dataclasses import dataclass

from mes_dag import BranchState, EvolutionDAG

@dataclass(frozen=True)
class Weights:
    eta1: float = 1.0
    eta2: float = 0.5
    eta3: float = 0.25


DEFAULT_ETA = Weights()


def cooling(state: BranchState) -> float:
    return 1.0 / (1.0 + state.selection_count)


def productivity(dag: EvolutionDAG, node_id: int, h: int) -> float:
    """P̂ = mean ΔU of the most recent H lineage children; 0 if none."""
    children = dag.children_of(node_id, kind="lineage")[-h:]
    if not children:
        return 0.0
    return sum(c.delta_U for c in children) / len(children)


def score(dag: EvolutionDAG, node_id: int, h: int, eta: Weights) -> float:
    state = dag.get(node_id)
    return (
        eta.eta1 * state.U
        + eta.eta2 * productivity(dag, node_id, h)
        + eta.eta3 * cooling(state)
    )


def select_parent(
    dag: EvolutionDAG,
    h: int,
    eta: Weights | None = None,
    *,
    cross_branch: bool = True,
    k_max: int | None = None,
) -> int:
    """Pick argmax over frontier.

    When cross_branch=False, only the best single lineage is considered —
    this mirrors the paper's Single-Level baseline, which also capped K_max.
    Keeping the two knobs separate is what makes the 2×2 factorial possible.
    """
    weights = eta or Weights()
    candidates = dag.all_nodes()

    if not cross_branch:
        # restrict to the lineage of the highest-U root-to-date (single branch)
        roots = [n for n in candidates if not dag.children_of(n.node_id, "lineage")]
        if roots:
            best_root = max(roots, key=lambda n: n.U)
            chain = {best_root.node_id}
            frontier = [best_root.node_id]
            while frontier:
                cur = frontier.pop()
                for child in dag.children_of(cur, "lineage"):
                    chain.add(child.node_id)
                    frontier.append(child.node_id)
            candidates = [n for n in candidates if n.node_id in chain]

    if k_max is not None:
        candidates = sorted(candidates, key=lambda n: n.U, reverse=True)[:k_max]

    if not candidates:
        raise ValueError("empty frontier")

    return max(candidates, key=lambda n: score(dag, n.node_id, h, weights)).node_id

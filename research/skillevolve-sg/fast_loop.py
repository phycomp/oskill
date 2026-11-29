"""Fast timescale: diagnose the single worst training example, accept by ΔU
measured on a *separate* validation batch (arXiv:2607.05297 §3.4).

Deliberately high-signal diagnostic, hedged against outliers by the independent
validation gate. Checker is deterministic by design — an LLM judge would emit
diagnostic tags only, never the U/ΔU numbers.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    case_id: str
    expected: str
    # Diagnostic tag produced by an LLM judge; never used to compute U.
    judge_tag: str = ""


def utility(cases: list[Case], checker) -> float:
    """U = pass rate on a fixed, stratified validation set."""
    if not cases:
        return 0.0
    passed = sum(1 for c in cases if checker(c)) / len(cases)
    return passed


def delta_u(parent_U: float, child_U: float) -> float:
    return child_U - parent_U


def worst_example(training: list[Case], checker) -> Case:
    """Single lowest-scoring training example; ties broken by case_id."""
    if not training:
        raise ValueError("empty training batch")
    scored = [(1.0 if checker(c) else 0.0, c.case_id, c) for c in training]
    return min(scored, key=lambda row: (row[0], row[1]))[2]


def evaluate_child(
    dag,
    *,
    parent_id: int,
    child_s: str,
    child_m: dict,
    tags: list[str],
    created_at: int,
    validation: list[Case],
    checker,
) -> tuple[int, float]:
    """Run one fast iteration; returns (child_node_id, ΔU)."""
    parent = dag.get(parent_id)
    child_U = utility(validation, checker)
    du = delta_u(parent.U, child_U)
    child_id = dag.add_node(
        s=child_s,
        m=child_m,
        U=child_U,
        delta_U=du,
        tags=tags,
        created_at=created_at,
    )
    dag.add_edge(parent_id, child_id, "lineage", created_at)
    return child_id, du


def select_inspiration(dag, tag: str, exclude: set[int] | None = None) -> list[int]:
    """Cross-branch retrieval — includes ΔU<=0 nodes persisted in G."""
    excluded = exclude or set()
    return [n.node_id for n in dag.find_by_tag(tag) if n.node_id not in excluded]

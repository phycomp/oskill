"""Slow timescale: fold H descendants into one synthetic meta-failure trace,
then rewrite all five meta-skill components as an accumulating chain
(arXiv:2607.05297 §3.5).

Analyzer names one responsible component; null triggers round-robin fallback.
Proposer emits edits for all five files; Evolvers apply them; child k+1 reads
child k's files, not the parent's.
"""

from __future__ import annotations

from dataclasses import dataclass

from fast_loop import Case, evaluate_child
from mes_dag import BranchState, EvolutionDAG

COMPONENTS = ("psi", "sigma", "alpha", "pi", "epsilon")


@dataclass(frozen=True)
class MetaFailureTrace:
    tags: tuple[str, ...]
    diagnoses: tuple[str, ...]
    outcomes: tuple[float, ...]
    p_hat: float

    def render(self) -> str:
        return (
            "[synthetic meta-failure trace]\n"
            f"tags: {', '.join(self.tags) or '(none)'}\n"
            f"diagnoses: {', '.join(self.diagnoses) or '(none)'}\n"
            f"outcomes(ΔU): {', '.join(f'{x:+.3f}' for x in self.outcomes) or '(none)'}\n"
            f"P̂: {self.p_hat:+.3f}\n"
        )


def fold_trace(window: list[BranchState], p_hat: float) -> MetaFailureTrace:
    tags: list[str] = []
    diagnoses: list[str] = []
    outcomes: list[float] = []
    for state in window:
        for tag in state.tags:
            if tag not in tags:
                tags.append(tag)
        diagnoses.append(state.m.get("diagnosis", "null"))
        outcomes.append(state.delta_U)
    return MetaFailureTrace(tuple(tags), tuple(diagnoses), tuple(outcomes), p_hat)


def analyze_component(trace: MetaFailureTrace, cursor: int) -> tuple[str, bool]:
    """Return (component, used_fallback). Null diagnosis -> round-robin."""
    for text in trace.diagnoses:
        if text in COMPONENTS:
            return text, False
    return COMPONENTS[cursor % len(COMPONENTS)], True


def propose_all(m: dict, target: str) -> dict:
    """Proposer emits an edit for every one of the five files (coherence).

    Each edit carries forward the previous file's content so child k+1
    genuinely reads child k's files rather than overwriting back to parent.
    """
    return {
        name: f"{m.get(name, '')}|edit:{name}:for:{target}".lstrip("|")
        for name in COMPONENTS
    }


def evolve_children(parent_m: dict, target: str, k_m: int) -> list[dict]:
    """child k+1 reads child k's files; the target is a moving one."""
    children: list[dict] = []
    current = dict(parent_m)
    for _ in range(k_m):
        current = propose_all(current, target)
        children.append(dict(current))
    return children


def slow_update(
    dag: EvolutionDAG,
    *,
    parent_id: int,
    h: int,
    k_m: int,
    cursor: int,
    created_at: int,
    p_hat: float,
    make_checker,
    validation: list[Case],
) -> tuple[list[int], str, bool]:
    """One slow-loop fire. Returns (child_ids, diagnosed_component, fallback)."""
    parent = dag.get(parent_id)
    window = dag.children_of(parent_id, kind="lineage")[-h:]
    trace = fold_trace(window, p_hat)
    target, used_fallback = analyze_component(trace, cursor)
    local_checker = make_checker(target)

    created: list[int] = []
    prev = parent_id
    for index, child_m in enumerate(evolve_children(parent.m, target, k_m)):
        child_id, _ = evaluate_child(
            dag,
            parent_id=prev,
            child_s=f"slow:{target}:gen{index}",
            child_m=child_m,
            tags=[target, "slow"],
            created_at=created_at,
            validation=validation,
            checker=local_checker,
        )
        created.append(child_id)
        # accumulate: next child's parent is the child just written
        prev = child_id
    return created, target, used_fallback

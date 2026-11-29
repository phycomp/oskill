"""End-to-end toy run with a deterministic mock backbone.

No model API, no fine-tune. Run `python3 main.py`.
"""

from __future__ import annotations

from dataclasses import dataclass

from fast_loop import Case, evaluate_child, select_inspiration, utility, worst_example
from frontier import DEFAULT_ETA, Weights, productivity, select_parent
from mes_dag import EvolutionDAG
from slow_loop import slow_update


@dataclass(frozen=True)
class MockConfig:
    h: int = 2
    k_m: int = 2
    eta: Weights = DEFAULT_ETA
    steps: int = 4
    cross_branch: bool = True
    k_max: int | None = None


def checker(case: Case, skill: str) -> bool:
    """Deterministic: skill string contains the expected token."""
    return case.expected in skill


def initial_meta() -> dict:
    return {
        "psi": "diagnose:default",
        "sigma": "retrieve:default",
        "alpha": "allocate:default",
        "pi": "propose:default",
        "epsilon": "evolve:default",
        "diagnosis": "null",
    }


def run(config: MockConfig = MockConfig()) -> EvolutionDAG:
    dag = EvolutionDAG()
    training = [Case("t1", "alpha"), Case("t2", "beta"), Case("t3", "gamma")]
    validation = [Case("v1", "alpha"), Case("v2", "beta")]
    clock = 0

    root_id = dag.add_node(
        s="skill:root",
        m=initial_meta(),
        U=utility(validation, lambda c: checker(c, "skill:root")),
        delta_U=0.0,
        tags=["root"],
        created_at=clock,
    )

    parent_id = root_id
    for step in range(config.steps):
        clock += 1
        worst = worst_example(training, lambda c: checker(c, dag.get(parent_id).s))
        inspirations = select_inspiration(dag, worst.judge_tag or "root")
        borrowed = ", ".join(str(i) for i in inspirations[:2]) or "none"
        child_s = f"skill:step{step}:alpha:{borrowed}"
        child_id, du = evaluate_child(
            dag,
            parent_id=parent_id,
            child_s=child_s,
            child_m=dict(dag.get(parent_id).m, diagnosis="pi"),
            tags=[worst.case_id, "fast"],
            created_at=clock,
            validation=validation,
            checker=lambda c, s=child_s: checker(c, s),
        )
        for source_id in inspirations[:2]:
            if source_id != child_id:
                dag.add_edge(source_id, child_id, "inspiration", clock)
        dag.bump_selection(parent_id)

        if (step + 1) % config.h == 0:
            clock += 1
            p_hat = productivity(dag, parent_id, config.h)
            created, target, fallback = slow_update(
                dag,
                parent_id=parent_id,
                h=config.h,
                k_m=config.k_m,
                cursor=step,
                created_at=clock,
                p_hat=p_hat,
                make_checker=lambda t: (lambda c: checker(c, f"skill:{t}")),
                validation=validation,
            )
            print(
                f"step {step}: slow fired -> {target} "
                f"(fallback={fallback}), children={created}"
            )
            parent_id = created[-1]
        else:
            parent_id = child_id

        next_parent = select_parent(
            dag,
            h=config.h,
            eta=config.eta,
            cross_branch=config.cross_branch,
            k_max=config.k_max,
        )
        dag.bump_selection(next_parent)
        parent_id = next_parent

    return dag


def main() -> None:
    dag = run()
    print("\n--- nodes ---")
    for node in dag.all_nodes():
        print(
            f"#{node.node_id:>2} U={node.U:.2f} ΔU={node.delta_U:+.2f} "
            f"sel={node.selection_count} archive={node.in_archive} tags={node.tags}"
        )
    print(
        f"\nedges: lineage={dag.count_edges('lineage')} "
        f"inspiration={dag.count_edges('inspiration')}"
    )
    print(f"ΔU<=0 nodes kept in G: "
          f"{sum(1 for n in dag.all_nodes() if not n.in_archive)}")
    dag.close()


if __name__ == "__main__":
    main()

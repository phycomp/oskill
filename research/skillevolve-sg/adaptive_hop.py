"""AHME reference implementation: adaptive-hop meta-evolution controller.

Spec: docs/superpowers/specs/2026-11-28-adaptive-hop-evolution-design.md.
Formula numbers below map one-to-one to that spec. They are this study's
extension of the distilled material, NOT formulas from the source paper.

Standard library only. The ``U`` / ``ΔU`` contract is shared with the two
tracks: U is a fixed, stratified validation pass rate; ΔU = child_U − parent_U;
a judge label only weights the router prior and never enters U or ΔU.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from mes_dag import EvolutionDAG

# Editable layers, spec §5.1. The three demo scenarios reuse this same set;
# only the semantics attached to each symbol change.
LAYERS: tuple[str, ...] = ("s", "ψ", "σ", "α", "π", "ε")

EPS = 1e-6


# ---- (2)(3)(5) metric contract -----------------------------------------

def hop_efficiency(delta_u: float, u: float, eps: float = EPS) -> float:
    """(5) ρ_t = ΔU_t / (H_t + ε), with H_t = 1 − U(b_t) from (4).

    At saturation H_t -> 0 and ρ_t vanishes, so a noisy ΔU cannot masquerade
    as a real gain. Returns 0.0 when headroom is non-positive.
    """
    headroom = 1.0 - u
    if headroom <= 0.0:
        return 0.0
    return delta_u / (headroom + eps)


def objective(rewards: list[float], gamma: float) -> float:
    """(6) J(π) = Σ γ^t · ρ_t, truncated by the caller's stop time."""
    return sum((gamma ** t) * r for t, r in enumerate(rewards))


# ---- (7)(8)(9)(10)(11) diagnostic prior + UCB router -------------------

def diagnostic_kernel(diagnosis: str, layer: str, w0: float) -> float:
    """(7) w(d, ℓ) = 1 if d == ℓ else w0.

    The diagnosis is a sampling-prior weight only; it never changes U or ΔU.
    """
    return 1.0 if diagnosis == layer else w0


@dataclass
class HopStats:
    """(8)(9) per-layer sample count and empirical mean of ρ."""

    w0: float = 0.25
    beta: float = 1.0
    n: dict[str, float] = field(default_factory=lambda: {k: 0.0 for k in LAYERS})
    mu: dict[str, float] = field(default_factory=lambda: {k: 0.0 for k in LAYERS})

    def observe(self, layer: str, diagnosis: str, rho: float) -> None:
        if layer not in LAYERS:
            raise ValueError(f"unknown layer: {layer}")
        w = diagnostic_kernel(diagnosis, layer, self.w0)
        self.n[layer] += w
        if self.n[layer] > 0:
            # (9) incremental weighted mean.
            self.mu[layer] += (w / self.n[layer]) * (rho - self.mu[layer])

    def reset(self) -> None:
        """Transfer (§5.6): reinitialize statistics, keep the (7) kernel."""
        self.n = {k: 0.0 for k in LAYERS}
        self.mu = {k: 0.0 for k in LAYERS}


def _ucb_scores(stats: HopStats, t: int) -> dict[str, float]:
    # (10) exploration term stays positive for untried layers (n=0 -> +1).
    bonus = math.sqrt(2.0 * math.log(t + 1) / 1.0) if t >= 0 else 0.0
    return {
        layer: stats.mu[layer] + stats.beta * math.sqrt(
            2.0 * math.log(t + 1) / (stats.n[layer] + 1.0)
        )
        for layer in LAYERS
    }


def ucb_select(stats: HopStats, t: int) -> tuple[str, dict[str, float]]:
    """(10) ℓ_t = argmax [ μ̂_ℓ + β·sqrt(2 ln(t+1)/(n_ℓ+1)) ]."""
    scores = _ucb_scores(stats, t)
    best = max(LAYERS, key=lambda layer: (scores[layer], -LAYERS.index(layer)))
    return best, scores


def optimistic_value(stats: HopStats, t: int) -> float:
    """(11) V_t = max over layers of the same UCB score."""
    return max(_ucb_scores(stats, t).values())


# ---- (12)(13) stop rule and adaptive horizon ---------------------------

def should_stop(
    *,
    u: float,
    t: int,
    v: float,
    hop: int,
    budget: int,
    cost: float,
    cost_budget: float,
    lam: float,
    eps_u: float,
) -> str | None:
    """(12) Return the first satisfied stop reason, or None to continue."""
    if u >= 1.0 - eps_u:
        return "ceiling"          # (12b)
    if v <= lam:
        return "value"            # (12a)
    if t >= budget or hop >= budget or cost > cost_budget:
        return "budget"           # (12c)
    return None


def adaptive_horizon(v: float, h0: float, h_min: int, h_max: int) -> int:
    """(13) h_t = clip(ceil(h0 / (1 + V_t)), h_min, h_max)."""
    raw = math.ceil(h0 / (1.0 + v))
    return max(h_min, min(h_max, raw))


# ---- (15)(16) transfer and distillation applications -------------------

def k_delta(trajectory: list[float], u_star: float, delta: float) -> int:
    """(15) K_D(δ) = min B with U_D(b_B) ≥ U*_D − δ; 0-based trajectory."""
    threshold = u_star - delta
    for index, value in enumerate(trajectory):
        if value >= threshold:
            return index
    return len(trajectory)


def distill_efficiency(cards_added: int, cards_missing: int, eps: float = EPS) -> float:
    """(16) ρ^distill_t = added / (still_missing + ε)."""
    return cards_added / (cards_missing + eps)


# ---- persistence: failed hops stay in DAG ------------------------------

def record_hop(
    dag: EvolutionDAG,
    *,
    parent: int,
    layer: str,
    u_before: float,
    u_after: float,
    trace: list[str] | None = None,
    created_at: int,
) -> int:
    """Persist every hop, including ΔU ≤ 0 failures (spec §2, §5 anti-goal).

    ΔU ≤ 0 nodes remain in G as inspiration clues but never enter the archive
    (``BranchState.in_archive`` is derived from ``delta_U > 0``).
    """
    if layer not in LAYERS:
        raise ValueError(f"unknown layer: {layer}")
    tags = [layer, *(trace or [])]
    child = dag.add_node(
        s=layer,
        m={"layer": layer, "trace": list(trace or [])},
        U=u_after,
        delta_U=u_after - u_before,
        tags=tags,
        created_at=created_at,
    )
    dag.add_edge(parent, child, "lineage", created_at)
    return child

"""RED/GREEN tests for the AHME reference implementation.

Spec: docs/superpowers/specs/2026-11-28-adaptive-hop-evolution-design.md §6.
Formula numbers in comments refer to that spec, not to the source paper.
"""

import math
import unittest

from adaptive_hop import (
    LAYERS,
    HopStats,
    adaptive_horizon,
    diagnostic_kernel,
    distill_efficiency,
    hop_efficiency,
    k_delta,
    objective,
    optimistic_value,
    record_hop,
    should_stop,
    ucb_select,
)
from mes_dag import EvolutionDAG


class TestHopEfficiency(unittest.TestCase):
    def test_ceiling_makes_rho_vanish(self):
        # (5): headroom -> 0 when U already saturated; noise must not count.
        self.assertLess(abs(hop_efficiency(0.0, 1.0)), 1e-9)
        self.assertAlmostEqual(hop_efficiency(0.5, 0.5), 0.5 / (0.5 + 1e-6), places=4)

    def test_delta_u_contract(self):
        # Shared contract: delta_U = child_U - parent_U, never judge-derived.
        self.assertAlmostEqual(hop_efficiency(0.2 - 0.5, 0.5), -0.3 / (0.5 + 1e-6), places=4)


class TestRouter(unittest.TestCase):
    def test_diagnostic_kernel_is_prior_only(self):
        # (7): diagnosis is a prior weight, not part of U or delta_U.
        self.assertEqual(diagnostic_kernel("ψ", "ψ", 0.25), 1.0)
        self.assertEqual(diagnostic_kernel("ψ", "s", 0.25), 0.25)

    def test_ucb_concentrates_on_high_reward_layer(self):
        stats = HopStats(w0=0.0, beta=0.1)  # low exploration -> concentrate
        for _ in range(12):
            stats.observe("ψ", "ψ", 0.4)
        for _ in range(12):
            stats.observe("s", "s", 0.0)
        layer, _ = ucb_select(stats, t=24)
        self.assertEqual(layer, "ψ")

    def test_ucb_still_explores_unknown_layers(self):
        stats = HopStats(w0=0.0, beta=4.0)
        picked: set[str] = set()
        for t in range(1, 40):
            layer, _ = ucb_select(stats, t=t)
            picked.add(layer)
            # (10): exploration must actually try the selected layer so its
            # uncertainty is resolved; otherwise the test re-picks one
            # untried arm forever.
            stats.observe(layer, layer, 0.1)
        self.assertGreater(len(picked), 1)

    def test_optimistic_value_matches_ucb_max(self):
        stats = HopStats(w0=0.0, beta=1.0)
        stats.observe("α", "α", 0.3)
        _, scores = ucb_select(stats, t=3)
        self.assertAlmostEqual(optimistic_value(stats, t=3), max(scores.values()), places=12)


class TestStopping(unittest.TestCase):
    def test_stop_when_value_below_lambda(self):
        reason = should_stop(u=0.4, t=3, v=0.01, hop=3, budget=12,
                             cost=1.0, cost_budget=100.0, lam=0.05, eps_u=0.02)
        self.assertEqual(reason, "value")

    def test_stop_when_saturated(self):
        reason = should_stop(u=0.995, t=3, v=0.5, hop=3, budget=12,
                             cost=1.0, cost_budget=100.0, lam=0.05, eps_u=0.02)
        self.assertEqual(reason, "ceiling")

    def test_stop_when_budget_exhausted(self):
        reason = should_stop(u=0.4, t=12, v=0.5, hop=12, budget=12,
                             cost=1.0, cost_budget=100.0, lam=0.05, eps_u=0.02)
        self.assertEqual(reason, "budget")

    def test_continue_otherwise(self):
        self.assertIsNone(should_stop(u=0.4, t=3, v=0.5, hop=3, budget=12,
                                      cost=1.0, cost_budget=100.0, lam=0.05, eps_u=0.02))

    def test_horizon_is_bounded(self):
        for v in (0.0, 0.25, 1.0, 10.0):
            h = adaptive_horizon(v, h0=3.0, h_min=1, h_max=6)
            self.assertTrue(1 <= h <= 6)


class TestTransferAndPersistence(unittest.TestCase):
    def test_reset_clears_stats_but_keeps_prior_kernel(self):
        stats = HopStats(w0=0.25, beta=1.0)
        stats.observe("ψ", "ψ", 0.5)
        self.assertGreater(stats.n["ψ"], 0)
        stats.reset()
        self.assertEqual(stats.n["ψ"], 0.0)
        self.assertEqual(stats.mu["ψ"], 0.0)
        # The (7) kernel parameter survives transfer; only samples are reset.
        self.assertEqual(stats.w0, 0.25)
        self.assertEqual(diagnostic_kernel("ψ", "ψ", stats.w0), 1.0)

    def test_failed_hop_still_written_to_dag(self):
        dag = EvolutionDAG()
        pid = dag.add_node(s="base", m={}, U=0.8, delta_U=0.0, tags=["base"], created_at=1)
        child = record_hop(dag, parent=pid, layer="σ", u_before=0.8, u_after=0.7,
                           trace=["delta_u<=0"], created_at=2)
        node = dag.get(child)
        self.assertAlmostEqual(node.delta_U, -0.1)
        self.assertFalse(node.in_archive)
        self.assertIn("σ", node.tags)
        self.assertEqual(dag.count_edges("lineage"), 1)
        dag.close()


class TestObjectiveAndTransferMetric(unittest.TestCase):
    def test_objective_uses_gamma_discount(self):
        self.assertAlmostEqual(objective([1.0, 1.0], gamma=0.5), 1.5, places=12)

    def test_k_delta(self):
        self.assertEqual(k_delta([0.5, 0.8, 0.95], u_star=1.0, delta=0.1), 2)

    def test_distill_efficiency(self):
        self.assertAlmostEqual(distill_efficiency(2, 4), 0.5, places=6)


if __name__ == "__main__":
    unittest.main()

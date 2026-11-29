"""Standard-library unittest suite — no pytest needed."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fast_loop import Case, delta_u, utility, worst_example
from frontier import Weights, cooling, productivity, score, select_parent
from main import MockConfig, run
from mes_dag import EvolutionDAG
from slow_loop import COMPONENTS, analyze_component, evolve_children, fold_trace


class TestDAG(unittest.TestCase):
    def test_edges_are_directed_and_acyclic(self):
        dag = EvolutionDAG()
        a = dag.add_node(s="a", m={}, U=0.5, delta_U=0.0, tags=["root"], created_at=0)
        b = dag.add_node(s="b", m={}, U=0.6, delta_U=0.1, tags=["x"], created_at=1)
        dag.add_edge(a, b, "lineage", 2)
        self.assertEqual(dag.count_edges("lineage"), 1)
        with self.assertRaises(ValueError):
            dag.add_edge(b, a, "lineage", 3)

    def test_negative_nodes_persist_but_not_archived(self):
        dag = EvolutionDAG()
        good = dag.add_node(s="g", m={}, U=0.6, delta_U=0.1, tags=["good"], created_at=0)
        bad = dag.add_node(s="b", m={}, U=0.3, delta_U=-0.2, tags=["bad"], created_at=1)
        self.assertEqual([n.node_id for n in dag.archive()], [good])
        self.assertEqual([n.node_id for n in dag.find_by_tag("bad")], [bad])

    def test_persistence_across_connections(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "g.sqlite3"
            dag = EvolutionDAG(path)
            dag.add_node(s="s", m={"pi": "x"}, U=0.5, delta_U=0.0,
                         tags=["root"], created_at=0)
            dag.close()
            reopened = EvolutionDAG(path)
            self.assertEqual(reopened.all_nodes()[0].m["pi"], "x")
            reopened.close()


class TestFrontier(unittest.TestCase):
    def test_cooling_decreases_with_selection(self):
        dag = EvolutionDAG()
        n = dag.add_node(s="s", m={}, U=0.5, delta_U=0.0, tags=[], created_at=0)
        first = cooling(dag.get(n))
        dag.bump_selection(n)
        self.assertLess(cooling(dag.get(n)), first)

    def test_productivity_uses_recent_window(self):
        dag = EvolutionDAG()
        root = dag.add_node(s="r", m={}, U=0.5, delta_U=0.0, tags=[], created_at=0)
        for i, du in enumerate([0.1, 0.3, -0.1], start=1):
            child = dag.add_node(s=f"c{i}", m={}, U=0.5 + du, delta_U=du,
                                 tags=[], created_at=i)
            dag.add_edge(root, child, "lineage", i + 10)
        self.assertAlmostEqual(productivity(dag, root, 2), 0.1)
        self.assertAlmostEqual(productivity(dag, root, 3), 0.1)

    def test_zero_weights_reproduce_greedy_failure(self):
        dag = EvolutionDAG()
        high = dag.add_node(s="high", m={}, U=0.9, delta_U=-0.2,
                            tags=[], created_at=0)
        low = dag.add_node(s="low", m={}, U=0.5, delta_U=0.2,
                           tags=[], created_at=1)
        for node_id in (high, low):
            dag.bump_selection(node_id)
        # Give `low` a productive child so P̂ differs from `high`'s.
        child = dag.add_node(s="c", m={}, U=0.7, delta_U=0.2,
                             tags=[], created_at=2)
        dag.add_edge(low, child, "lineage", 3)
        # With η2=η3=0, the stagnant high-U node wins despite low's productivity.
        picked = select_parent(dag, h=2, eta=Weights(eta1=1.0, eta2=0.0, eta3=0.0))
        self.assertEqual(picked, high)
        # Restoring productivity changes the choice.
        picked2 = select_parent(dag, h=2, eta=Weights(eta1=0.2, eta2=1.0, eta3=0.0))
        self.assertEqual(picked2, low)


class TestFastLoop(unittest.TestCase):
    def test_worst_single_example(self):
        cases = [Case("a", "x"), Case("b", "y"), Case("c", "z")]
        checker = lambda c: c.expected in "skill:x"
        self.assertEqual(worst_example(cases, checker).case_id, "b")

    def test_delta_is_child_minus_parent(self):
        self.assertAlmostEqual(delta_u(0.5, 0.7), 0.2)
        cases = [Case("v1", "x"), Case("v2", "y")]
        self.assertAlmostEqual(utility(cases, lambda c: c.expected == "x"), 0.5)


class TestSlowLoop(unittest.TestCase):
    def test_null_diagnosis_uses_round_robin(self):
        trace = fold_trace([], p_hat=0.0)
        first, used_fallback = analyze_component(trace, 0)
        self.assertTrue(used_fallback)
        self.assertEqual(first, COMPONENTS[0])
        second, _ = analyze_component(trace, 1)
        self.assertEqual(second, COMPONENTS[1])

    def test_children_accumulate(self):
        parent = {name: "v0" for name in COMPONENTS}
        children = evolve_children(parent, "pi", 3)
        self.assertEqual(len(children), 3)
        self.assertIn("v0", children[0]["pi"])
        self.assertIn(children[0]["pi"], children[1]["pi"])


class TestEndToEnd(unittest.TestCase):
    def test_full_iteration(self):
        dag = run(MockConfig(steps=4, h=2, k_m=2))
        nodes = dag.all_nodes()
        self.assertGreater(len(nodes), 1)
        self.assertGreater(dag.count_edges("lineage"), 0)
        self.assertTrue(any(n.delta_U <= 0 for n in nodes))
        dag.close()


if __name__ == "__main__":
    unittest.main()

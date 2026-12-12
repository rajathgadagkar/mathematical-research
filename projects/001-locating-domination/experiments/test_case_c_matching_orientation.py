"""Regression test for a valid orientation rejected by the former 2-SAT encoding."""

import unittest

import networkx as nx

from case_c_matching_orientation_audit import all_perfect_matchings, is_ld_set, try_orientation


class CaseCOrientationRegressionTest(unittest.TestCase):
    def test_perfect_matching_enumerator_is_complete_on_cycle(self):
        cycle = nx.cycle_graph(4)
        matchings = list(all_perfect_matchings(cycle))
        self.assertEqual(len(matchings), 2)
        self.assertEqual(
            {frozenset(matching) for matching in matchings},
            {
                frozenset({(0, 1), (2, 3)}),
                frozenset({(0, 3), (1, 2)}),
            },
        )

    def test_previous_false_negative_has_a_verified_orientation(self):
        graph6 = "I?b@f@WF?"
        graph = nx.from_graph6_bytes(graph6.encode("ascii"))

        terminals = tuple(sorted(v for v, degree in graph.degree() if degree == 2))
        self.assertEqual(terminals, (2, 6))
        s, t = terminals
        a = next(v for v in graph.neighbors(s) if v != t)
        b = next(v for v in graph.neighbors(t) if v != s)
        self.assertEqual((a, b), (7, 3))

        matching = ((0, 7), (1, 5), (3, 8), (4, 9))
        core = graph.copy()
        core.remove_nodes_from(terminals)
        self.assertTrue(all(core.has_edge(u, v) for u, v in matching))

        found, selected, checked = try_orientation(graph, matching, (a, b))
        self.assertTrue(found)
        self.assertEqual(set(selected), {1, 3, 4, 7})
        self.assertEqual(checked, 1)
        self.assertTrue(is_ld_set(graph, set(selected)))
        self.assertEqual(len(selected), graph.number_of_nodes() // 2 - 1)


if __name__ == "__main__":
    unittest.main()

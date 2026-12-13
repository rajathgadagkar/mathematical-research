"""Regression fixture for a dual terminal-rooted-square obstruction."""
import itertools
import sys
import unittest
from pathlib import Path

import networkx as nx

EXPERIMENTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS_DIR))

from case_c_terminal_obstruction_audit import (
    build_clauses,
    is_ld_set,
    satisfying_assignments,
)

GRAPH6 = b"M?@Ki@gc@aCI_?A?_"
TERMINALS = (12, 13)
ANCHORS = (0, 4)
MATCHING = (
    (0, 6), (1, 8), (2, 11),
    (3, 9), (4, 5), (7, 10),
)


class CaseCAdjacentAnchorMateCounterexampleTests(unittest.TestCase):
    def setUp(self):
        self.graph = nx.from_graph6_bytes(GRAPH6)

    def test_fixture_is_a_valid_case_c_graph(self):
        graph = self.graph
        self.assertEqual(graph.number_of_nodes(), 14)
        self.assertTrue(nx.is_connected(graph))
        self.assertEqual(graph.degree(12), 2)
        self.assertEqual(graph.degree(13), 2)
        self.assertTrue(graph.has_edge(12, 13))
        self.assertTrue(all(
            graph.degree(v) == 3 for v in graph if v not in TERMINALS
        ))
        self.assertFalse(graph.has_edge(*ANCHORS))
        self.assertEqual(sum(nx.triangles(graph).values()), 0)

        # Check both open- and closed-twin-freeness.
        neighbourhoods = {
            v: set(graph.neighbors(v)) for v in graph
        }
        for u, v in itertools.combinations(graph.nodes(), 2):
            self.assertNotEqual(neighbourhoods[u], neighbourhoods[v])
            self.assertNotEqual(
                neighbourhoods[u] | {u},
                neighbourhoods[v] | {v},
            )

        cycles = (
            (0, 6, 3, 9),
            (4, 5, 1, 8),
            (2, 10, 7, 11),
        )
        for cycle in cycles:
            for u, v in zip(cycle, cycle[1:] + cycle[:1]):
                self.assertTrue(graph.has_edge(u, v))
            self.assertFalse(set(cycle) & set(TERMINALS))

    def test_two_rooted_square_clauses_force_both_ends_of_one_matching_edge(self):
        graph = self.graph
        core = graph.copy()
        core.remove_nodes_from(TERMINALS)
        matching_edges = {tuple(sorted(e)) for e in MATCHING}

        self.assertEqual(
            {v for edge in MATCHING for v in edge},
            set(core.nodes()),
        )
        self.assertTrue(all(core.has_edge(*edge) for edge in MATCHING))
        self.assertIn((5, 6), {tuple(sorted(e)) for e in core.edges()})
        self.assertNotIn((1, 3), matching_edges)
        self.assertIn((2, 11), matching_edges)

        _, model, clauses = build_clauses(
            graph, TERMINALS, ANCHORS, MATCHING
        )
        self.assertEqual(len(clauses), 4)

        terminal_a = next(c for c in clauses if c["type"] == "terminal_a")
        terminal_b = next(c for c in clauses if c["type"] == "terminal_b")
        self.assertEqual(set(terminal_a["vertices"]), {3, 5})
        self.assertEqual(set(terminal_b["vertices"]), {1, 6})

        c4_by_cycle = {
            frozenset(c["cycle_vertices"]): set(c["vertices"])
            for c in clauses if c["type"] == "c4"
        }
        self.assertEqual(
            c4_by_cycle[frozenset((0, 6, 3, 9))],
            {6, 9, 5, 11},
        )
        self.assertEqual(
            c4_by_cycle[frozenset((4, 5, 1, 8))],
            {5, 8, 6, 2},
        )

        # The full formula is unsatisfiable, and every clause is necessary.
        variable_count = len(model.variable_edges)
        self.assertEqual(
            satisfying_assignments(clauses, variable_count),
            [],
        )
        for removed_index in range(len(clauses)):
            proper_subfamily = (
                clauses[:removed_index] + clauses[removed_index + 1:]
            )
            self.assertTrue(
                satisfying_assignments(proper_subfamily, variable_count)
            )

        # Independently compare every orientation with direct LD checking.
        direct_assignments = []
        for bits in itertools.product((False, True), repeat=variable_count):
            selected = model.selected_set(bits)
            if is_ld_set(graph, selected):
                direct_assignments.append(bits)
        self.assertEqual(direct_assignments, [])

    def test_one_alternating_four_cycle_repairs_the_failing_matching(self):
        graph = self.graph
        repaired_matching = (
            (0, 6), (1, 8), (2, 10),
            (3, 9), (4, 5), (7, 11),
        )
        witness = {0, 1, 2, 3, 4, 11}

        # The switch is exactly the alternating square 2-10-7-11-2:
        # remove (2,11),(7,10), add (2,10),(7,11).
        original_edges = {tuple(sorted(e)) for e in MATCHING}
        repaired_edges = {tuple(sorted(e)) for e in repaired_matching}
        self.assertEqual(
            original_edges - repaired_edges,
            {(2, 11), (7, 10)},
        )
        self.assertEqual(
            repaired_edges - original_edges,
            {(2, 10), (7, 11)},
        )

        self.assertEqual(len(witness), 6)
        self.assertTrue(set(ANCHORS).issubset(witness))
        self.assertTrue(all(
            (u in witness) != (v in witness)
            for u, v in repaired_matching
        ))
        self.assertTrue(is_ld_set(graph, witness))

        _, model, clauses = build_clauses(
            graph, TERMINALS, ANCHORS, repaired_matching
        )
        assignments = satisfying_assignments(clauses, len(model.variable_edges))
        self.assertEqual(len(assignments), 1)
        self.assertEqual(model.selected_set(assignments[0]), witness)

    def test_other_core_matching_repairs_the_graph_level_construction(self):
        graph = self.graph
        alternative = (
            (0, 6), (1, 5), (2, 10),
            (3, 9), (4, 8), (7, 11),
        )
        witness = {0, 2, 4, 5, 9, 11}

        self.assertEqual(len(witness), 6)
        self.assertTrue(set(ANCHORS).issubset(witness))
        self.assertTrue(all(
            (u in witness) != (v in witness)
            for u, v in alternative
        ))
        self.assertTrue(is_ld_set(graph, witness))


if __name__ == "__main__":
    unittest.main()

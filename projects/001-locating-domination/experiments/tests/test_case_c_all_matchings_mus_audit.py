"""Generic all-matching MUS audit regression tests."""
import itertools
import sys
import unittest
from pathlib import Path

import networkx as nx

EXPERIMENTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS_DIR))

from case_c_all_matchings_mus_audit import analyse_graph, analyse_matching
from case_c_matching_orientation_audit import all_perfect_matchings
from case_c_terminal_obstruction_audit import build_clauses, is_ld_set


GRAPH6 = b"M?@Ki@gc@aCI_?A?_"
TERMINALS = (12, 13)
ANCHORS = (0, 4)
DUAL_SQUARE_MATCHING = (
    (0, 6), (1, 8), (2, 11),
    (3, 9), (4, 5), (7, 10),
)


class CaseCAllMatchingsMusAuditTests(unittest.TestCase):
    def test_dual_square_counterexample_is_recorded_without_hardcoded_classification(self):
        graph = nx.from_graph6_bytes(GRAPH6)
        result = analyse_matching(
            graph, TERMINALS, ANCHORS, DUAL_SQUARE_MATCHING, 0
        )
        self.assertEqual(result["status"], "baseline_failure")
        self.assertTrue(result["anchor_mates_adjacent"])
        self.assertTrue(result["terminal_clauses_satisfiable"])
        self.assertEqual(len(result["muses"]), 1)

        mus = result["muses"][0]
        self.assertEqual(mus["size"], 4)
        self.assertEqual(
            mus["constraint_type_counts"],
            {"c4": 2, "terminal_a": 1, "terminal_b": 1},
        )
        self.assertIn(
            [2, 11],
            mus["support_matching_edges"],
        )
        self.assertEqual(
            {c["type"] for c in mus["clauses"]},
            {"terminal_a", "terminal_b", "c4"},
        )
        self.assertEqual(
            sum(c["type"] == "c4" for c in mus["clauses"]),
            2,
        )

    def test_all_ten_core_matchings_of_fixture_are_enumerated_and_verified(self):
        graph = nx.from_graph6_bytes(GRAPH6)
        core = graph.copy()
        core.remove_nodes_from(TERMINALS)

        matchings = list(all_perfect_matchings(core))
        self.assertEqual(len(matchings), 10)

        graph_result = analyse_graph(graph, GRAPH6.decode("ascii"))
        self.assertEqual(graph_result["perfect_matchings_enumerated"], 10)
        self.assertEqual(graph_result["baseline_successes"], 9)
        self.assertEqual(graph_result["baseline_failures"], 1)

        # Independent direct verification of every orientation for every PM.
        for matching in matchings:
            _, model, clauses = build_clauses(
                graph, TERMINALS, ANCHORS, matching
            )
            formula_assignments = []
            direct_assignments = []
            for bits in itertools.product(
                (False, True), repeat=len(model.variable_edges)
            ):
                selected = model.selected_set(bits)
                if all(
                    any(
                        bool(bits[int(var)]) == bool(value)
                        for var, value in clause["literals"]
                    )
                    for clause in clauses
                ):
                    formula_assignments.append(bits)
                if is_ld_set(graph, selected):
                    direct_assignments.append(bits)
            self.assertEqual(set(formula_assignments), set(direct_assignments))


if __name__ == "__main__":
    unittest.main()

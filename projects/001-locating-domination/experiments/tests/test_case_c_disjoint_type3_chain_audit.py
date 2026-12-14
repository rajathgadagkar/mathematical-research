import sys
import unittest
from pathlib import Path

import networkx as nx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from case_c_disjoint_type3_chain_audit import (
    analyse_boolean_chain,
    analyse_disjoint_mus,
)


def clause(kind, literals):
    return {"type": kind, "literals": literals}


class DisjointType3BooleanChainTests(unittest.TestCase):
    def test_canonical_chain_is_detected(self):
        clauses = [
            clause("terminal_a", [[0, False]]),
            clause("terminal_b", [[2, True]]),
            clause("c4", [[0, True], [1, False]]),
            clause("c4", [[1, True], [2, False]]),
        ]
        result = analyse_boolean_chain(clauses)
        self.assertTrue(result["valid"])
        self.assertEqual(result["support_path"], [0, 1, 2])
        self.assertNotEqual(
            result["middle_value_forced_by_terminal_a_side"],
            result["middle_value_forced_by_terminal_b_side"],
        )

    def test_sign_reversed_and_relabelled_chain_is_detected(self):
        # Rename u,v,w to 7,3,9 and complement all three variables.
        clauses = [
            clause("terminal_a", [[7, True]]),
            clause("terminal_b", [[3, False]]),
            clause("c4", [[7, False], [9, True]]),
            clause("c4", [[9, False], [3, True]]),
        ]
        self.assertTrue(analyse_boolean_chain(clauses)["valid"])

    def test_disconnected_binary_constraints_are_rejected(self):
        clauses = [
            clause("terminal_a", [[0, False]]),
            clause("terminal_b", [[2, True]]),
            clause("c4", [[0, True], [1, False]]),
            clause("c4", [[2, False], [3, True]]),
        ]
        self.assertFalse(analyse_boolean_chain(clauses)["valid"])

    def test_same_middle_value_is_rejected(self):
        clauses = [
            clause("terminal_a", [[0, False]]),
            clause("terminal_b", [[2, True]]),
            clause("c4", [[0, True], [1, False]]),
            clause("c4", [[1, False], [2, False]]),
        ]
        self.assertFalse(analyse_boolean_chain(clauses)["valid"])


    def test_order14_disjoint_square_example_has_cross_matching_chain(self):
        # First disjoint-square example in the user's complete report.
        graph6 = "M???E?wH`gR?Q_P_?"
        H = nx.from_graph6_bytes(graph6.encode("ascii"))
        graph_record = {
            "graph6": graph6,
            "order": 14,
            "terminals": [0, 7],
            "terminal_neighbours": [11, 1],
        }
        matching_result = {
            "matching_index": 2,
            "anchor_mates": [4, 12],
            "matching": [[1, 12], [2, 9], [3, 8], [4, 11], [5, 10], [6, 13]],
            "free_variable_edges": [[2, 9], [3, 8], [5, 10], [6, 13]],
        }
        clauses = [
            clause("terminal_a", [[1, False]]),
            clause("terminal_b", [[3, True]]),
            {
                **clause("c4", [[1, True], [2, False]]),
                "cycle_vertices": [3, 4, 8, 11],
                "outside_pair": [3, 4],
                "third_neighbours": [10, 12],
            },
            {
                **clause("c4", [[2, True], [3, False]]),
                "cycle_vertices": [1, 6, 12, 13],
                "outside_pair": [12, 13],
                "third_neighbours": [4, 5],
            },
        ]
        mus = {
            "size": 4,
            "constraint_type_counts": {
                "c4": 2, "terminal_a": 1, "terminal_b": 1
            },
            "clauses": clauses,
        }
        result = analyse_disjoint_mus(H, graph_record, matching_result, mus)
        self.assertTrue(result["all_checks_pass"])
        self.assertEqual(result["cross_matching_edge"], [5, 10])
        self.assertEqual(result["boolean_chain"]["support_path"], [1, 2, 3])

    def test_nonunit_terminal_clause_is_rejected(self):
        clauses = [
            clause("terminal_a", [[0, False], [4, True]]),
            clause("terminal_b", [[2, True]]),
            clause("c4", [[0, True], [1, False]]),
            clause("c4", [[1, True], [2, False]]),
        ]
        self.assertFalse(analyse_boolean_chain(clauses)["valid"])


if __name__ == "__main__":
    unittest.main()

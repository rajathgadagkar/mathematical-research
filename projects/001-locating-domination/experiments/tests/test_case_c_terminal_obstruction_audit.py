"""Regression fixtures for the Case-C terminal obstruction classifier."""
import sys
import unittest
from pathlib import Path

import networkx as nx

EXPERIMENTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS_DIR))

from case_c_terminal_obstruction_audit import analyse_matching


class CaseCTerminalObstructionAuditTests(unittest.TestCase):
    def test_terminal_clauses_force_opposite_endpoints_of_one_matching_edge(self):
        graph = nx.from_graph6_bytes(b"I?b@f@WJ?")
        matching = ((0, 5), (1, 7), (2, 9), (4, 8))
        result = analyse_matching(graph, (3, 6), (8, 2), matching)
        self.assertEqual(
            result["classification"],
            "adjacent_anchor_mates_third_neighbours_matched",
        )
        self.assertEqual(len(result["muses"]), 1)
        self.assertEqual(result["muses"][0]["size"], 2)
        self.assertEqual(
            result["structural_certificate"]["terminal_conflict_matching_edge"],
            [0, 5],
        )
        self.assertEqual(
            set(map(tuple, result["mus_support_matching_edges"])),
            {(0, 5), (1, 7), (2, 9)},
        )

    def test_adjacent_anchor_mates_have_terminal_rooted_square_obstruction(self):
        graph = nx.from_graph6_bytes(b"O???C@_EAgW_g_J??[?U?")
        matching = (
            (0, 12), (1, 11), (2, 8), (4, 13),
            (5, 10), (6, 14), (7, 15),
        )
        result = analyse_matching(graph, (3, 9), (10, 4), matching)
        self.assertEqual(
            result["classification"],
            "adjacent_anchor_mates_third_neighbours_not_matched_c4_obstruction",
        )
        self.assertEqual(result["muses"][0]["size"], 3)
        self.assertEqual(
            result["structural_certificate"]["terminal_rooted_square_sides"],
            ["a-side"],
        )
        self.assertEqual(len(result["mus_support_matching_edges"]), 4)

    def test_nonadjacent_anchor_mates_have_four_clause_two_variable_core(self):
        graph = nx.from_graph6_bytes(b"Q??????o@oE_I_F??wCB?OWAA_?")
        matching = (
            (0, 17), (2, 10), (3, 11), (4, 12),
            (5, 13), (6, 14), (7, 16), (8, 15),
        )
        result = analyse_matching(graph, (1, 9), (16, 0), matching)
        self.assertEqual(
            result["classification"],
            "nonadjacent_anchor_mates_two_c4_clause_obstruction",
        )
        self.assertEqual(result["muses"][0]["size"], 4)
        self.assertTrue(
            result["structural_certificate"][
                "four_binary_clause_sign_patterns_cover_all_assignments"
            ]
        )
        self.assertEqual(len(result["mus_support_matching_edges"]), 4)


if __name__ == "__main__":
    unittest.main()

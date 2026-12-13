"""Regression tests for exhaustive alternate matching search."""

import sys
import unittest
from pathlib import Path

import networkx as nx

EXPERIMENTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS_DIR))

from case_c_matching_orientation_audit import is_ld_set
from case_c_terminal_clean_all_matchings import analyse_graph


class CaseCTerminalCleanAllMatchingsTests(unittest.TestCase):
    def test_alternate_matching_repairs_order_eighteen_example_one(self):
        graph6 = "Q??????o@oE_I_F??wCB?OWAA_?"
        H = nx.from_graph6_bytes(graph6.encode("ascii"))

        result = analyse_graph(H, graph6)

        self.assertFalse(result["initial_has_terminal_clean_transversal"])
        self.assertEqual(result["search"]["status"], "alternate_matching_found")
        self.assertGreater(
            result["search"]["perfect_matchings_tested_including_initial"], 1
        )
        self.assertTrue(is_ld_set(H, set(result["search"]["witness"])))

    def test_alternate_matching_repairs_order_eighteen_example_two(self):
        graph6 = "Q????A?o@_X?QGBG?q@E?Co?d??"
        H = nx.from_graph6_bytes(graph6.encode("ascii"))

        result = analyse_graph(H, graph6)

        self.assertFalse(result["initial_has_terminal_clean_transversal"])
        self.assertEqual(result["search"]["status"], "alternate_matching_found")
        self.assertGreater(
            result["search"]["perfect_matchings_tested_including_initial"], 1
        )
        self.assertTrue(is_ld_set(H, set(result["search"]["witness"])))


if __name__ == "__main__":
    unittest.main()

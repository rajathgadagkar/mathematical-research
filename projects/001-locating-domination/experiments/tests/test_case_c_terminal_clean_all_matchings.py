"""Regression tests for exhaustive alternate matching search."""

import sys
import unittest
from pathlib import Path

import networkx as nx

EXPERIMENTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS_DIR))

from case_c_matching_orientation_audit import is_ld_set
from case_c_terminal_clean_all_matchings import (
    analyse_graph,
    alternating_cycle_decomposition,
    matching_after_cycle_switches,
)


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

    def test_symmetric_difference_is_decomposed_into_alternating_cycles(self):
        initial = ((0, 1), (2, 3), (4, 5), (6, 7))
        alternate = ((0, 3), (1, 2), (4, 7), (5, 6))

        cycles = alternating_cycle_decomposition(initial, alternate)

        self.assertEqual([cycle["length"] for cycle in cycles], [4, 4])
        self.assertEqual(
            [cycle["edge_types"] for cycle in cycles],
            [
                ["initial", "alternate", "initial", "alternate"],
                ["initial", "alternate", "initial", "alternate"],
            ],
        )
        rebuilt = matching_after_cycle_switches(
            initial, cycles, (0, 1)
        )
        self.assertEqual(set(rebuilt), set(alternate))

    def test_alternate_matching_recovery_has_a_verified_partial_cycle_switch(self):
        graph6 = "Q??????o@oE_I_F??wCB?OWAA_?"
        H = nx.from_graph6_bytes(graph6.encode("ascii"))

        result = analyse_graph(H, graph6)
        switch = result["search"]["switch_analysis"]
        local = switch["local_cycle_switch_minimum"]

        self.assertGreater(switch["alternating_cycle_count"], 0)
        self.assertTrue(
            all(length >= 4 and length % 2 == 0
                for length in switch["alternating_cycle_lengths"])
        )
        self.assertGreaterEqual(local["minimum_changed_matching_edges"], 1)
        self.assertGreaterEqual(local["submatching_candidates_checked"], 1)
        self.assertTrue(is_ld_set(H, set(local["witness"])))


if __name__ == "__main__":
    unittest.main()

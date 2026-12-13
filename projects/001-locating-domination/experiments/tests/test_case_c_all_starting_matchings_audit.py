"""Regression tests for the all-starting-matchings Case-C audit."""

import sys
import unittest
from pathlib import Path

import networkx as nx

EXPERIMENTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS_DIR))

from case_c_matching_orientation_audit import all_perfect_matchings, is_ld_set, matching_key
from case_c_all_starting_matchings_audit import analyse_recovery_record


class CaseCAllStartingMatchingsAuditTests(unittest.TestCase):
    def test_petersen_perfect_matchings_are_enumerated_once(self):
        graph = nx.petersen_graph()
        matchings = [matching_key(m) for m in all_perfect_matchings(graph)]

        self.assertEqual(len(matchings), 6)
        self.assertEqual(len(set(matchings)), 6)
        for matching in matchings:
            vertices = [v for edge in matching for v in edge]
            self.assertEqual(set(vertices), set(graph.nodes()))
            self.assertEqual(len(vertices), len(set(vertices)))
            self.assertTrue(all(graph.has_edge(u, v) for u, v in matching))

    def _exceptional_order_18_record(self):
        return {
            "order": 18,
            "graph6": "Q????A?WA_T?k?DG?s?M?Ao?HO?",
            "terminals": [1, 10],
            "terminal_neighbours": [9, 3],
            "initial_matching": [
                [0, 11], [2, 9], [3, 12], [4, 17],
                [5, 13], [6, 15], [7, 16], [8, 14],
            ],
        }

    def test_exceptional_order_18_graph_all_starting_matchings(self):
        result = analyse_recovery_record(self._exceptional_order_18_record())

        self.assertEqual(result["perfect_matchings_enumerated"], 13)
        self.assertEqual(result["matchings_with_baseline_ld_transversal"], 5)
        self.assertEqual(result["matchings_failing_at_baseline"], 8)
        self.assertEqual(result["baseline_failures_repaired_by_one_cycle"], 8)
        self.assertEqual(result["baseline_failures_without_one_cycle_repair"], 0)
        self.assertTrue(
            result["all_starting_matchings_work_or_have_one_cycle_repair"]
        )
        self.assertEqual(
            result["alternating_cycles_examined_across_failing_matchings"], 66
        )
        self.assertEqual(result["successful_single_cycle_switches"], 30)
        self.assertEqual(
            result["shortest_repair_cycle_length_histogram"],
            {"10": 6, "12": 2},
        )

        H = nx.from_graph6_bytes(result["graph6"].encode("ascii"))
        for matching_result in result["matching_results"]:
            if matching_result["baseline_witness"] is not None:
                self.assertTrue(
                    is_ld_set(H, set(matching_result["baseline_witness"]))
                )
            for repair in matching_result["shortest_successful_switches"]:
                self.assertTrue(
                    is_ld_set(H, set(repair["locating_dominating_witness"]))
                )

    def test_stored_alternate_witness_is_independently_validated(self):
        record = self._exceptional_order_18_record()
        record["search"] = {
            "status": "alternate_matching_found",
            "witness_matching": [
                [0, 8], [2, 11], [3, 12], [4, 16],
                [5, 13], [6, 14], [7, 15], [9, 17],
            ],
        }
        result = analyse_recovery_record(record)

        self.assertTrue(result["stored_alternate_witness_validated"])
        self.assertEqual(
            result["stored_alternate_witness_matching"],
            record["search"]["witness_matching"],
        )


if __name__ == "__main__":
    unittest.main()

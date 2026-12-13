"""Tests for exhaustive one-cycle exchange neighbourhood enumeration."""

import sys
import unittest
from pathlib import Path

import networkx as nx

EXPERIMENTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS_DIR))

from case_c_matching_orientation_audit import is_ld_set, matching_key
from case_c_one_cycle_exchange_audit import (
    analyse_recovery_record,
    enumerate_simple_alternating_cycles,
    flip_one_alternating_cycle,
    validate_perfect_matching,
)


class CaseCOneCycleExchangeAuditTests(unittest.TestCase):
    def test_enumerates_a_single_alternating_four_cycle(self):
        core = nx.cycle_graph(4)
        matching = ((0, 1), (2, 3))

        cycles = enumerate_simple_alternating_cycles(core, matching)

        self.assertEqual(len(cycles), 1)
        self.assertEqual(cycles[0]["length"], 4)
        switched = flip_one_alternating_cycle(matching, cycles[0])
        self.assertEqual(
            set(switched),
            { (0, 3), (1, 2) },
        )
        self.assertEqual(validate_perfect_matching(core, switched), switched)

    def test_enumerates_disjoint_alternating_cycles_without_duplicates(self):
        matching = ((0, 1), (2, 3), (4, 5), (6, 7))
        alternate_edges = ((0, 3), (1, 2), (4, 7), (5, 6))
        core = nx.Graph()
        core.add_nodes_from(range(8))
        core.add_edges_from(matching)
        core.add_edges_from(alternate_edges)

        cycles = enumerate_simple_alternating_cycles(core, matching)

        self.assertEqual([cycle["length"] for cycle in cycles], [4, 4])
        switched_all = set(matching)
        for cycle in cycles:
            switched_all = (
                switched_all - {tuple(edge) for edge in cycle["matching_edges"]}
                | {tuple(edge) for edge in cycle["nonmatching_edges"]}
            )
        self.assertEqual(switched_all, set(alternate_edges))

    def _recovery_record(self, graph6):
        H = nx.from_graph6_bytes(graph6.encode("ascii"))
        terminals = tuple(sorted(
            vertex for vertex, degree in H.degree() if degree == 2
        ))
        s, t = terminals
        a = next(vertex for vertex in H.neighbors(s) if vertex != t)
        b = next(vertex for vertex in H.neighbors(t) if vertex != s)
        core = H.copy()
        core.remove_nodes_from(terminals)
        initial_matching = matching_key(
            nx.max_weight_matching(core, maxcardinality=True)
        )
        return {
            "order": H.number_of_nodes(),
            "graph6": graph6,
            "terminals": list(terminals),
            "terminal_neighbours": [a, b],
            "initial_matching": [list(edge) for edge in initial_matching],
        }

    def test_order_eighteen_recovery_one_has_a_single_cycle_repair(self):
        graph6 = "Q??????o@oE_I_F??wCB?OWAA_?"
        result = analyse_recovery_record(self._recovery_record(graph6))

        self.assertTrue(result["one_cycle_repair_found"])
        self.assertGreater(result["alternating_cycles_examined"], 0)
        self.assertGreater(result["successful_single_cycle_switches"], 0)
        for cycle in result["cycles"]:
            if cycle["successful"]:
                H = nx.from_graph6_bytes(graph6.encode("ascii"))
                self.assertTrue(
                    is_ld_set(H, set(cycle["locating_dominating_witness"]))
                )

    def test_order_eighteen_recovery_two_has_a_single_cycle_repair(self):
        graph6 = "Q????A?o@_X?QGBG?q@E?Co?d??"
        result = analyse_recovery_record(self._recovery_record(graph6))

        self.assertTrue(result["one_cycle_repair_found"])
        self.assertGreater(result["alternating_cycles_examined"], 0)
        self.assertGreater(result["successful_single_cycle_switches"], 0)


if __name__ == "__main__":
    unittest.main()

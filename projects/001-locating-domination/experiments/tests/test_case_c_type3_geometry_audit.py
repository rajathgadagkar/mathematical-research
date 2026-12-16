import networkx as nx
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from case_c_type3_geometry_audit import (
    cycle_profile,
    edge,
    sign_pattern_audit,
)


class Type3GeometryAuditTests(unittest.TestCase):
    def test_four_sign_patterns(self):
        by_type = {
            "terminal_a": [{"literals": [[0, False], [1, False]]}],
            "terminal_b": [{"literals": [[0, True], [1, True]]}],
            "c4": [
                {"literals": [[0, False], [1, True]]},
                {"literals": [[0, True], [1, False]]},
            ],
        }
        result = sign_pattern_audit(by_type)
        self.assertTrue(result["valid"])
        self.assertTrue(result["terminal_pair_complementary"])
        self.assertTrue(result["c4_pair_complementary"])
        self.assertEqual(
            {tuple(x) for x in result["signatures"]},
            {(False, False), (False, True), (True, False), (True, True)},
        )

    def test_missing_sign_pattern_is_rejected(self):
        by_type = {
            "terminal_a": [{"literals": [[0, False], [1, False]]}],
            "terminal_b": [{"literals": [[0, True], [1, True]]}],
            "c4": [
                {"literals": [[0, False], [1, True]]},
                {"literals": [[0, False], [1, True]]},
            ],
        }
        result = sign_pattern_audit(by_type)
        self.assertFalse(result["valid"])

    def test_two_squares_share_one_matching_edge(self):
        # Pass sorted vertex sets, deliberately not the cycle traversal order.
        cycle1_vertices = [7, 8, 15, 16]
        cycle2_vertices = [0, 8, 15, 17]
        cycles_in_order = ([7, 16, 8, 15], [0, 17, 8, 15])
        H = nx.Graph()
        for cyc in cycles_in_order:
            for i in range(4):
                H.add_edge(cyc[i], cyc[(i + 1) % 4])
        M = {
            edge(7, 16), edge(8, 15), edge(0, 17), edge(6, 14)
        }
        p1 = cycle_profile(H, cycle1_vertices, M)
        p2 = cycle_profile(H, cycle2_vertices, M)
        self.assertTrue(p1["valid_ordered_c4"])
        self.assertTrue(p1["alternating_with_matching"])
        self.assertTrue(p2["valid_ordered_c4"])
        self.assertTrue(p2["alternating_with_matching"])
        e1 = {tuple(e) for e in p1["cycle_edges"]}
        e2 = {tuple(e) for e in p2["cycle_edges"]}
        m1 = {tuple(e) for e in p1["matching_edges_on_cycle"]}
        m2 = {tuple(e) for e in p2["matching_edges_on_cycle"]}
        self.assertEqual(e1 & e2, {edge(8, 15)})
        self.assertEqual(m1 & m2, {edge(8, 15)})

    def test_nonalternating_cycle_is_detected(self):
        cycle = [0, 1, 2, 3]
        H = nx.Graph()
        H.add_edges_from([(0, 1), (1, 2), (2, 3), (3, 0)])
        M = {edge(0, 1)}
        profile = cycle_profile(H, cycle, M)
        self.assertTrue(profile["valid_ordered_c4"])
        self.assertFalse(profile["alternating_with_matching"])


if __name__ == "__main__":
    unittest.main()

"""Regression tests for separating completion and terminal signature constraints."""

import sys
import unittest
from pathlib import Path

import networkx as nx

EXPERIMENTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS_DIR))

from case_c_terminal_clean_audit import profile_one_matching


class CaseCTerminalCleanAuditTests(unittest.TestCase):
    def test_order_ten_example_has_completion_ld_sets_and_terminal_collision(self):
        graph6 = "I?b@f@WF?"
        H = nx.from_graph6_bytes(graph6.encode("ascii"))
        terminals = tuple(sorted(v for v, degree in H.degree() if degree == 2))
        s, t = terminals
        a = next(v for v in H.neighbors(s) if v != t)
        b = next(v for v in H.neighbors(t) if v != s)

        G = H.copy()
        G.remove_nodes_from((s, t))
        G.add_edge(a, b)
        matching = ((0, 7), (1, 5), (3, 8), (4, 9))

        result = profile_one_matching(H, G, matching, (a, b), (a, b))
        counts = result["counts"]
        self.assertEqual(counts["orientations"], 4)
        self.assertEqual(counts["completion_ld"], 3)
        self.assertEqual(counts["original_H_ld"], 2)
        self.assertEqual(counts["terminal_failure_a"], 1)
        self.assertEqual(counts.get("terminal_failure_b", 0), 0)
        self.assertEqual(counts["terminal_clean_completion_ld"], 2)


if __name__ == "__main__":
    unittest.main()

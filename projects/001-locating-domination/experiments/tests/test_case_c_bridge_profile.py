"""Regression tests for the Case-C cubic completion profile."""

import sys
import unittest
from pathlib import Path

import networkx as nx

EXPERIMENTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS_DIR))

from case_c_bridge_profile import cubic_completion_profile, profile_graph


class CaseCBridgeProfileTests(unittest.TestCase):
    def test_known_bridgeless_order_ten_case(self):
        graph6 = "I?B@t`ge?"
        graph = nx.from_graph6_bytes(graph6.encode("ascii"))

        profile = profile_graph(graph, graph6)
        self.assertIsNotNone(profile)
        self.assertEqual(profile["category"], "bridgeless")
        self.assertEqual(profile["bridge_count"], 0)

        completion = profile["cubic_completion"]
        self.assertEqual(completion["order"], 8)
        self.assertTrue(completion["connected"])
        self.assertTrue(completion["cubic"])
        self.assertTrue(completion["core_twin_free"])
        self.assertEqual(completion["core_twin_pairs"], [])
        self.assertTrue(completion["twin_free"])
        self.assertTrue(completion["triangle_free"])
        self.assertEqual(completion["twin_pairs"], [])
        self.assertEqual(completion["triangle_count"], 0)

    def test_completion_is_cubic_and_retains_its_anchor_edge(self):
        graph6 = "I?B@t`ge?"
        graph = nx.from_graph6_bytes(graph6.encode("ascii"))
        degrees = dict(graph.degree())
        terminals = tuple(sorted(v for v, degree in degrees.items() if degree == 2))
        s, t = terminals
        a = next(v for v in graph.neighbors(s) if v != t)
        b = next(v for v in graph.neighbors(t) if v != s)

        profile = cubic_completion_profile(graph, s, t, a, b)
        self.assertTrue(profile["cubic"])
        self.assertTrue(profile["connected"])
        self.assertEqual(profile["order"], graph.number_of_nodes() - 2)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Regression tests for the Project 001 graph6 and exact LD checker."""

import importlib.util
from pathlib import Path
import sys
import unittest

SCRIPT = Path(__file__).parents[1] / "ld_audit.py"
SPEC = importlib.util.spec_from_file_location("ld_audit", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
ld = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = ld
SPEC.loader.exec_module(ld)


class Graph6AndLocatingDominationTests(unittest.TestCase):
    def test_k4_is_cubic_but_not_twin_free(self):
        graph = ld.parse_graph6("C~")
        self.assertEqual(graph.n, 4)
        self.assertEqual(graph.edge_count, 6)
        self.assertTrue(ld.is_connected(graph))
        self.assertTrue(ld.is_cubic(graph))
        self.assertFalse(ld.is_twin_free(graph))
        gamma, _, _ = ld.exact_gamma_ld(graph)
        self.assertEqual(gamma, 3)

    def test_triangular_prism(self):
        graph = ld.parse_graph6("E{Sw")
        self.assertEqual(graph.n, 6)
        self.assertEqual(graph.edge_count, 9)
        self.assertTrue(ld.is_connected(graph))
        self.assertTrue(ld.is_cubic(graph))
        self.assertTrue(ld.is_twin_free(graph))
        gamma, _, witness = ld.exact_gamma_ld(graph)
        self.assertEqual(gamma, 3)
        self.assertTrue(ld.is_locating_dominating(
            graph, sum(1 << v for v in witness)
        ))

    def test_cube(self):
        graph = ld.parse_graph6("Gl_XIS")
        self.assertEqual(graph.n, 8)
        self.assertEqual(graph.edge_count, 12)
        self.assertTrue(ld.is_connected(graph))
        self.assertTrue(ld.is_cubic(graph))
        self.assertTrue(ld.is_twin_free(graph))
        gamma, _, witness = ld.exact_gamma_ld(graph)
        self.assertEqual(gamma, 4)
        self.assertTrue(ld.is_locating_dominating(
            graph, sum(1 << v for v in witness)
        ))

    def test_invalid_sparse6_is_rejected(self):
        with self.assertRaises(ValueError):
            ld.parse_graph6(":A_")

    def test_graph6_order_and_degree_checks(self):
        graph = ld.parse_graph6("Gl_XIS")
        self.assertEqual([x.bit_count() for x in graph.adj], [3] * 8)


if __name__ == "__main__":
    unittest.main()

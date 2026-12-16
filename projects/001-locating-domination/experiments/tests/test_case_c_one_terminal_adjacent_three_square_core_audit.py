from __future__ import annotations

import importlib.util
import sys
import types
import unittest
from pathlib import Path

# The audit script locates its sibling project modules when imported from tests/.
try:
    import case_c_one_terminal_adjacent_three_square_core_audit as module
except ModuleNotFoundError:
    EXPERIMENTS = Path(__file__).resolve().parent.parent
    if str(EXPERIMENTS) not in sys.path:
        sys.path.insert(0, str(EXPERIMENTS))
    import case_c_one_terminal_adjacent_three_square_core_audit as module

class OneTerminalAdjacentThreeSquareAuditTests(unittest.TestCase):
    def test_canonicalization_ignores_free_variable_renaming(self):
        formula_a = [
            [[0, True]],
            [[0, False], [1, True]],
            [[1, False], [2, True]],
            [[2, False], [3, True]],
        ]
        formula_b = [
            [[3, False]],
            [[2, True], [3, True]],
            [[0, False], [2, False]],
            [[0, True], [1, False]],
        ]
        sig_a = module.canonical_three_clause_signature(formula_a, (0, 1, 2))
        sig_b = module.canonical_three_clause_signature(formula_b, (0, 1, 2))
        self.assertEqual(sig_a, sig_b)

    def test_canonicalization_ignores_clause_order(self):
        formula = [
            [[0, True]],
            [[0, False], [1, True]],
            [[1, False], [2, True]],
            [[2, False], [3, True]],
        ]
        sig_forward = module.canonical_three_clause_signature(formula, (0, 1, 2))
        sig_reordered = module.canonical_three_clause_signature(formula, (2, 0, 1))
        self.assertEqual(sig_forward, sig_reordered)

    def test_canonicalization_keeps_terminal_complement_distinguished(self):
        formula = [
            [[0, True]],
            [[0, False], [1, True]],
            [[1, False], [2, True]],
            [[2, False], [3, True]],
        ]
        signature = module.canonical_three_clause_signature(formula, (0, 1, 2))
        literals = {literal for clause in signature for literal in clause}
        self.assertIn((0, 1), literals)
        self.assertNotIn((0, 0), literals)

    def test_canonicalization_rejects_wrong_core_size(self):
        formula = [[[0, True]], [[0, False]], [[1, True]], [[2, True]]]
        with self.assertRaises(ValueError):
            module.canonical_three_clause_signature(formula, (0, 1))

    def test_degree_overload_reports_capacity_and_edges(self):
        edges = {("A", "x"), ("A", "y"), ("A", "z")}
        overloads = module._degree_overloads(edges, {"A": 2, "B": 2})
        self.assertEqual(overloads["A"]["degree"], 3)
        self.assertEqual(overloads["A"]["capacity"], 2)
        self.assertEqual(overloads["A"]["excess"], 1)
        self.assertEqual(len(overloads["A"]["incident_edges"]), 3)

    def test_triangle_detector_finds_matching_triangle(self):
        triangles = module._triangles({("A", "B"), ("A", "x"), ("B", "x")})
        self.assertEqual(triangles, [["A", "B", "x"]])

    def test_triangle_detector_is_order_invariant(self):
        a = module._triangles({("A", "B"), ("A", "x"), ("B", "x")})
        b = module._triangles({("x", "B"), ("x", "A"), ("B", "A")})
        self.assertEqual(a, b)

    def test_conflict_profile_classifies_degree_only(self):
        option = {"nonmatching_edges": [["A", "x"]], "option_id": 0}
        profile = module._conflict_profile(
            set(), set(), {"A": 0}, (option,), (2,)
        )
        self.assertEqual(profile["outcome"], "degree_capacity_only")
        self.assertEqual(profile["overload_contributing_square_clauses"]["A"], [2])

    def test_conflict_profile_classifies_mixed_degree_and_triangle(self):
        option = {
            "nonmatching_edges": [["A", "B"], ["A", "x"], ["B", "x"]],
            "option_id": 0,
        }
        profile = module._conflict_profile(
            set(), set(), {"A": 0, "B": 2}, (option,), (1,)
        )
        self.assertEqual(profile["outcome"], "mixed_degree_and_triangle")
        self.assertTrue(profile["triangles"])

    def test_conflict_profile_classifies_triangle_only(self):
        option = {
            "nonmatching_edges": [["A", "B"], ["A", "x"], ["B", "x"]],
            "option_id": 0,
        }
        profile = module._conflict_profile(
            set(), set(), {"A": 2, "B": 2, "x": 2}, (option,), (1,)
        )
        self.assertEqual(profile["outcome"], "triangle_only")

    def test_vertex_role_mapping(self):
        self.assertEqual(module._vertex_role("A"), "terminal_anchor_mate")
        self.assertEqual(module._vertex_role("B"), "other_anchor_mate")
        self.assertEqual(module._vertex_role("a"), "terminal_leaf")
        self.assertEqual(module._vertex_role("v2-"), "free_matching_endpoint")

    def test_contributor_clause_indices_are_preserved(self):
        first = {"nonmatching_edges": [["z", "p"]], "option_id": 3}
        second = {"nonmatching_edges": [["z", "q"]], "option_id": 1}
        profile = module._conflict_profile(
            set(), set(), {"z": 1}, (first, second), (4, 1)
        )
        self.assertEqual(profile["outcome"], "degree_capacity_only")
        self.assertEqual(profile["overload_contributing_square_clauses"]["z"], [4, 1])

    def test_locally_valid_product_is_not_mislabelled(self):
        option = {"nonmatching_edges": [["u", "v"]], "option_id": 0}
        profile = module._conflict_profile(
            set(), set(), {"u": 2, "v": 2}, (option,), (0,)
        )
        self.assertEqual(profile["outcome"], "locally_valid")


if __name__ == "__main__":
    unittest.main()

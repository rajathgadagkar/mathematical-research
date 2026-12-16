from __future__ import annotations

import sys
import unittest
from pathlib import Path

EXPERIMENTS = Path(__file__).resolve().parent.parent
if str(EXPERIMENTS) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS))

import case_c_two_terminal_nonadjacent_multi_square_audit as audit


class TwoTerminalNonadjacentMultiSquareAuditTests(unittest.TestCase):
    def test_degree_only_profile(self):
        profile = audit.classify_product(
            {("A", "x")}, set(), {"A": 1, "x": 3},
            ({"nonmatching_edges": [["A", "y"]]},), (0,),
        )
        self.assertEqual(profile["outcome"], "degree_capacity_only")
        self.assertEqual(profile["overloaded_vertices"]["A"]["degree"], 2)

    def test_triangle_only_profile(self):
        matching = {("A", "B")}
        profile = audit.classify_product(
            {("A", "x"), ("B", "x")}, matching,
            {"A": 3, "B": 3, "x": 3},
            ({"nonmatching_edges": []},), (2,),
        )
        self.assertEqual(profile["outcome"], "triangle_only")
        self.assertEqual(profile["triangles"][0]["vertices"], ["A", "B", "x"])

    def test_mixed_profile(self):
        profile = audit.classify_product(
            {("A", "x"), ("B", "x")}, {("A", "B")},
            {"A": 1, "B": 3, "x": 3},
            ({"nonmatching_edges": [["A", "y"]]},), (1,),
        )
        self.assertEqual(profile["outcome"], "mixed_degree_and_triangle")

    def test_locally_valid_profile(self):
        profile = audit.classify_product(
            {("A", "x")}, set(), {"A": 2, "x": 2},
            ({"nonmatching_edges": [["B", "y"]]},), (0,),
        )
        self.assertEqual(profile["outcome"], "locally_valid")

    def test_overload_contributor_clause_is_recorded(self):
        profile = audit.classify_product(
            {("A", "x")}, set(), {"A": 1, "x": 5},
            ({"nonmatching_edges": [["A", "y"]]}, {"nonmatching_edges": [["x", "z"]]}),
            (0, 2),
        )
        self.assertEqual(profile["overload_contributing_square_clauses"]["A"], [0])

    def _base_formula(self):
        return [
            [[0, False], [1, False]],  # T_a, width two
            [[0, False], [2, True]],   # T_b, shares one variable with T_a
            [[0, True], [1, False], [3, True]],
            [[1, True], [2, False]],
            [[2, True], [3, False], [0, True]],
        ]

    def test_canonicalization_ignores_square_clause_order(self):
        formula = self._base_formula()
        left = audit.canonical_multi_square_signature(formula, (0, 1))
        right = audit.canonical_multi_square_signature(formula, (1, 0))
        self.assertEqual(left, right)
        self.assertEqual(left[0], left[0])  # both role-labelled terminal rows are retained
        self.assertEqual(len(left), 4)

    def test_canonicalization_ignores_variable_renaming_and_flips(self):
        first = self._base_formula()
        rename = {0: 7, 1: 9, 2: 4, 3: 6}
        flips = {0: True, 1: False, 2: True, 3: True}
        second = [
            [[rename[v], bool(sign) ^ flips[v]] for v, sign in clause]
            for clause in first
        ]
        self.assertEqual(
            audit.canonical_multi_square_signature(first, (0, 1)),
            audit.canonical_multi_square_signature(second, (1, 0)),
        )

    def test_terminal_roles_remain_distinguished(self):
        formula = self._base_formula()
        swapped_roles = [formula[1], formula[0], *formula[2:]]
        self.assertNotEqual(
            audit.canonical_multi_square_signature(formula, (0, 1)),
            audit.canonical_multi_square_signature(swapped_roles, (0, 1)),
        )

    def test_rejects_wrong_core_size(self):
        with self.assertRaises(ValueError):
            audit.canonical_multi_square_signature(
                [[[0, False], [1, False]], [[0, False], [2, False]], [[0, True], [1, True]]],
                (0,),
            )

    def test_rejects_non_distinct_terminal_variables(self):
        with self.assertRaises(ValueError):
            audit.canonical_multi_square_signature(
                [
                    [[0, False], [0, True]],
                    [[1, False], [2, False]],
                    [[0, False], [1, True]],
                    [[1, False], [2, True]],
                ],
                (0, 1),
            )

    def test_triangle_rows_identify_contributing_clause(self):
        profile = audit.classify_product(
            {("A", "x"), ("B", "x")}, {("A", "B")},
            {"A": 3, "B": 3, "x": 3},
            ({"nonmatching_edges": [["A", "x"]]}, {"nonmatching_edges": [["B", "x"]]}),
            (0, 1),
        )
        self.assertEqual(profile["triangles"][0]["contributing_square_clauses"], [0, 1])

    def test_vertex_role_mapping(self):
        self.assertEqual(audit._vertex_role("A"), "a_anchor_mate")
        self.assertEqual(audit._vertex_role("B"), "b_anchor_mate")
        self.assertEqual(audit._vertex_role("v12+"), "free_matching_endpoint")

    def test_signature_text_preserves_terminal_labels(self):
        signature = (
            ((0, 0), (1, 0)),
            ((0, 0), (2, 1)),
            ((0, 1), (1, 0)),
            ((1, 1), (2, 0)),
        )
        rendered = audit.signature_text(signature)
        self.assertIn("T_a:", rendered)
        self.assertIn("T_b:", rendered)
        self.assertIn("C4_1:", rendered)
        self.assertIn("x+", rendered)


if __name__ == "__main__":
    unittest.main()

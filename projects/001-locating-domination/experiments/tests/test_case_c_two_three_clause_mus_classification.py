from __future__ import annotations

import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from case_c_two_three_clause_mus_classification import (
    adjacent_one_terminal_pair_audit,
    classify_small_mus_structures,
    falsifying_fraction,
    formula_satisfiable,
    is_mus,
    union_bound_guarantees_satisfiable,
)


class CaseCTwoThreeClauseMusClassificationTests(unittest.TestCase):
    def test_clause_falsifying_probability(self):
        self.assertEqual(falsifying_fraction(1), Fraction(1, 2))
        self.assertEqual(falsifying_fraction(2), Fraction(1, 4))
        self.assertEqual(falsifying_fraction(3), Fraction(1, 8))

    def test_union_bound_for_two_or_three_wide_clauses(self):
        self.assertTrue(union_bound_guarantees_satisfiable([2, 2]))
        self.assertTrue(union_bound_guarantees_satisfiable([2, 2, 2]))

    def test_unit_plus_two_binary_clauses_is_not_ruled_out_by_union_bound(self):
        self.assertFalse(union_bound_guarantees_satisfiable([1, 2, 2]))

    def test_unit_plus_two_binary_can_be_a_mus_abstractly(self):
        # This abstract MUS is precisely why the Case-C graph geometry is needed.
        formula = (
            (("R", True),),
            (("R", False), ("Q", True)),
            (("R", False), ("Q", False)),
        )
        self.assertTrue(is_mus(formula))

    def test_size_two_terminal_units_are_mus_iff_complementary(self):
        self.assertTrue(is_mus(((('R', True),), (('R', False),))))
        self.assertFalse(is_mus(((('R', True),), (('R', True),))))

    def test_two_terminal_units_and_one_c4_have_unique_complementary_clause(self):
        result = classify_small_mus_structures()
        self.assertTrue(result["two_terminal_units_plus_one_c4"]["only_complementary_clause_survives"])
        row = result["two_terminal_units_plus_one_c4"]["unsatisfiable_c4_candidates"][0]
        self.assertEqual(row["c4_clause"], (("R", False), ("Q", False)))
        self.assertTrue(row["is_mus"])

    def test_adjacent_one_terminal_branch_has_one_boolean_unsat_pair(self):
        result = adjacent_one_terminal_pair_audit()
        self.assertTrue(result["all_other_pairs_satisfiable"])
        self.assertEqual(result["unique_forbidden_sign_pattern"], ["A_plus", "B_minus"])

    def test_unique_unsat_pair_is_minimal(self):
        formula = (
            (("R", True),),
            (("R", False), ("Q", True)),
            (("Q", False), ("R", False)),
        )
        self.assertFalse(formula_satisfiable(formula))
        self.assertTrue(is_mus(formula))

    def test_forbidden_pair_has_triangle_witness_edges(self):
        result = adjacent_one_terminal_pair_audit()
        self.assertEqual(
            result["triangle_forbidden_edge_pattern"],
            ["x-q", "q-y", "y-x"],
        )

    def test_a_c4_clause_with_both_anchor_mates_as_third_neighbours_is_redundant(self):
        # Clause R or Q is automatically true under the R terminal unit.
        formula = ((("R", True),), (("R", True), ("Q", True)))
        self.assertTrue(formula_satisfiable(formula))
        self.assertFalse(is_mus(formula))

    def test_nonempty_clause_width_validation(self):
        with self.assertRaises(ValueError):
            falsifying_fraction(0)
        with self.assertRaises(ValueError):
            union_bound_guarantees_satisfiable([2, 0])


if __name__ == "__main__":
    unittest.main()

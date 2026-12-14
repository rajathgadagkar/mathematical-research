from __future__ import annotations

import sys
import unittest
from pathlib import Path

EXPERIMENTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(EXPERIMENTS_DIR))

from case_c_five_clause_mus_abstract_search import (
    canonical_signature,
    clause_false_mask,
    enumerate_all,
    enumerate_branch,
    is_mus_masks,
)


class CaseCFiveClauseAbstractSearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = enumerate_all()

    def test_tarsi_bound_is_four_variables(self):
        self.assertIn("at most four variables", self.result["theorem_bound"])
        self.assertEqual(
            [row["variable_count"] for row in self.result["branches"]["adjacent_anchor_mates"]],
            [1, 2, 3, 4],
        )
        self.assertEqual(
            [row["variable_count"] for row in self.result["branches"]["nonadjacent_anchor_mates"]],
            [2, 3, 4],
        )

    def test_only_allowed_terminal_widths_are_enumerated(self):
        for row in self.result["branches"]["adjacent_anchor_mates"]:
            self.assertEqual(row["terminal_width"], 1)
        for row in self.result["branches"]["nonadjacent_anchor_mates"]:
            self.assertEqual(row["terminal_width"], 2)

    def test_every_reported_class_has_three_c4_clauses_of_width_two_to_four(self):
        for rows in self.result["branches"].values():
            for row in rows:
                for item in row["classes"]:
                    self.assertEqual(len(item["c4_widths"]), 3)
                    self.assertTrue(all(2 <= width <= 4 for width in item["c4_widths"]))

    def test_adjacent_branch_has_abstract_five_clause_mus_candidates(self):
        rows = self.result["branches"]["adjacent_anchor_mates"]
        order_four = next(row for row in rows if row["variable_count"] == 4)
        self.assertEqual(order_four["canonical_five_clause_classes"], 44)
        self.assertEqual(order_four["five_clause_mus_representatives_found"], 288)

    def test_nonadjacent_branch_has_abstract_five_clause_mus_candidates(self):
        rows = self.result["branches"]["nonadjacent_anchor_mates"]
        by_n = {row["variable_count"]: row for row in rows}
        self.assertEqual(by_n[3]["canonical_five_clause_classes"], 46)
        self.assertEqual(by_n[4]["canonical_five_clause_classes"], 26)

    def test_five_clause_chain_is_a_real_abstract_mus(self):
        # R & Q & (not R or X) & (not X or Y) & (not Y or not Q).
        formula = (
            ((0, True),),
            ((1, True),),
            ((0, False), (2, True)),
            ((2, False), (3, True)),
            ((3, False), (1, False)),
        )
        masks = tuple(clause_false_mask(clause, 4) for clause in formula)
        self.assertTrue(is_mus_masks(masks, (1 << 16) - 1))

    def test_five_clause_chain_is_present_in_adjacent_abstract_classification(self):
        formula = (
            ((0, True),), ((1, True),),
            ((0, False), (2, True)),
            ((2, False), (3, True)),
            ((3, False), (1, False)),
        )
        signature = canonical_signature(formula, 4)
        classes = enumerate_branch(4, 1)["classes"]
        signatures = {
            tuple(tuple(tuple(lit) for lit in clause) for clause in item["canonical_formula"])
            for item in classes
        }
        self.assertIn(signature, signatures)

    def test_redundant_clause_prevents_minimality(self):
        formula = (
            ((0, True),), ((1, True),),
            ((0, False), (2, True)),
            ((2, False), (3, True)),
            ((3, False), (1, False)),
        )
        # Replacing the last clause with a duplicate of the first makes the
        # five-clause family non-distinct and non-minimal; the raw falsifying
        # masks also demonstrate that an extra clause cannot certify MUS size.
        masks = tuple(clause_false_mask(clause, 4) for clause in formula[:4]) + (
            clause_false_mask(formula[0], 4),
        )
        self.assertFalse(is_mus_masks(masks, (1 << 16) - 1))

    def test_variable_renaming_and_complementation_preserve_canonical_class(self):
        formula = (
            ((0, True),), ((1, True),),
            ((0, False), (2, True)),
            ((2, False), (3, True)),
            ((3, False), (1, False)),
        )
        transformed = (
            ((3, False),), ((0, False),),
            ((3, True), (2, False)),
            ((2, True), (1, True)),
            ((1, False), (0, True)),
        )
        self.assertEqual(canonical_signature(formula, 4), canonical_signature(transformed, 4))

    def test_c4_clause_order_does_not_change_canonical_signature(self):
        formula = (
            ((0, True),), ((1, True),),
            ((0, False), (2, True)),
            ((2, False), (3, True)),
            ((3, False), (1, False)),
        )
        reordered = (formula[0], formula[1], formula[4], formula[2], formula[3])
        self.assertEqual(canonical_signature(formula, 4), canonical_signature(reordered, 4))

    def test_no_claim_of_graph_realizability_is_made(self):
        self.assertIn("over-approximation", self.result["scope"])
        self.assertIn("No full graph-realizability constraints", self.result["scope"])


if __name__ == "__main__":
    unittest.main()

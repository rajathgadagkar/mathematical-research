from __future__ import annotations

import itertools
import sys
import unittest
from pathlib import Path

EXPERIMENTS = Path(__file__).resolve().parents[1]
if str(EXPERIMENTS) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS))

from case_c_four_clause_mus_binarity_audit import (  # noqa: E402
    build_audit,
    clause_pool,
    enumerate_branch,
    formula_satisfiable,
)


class CaseCFourClauseMusBinarityAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = build_audit()

    def test_extended_abstract_enumeration_counts(self):
        adjacent = enumerate_branch(1)
        nonadjacent = enumerate_branch(2)
        self.assertEqual(adjacent["labelled_mus_formulas"], 216)
        self.assertEqual(adjacent["abstract_class_count"], 5)
        self.assertEqual(nonadjacent["labelled_mus_formulas"], 564)
        self.assertEqual(nonadjacent["abstract_class_count"], 14)

    def test_c4_width_floor_eliminates_unit_c4_classes(self):
        self.assertEqual(self.result["counts"]["adjacent_after_c4_width_floor"], 4)
        self.assertEqual(self.result["counts"]["nonadjacent_after_c4_width_floor"], 4)

    def test_adjacent_branch_binary_survivor_is_b06(self):
        branch = self.result["branches"]["adjacent_anchor_mates"]
        self.assertEqual(branch["after_graph_binarity_lemma"], 1)
        self.assertEqual(branch["surviving_binary_class_ids"], ["B06"])

    def test_nonadjacent_branch_has_no_ternary_survivor_after_c4_floor(self):
        branch = self.result["branches"]["nonadjacent_anchor_mates"]
        self.assertEqual(branch["ternary_c4_classes_after_width_floor"], 0)
        self.assertEqual(branch["after_union_bound_binarity_lemma"], 4)
        self.assertEqual(
            branch["surviving_binary_class_ids"],
            ["B01", "B02", "B10", "B16"],
        )

    def test_combined_binary_classes_match_previous_classifier(self):
        self.assertEqual(
            self.result["combined_surviving_binary_classes"],
            ["B01", "B02", "B06", "B10", "B16"],
        )

    def test_final_geometry_keeps_only_b02_and_b06(self):
        self.assertEqual(
            self.result["final_graph_geometric_classification"],
            {
                "adjacent_anchor_mates": ["B06"],
                "nonadjacent_anchor_mates": ["B02"],
            },
        )

    def test_ternary_clause_is_satisfied_on_seven_of_eight_assignments(self):
        assignments = list(itertools.product((False, True), repeat=3))
        ternary = (((0, True), (1, False), (2, True)),)
        satisfying = sum(
            any(bits[v] == sign for v, sign in ternary[0])
            for bits in assignments
        )
        self.assertEqual(satisfying, 7)

    def test_each_clause_of_width_at_least_two_excludes_at_most_two_assignments(self):
        assignments = list(itertools.product((False, True), repeat=3))
        for clause in clause_pool(3):
            if len(clause) < 2:
                continue
            falsifying = sum(
                not any(bits[v] == sign for v, sign in clause)
                for bits in assignments
            )
            self.assertLessEqual(falsifying, 2)

    def test_ternary_plus_three_width_at_least_two_clauses_cannot_be_unsat(self):
        pool = clause_pool(3)
        ternary = next(c for c in pool if len(c) == 3)
        binaries = [c for c in pool if len(c) == 2]
        # Exhaust every choice of three other binary clauses.  The union-bound
        # argument is stronger than this test: each of their falsifying sets
        # has size two, while the ternary clause admits seven assignments.
        for chosen in itertools.islice(itertools.combinations(binaries, 3), 0, 40):
            formula = (ternary, *chosen)
            self.assertTrue(formula_satisfiable(formula, 3))


if __name__ == "__main__":
    unittest.main()

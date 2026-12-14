from __future__ import annotations

import unittest

from case_c_four_clause_structural_classification import build_reduction


class CaseCFourClauseStructuralClassificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = build_reduction()

    def test_all_24_abstract_classes_are_accounted_for(self):
        self.assertEqual(self.result["counts"]["abstract"], 24)

    def test_binary_c4_requirement_leaves_13_classes(self):
        self.assertEqual(self.result["counts"]["binary_c4_pair"], 13)

    def test_terminal_width_dichotomy_leaves_five_classes(self):
        self.assertEqual(self.result["counts"]["terminal_width_compatible"], 5)
        self.assertEqual(
            self.result["classes_after_terminal_width_dichotomy"],
            ["B01", "B02", "B06", "B10", "B16"],
        )

    def test_adjacent_anchor_branch_has_only_type_iii_b(self):
        self.assertEqual(
            self.result["adjacent_anchor_branch_candidates"], ["B06"]
        )

    def test_nonadjacent_branch_has_four_abstract_candidates(self):
        self.assertEqual(
            self.result["nonadjacent_anchor_branch_candidates"],
            ["B01", "B02", "B10", "B16"],
        )

    def test_graph_theorem_retains_only_type_iii_a_and_type_iii_b(self):
        self.assertEqual(
            self.result["graph_theorem_outcomes"],
            {
                "adjacent_anchor_mates": ["B06"],
                "nonadjacent_anchor_mates": ["B02"],
            },
        )


if __name__ == "__main__":
    unittest.main()

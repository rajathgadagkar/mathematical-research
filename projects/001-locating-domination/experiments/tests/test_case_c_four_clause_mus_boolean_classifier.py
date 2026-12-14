from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from case_c_four_clause_mus_boolean_classifier import (
    analyse_observed_files,
    canonical_signature,
    enumerate_boolean_classes,
    is_minimal_unsatisfiable,
)


class FourClauseBooleanMusClassifierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = enumerate_boolean_classes()
        cls.classes = cls.result["classes"]

    def _find_class(self, formula):
        signature, n = canonical_signature(formula)
        for item in self.classes:
            candidate = tuple(
                tuple((int(v), bool(value)) for v, value in clause)
                for clause in item["canonical_formula"]
            )
            if (candidate, item["variable_count"]) == (signature, n):
                return item
        self.fail("formula did not map to an enumerated canonical class")

    def test_tarsi_bound_exhaustive_counts(self):
        self.assertEqual(self.result["per_variable_count"]["1"]["labelled_role_formulas"], 0)
        self.assertEqual(self.result["per_variable_count"]["2"]["labelled_role_formulas"], 12)
        self.assertEqual(self.result["per_variable_count"]["2"]["canonical_classes"], 2)
        self.assertEqual(self.result["per_variable_count"]["3"]["labelled_role_formulas"], 936)
        self.assertEqual(self.result["per_variable_count"]["3"]["canonical_classes"], 22)
        self.assertEqual(self.result["canonical_class_count"], 24)

    def test_type3a_four_sign_obstruction_class(self):
        formula = (
            ((0, False), (1, False)),
            ((0, True), (1, True)),
            ((0, False), (1, True)),
            ((0, True), (1, False)),
        )
        self.assertTrue(is_minimal_unsatisfiable(formula, 2))
        item = self._find_class(formula)
        self.assertEqual(item["observed_family_label"], "type_iii_a_boolean_pattern")

    def test_other_two_variable_role_pairing_is_not_mislabeled_type3a(self):
        formula = (
            ((0, False), (1, False)),
            ((0, False), (1, True)),
            ((0, True), (1, False)),
            ((0, True), (1, True)),
        )
        self.assertTrue(is_minimal_unsatisfiable(formula, 2))
        item = self._find_class(formula)
        self.assertTrue(item["all_four_sign_patterns_on_two_variables"])
        self.assertFalse(item["terminal_clauses_complementary"])
        self.assertFalse(item["c4_clauses_complementary"])
        self.assertEqual(
            item["observed_family_label"],
            "two_variable_four_signs_other_role_pairing",
        )

    def test_type3b_three_variable_chain_class(self):
        formula = (
            ((0, False),),
            ((2, True),),
            ((0, True), (1, False)),
            ((1, True), (2, False)),
        )
        self.assertTrue(is_minimal_unsatisfiable(formula, 3))
        item = self._find_class(formula)
        self.assertEqual(item["observed_family_label"], "type_iii_b_boolean_chain")

    def test_canonicalization_ignores_variable_names_flips_and_c4_order(self):
        original = (
            ((0, False),), ((2, True),),
            ((0, True), (1, False)), ((1, True), (2, False)),
        )
        renamed_flipped = (
            ((8, True),), ((4, False),),
            ((8, False), (6, True)), ((6, False), (4, True)),
        )
        self.assertEqual(canonical_signature(original), canonical_signature(renamed_flipped))

    def test_rejects_formula_with_repeated_clause(self):
        formula = (
            ((0, False),), ((0, False),),
            ((0, True), (1, False)), ((1, True),),
        )
        self.assertFalse(is_minimal_unsatisfiable(formula, 2))

    def test_observed_file_mapping_and_completeness(self):
        clauses = [
            {"type": "terminal_a", "literals": [[0, False]]},
            {"type": "terminal_b", "literals": [[2, True]]},
            {"type": "c4", "literals": [[0, True], [1, False]]},
            {"type": "c4", "literals": [[1, True], [2, False]]},
        ]
        formula = (
            ((0, False),), ((2, True),),
            ((0, True), (1, False)), ((1, True), (2, False)),
        )
        expected_class = self._find_class(formula)["class_id"]
        graph = {
            "record_type": "case_c_all_matchings_mus_graph",
            "graph6": "fixture", "order": 14,
            "matching_results": [{
                "status": "baseline_failure",
                "anchor_mates_adjacent": True,
                "muses": [{
                    "size": 4,
                    "constraint_type_counts": {"terminal_a": 1, "terminal_b": 1, "c4": 2},
                    "clauses": clauses,
                }],
            }],
        }
        summary = {
            "record_type": "case_c_all_matchings_mus_summary",
            "complete_case_c_input_processed": True,
            "case_c_graphs_processed": 1,
            "candidate_graphs_seen": 1,
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.jsonl"
            path.write_text(json.dumps(graph) + "\n" + json.dumps(summary) + "\n")
            observed = analyse_observed_files([path], self.result)
        self.assertTrue(observed["all_input_files_complete"])
        self.assertEqual(observed["target_muses"], 1)
        self.assertEqual(observed["observed_class_counts"], {expected_class: 1})
        self.assertEqual(observed["unmatched_abstract_classes"], 0)


if __name__ == "__main__":
    unittest.main()

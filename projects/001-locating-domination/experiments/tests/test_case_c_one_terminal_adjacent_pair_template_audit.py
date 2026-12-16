from __future__ import annotations

import copy
import itertools
import sys
import unittest
from pathlib import Path

EXPERIMENTS = Path(__file__).resolve().parent.parent
if str(EXPERIMENTS) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS))

import case_c_five_clause_obstruction_certificates as certificates
import case_c_one_terminal_adjacent_pair_template_audit as audit


FORMULA_33 = [
    [[0, False]],
    [[0, True], [1, False], [2, False]],
    [[0, True], [1, False], [2, True]],
    [[1, True], [2, False]],
    [[1, True], [2, True]],
]

FORMULA_23_MIXED_TREE = [
    [[0, False]],
    [[0, True], [1, False]],
    [[0, True], [1, True], [2, False]],
    [[0, True], [1, True], [2, True], [3, False]],
    [[0, True], [2, True], [3, True]],
]


def fixture_row(formula, variable_count, class_key="synthetic"):
    return {
        "class_key": class_key,
        "composition": "one_terminal_adjacent",
        "formula": copy.deepcopy(formula),
        "variable_count": variable_count,
        "footprint_domains": certificates._build_square_domains(
            formula, variable_count, "one_terminal_adjacent"
        ),
    }


def pair_core_for(row, indices):
    cores = certificates._minimal_infeasible_cores(
        row["formula"], row["variable_count"], "one_terminal_adjacent"
    )
    for core in cores:
        if core["square_clause_indices"] == list(indices):
            return core
    raise AssertionError(f"fixture formula has no pair core at {indices}")


class OneTerminalAdjacentPairTemplateAuditTests(unittest.TestCase):
    def test_width_three_pair_template_exhausts_all_36_degree_combinations(self):
        row = fixture_row(FORMULA_33, 3)
        core = pair_core_for(row, (0, 1))
        result = audit._analyse_pair_core(row, core)
        self.assertEqual(result["base_admissible_option_counts"], [6, 6])
        self.assertEqual(result["product_footprints_checked"], 36)
        self.assertEqual(result["degree_rejected_pairs"], 36)
        self.assertEqual(result["triangle_only_pairs"], 0)
        self.assertEqual(result["locally_valid_pairs"], 0)

    def test_mixed_source_tree_can_reduce_to_degree_only_full_pair_check(self):
        row = fixture_row(FORMULA_23_MIXED_TREE, 4, "synthetic-mixed")
        core = pair_core_for(row, (0, 3))
        self.assertEqual(core["obstruction_kind"], "mixed_degree_and_triangle")
        result = audit._analyse_pair_core(row, core)
        self.assertEqual(result["base_admissible_option_counts"], [2, 6])
        self.assertEqual(result["product_footprints_checked"], 12)
        self.assertEqual(result["degree_rejected_pairs"], 12)
        self.assertEqual(result["triangle_only_pairs"], 0)
        self.assertTrue(result["all_individually_admissible_pairs_degree_rejected"])

    def test_canonicalization_ignores_free_variable_renaming(self):
        original = audit.canonical_pair_signature(FORMULA_33, (0, 1))
        transformed = copy.deepcopy(FORMULA_33)
        # Swap nonterminal matching variables 1 and 2 without changing signs.
        for clause in transformed:
            for literal in clause:
                if literal[0] == 1:
                    literal[0] = 2
                elif literal[0] == 2:
                    literal[0] = 1
        self.assertEqual(original, audit.canonical_pair_signature(transformed, (0, 1)))

    def test_canonicalization_ignores_endpoint_swaps_of_free_variables(self):
        original = audit.canonical_pair_signature(FORMULA_33, (0, 1))
        transformed = copy.deepcopy(FORMULA_33)
        for clause in transformed:
            for literal in clause:
                if literal[0] in (1, 2):
                    literal[1] = not literal[1]
        self.assertEqual(original, audit.canonical_pair_signature(transformed, (0, 1)))

    def test_canonicalization_keeps_terminal_complement_distinguished(self):
        original = audit.canonical_pair_signature(FORMULA_33, (0, 1))
        transformed = copy.deepcopy(FORMULA_33)
        # Change only the square-clause endpoint on the terminal matching pair.
        for clause in transformed[1:3]:
            for literal in clause:
                if literal[0] == 0:
                    literal[1] = False
        changed = audit.canonical_pair_signature(transformed, (0, 1))
        self.assertNotEqual(original, changed)

    def test_width_two_clauses_have_two_individually_admissible_options(self):
        row = fixture_row(FORMULA_23_MIXED_TREE, 4)
        core = pair_core_for(row, (0, 3))
        result = audit._analyse_pair_core(row, core)
        self.assertCountEqual(result["base_admissible_option_counts"], [2, 6])

    def test_pair_core_rejects_wrong_composition(self):
        row = fixture_row(FORMULA_33, 3)
        row["composition"] = "two_terminals_adjacent"
        core = pair_core_for(row | {"composition": "one_terminal_adjacent"}, (0, 1))
        with self.assertRaisesRegex(ValueError, "requires|expected|composition"):
            audit._analyse_pair_core(row, core)

    def test_pair_core_rejects_forged_tree_flag(self):
        row = fixture_row(FORMULA_33, 3)
        core = pair_core_for(row, (0, 1))
        forged = copy.deepcopy(core)
        forged["tree_replay_verified"] = False
        with self.assertRaisesRegex(ValueError, "verified"):
            audit._analyse_pair_core(row, forged)

    def test_pair_core_rejects_missing_deletion_witness(self):
        row = fixture_row(FORMULA_33, 3)
        core = pair_core_for(row, (0, 1))
        forged = copy.deepcopy(core)
        forged["minimality_deletion_witnesses"].pop()
        with self.assertRaisesRegex(ValueError, "two deletion witnesses"):
            audit._analyse_pair_core(row, forged)

    def test_pair_core_rejects_wrong_record_type_at_audit_entry(self):
        with self.assertRaisesRegex(ValueError, "not a five-clause"):
            audit.audit({"record_type": "wrong", "classes": []})

    def test_signature_text_displays_disjunction_and_terminal_role(self):
        signature = audit.canonical_pair_signature(FORMULA_33, (0, 1))
        rendered = audit.signature_text(signature)
        self.assertIn("Z+", rendered)
        self.assertIn(" ∨ ", rendered)

    def test_product_outcome_accounting_is_exhaustive(self):
        row = fixture_row(FORMULA_33, 3)
        core = pair_core_for(row, (0, 1))
        result = audit._analyse_pair_core(row, core)
        self.assertEqual(
            result["product_footprints_checked"],
            result["degree_rejected_pairs"]
            + result["triangle_only_pairs"]
            + result["locally_valid_pairs"],
        )


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

EXPERIMENTS = Path(__file__).resolve().parent.parent
if str(EXPERIMENTS) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS))

import case_c_adjacent_anchor_pair_core_capacity_lemma as audit_module
import case_c_five_clause_all_compositions_local_geometry_audit as geometry
import case_c_five_clause_obstruction_certificates as certificates


def make_class_row(class_key: str, formula: list[list[list[object]]]) -> dict:
    formula = copy.deepcopy(formula)
    variable_count = 4
    composition = "two_terminals_adjacent"
    cores = certificates._minimal_infeasible_cores(
        formula, variable_count, composition
    )
    domains = certificates._build_square_domains(
        formula, variable_count, composition
    )
    return {
        "class_key": class_key,
        "base_class_id": class_key,
        "composition": composition,
        "variable_count": variable_count,
        "anchor_mates_adjacent": True,
        "formula": formula,
        "square_clause_count": 3,
        "footprint_domains": domains,
        "footprint_domains_replay_verified": True,
        "source_formula_rechecked_as_mus": True,
        "minimal_obstruction_cores": cores,
    }


FORMULA_WIDTH2_WIDTH4 = [
    [[0, False]],
    [[1, False]],
    [[0, True], [1, True], [2, False]],
    [[0, True], [1, True], [2, True], [3, False]],
    [[0, True], [3, True]],
]

FORMULA_WIDTH2_WIDTH2 = [
    [[0, False]],
    [[1, False]],
    [[0, True], [2, False]],
    [[0, True], [3, False]],
    [[1, True], [2, True], [3, True]],
]

FORMULA_B_SIDE = [
    [[0, False]],
    [[1, False]],
    [[0, True], [1, True], [2, True], [3, False]],
    [[1, True], [3, True]],
    [[0, True], [1, True], [2, False]],
]


class AdjacentAnchorPairCoreCapacityLemmaTests(unittest.TestCase):
    def _pair_core(self, formula, class_key="synthetic"):
        row = make_class_row(class_key, formula)
        pair_cores = [
            core for core in row["minimal_obstruction_cores"]
            if len(core["square_clause_indices"]) == 2
        ]
        self.assertEqual(len(pair_cores), 1)
        return row, pair_cores[0]

    def test_width_two_width_four_core_has_unique_seed_and_repeated_endpoint(self):
        row, core = self._pair_core(FORMULA_WIDTH2_WIDTH4)
        result = audit_module._analyse_pair_core(row, core)
        self.assertEqual(sorted(result["clause_widths"]), [2, 4])
        self.assertEqual(result["terminal_side"], "A")
        self.assertEqual(result["seed_nonmatching_neighbours_of_repeated_endpoint"],
                         ["a", result["seed_other_endpoint"]])
        self.assertEqual(result["full_pair_combinations_checked"], 144)
        self.assertTrue(result["all_other_options_overload_repeated_endpoint"])

    def test_two_width_two_clauses_share_anchor_padding_and_one_free_endpoint(self):
        row, core = self._pair_core(FORMULA_WIDTH2_WIDTH2)
        result = audit_module._analyse_pair_core(row, core)
        self.assertEqual(sorted(result["clause_widths"]), [2, 2])
        self.assertEqual(
            set(result["raw_set_intersection"]),
            {"A", "B", result["repeated_endpoint"]},
        )
        self.assertTrue(result["all_product_combinations_degree_rejected"])

    def test_B_terminal_case_is_symmetric(self):
        row, core = self._pair_core(FORMULA_B_SIDE)
        result = audit_module._analyse_pair_core(row, core)
        self.assertEqual(result["terminal_side"], "B")
        self.assertIn("b", result["seed_nonmatching_neighbours_of_repeated_endpoint"])
        self.assertEqual(len(result["other_square_options"]), 12)

    def test_every_second_option_has_one_third_neighbour_edge_at_shared_endpoint(self):
        row, core = self._pair_core(FORMULA_WIDTH2_WIDTH4)
        result = audit_module._analyse_pair_core(row, core)
        z = result["repeated_endpoint"]
        self.assertEqual(len(result["other_square_options"]), 12)
        for item in result["other_square_options"]:
            edge = item["third_neighbour_edge_at_z"]
            self.assertIn(z, edge)
            self.assertNotIn("a", edge)
            self.assertNotEqual(item["new_neighbour_of_z"], result["seed_other_endpoint"])

    def test_unique_seed_option_is_degree_feasible_and_saturates_endpoint(self):
        row, core = self._pair_core(FORMULA_WIDTH2_WIDTH4)
        result = audit_module._analyse_pair_core(row, core)
        self.assertEqual(result["base_feasible_seed_outside_pair"],
                         ["A", result["repeated_endpoint"]])
        self.assertEqual(
            set(result["base_feasible_seed_third_neighbours"]),
            {"B", result["seed_other_endpoint"]},
        )

    def test_certificate_tree_and_deletion_witnesses_are_required(self):
        row, core = self._pair_core(FORMULA_WIDTH2_WIDTH4)
        corrupted = copy.deepcopy(core)
        corrupted["exhaustive_search_tree"]["branches"].pop()
        with self.assertRaisesRegex(ValueError, "search tree failed replay"):
            audit_module._analyse_pair_core(row, corrupted)

    def test_minimality_witnesses_are_independently_checked(self):
        row, core = self._pair_core(FORMULA_WIDTH2_WIDTH4)
        corrupted = copy.deepcopy(core)
        corrupted["minimality_deletion_witnesses"][0]["feasible_witness"]["forced_nonmatching_edges"] = []
        with self.assertRaisesRegex(ValueError, "minimality deletion witness"):
            audit_module._analyse_pair_core(row, corrupted)

    def test_wrong_composition_is_rejected(self):
        row, core = self._pair_core(FORMULA_WIDTH2_WIDTH4)
        row["composition"] = "two_terminals_nonadjacent"
        with self.assertRaisesRegex(ValueError, "requires two_terminals_adjacent"):
            audit_module._analyse_pair_core(row, core)

    def test_pair_core_requires_exactly_one_terminal_complement_in_seed(self):
        row, core = self._pair_core(FORMULA_WIDTH2_WIDTH4)
        # A malformed source formula must be rejected before any geometry claim.
        row["formula"][2] = [[2, True], [3, True], [2, False]]
        with self.assertRaises(ValueError):
            audit_module._analyse_pair_core(row, core)

    def test_audit_reconciles_a_synthetic_pair_core(self):
        row = make_class_row("synthetic", FORMULA_WIDTH2_WIDTH4)
        partial = {
            "record_type": "case_c_five_clause_local_obstruction_certificates",
            "counts": {},
            "classes": [row],
        }
        result = audit_module.audit(partial)
        self.assertEqual(result["counts"]["two_terminal_adjacent_classes"], 1)
        self.assertEqual(result["counts"]["two_square_cores_explained"], 1)
        self.assertEqual(result["counts"]["full_pair_combinations_checked"], 144)

    def test_complete_mode_rejects_partial_census(self):
        row = make_class_row("synthetic", FORMULA_WIDTH2_WIDTH4)
        partial = {
            "record_type": "case_c_five_clause_local_obstruction_certificates",
            "counts": {},
            "classes": [row],
        }
        with self.assertRaisesRegex(ValueError, "expected complete"):
            audit_module.audit(partial, require_complete=True)

    def test_wrong_record_type_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "not a five-clause"):
            audit_module.audit({"record_type": "wrong", "classes": []})


if __name__ == "__main__":
    unittest.main()

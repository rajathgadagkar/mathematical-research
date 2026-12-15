from __future__ import annotations

import sys
import unittest
from pathlib import Path

EXPERIMENTS = Path(__file__).resolve().parent.parent
if str(EXPERIMENTS) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS))

import case_c_five_clause_all_compositions_local_geometry_audit as geometry
import case_c_five_clause_obstruction_certificates as certificates
import case_c_adjacent_anchor_single_square_lemma as lemma


class AdjacentAnchorSingleSquareLemmaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.variable_count = 8
        self.formula_disjoint = [
            [[0, True]],
            [[1, True]],
            [[2, True], [3, True]],
            [[4, True], [5, True]],
            [[6, True], [7, True]],
        ]

    def test_width_three_raw_sets_have_isolated_saturated_anchors(self) -> None:
        formula = [
            [[0, True]],
            [[1, True]],
            [[2, True], [3, True], [4, True]],
            [[5, True], [6, True]],
            [[6, False], [7, True]],
        ]
        r_a, r_b, neighbourhoods = lemma._terminal_neighbourhoods(formula)
        self.assertEqual(r_a, "v0+")
        self.assertEqual(r_b, "v1+")
        raw_sets = geometry.c4_raw_vertex_sets(formula[2])
        self.assertEqual(len(raw_sets), 2)
        self.assertTrue(lemma._isolated_anchor(raw_sets[0], "A", neighbourhoods["A"]))
        self.assertTrue(lemma._isolated_anchor(raw_sets[1], "B", neighbourhoods["B"]))

    def test_adjacent_other_anchor_prevents_naive_isolation_for_width_two(self) -> None:
        _, _, neighbourhoods = lemma._terminal_neighbourhoods(self.formula_disjoint)
        raw = {"A", "B", "v2+", "v3+"}
        self.assertFalse(lemma._isolated_anchor(raw, "A", neighbourhoods["A"]))
        self.assertFalse(lemma._isolated_anchor(raw, "B", neighbourhoods["B"]))

    def test_all_width_two_disjoint_terminal_footprints_overload_a_saturated_anchor(self) -> None:
        formula = self.formula_disjoint
        base, forbidden, error = geometry._terminal_base_edges("two_terminals_adjacent", formula)
        self.assertIsNone(error)
        matching = geometry.base_matching(self.variable_count)
        caps = geometry.nonmatching_caps(self.variable_count)
        options = geometry.square_options(formula[2], matching, forbidden)
        self.assertEqual(len(options), 12)
        for option in options:
            merged = set(base) | geometry._normalise_edges(option["nonmatching_edges"])
            valid, reason = geometry._partial_valid(merged, matching, forbidden, caps)
            overloaded = lemma._overloaded_vertices(merged, caps)
            self.assertFalse(valid)
            self.assertEqual(reason, "nonmatching_degree_capacity_exceeded")
            self.assertTrue({"A", "B"}.intersection(overloaded))

    def test_terminal_complement_width_two_clause_has_explicit_escape(self) -> None:
        formula = [
            [[0, True]],
            [[1, True]],
            [[0, False], [2, True]],
            [[3, True], [4, True]],
            [[5, True], [6, True]],
        ]
        witness = lemma.construct_terminal_complement_escape(
            formula, 7, formula[2]
        )
        self.assertEqual(witness["outside_pair"], ["A", "v0-"])
        self.assertEqual(witness["third_neighbours_in_outside_order"], ["B", "v2+"])
        self.assertTrue(witness["degree_valid"])
        self.assertTrue(witness["triangle_free"])

    def test_terminal_complement_escape_is_symmetric_for_B(self) -> None:
        formula = [
            [[0, True]],
            [[1, True]],
            [[1, False], [2, True]],
            [[3, True], [4, True]],
            [[5, True], [6, True]],
        ]
        witness = lemma.construct_terminal_complement_escape(
            formula, 7, formula[2]
        )
        self.assertEqual(witness["outside_pair"], ["B", "v1-"])
        self.assertEqual(witness["third_neighbours_in_outside_order"], ["A", "v2+"])
        self.assertTrue(witness["degree_valid"])

    def test_escape_rejects_clauses_with_both_terminal_complements(self) -> None:
        formula = [
            [[0, True]],
            [[1, True]],
            [[0, False], [1, False]],
            [[2, True], [3, True]],
            [[4, True], [5, True]],
        ]
        with self.assertRaises(ValueError):
            lemma.construct_terminal_complement_escape(formula, 6, formula[2])

    def test_escape_rejects_clause_with_no_terminal_complement(self) -> None:
        with self.assertRaises(ValueError):
            lemma.construct_terminal_complement_escape(
                self.formula_disjoint, self.variable_count, self.formula_disjoint[2]
            )


    def _synthetic_core(self, formula: list[list[list[object]]], variable_count: int) -> dict[str, object]:
        result = certificates._search_subset(
            formula, variable_count, "two_terminals_adjacent", (0,), keep_tree=True
        )
        reduced = certificates._search_subset(
            formula, variable_count, "two_terminals_adjacent", (), keep_tree=False
        )
        deletion_witness = certificates._compact_feasible_witness(
            formula, variable_count, "two_terminals_adjacent", reduced
        )
        self.assertFalse(result["feasible"])
        self.assertEqual(result["status"], "infeasible")
        self.assertIsNotNone(result["tree"])
        return {
            "square_clause_indices": [0],
            "square_clauses": [formula[2]],
            "obstruction_kind": "degree_capacity_only",
            "option_counts": result["option_counts"],
            "exhaustive_search_tree": result["tree"],
            "tree_replay_verified": True,
            "minimality_verified": True,
            "minimality_deletion_witnesses": [{
                "removed_square_clause_index": 0,
                "remaining_square_clause_indices": [],
                "feasible_witness": deletion_witness,
            }],
        }

    def test_full_core_analyser_handles_width_three_mus(self) -> None:
        # Units x,y and three clauses reduce to (z), (not z or w), (not w).
        formula = [
            [[0, True]],
            [[1, True]],
            [[0, False], [1, False], [2, True]],
            [[2, False], [3, True]],
            [[3, False], [0, False]],
        ]
        core = self._synthetic_core(formula, 4)
        row = {
            "class_key": "synthetic-width3",
            "composition": "two_terminals_adjacent",
            "variable_count": 4,
            "formula": formula,
        }
        result = lemma._analyse_core(row, core)
        self.assertEqual(result["pattern"], "width3_isolated_anchor")
        self.assertEqual(len(result["raw_sets"]), 2)
        self.assertTrue(result["all_options_rejected_at_isolated_anchor"])

    def test_full_core_analyser_handles_width_two_disjoint_mus(self) -> None:
        # Under x=y=true, the three C4 clauses reduce to (z or w), not z, not w.
        formula = [
            [[0, True]],
            [[1, True]],
            [[2, True], [3, True]],
            [[2, False], [0, False]],
            [[3, False], [1, False]],
        ]
        core = self._synthetic_core(formula, 4)
        row = {
            "class_key": "synthetic-width2-disjoint",
            "composition": "two_terminals_adjacent",
            "variable_count": 4,
            "formula": formula,
        }
        result = lemma._analyse_core(row, core)
        self.assertEqual(result["pattern"], "width2_joint_anchor_saturation")
        self.assertEqual(len(result["raw_sets"]), 1)
        self.assertTrue(result["all_options_rejected_at_A_or_B"])

    def test_audit_aggregates_synthetic_width_two_and_width_three_cores(self) -> None:
        width_three = [
            [[0, True]],
            [[1, True]],
            [[0, False], [1, False], [2, True]],
            [[2, False], [3, True]],
            [[3, False], [0, False]],
        ]
        width_two = [
            [[0, True]],
            [[1, True]],
            [[2, True], [3, True]],
            [[2, False], [0, False]],
            [[3, False], [1, False]],
        ]
        rows = []
        for key, formula, n in (
            ("synthetic-width3", width_three, 4),
            ("synthetic-width2", width_two, 4),
        ):
            rows.append({
                "class_key": key,
                "composition": "two_terminals_adjacent",
                "variable_count": n,
                "formula": formula,
                "footprint_domains": certificates._build_square_domains(
                    formula, n, "two_terminals_adjacent"
                ),
                "minimal_obstruction_cores": [self._synthetic_core(formula, n)],
            })
        result = lemma.audit({
            "record_type": "case_c_five_clause_local_obstruction_certificates",
            "classes": rows,
        })
        self.assertEqual(result["counts"]["singleton_square_obstruction_cores"], 2)
        self.assertEqual(result["counts"]["singleton_clause_width_histogram"], {"2": 1, "3": 1})
        self.assertTrue(result["counts"]["all_singleton_options_rejected_by_degree_capacity"])

    def test_wrong_certificate_record_type_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            lemma.audit({"record_type": "not_certificates", "classes": []})

    def test_overload_counter_respects_terminal_vertex_capacity_one(self) -> None:
        caps = {"a": 1, "A": 2}
        overloaded = lemma._overloaded_vertices({("a", "x"), ("a", "y")}, caps)
        self.assertEqual(overloaded["a"], {"degree": 2, "capacity": 1})
        self.assertNotIn("A", overloaded)


if __name__ == "__main__":
    unittest.main()

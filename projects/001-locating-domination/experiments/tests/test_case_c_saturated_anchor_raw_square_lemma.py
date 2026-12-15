from __future__ import annotations

import sys
import unittest
from pathlib import Path

EXPERIMENTS = Path(__file__).resolve().parent.parent
if str(EXPERIMENTS) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS))

import case_c_saturated_anchor_raw_square_lemma as lemma
import case_c_five_clause_all_compositions_local_geometry_audit as geometry


class SaturatedAnchorRawSquareLemmaTests(unittest.TestCase):
    def test_one_terminal_nonadjacent_neighbourhood_is_extracted(self):
        formula = [
            [[0, False], [1, False]],
            [[0, True], [1, False]],
            [[0, True], [1, True], [2, False]],
            [[0, True], [2, True]],
            [[1, True], [2, True]],
        ]
        neighbours = lemma.saturated_anchor_neighbour_sets(
            "one_terminal_nonadjacent", formula
        )
        self.assertEqual(neighbours, {"A": {"v0-", "v1-"}})

    def test_two_terminal_nonadjacent_neighbourhoods_are_extracted(self):
        formula = [
            [[0, False], [1, False]],
            [[0, False], [1, True]],
            [[0, True], [1, False]],
            [[0, True], [1, True], [2, False]],
            [[0, True], [1, True], [2, True]],
        ]
        neighbours = lemma.saturated_anchor_neighbour_sets(
            "two_terminals_nonadjacent", formula
        )
        self.assertEqual(neighbours["A"], {"v0-", "v1-"})
        self.assertEqual(neighbours["B"], {"v0-", "v1+"})

    def test_isolated_anchor_detected_when_raw_set_misses_all_neighbours(self):
        witnesses = lemma.isolated_saturated_anchors(
            ["A", "B", "v0+", "v1+"],
            {"A": {"v0-", "v1-"}, "B": {"v0-", "v1+"}},
        )
        self.assertEqual([row["anchor"] for row in witnesses], ["A"])

    def test_matching_mate_is_included_in_existing_neighbourhood(self):
        witnesses = lemma.isolated_saturated_anchors(
            ["A", "a", "v0+", "v1+"],
            {"A": {"v0-", "v1-"}},
        )
        self.assertEqual(witnesses, [])

    def test_anchor_with_one_raw_existing_neighbour_is_not_isolated(self):
        witnesses = lemma.isolated_saturated_anchors(
            ["A", "B", "v0-", "v1+"],
            {"A": {"v0-", "v1-"}},
        )
        self.assertEqual(witnesses, [])

    def test_width_two_raw_set_is_covered_by_saturated_anchor(self):
        clause = [[0, True], [2, True]]
        raw_sets = geometry.c4_raw_vertex_sets(clause)
        neighbours = {"A": {"v0-", "v1-"}}
        self.assertEqual(len(raw_sets), 1)
        self.assertEqual(
            [row["anchor"] for row in lemma.isolated_saturated_anchors(raw_sets[0], neighbours)],
            ["A"],
        )

    def test_width_three_two_terminal_raw_sets_each_have_isolated_anchor(self):
        clause = [[0, True], [2, True], [3, False]]
        raw_sets = geometry.c4_raw_vertex_sets(clause)
        neighbours = {"A": {"v0-", "v1-"}, "B": {"v0-", "v1+"}}
        self.assertEqual(len(raw_sets), 2)
        for raw in raw_sets:
            self.assertTrue(lemma.isolated_saturated_anchors(raw, neighbours))

    def test_unsupported_composition_is_rejected(self):
        with self.assertRaises(ValueError):
            lemma.saturated_anchor_neighbour_sets("two_terminals_adjacent", [[], []])

    def test_wrong_source_record_type_is_rejected(self):
        with self.assertRaises(ValueError):
            lemma.audit({"record_type": "wrong", "classes": []})

    def test_complete_audit_rejects_incomplete_input(self):
        data = {
            "record_type": "case_c_five_clause_local_obstruction_certificates",
            "classes": [],
        }
        with self.assertRaises(ValueError):
            lemma.audit(data, require_complete=True)

    def test_all_returned_options_overload_an_isolated_anchor(self):
        formula = [
            [[0, False], [1, False]],
            [[0, False], [1, True]],
            [[0, True], [1, False]],
            [[0, True], [1, True], [2, False]],
            [[0, True], [2, True]],
        ]
        composition = "two_terminals_nonadjacent"
        neighbours = lemma.saturated_anchor_neighbour_sets(composition, formula)
        matching = geometry.base_matching(3)
        base, forbidden, _ = geometry._terminal_base_edges(composition, formula)
        caps = geometry.nonmatching_caps(3)
        clause = formula[4]
        for raw in geometry.c4_raw_vertex_sets(clause):
            isolated = lemma.isolated_saturated_anchors(raw, neighbours)
            self.assertTrue(isolated)
            options = [
                option for option in geometry.square_options(clause, matching, forbidden)
                if set(option["raw_vertices"]) == set(raw)
            ]
            self.assertTrue(options)
            for option in options:
                self.assertTrue(any(
                    lemma._degree_overloads_at_anchor(
                        option, base, matching, forbidden, caps, witness["anchor"]
                    )
                    for witness in isolated
                ))


if __name__ == "__main__":
    unittest.main()

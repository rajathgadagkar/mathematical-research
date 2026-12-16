import sys
import unittest
from pathlib import Path

EXPERIMENTS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EXPERIMENTS_DIR))

from case_c_five_clause_all_compositions_local_geometry_audit import (
    _extract_square_clauses,
    _partial_valid,
    _terminal_base_edges,
    audit,
    base_matching,
    find_joint_local_footprint,
    nonmatching_caps,
    norm_edge,
    square_options,
    validate_abstract_mus,
)


TYPE_IIIA_TWO_TERMINAL_FORMULA = [
    [[0, False], [1, False]],  # T_a: neighbours 14,15
    [[0, True], [1, True]],   # T_b: neighbours 6,8
    [[0, False], [1, True]], # first shared-square clause
    [[0, True], [1, False]], # second shared-square clause
]

TYPE_IIIB_TERMINAL_BASE = [
    [[0, False]],
    [[1, False]],
]
TYPE_IIIB_C4S = [
    [[0, True], [2, True]],
    [[1, True], [2, False]],
]


def compatible_square_pair(formula, variable_count, composition):
    base_edges, forbidden_edges, error = _terminal_base_edges(composition, formula)
    if error:
        return False
    matching = base_matching(variable_count)
    caps = nonmatching_caps(variable_count)
    clauses = _extract_square_clauses(composition, formula)[:2]
    if len(clauses) != 2:
        return False
    option_rows = [
        square_options(clause, matching, forbidden_edges)
        for clause in clauses
    ]
    for first in option_rows[0]:
        e1 = {tuple(edge) for edge in first["nonmatching_edges"]}
        ok, _ = _partial_valid(base_edges | e1, matching, forbidden_edges, caps)
        if not ok:
            continue
        for second in option_rows[1]:
            e2 = {tuple(edge) for edge in second["nonmatching_edges"]}
            ok, _ = _partial_valid(base_edges | e1 | e2, matching, forbidden_edges, caps)
            if ok:
                return True
    return False


class CaseCFiveClauseAllCompositionsLocalGeometryAuditTests(unittest.TestCase):
    def test_two_terminal_adjacent_base_edges_encode_both_terminal_units(self):
        formula = [
            [[0, False]],
            [[1, False]],
            [[0, True], [1, True], [2, False]],
            [[0, True], [1, True], [2, True], [3, False]],
            [[0, True], [1, True], [2, True], [3, True]],
        ]
        base, forbidden, error = _terminal_base_edges("two_terminals_adjacent", formula)
        self.assertIsNone(error)
        self.assertEqual(base, {
            norm_edge("A", "B"),
            norm_edge("A", "v0-"),
            norm_edge("B", "v1-"),
        })
        self.assertEqual(forbidden, set())

    def test_two_terminal_nonadjacent_base_edges_encode_both_binary_neighbourhoods(self):
        formula = [
            [[0, False], [1, False]],
            [[0, True], [1, True]],
            [[0, True], [1, False]],
            [[0, False], [1, True], [2, False]],
            [[0, False], [1, True], [2, True]],
        ]
        base, forbidden, error = _terminal_base_edges("two_terminals_nonadjacent", formula)
        self.assertIsNone(error)
        self.assertEqual(base, {
            norm_edge("A", "v0-"), norm_edge("A", "v1-"),
            norm_edge("B", "v0+"), norm_edge("B", "v1+"),
        })
        self.assertEqual(forbidden, {norm_edge("A", "B")})

    def test_adjacent_branch_requires_two_unit_terminal_clauses(self):
        formula = [
        [[0, False], [1, False]], [[1, False]],
        [[0, True], [1, True]], [[0, False], [1, True]], [[0, True], [1, False]],
    ]
        valid, reason = validate_abstract_mus(formula, 2, "two_terminals_adjacent")
        self.assertFalse(valid)
        self.assertEqual(reason, "adjacent_terminal_clauses_are_not_both_units")

    def test_nonadjacent_branch_requires_two_binary_terminal_clauses(self):
        formula = [
        [[0, False]], [[1, False], [2, True]],
        [[0, True], [1, True]], [[0, False], [1, True]], [[0, True], [1, False]],
    ]
        valid, reason = validate_abstract_mus(formula, 3, "two_terminals_nonadjacent")
        self.assertFalse(valid)
        self.assertEqual(reason, "nonadjacent_terminal_clauses_are_not_both_binary")

    def test_two_terminal_adjacent_source_example_is_a_five_clause_mus(self):
        formula = [
            [[0, False]],
            [[1, False]],
            [[0, True], [1, True], [2, False]],
            [[0, True], [1, True], [2, True], [3, False]],
            [[0, True], [1, True], [2, True], [3, True]],
        ]
        self.assertEqual(validate_abstract_mus(formula, 4, "two_terminals_adjacent"), (True, None))

    def test_two_terminal_nonadjacent_source_example_is_a_five_clause_mus(self):
        formula = [
            [[0, False], [1, False]],
            [[0, False], [1, True]],
            [[0, True], [1, False]],
            [[0, True], [1, True], [2, False]],
            [[0, True], [1, True], [2, True]],
        ]
        self.assertEqual(validate_abstract_mus(formula, 3, "two_terminals_nonadjacent"), (True, None))

    def test_two_terminal_square_extractor_keeps_last_three_clauses(self):
        formula = [
            [[0, False]], [[1, False]],
            [[0, True], [1, True], [2, False]],
            [[0, True], [1, True], [2, True], [3, False]],
            [[0, True], [1, True], [2, True], [3, True]],
        ]
        self.assertEqual(_extract_square_clauses("two_terminals_adjacent", formula), formula[2:])

    def test_known_type_iii_a_terminal_and_shared_square_geometry_is_admissible(self):
        # Re-encodes the order-18 Type III-A fixture: A=7, B=17,
        # free matching pairs (6,14) and (8,15).  The two terminal clauses
        # force A--14, A--15, B--6, B--8; the two C4 clauses are the other
        # two sign patterns on the same variables.
        formula = [
            [[0, False], [1, False]],
            [[0, True], [1, True]],
            [[0, False], [1, True]],
            [[0, True], [1, False]],
            [[0, True], [1, True]],  # unused fifth clause for five-clause API
        ]
        self.assertTrue(compatible_square_pair(formula, 2, "two_terminals_nonadjacent"))

    def test_known_type_iii_b_terminal_and_disjoint_square_geometry_is_admissible(self):
        formula = TYPE_IIIB_TERMINAL_BASE + TYPE_IIIB_C4S + [[[0, False], [1, True]]]
        self.assertTrue(compatible_square_pair(formula, 3, "two_terminals_adjacent"))

    def test_search_limit_is_not_reported_as_local_exclusion_for_two_terminal_case(self):
        formula = [
            [[0, False]], [[1, False]],
            [[0, True], [1, True], [2, False]],
            [[0, True], [1, True], [2, True], [3, False]],
            [[0, True], [1, True], [2, True], [3, True]],
        ]
        result = find_joint_local_footprint(
            formula, 4, "two_terminals_adjacent", max_nodes=1
        )
        self.assertEqual(result["status"], "search_limit_reached")

    def test_two_terminal_mus_classes_are_included_in_global_audit(self):
        adjacent = [
            [[0, False]], [[1, False]],
            [[0, True], [1, True], [2, False]],
            [[0, True], [1, True], [2, True], [3, False]],
            [[0, True], [1, True], [2, True], [3, True]],
        ]
        nonadjacent = [
            [[0, False], [1, False]], [[0, False], [1, True]],
            [[0, True], [1, False]], [[0, True], [1, True], [2, False]],
            [[0, True], [1, True], [2, True]],
        ]
        data = {
            "record_type": "case_c_abstract_five_clause_full_composition_search",
            "no_terminal": [],
            "one_terminal_adjacent": [],
            "one_terminal_nonadjacent": [],
            "two_terminals_adjacent": [{
                "variable_count": 4,
                "classes": [{"class_id": "F001", "canonical_formula": adjacent}],
            }],
            "two_terminals_nonadjacent": [{
                "variable_count": 3,
                "classes": [{"class_id": "F001", "canonical_formula": nonadjacent}],
            }],
        }
        result = audit(data)
        self.assertEqual(result["counts"]["total_abstract_classes"], 2)
        self.assertEqual(result["counts"]["total_local_instances"], 2)
        self.assertEqual(result["counts"]["two_terminal_classes"], 2)
        self.assertEqual(result["counts"]["source_formulas_rechecked_as_mus"], 2)
        self.assertTrue(result["counts"]["all_local_searches_exhausted"])


if __name__ == "__main__":
    unittest.main()

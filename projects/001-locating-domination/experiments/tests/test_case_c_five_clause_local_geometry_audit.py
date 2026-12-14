import sys
import unittest
from pathlib import Path

EXPERIMENTS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EXPERIMENTS_DIR))

from case_c_five_clause_local_geometry_audit import (
    _partial_valid,
    audit,
    base_matching,
    c4_raw_vertex_sets,
    find_joint_local_footprint,
    literal_vertex,
    mate_vertex,
    nonmatching_caps,
    norm_edge,
    square_options,
    validate_abstract_mus,
)


class CaseCFiveClauseLocalGeometryAuditTests(unittest.TestCase):
    def _has_compatible_square_pair(self, clauses, variable_count, base_edges, forbidden_edges):
        matching = base_matching(variable_count)
        caps = nonmatching_caps(variable_count)
        option_rows = [
            square_options(clause, matching, forbidden_edges)
            for clause in clauses
        ]
        for first in option_rows[0]:
            first_edges = {tuple(edge) for edge in first["nonmatching_edges"]}
            ok, _ = _partial_valid(base_edges | first_edges, matching, forbidden_edges, caps)
            if not ok:
                continue
            for second in option_rows[1]:
                second_edges = {tuple(edge) for edge in second["nonmatching_edges"]}
                ok, _ = _partial_valid(
                    base_edges | first_edges | second_edges,
                    matching,
                    forbidden_edges,
                    caps,
                )
                if ok:
                    return True
        return False

    def test_literal_endpoint_mapping_and_matching_mates(self):
        self.assertEqual(literal_vertex((2, True)), "v2+")
        self.assertEqual(literal_vertex((2, False)), "v2-")
        self.assertEqual(mate_vertex("v2+"), "v2-")
        self.assertEqual(mate_vertex("v2-"), "v2+")
        self.assertEqual(mate_vertex("A"), "a")
        self.assertEqual(mate_vertex("B"), "b")

    def test_raw_square_padding_uses_only_false_anchor_mates(self):
        width_two = c4_raw_vertex_sets([[0, True], [1, False]])
        width_three = c4_raw_vertex_sets([[0, True], [1, False], [2, True]])
        width_four = c4_raw_vertex_sets([[0, True], [1, False], [2, True], [3, False]])
        self.assertEqual(len(width_two), 1)
        self.assertEqual(set(width_two[0]), {"A", "B", "v0+", "v1-"})
        self.assertEqual(len(width_three), 2)
        self.assertEqual({frozenset(row) for row in width_three}, {
            frozenset(("A", "v0+", "v1-", "v2+")),
            frozenset(("B", "v0+", "v1-", "v2+")),
        })
        self.assertEqual(len(width_four), 1)
        self.assertNotIn("A", width_four[0])
        self.assertNotIn("B", width_four[0])

    def test_each_square_option_has_two_cycle_edges_and_two_third_edges(self):
        options = square_options([[0, True], [1, False]], base_matching(2), set())
        self.assertTrue(options)
        for option in options:
            self.assertEqual(len(option["cycle_vertices"]), 4)
            self.assertEqual(len(set(option["cycle_vertices"])), 4)
            self.assertEqual(len(option["nonmatching_edges"]), 4)
            self.assertEqual(len(set(tuple(e) for e in option["nonmatching_edges"])), 4)
            self.assertEqual(len(option["outside_pair"]), 2)
            self.assertEqual(len(option["third_neighbours_in_outside_order"]), 2)

    def test_existing_type_iii_a_geometry_is_locally_admissible(self):
        # This reproduces the shared-square matching geometry from the
        # existing Type III-A fixture.  It is a positive control for the
        # local footprint generator, not a five-clause example.
        base = {
            norm_edge("A", "v0-"),
            norm_edge("A", "v1+"),
        }
        clauses = (
            [[0, True], [1, True]],
            [[0, False], [1, False]],
        )
        self.assertTrue(self._has_compatible_square_pair(
            clauses, 2, base, {norm_edge("A", "B")}
        ))

    def test_existing_type_iii_b_geometry_is_locally_admissible(self):
        # This reproduces the disjoint-square chain geometry from the
        # existing Type III-B fixture.  It is another positive control.
        base = {
            norm_edge("A", "B"),
            norm_edge("A", "v0-"),
            norm_edge("B", "v1-"),
        }
        clauses = (
            [[0, True], [2, True]],
            [[1, True], [2, False]],
        )
        self.assertTrue(self._has_compatible_square_pair(clauses, 3, base, set()))

    def test_anchor_nonmatching_degree_capacity_is_one(self):
        caps = nonmatching_caps(2)
        self.assertEqual(caps["a"], 1)
        self.assertEqual(caps["b"], 1)
        self.assertEqual(caps["A"], 2)
        self.assertEqual(caps["B"], 2)
        self.assertFalse(_partial_valid(
            {norm_edge("a", "v0+"), norm_edge("a", "v1+")},
            base_matching(2), set(), caps
        )[0])

    def test_triangle_created_by_forced_edges_is_rejected(self):
        matching = base_matching(1)
        # a-A is a matching edge; A-B and a-B complete a triangle.
        forced = {norm_edge("A", "B"), norm_edge("a", "B")}
        ok, reason = _partial_valid(forced, matching, set(), nonmatching_caps(1))
        self.assertFalse(ok)
        self.assertEqual(reason, "forced_subgraph_contains_triangle")

    def test_nonadjacent_anchor_mates_are_kept_nonadjacent(self):
        clause = [[0, True], [1, False]]
        forbidden = {norm_edge("A", "B")}
        for option in square_options(clause, base_matching(2), forbidden):
            edges = {tuple(edge) for edge in option["nonmatching_edges"]}
            self.assertNotIn(norm_edge("A", "B"), edges)

    def test_abstract_five_clause_mus_examples_have_no_local_footprint(self):
        no_terminal = [
            [[0, False], [1, False]],
            [[0, False], [1, True]],
            [[0, True], [1, False]],
            [[0, True], [1, True], [2, False]],
            [[0, True], [1, True], [2, True]],
        ]
        one_terminal = [
            [[0, False]],
            [[0, True], [1, False], [2, False]],
            [[0, True], [1, False], [2, True]],
            [[0, True], [1, True], [2, False]],
            [[0, True], [1, True], [2, True]],
        ]
        for branch in ("no_terminal_adjacent", "no_terminal_nonadjacent"):
            result = find_joint_local_footprint(no_terminal, 3, branch)
            self.assertEqual(result["status"], "locally_excluded")
        result = find_joint_local_footprint(one_terminal, 3, "one_terminal_adjacent")
        self.assertEqual(result["status"], "locally_excluded")

    def test_source_abstract_mus_is_independently_rechecked(self):
        formula = [
            [[0, False], [1, False]],
            [[0, False], [1, True]],
            [[0, True], [1, False]],
            [[0, True], [1, True], [2, False]],
            [[0, True], [1, True], [2, True]],
        ]
        self.assertEqual(validate_abstract_mus(formula, 3, "no_terminal_nonadjacent"), (True, None))

    def test_satisfiable_or_nonminimal_source_formula_is_rejected(self):
        satisfiable = [
            [[0, True]],
            [[0, True], [1, False]],
            [[0, False], [1, True]],
            [[0, True], [1, True], [2, False]],
            [[0, True], [1, True], [2, True]],
        ]
        valid, reason = validate_abstract_mus(satisfiable, 3, "one_terminal_adjacent")
        self.assertFalse(valid)
        self.assertEqual(reason, "formula_is_satisfiable")

    def test_search_limit_is_not_reported_as_local_exclusion(self):
        no_terminal = [
            [[0, False], [1, False]],
            [[0, False], [1, True]],
            [[0, True], [1, False]],
            [[0, True], [1, True], [2, False]],
            [[0, True], [1, True], [2, True]],
        ]
        result = find_joint_local_footprint(
            no_terminal, 3, "no_terminal_nonadjacent", max_nodes=1
        )
        self.assertEqual(result["status"], "search_limit_reached")

    def test_audit_counts_no_terminal_anchor_branches_separately(self):
        no_terminal = [
            [[0, False], [1, False]],
            [[0, False], [1, True]],
            [[0, True], [1, False]],
            [[0, True], [1, True], [2, False]],
            [[0, True], [1, True], [2, True]],
        ]
        data = {
            "record_type": "case_c_abstract_five_clause_full_composition_search",
            "no_terminal": [{
                "variable_count": 3,
                "classes": [{"class_id": "F001", "variable_count": 3,
                             "canonical_formula": no_terminal}],
            }],
            "one_terminal_adjacent": [],
            "one_terminal_nonadjacent": [],
        }
        result = audit(data)
        self.assertEqual(result["counts"]["classes_with_no_terminal_branch_split"], 1)
        self.assertEqual(result["counts"]["no_terminal_branch_runs"], 2)
        self.assertEqual(result["counts"]["total_local_instances"], 2)
        self.assertEqual(result["counts"]["status_counts"], {"locally_excluded": 2})


if __name__ == "__main__":
    unittest.main()

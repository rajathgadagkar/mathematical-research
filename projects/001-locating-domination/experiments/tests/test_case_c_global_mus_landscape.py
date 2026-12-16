from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from case_c_global_mus_landscape import (
    _composition_key,
    _cycle_intersection_profile,
    analyse_files,
    formula_satisfiable,
    render_report,
    validate_mus,
)


def make_mus():
    clauses = [
        {"id": "terminal_a", "type": "terminal_a", "vertices": [1, 4],
         "raw_vertices": [1, 4], "literals": [[0, True]]},
        {"id": "terminal_b", "type": "terminal_b", "vertices": [3, 5],
         "raw_vertices": [3, 5], "literals": [[0, False]]},
    ]
    return {
        "clause_indices": [0, 1],
        "clause_ids": ["terminal_a", "terminal_b"],
        "size": 2,
        "constraint_type_counts": {"terminal_a": 1, "terminal_b": 1},
        "raw_vertices": [0, 1, 2, 3, 4, 5],
        "support_matching_edges": [[0, 1], [2, 3], [4, 5]],
        "clauses": clauses,
    }


def write_fixture(path: Path, *, complete=True, summary_muses=1, size_hist=None):
    graph = {
        "record_type": "case_c_all_matchings_mus_graph",
        "order": 10,
        "graph6": "fixture-graph6-A",
        "terminals": [8, 9],
        "terminal_neighbours": [0, 2],
        "perfect_matchings_enumerated": 1,
        "matching_results": [{
            "matching_index": 0,
            "matching": [[0, 1], [2, 3], [4, 5]],
            "anchor_mates": [1, 3],
            "anchor_mates_adjacent": True,
            "free_variable_edges": [[4, 5]],
            "criterion_clause_count": 2,
            "status": "baseline_failure",
            "muses": [make_mus()],
        }],
    }
    summary = {
        "record_type": "case_c_all_matchings_mus_summary",
        "candidate_graphs_seen": 1,
        "case_c_graphs_processed": 1,
        "complete_case_c_input_processed": complete,
        "overall": {
            "graphs": 1,
            "perfect_matchings": 1,
            "baseline_failures": 1,
            "muses": summary_muses,
            "mus_size_histogram": size_hist if size_hist is not None else {"2": 1},
            "mus_constraint_composition_histogram": {
                "terminal_ax1+terminal_bx1": 1
            },
        },
    }
    path.write_text(json.dumps(graph) + "\n" + json.dumps(summary) + "\n", encoding="ascii")


class GlobalMusLandscapeTests(unittest.TestCase):
    def test_composition_key_is_stable_and_sorted(self):
        self.assertEqual(
            _composition_key({"terminal_b": 1, "c4": 2, "terminal_a": 1}),
            "c4x2+terminal_ax1+terminal_bx1",
        )

    def test_formula_satisfiability(self):
        self.assertFalse(formula_satisfiable([
            {"literals": [[0, True]]}, {"literals": [[0, False]]}
        ], 1))
        self.assertTrue(formula_satisfiable([
            {"literals": [[0, True], [1, True]]}
        ], 2))

    def test_validates_minimal_unsatisfiable_formula(self):
        self.assertTrue(validate_mus(make_mus(), 1)["valid"])

    def test_rejects_satisfiable_formula(self):
        mus = make_mus()
        mus["clauses"][1]["literals"] = [[0, True]]
        self.assertEqual(validate_mus(mus, 1)["reason"], "formula_is_satisfiable")

    def test_rejects_unsat_formula_with_redundant_clause(self):
        mus = make_mus()
        mus["clauses"].append({
            "id": "extra", "type": "c4", "vertices": [6], "literals": [[1, True]]
        })
        mus["size"] = 3
        self.assertEqual(validate_mus(mus, 2)["reason"], "clause_2_is_redundant")

    def test_rejects_non_boolean_literal_value(self):
        mus = make_mus()
        mus["clauses"][0]["literals"] = [[0, "true"]]
        self.assertEqual(validate_mus(mus, 1)["reason"], "malformed_literal")

    def test_rejects_out_of_range_variable(self):
        mus = make_mus()
        mus["clauses"][0]["literals"] = [[4, True]]
        self.assertEqual(validate_mus(mus, 1)["reason"], "literal_variable_out_of_range")

    def test_cycle_intersection_detects_shared_matching_edge(self):
        clauses = [
            {"type": "c4", "id": "q1", "cycle_vertices": [0, 1, 2, 3]},
            {"type": "c4", "id": "q2", "cycle_vertices": [0, 1, 4, 5]},
        ]
        profile = _cycle_intersection_profile(clauses, [[0, 1], [2, 3], [4, 5]])
        self.assertEqual(profile[0]["kind"], "one_shared_matching_edge")

    def test_cycle_intersection_detects_disjoint_squares(self):
        clauses = [
            {"type": "c4", "id": "q1", "cycle_vertices": [0, 1, 2, 3]},
            {"type": "c4", "id": "q2", "cycle_vertices": [4, 5, 6, 7]},
        ]
        profile = _cycle_intersection_profile(clauses, [[0, 1], [2, 3], [4, 5], [6, 7]])
        self.assertEqual(profile[0]["kind"], "vertex_disjoint")

    def test_aggregates_and_reconciles_complete_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.jsonl"
            write_fixture(path)
            result = analyse_files([path])
        self.assertTrue(result["all_input_files_complete"])
        self.assertEqual(result["global_counts"]["case_c_graphs"], 1)
        self.assertEqual(result["global_counts"]["perfect_matching_records"], 1)
        self.assertEqual(result["global_counts"]["mus_occurrences"], 1)
        self.assertEqual(result["mus_size_histogram"], {"2": 1})
        self.assertEqual(result["independent_mus_validation_errors"], {})

    def test_report_contains_global_landscape_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.jsonl"
            write_fixture(path)
            result = analyse_files([path])
        report = render_report(result)
        self.assertIn("GLOBAL CASE-C MUS LANDSCAPE", report)
        self.assertIn("MUS SIZE HISTOGRAM", report)
        self.assertIn("CLAUSE COMPOSITION HISTOGRAM", report)
        self.assertIn("graph6=fixture-graph6-A", report)

    def test_incomplete_summary_is_not_marked_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.jsonl"
            write_fixture(path, complete=False)
            result = analyse_files([path])
        self.assertFalse(result["all_input_files_complete"])

    def test_summary_mus_count_mismatch_is_not_marked_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.jsonl"
            write_fixture(path, summary_muses=2)
            result = analyse_files([path])
        self.assertFalse(result["all_input_files_complete"])

    def test_duplicate_graph6_across_inputs_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            first, second = Path(tmp) / "first.jsonl", Path(tmp) / "second.jsonl"
            write_fixture(first)
            write_fixture(second)
            with self.assertRaisesRegex(ValueError, "duplicate graph6"):
                analyse_files([first, second])


if __name__ == "__main__":
    unittest.main()

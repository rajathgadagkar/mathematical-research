from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPERIMENTS = next(
    candidate for candidate in (HERE, HERE.parent)
    if (candidate / "case_c_five_clause_obstruction_pattern_analysis.py").exists()
)
if str(EXPERIMENTS) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS))

import case_c_five_clause_obstruction_pattern_analysis as analysis


class CaseCFiveClauseObstructionPatternAnalysisTests(unittest.TestCase):
    def test_vertex_roles_are_coarsened_correctly(self):
        self.assertEqual(analysis.vertex_role("a"), "terminal_anchor")
        self.assertEqual(analysis.vertex_role("b"), "terminal_anchor")
        self.assertEqual(analysis.vertex_role("A"), "anchor_mate")
        self.assertEqual(analysis.vertex_role("B"), "anchor_mate")
        self.assertEqual(analysis.vertex_role("v13-"), "free_endpoint")

    def test_matching_mates_detect_anchor_and_free_pairs(self):
        self.assertTrue(analysis.are_matching_mates("a", "A"))
        self.assertTrue(analysis.are_matching_mates("b", "B"))
        self.assertTrue(analysis.are_matching_mates("v2+", "v2-"))
        self.assertFalse(analysis.are_matching_mates("v2+", "v3-"))

    def test_edge_role_is_invariant_under_free_pair_relabelling(self):
        self.assertEqual(
            analysis.edge_role("v0+", "v1-"),
            analysis.edge_role("v7-", "v4+"),
        )

    def test_degree_witness_is_reduced_to_structural_roles(self):
        signature = analysis._degree_witness_signature({
            "vertex": "v8+",
            "nonmatching_degree": 3,
            "capacity": 2,
            "incident_nonmatching_edges": [["v8+", "A"], ["v8+", "v1-"], ["v8+", "b"]],
        })
        self.assertEqual(signature["overloaded_vertex_role"], "free_endpoint")
        self.assertEqual(signature["excess"], 1)
        self.assertEqual(sum(signature["incident_edge_roles"].values()), 3)

    def test_triangle_signature_counts_matching_edges(self):
        signature = analysis._triangle_signature(["a", "A", "v0+"])
        self.assertEqual(signature["matching_edges_in_triangle"], 1)
        self.assertEqual(signature["vertex_roles"]["terminal_anchor"], 1)
        self.assertEqual(signature["vertex_roles"]["anchor_mate"], 1)

    def test_tree_conflict_collector_reads_degree_rejections(self):
        tree = {
            "kind": "decision_node",
            "branches": [{
                "option_id": 0,
                "outcome": "pruned",
                "reason": "nonmatching_degree_capacity_exceeded",
                "details": {"overloaded_vertices": [{
                    "vertex": "A", "nonmatching_degree": 3, "capacity": 2,
                    "incident_nonmatching_edges": [["A", "v0+"], ["A", "v1+"], ["A", "v2-"]],
                }]},
            }],
        }
        summary = analysis.collect_tree_conflicts(tree)
        self.assertEqual(summary["reason_histogram"], {"nonmatching_degree_capacity_exceeded": 1})
        self.assertEqual(sum(summary["degree_patterns"].values()), 1)

    def test_tree_conflict_collector_reads_triangle_rejections(self):
        tree = {
            "kind": "decision_node",
            "branches": [{
                "option_id": 0,
                "outcome": "pruned",
                "reason": "forced_subgraph_contains_triangle",
                "details": {"triangles": [["a", "A", "v0+"]]},
            }],
        }
        summary = analysis.collect_tree_conflicts(tree)
        self.assertEqual(summary["reason_histogram"], {"forced_subgraph_contains_triangle": 1})
        self.assertEqual(sum(summary["triangle_patterns"].values()), 1)

    def test_empty_domain_tree_is_identified(self):
        summary = analysis.collect_tree_conflicts({
            "kind": "empty_option_set", "square_clause_index": 0,
            "formula_clause_index": 2, "option_count": 0,
        })
        self.assertEqual(summary["reason_histogram"], {"empty_option_set": 1})

    def test_core_profile_uses_clause_width_and_domain_size(self):
        row = {"footprint_domains": [
            {"square_clause_index": 0, "options": [{}, {}]},
            {"square_clause_index": 1, "options": [{}]},
        ]}
        core = {
            "square_clause_indices": [0, 1],
            "square_clauses": [[[0, True], [1, False]], [[0, False], [2, True], [3, False]]],
            "obstruction_kind": "degree_capacity_only",
            "exhaustive_search_tree": {"kind": "empty_option_set", "square_clause_index": 0},
        }
        profile = analysis._core_profile(row, core)
        self.assertEqual(profile["core_size"], 2)
        self.assertEqual(profile["clause_widths"], [2, 3])
        self.assertEqual(profile["option_counts_by_core_clause"], [2, 1])
        self.assertEqual(profile["root_kind"], "single_square_empty_domain")

    def _sample_data(self):
        overload_tree = {
            "kind": "decision_node",
            "square_clause_index": 0,
            "formula_clause_index": 2,
            "branches": [{
                "option_id": 0,
                "outcome": "pruned",
                "reason": "nonmatching_degree_capacity_exceeded",
                "details": {"overloaded_vertices": [{
                    "vertex": "A", "nonmatching_degree": 3, "capacity": 2,
                    "incident_nonmatching_edges": [["A", "v0+"], ["A", "v1+"], ["A", "v2-"]],
                }]},
            }],
        }
        one_core = {
            "square_clause_indices": [0], "formula_clause_indices": [2],
            "square_clauses": [[[0, True], [1, False]]],
            "obstruction_kind": "degree_capacity_only", "exhaustive_search_tree": overload_tree,
        }
        return {
            "record_type": "case_c_five_clause_local_obstruction_certificates",
            "counts": {
                "local_instances": 1, "abstract_classes": 1,
                "minimal_obstruction_cores": 1,
                "all_certificate_trees_replay_verified": True,
                "all_footprint_domains_replay_verified": True,
                "all_minimality_deletion_witnesses_verified": True,
            },
            "classes": [{
                "class_key": "fixture-1", "base_class_id": "fixture-1",
                "composition": "two_terminals_adjacent", "variable_count": 3,
                "anchor_mates_adjacent": True,
                "footprint_domains": [{"square_clause_index": 0, "options": [{"id": 0}]}],
                "minimal_obstruction_cores": [one_core],
            }],
        }

    def test_analyze_groups_identical_structural_signatures(self):
        data = self._sample_data()
        duplicate = dict(data["classes"][0])
        duplicate["class_key"] = "fixture-2"
        duplicate["base_class_id"] = "fixture-2"
        data["classes"].append(duplicate)
        data["counts"].update({"local_instances": 2, "abstract_classes": 2, "minimal_obstruction_cores": 2})
        result = analysis.analyze(data)
        self.assertEqual(result["counts"]["minimal_obstruction_cores"], 2)
        self.assertEqual(result["counts"]["distinct_structural_patterns"], 1)
        self.assertEqual(result["all_patterns"][0]["occurrences"], 2)

    def test_analyze_requires_complete_source_metadata_when_requested(self):
        data = self._sample_data()
        with self.assertRaises(ValueError):
            analysis.analyze(data, require_complete=True)

    def test_analyze_rejects_wrong_record_type(self):
        with self.assertRaises(ValueError):
            analysis.analyze({"record_type": "wrong", "classes": []})

    def test_report_states_the_logical_limitation(self):
        result = analysis.analyze(self._sample_data())
        report = analysis.render_report(result)
        self.assertIn("relaxed local-footprint model", report)
        self.assertIn("MOST COMMON STRUCTURAL PATTERNS", report)


if __name__ == "__main__":
    unittest.main()

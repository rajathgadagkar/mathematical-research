from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

EXPERIMENTS = Path(__file__).resolve().parent.parent
if str(EXPERIMENTS) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS))

import case_c_five_clause_obstruction_family_analysis as families


class CaseCFiveClauseObstructionFamilyAnalysisTests(unittest.TestCase):
    def _sample_data(self):
        # Small synthetic certificate shape. It is not a full census; it tests
        # role coarsening and aggregation independently of a particular graph.
        degree = {
            "overloaded_vertex_role": "anchor_mate",
            "degree": 3,
            "capacity": 2,
            "excess": 1,
            "incident_edge_roles": {"anchor_mate+free_endpoint:nonmatching": 3},
            "neighbour_roles": {"free_endpoint": 3},
        }
        tree = {
            "kind": "decision_node",
            "branches": [{
                "option_id": 0,
                "outcome": "pruned",
                "reason": "nonmatching_degree_capacity_exceeded",
                "details": {"overloaded_vertices": [{
                    "vertex": "A", "nonmatching_degree": 3, "capacity": 2,
                    "incident_nonmatching_edges": [["A", "v0+"], ["A", "v1+"], ["A", "v2+"]],
                }]},
            }],
        }
        empty = {
            "kind": "empty_option_set", "square_clause_index": 0,
            "formula_clause_index": 2, "raw_clause": [[0, True], [1, False]], "option_count": 0,
        }
        core1 = {
            "square_clause_indices": [0], "square_clauses": [[[0, True], [1, False]]],
            "obstruction_kind": "degree_capacity_only", "exhaustive_search_tree": tree,
        }
        core2 = {
            "square_clause_indices": [0], "square_clauses": [[[3, True], [4, False]]],
            "obstruction_kind": "individual_square_has_no_admissible_footprint",
            "exhaustive_search_tree": empty,
        }
        return {
            "record_type": "case_c_five_clause_local_obstruction_certificates",
            "counts": {"local_instances": 2, "abstract_classes": 2,
                       "minimal_obstruction_cores": 2,
                       "all_source_formulas_rechecked_as_mus": True,
                       "all_footprint_domains_replay_verified": True,
                       "all_certificate_trees_replay_verified": True,
                       "all_minimality_deletion_witnesses_verified": True},
            "classes": [
                {"class_key": "C1", "composition": "one_terminal_adjacent",
                 "base_class_id": "C1", "footprint_domains": [
                     {"square_clause_index": 0, "options": []}],
                 "minimal_obstruction_cores": [core1]},
                {"class_key": "C2", "composition": "two_terminals_adjacent",
                 "base_class_id": "C2", "footprint_domains": [
                     {"square_clause_index": 0, "options": []}],
                 "minimal_obstruction_cores": [core2]},
            ],
        }

    def test_coarse_signature_forgets_free_endpoint_indices(self):
        data = self._sample_data()
        first = families._core_mechanisms(data["classes"][0], data["classes"][0]["minimal_obstruction_cores"][0])
        changed = copy.deepcopy(data["classes"][0])
        changed["minimal_obstruction_cores"][0]["exhaustive_search_tree"]["branches"][0]["details"]["overloaded_vertices"][0]["vertex"] = "B"
        second = families._core_mechanisms(changed, changed["minimal_obstruction_cores"][0])
        self.assertEqual(first["coarse_signature"], second["coarse_signature"])

    def test_detailed_signature_preserves_degree_witness_type(self):
        data = self._sample_data()
        row = data["classes"][0]
        item = families._core_mechanisms(row, row["minimal_obstruction_cores"][0])
        self.assertEqual(item["detailed_signature"]["degree_witness_templates"][0]["capacity"], 2)
        self.assertEqual(item["detailed_signature"]["degree_witness_templates"][0]["degree"], 3)

    def test_analyze_builds_detailed_and_coarse_families(self):
        result = families.analyze(self._sample_data())
        self.assertEqual(result["counts"]["minimal_obstruction_cores"], 2)
        self.assertGreaterEqual(result["counts"]["detailed_mechanism_families"], 1)
        self.assertGreaterEqual(result["counts"]["coarse_mechanism_schemas"], 1)
        self.assertEqual(sum(x["occurrences"] for x in result["coarse_mechanism_schemas"]), 2)

    def test_coarse_family_can_collect_different_compositions(self):
        data = self._sample_data()
        # Use the same degree-conflict mechanism in the second context too.
        row1 = data["classes"][0]
        row2 = copy.deepcopy(row1)
        row2["class_key"] = "C2"
        row2["composition"] = "two_terminals_adjacent"
        data["classes"] = [row1, row2]
        data["counts"].update({"local_instances": 2, "abstract_classes": 2, "minimal_obstruction_cores": 2})
        result = families.analyze(data)
        shared = next(group for group in result["coarse_mechanism_schemas"] if group["occurrences"] == 2)
        self.assertEqual(set(shared["by_composition"]), {"one_terminal_adjacent", "two_terminals_adjacent"})

    def test_wrong_record_type_is_rejected(self):
        with self.assertRaises(ValueError):
            families.analyze({"record_type": "wrong", "classes": []})

    def test_core_count_mismatch_is_rejected(self):
        data = self._sample_data()
        data["counts"]["minimal_obstruction_cores"] = 9
        with self.assertRaises(ValueError):
            families.analyze(data)

    def test_complete_mode_rejects_partial_input(self):
        with self.assertRaises(ValueError):
            families.analyze(self._sample_data(), require_complete=True)

    def test_report_states_logical_limitation(self):
        result = families.analyze(self._sample_data())
        report = families.render_report(result)
        self.assertIn("not yet mathematical lemmas", report)

    def test_family_ids_are_stable(self):
        data = self._sample_data()
        first = families.analyze(data)
        second = families.analyze(data)
        self.assertEqual(
            [row["family_id"] for row in first["coarse_mechanism_schemas"]],
            [row["family_id"] for row in second["coarse_mechanism_schemas"]],
        )


if __name__ == "__main__":
    unittest.main()

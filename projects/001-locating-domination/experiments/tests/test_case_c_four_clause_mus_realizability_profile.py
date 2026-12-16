from __future__ import annotations

import unittest

import networkx as nx

from case_c_four_clause_mus_realizability_profile import (
    _cycle_relation,
    _reconstruct_simplified_clause,
    _square_profile,
    _vertex_selection_source,
    _class_index,
    analyse_files,
    analyse_instance,
    canonical_witness,
    clause_rows_and_formula,
    matching_maps,
)
from case_c_four_clause_mus_boolean_classifier import enumerate_boolean_classes
from case_c_four_clause_mus_boolean_classifier import canonical_signature, is_minimal_unsatisfiable


class FourClauseMusRealizabilityProfileTests(unittest.TestCase):
    def test_sparse_global_matching_variable_indices_are_compacted_for_mus_recheck(self):
        # In a large matching, a four-clause MUS may use only a sparse subset
        # of the global free-edge variable indices. The graph indices must be
        # retained for edge provenance, but SAT rechecking needs 0..n-1.
        formula = (
            ((4, False),),
            ((13, True),),
            ((4, True), (9, False)),
            ((9, True), (13, False)),
        )
        witness = canonical_witness(formula)
        self.assertEqual(witness["input_variables"], [4, 9, 13])
        self.assertEqual(witness["variable_count"], 3)
        self.assertEqual(
            sorted({v for clause in witness["compact_formula"] for v, _ in clause}),
            [0, 1, 2],
        )
        self.assertTrue(is_minimal_unsatisfiable(
            witness["compact_formula"], witness["variable_count"]
        ))
        self.assertEqual(
            set(witness["canonical_to_input_variable"].values()), {4, 9, 13}
        )

    def test_canonical_witness_agrees_with_canonical_signature(self):
        formula = (
            ((0, False),),
            ((2, True),),
            ((0, True), (1, False)),
            ((1, True), (2, False)),
        )
        witness = canonical_witness(formula)
        signature, n = canonical_signature(formula)
        self.assertEqual(witness["signature"], signature)
        self.assertEqual(witness["variable_count"], n)
        self.assertEqual(set(witness["canonical_to_input_variable"]), set(range(n)))

    def test_canonical_witness_tracks_c4_clause_source_order(self):
        mus = {
            "clauses": [
                {"id": "ta", "type": "terminal_a", "literals": [[0, False]]},
                {"id": "tb", "type": "terminal_b", "literals": [[2, True]]},
                {"id": "c4z", "type": "c4", "literals": [[1, True], [2, False]]},
                {"id": "c4a", "type": "c4", "literals": [[0, True], [1, False]]},
            ]
        }
        rows, formula = clause_rows_and_formula(mus)
        witness = canonical_witness(formula)
        self.assertEqual([r["id"] for r in rows[:2]], ["ta", "tb"])
        self.assertEqual(set(r["id"] for r in rows[2:]), {"c4a", "c4z"})
        self.assertEqual(len(witness["canonical_clause_source_order"]), 4)

    def test_matching_endpoint_truth_values(self):
        matching = [[0, 5], [2, 6], [1, 4], [3, 7]]
        mate, _ = matching_maps(matching)
        free_edges = [[1, 4], [3, 7]]
        var_by_vertex = {v: i for i, edge in enumerate(free_edges) for v in edge}
        self.assertEqual(mate[0], 5)
        self.assertEqual(
            _vertex_selection_source(1, (0, 2), mate, free_edges, var_by_vertex)["selection_truth_value"],
            True,
        )
        self.assertEqual(
            _vertex_selection_source(4, (0, 2), mate, free_edges, var_by_vertex)["selection_truth_value"],
            False,
        )

    def test_anchor_and_anchor_mate_are_fixed_constants(self):
        matching = [[0, 5], [2, 6], [1, 4], [3, 7]]
        mate, _ = matching_maps(matching)
        free_edges = [[1, 4], [3, 7]]
        var_by_vertex = {v: i for i, edge in enumerate(free_edges) for v in edge}
        selected = _vertex_selection_source(0, (0, 2), mate, free_edges, var_by_vertex)
        unselected = _vertex_selection_source(5, (0, 2), mate, free_edges, var_by_vertex)
        self.assertEqual(selected["source"], "forced_selected_anchor")
        self.assertEqual(selected["selection_truth_value"], True)
        self.assertEqual(unselected["source"], "forced_unselected_anchor_mate")
        self.assertEqual(unselected["selection_truth_value"], False)

    def test_raw_clause_reconstruction_removes_fixed_false_vertex(self):
        rows = [
            {"vertex": 5, "source": "forced_unselected_anchor_mate", "selection_truth_value": False},
            {"vertex": 1, "source": "free_matching_edge_endpoint", "variable": 0,
             "selection_truth_value": True},
        ]
        reconstructed, fixed_true = _reconstruct_simplified_clause([5, 1], rows)
        self.assertFalse(fixed_true)
        self.assertEqual(reconstructed, [[0, True]])

    def test_raw_clause_reconstruction_detects_forced_selected_anchor(self):
        rows = [
            {"vertex": 0, "source": "forced_selected_anchor", "selection_truth_value": True},
            {"vertex": 1, "source": "free_matching_edge_endpoint", "variable": 0,
             "selection_truth_value": True},
        ]
        reconstructed, fixed_true = _reconstruct_simplified_clause([0, 1], rows)
        self.assertTrue(fixed_true)
        self.assertIsNone(reconstructed)

    def test_square_profile_checks_alternation_and_third_neighbours(self):
        graph = nx.Graph()
        graph.add_nodes_from(range(8))
        graph.add_edges_from([
            (0, 1), (1, 2), (2, 3), (3, 0),
            (0, 4), (2, 5), (4, 6), (5, 7),
        ])
        matching = [[0, 1], [2, 3], [4, 6], [5, 7]]
        mate, edges = matching_maps(matching)
        clause = {
            "id": "c4:test",
            "cycle_vertices": [0, 1, 2, 3],
            "outside_pair": [0, 2],
            "third_neighbours": [4, 5],
            "raw_vertices": [0, 2, 4, 5],
        }
        profile = _square_profile(graph, graph, clause, mate, edges, (20, 21))
        self.assertTrue(profile["cycle_is_induced_c4"])
        self.assertTrue(profile["alternating_with_matching"])
        self.assertTrue(profile["outside_pair_mates_complete_the_cycle"])
        self.assertTrue(profile["third_neighbour_data_matches_graph"])
        self.assertTrue(profile["raw_clause_vertex_set_matches_outside_plus_third"])

    def test_cycle_intersection_detects_shared_matching_edge(self):
        mate, _ = matching_maps([[0, 1], [2, 3], [4, 5], [6, 7]])
        first = {"cycle_vertices": [0, 1, 2, 3], "cycle_edges": [[0, 1], [1, 2], [2, 3], [0, 3]]}
        second = {"cycle_vertices": [0, 1, 4, 5], "cycle_edges": [[0, 1], [1, 4], [4, 5], [0, 5]]}
        relation = _cycle_relation(first, second, mate)
        self.assertEqual(relation["relation"], "share_one_matching_edge")
        self.assertEqual(relation["shared_matching_edges"], [[0, 1]])

    def test_cycle_intersection_detects_vertex_disjoint_squares(self):
        mate, _ = matching_maps([[0, 1], [2, 3], [4, 5], [6, 7]])
        first = {"cycle_vertices": [0, 1, 2, 3], "cycle_edges": [[0, 1], [1, 2], [2, 3], [0, 3]]}
        second = {"cycle_vertices": [4, 5, 6, 7], "cycle_edges": [[4, 5], [5, 6], [6, 7], [4, 7]]}
        relation = _cycle_relation(first, second, mate)
        self.assertEqual(relation["relation"], "vertex_disjoint")
        self.assertEqual(relation["shared_vertex_count"], 0)


    def test_type_iii_a_case_c_fixture_reconstructs_shared_square_provenance(self):
        a, ap, b, bp, r, s, p, q = range(8)
        e1, e2, e3, e4, e5, e6, e7, e8 = range(8, 16)
        terminal_s, terminal_t = 16, 17
        graph = nx.Graph()
        graph.add_nodes_from(range(18))
        graph.add_edges_from([
            (a, ap), (b, bp), (a, r), (b, s), (ap, s), (ap, p),
            (r, s), (r, bp), (bp, q), (p, q), (p, e1), (q, e8),
        ])
        graph.add_edges_from(zip(range(8, 15), range(9, 16)))
        matching = [[a, ap], [b, bp], [r, s], [p, q],
                    [e1, e4], [e2, e6], [e3, e7], [e5, e8]]
        graph.add_edges_from(matching)
        graph.add_edges_from([(terminal_s, terminal_t), (terminal_s, a), (terminal_t, b)])

        free_edges = [list(e) for e in sorted(tuple(sorted(e)) for e in matching)
                      if tuple(sorted(e)) not in {(a, ap), (b, bp)}]
        mus = {
            "size": 4,
            "constraint_type_counts": {"c4": 2, "terminal_a": 1, "terminal_b": 1},
            "clauses": [
                {"id": "terminal_a", "type": "terminal_a", "raw_vertices": [s, p],
                 "literals": [[0, False], [1, True]]},
                {"id": "terminal_b", "type": "terminal_b", "raw_vertices": [r, q],
                 "literals": [[0, True], [1, False]]},
                {"id": "c4:a", "type": "c4", "raw_vertices": [ap, r, p, bp],
                 "outside_pair": [ap, r], "cycle_vertices": [a, ap, r, s],
                 "third_neighbours": [p, bp], "literals": [[0, True], [1, True]]},
                {"id": "c4:b", "type": "c4", "raw_vertices": [s, bp, ap, q],
                 "outside_pair": [s, bp], "cycle_vertices": [b, bp, r, s],
                 "third_neighbours": [ap, q], "literals": [[0, False], [1, False]]},
            ],
        }
        graph_record = {
            "order": 18,
            "graph6": nx.to_graph6_bytes(graph, header=False).decode("ascii").strip(),
            "terminals": [terminal_s, terminal_t],
            "terminal_neighbours": [a, b],
        }
        matching_result = {
            "matching_index": 0,
            "matching": [list(e) for e in sorted(tuple(sorted(e)) for e in matching)],
            "anchor_mates": [ap, bp],
            "anchor_mates_adjacent": False,
            "free_variable_edges": free_edges,
        }
        abstract = enumerate_boolean_classes()
        profile = analyse_instance(graph, graph_record, matching_result, mus, _class_index(abstract))
        self.assertEqual(profile["class_id"], "B02")
        self.assertFalse(profile["anchor_mates_adjacent"])
        self.assertEqual(profile["square_intersection"]["relation"], "share_one_matching_edge")
        self.assertTrue(profile["all_raw_literals_reconstructed"])
        self.assertTrue(profile["all_square_provenance_checks_pass"])
        self.assertTrue(profile["all_case_c_graph_checks_pass"])

        # Reorder unused global free-matching variables before the two used
        # variables. This reproduces the sparse indices encountered in real
        # census records while preserving the same graph and matching.
        sparse_matching_result = dict(matching_result)
        sparse_free_edges = free_edges[2:] + free_edges[:2]
        old_to_new = {0: 4, 1: 5, 2: 0, 3: 1, 4: 2, 5: 3}
        sparse_matching_result["free_variable_edges"] = sparse_free_edges
        sparse_mus = {
            **mus,
            "clauses": [
                {
                    **clause,
                    "literals": [[old_to_new[int(v)], bool(value)] for v, value in clause["literals"]],
                }
                for clause in mus["clauses"]
            ],
        }
        sparse_profile = analyse_instance(
            graph, graph_record, sparse_matching_result, sparse_mus, _class_index(abstract)
        )
        self.assertEqual(sparse_profile["class_id"], "B02")
        self.assertEqual(
            {row["variable"] for clause in sparse_profile["clause_provenance"]
             for row in clause["literal_matching_edge_provenance"]},
            {4, 5},
        )
        self.assertTrue(sparse_profile["all_raw_literals_reconstructed"])
        self.assertTrue(sparse_profile["all_case_c_graph_checks_pass"])

    def test_type_iii_b_case_c_fixture_reconstructs_disjoint_chain_provenance(self):
        a, ap, b, bp, x, xp, y, yp, p, q = range(10)
        terminal_s, terminal_t = 10, 11
        graph = nx.Graph()
        graph.add_nodes_from(range(12))
        graph.add_edges_from([
            (a, ap), (b, bp), (ap, bp),
            (a, x), (x, xp), (xp, ap),
            (b, y), (y, yp), (yp, bp),
            (x, p), (p, q), (q, y), (p, yp), (q, xp),
            (terminal_s, terminal_t), (terminal_s, a), (terminal_t, b),
        ])
        matching = [[a, ap], [b, bp], [x, xp], [y, yp], [p, q]]
        free_edges = [list(e) for e in sorted(tuple(sorted(e)) for e in matching)
                      if tuple(sorted(e)) not in {(a, ap), (b, bp)}]
        mus = {
            "size": 4,
            "constraint_type_counts": {"c4": 2, "terminal_a": 1, "terminal_b": 1},
            "clauses": [
                {"id": "terminal_a", "type": "terminal_a", "raw_vertices": [bp, xp],
                 "literals": [[0, False]]},
                {"id": "terminal_b", "type": "terminal_b", "raw_vertices": [ap, yp],
                 "literals": [[1, False]]},
                {"id": "c4:a", "type": "c4", "raw_vertices": [ap, x, bp, p],
                 "outside_pair": [ap, x], "cycle_vertices": [a, ap, x, xp],
                 "third_neighbours": [bp, p], "literals": [[0, True], [2, True]]},
                {"id": "c4:b", "type": "c4", "raw_vertices": [bp, y, ap, q],
                 "outside_pair": [bp, y], "cycle_vertices": [b, bp, y, yp],
                 "third_neighbours": [ap, q], "literals": [[1, True], [2, False]]},
            ],
        }
        graph_record = {
            "order": 12,
            "graph6": nx.to_graph6_bytes(graph, header=False).decode("ascii").strip(),
            "terminals": [terminal_s, terminal_t],
            "terminal_neighbours": [a, b],
        }
        matching_result = {
            "matching_index": 0,
            "matching": [list(e) for e in sorted(tuple(sorted(e)) for e in matching)],
            "anchor_mates": [ap, bp],
            "anchor_mates_adjacent": True,
            "free_variable_edges": free_edges,
        }
        abstract = enumerate_boolean_classes()
        profile = analyse_instance(graph, graph_record, matching_result, mus, _class_index(abstract))
        self.assertEqual(profile["class_id"], "B06")
        self.assertTrue(profile["anchor_mates_adjacent"])
        self.assertEqual(profile["square_intersection"]["relation"], "vertex_disjoint")
        self.assertTrue(profile["all_raw_literals_reconstructed"])
        self.assertTrue(profile["all_square_provenance_checks_pass"])
        self.assertTrue(profile["all_case_c_graph_checks_pass"])


    def test_file_aggregator_keeps_unobserved_classes_undetermined(self):
        import json
        import tempfile
        from pathlib import Path

        a, ap, b, bp, x, xp, y, yp, p, q = range(10)
        terminal_s, terminal_t = 10, 11
        graph = nx.Graph()
        graph.add_nodes_from(range(12))
        graph.add_edges_from([
            (a, ap), (b, bp), (ap, bp),
            (a, x), (x, xp), (xp, ap),
            (b, y), (y, yp), (yp, bp),
            (x, p), (p, q), (q, y), (p, yp), (q, xp),
            (terminal_s, terminal_t), (terminal_s, a), (terminal_t, b),
        ])
        matching = [[a, ap], [b, bp], [x, xp], [y, yp], [p, q]]
        matching = [list(e) for e in sorted(tuple(sorted(e)) for e in matching)]
        free_edges = [e for e in matching if tuple(e) not in {(a, ap), (b, bp)}]
        mus = {
            "size": 4,
            "constraint_type_counts": {"c4": 2, "terminal_a": 1, "terminal_b": 1},
            "clauses": [
                {"id": "terminal_a", "type": "terminal_a", "raw_vertices": [bp, xp],
                 "literals": [[0, False]]},
                {"id": "terminal_b", "type": "terminal_b", "raw_vertices": [ap, yp],
                 "literals": [[1, False]]},
                {"id": "c4:a", "type": "c4", "raw_vertices": [ap, x, bp, p],
                 "outside_pair": [ap, x], "cycle_vertices": [a, ap, x, xp],
                 "third_neighbours": [bp, p], "literals": [[0, True], [2, True]]},
                {"id": "c4:b", "type": "c4", "raw_vertices": [bp, y, ap, q],
                 "outside_pair": [bp, y], "cycle_vertices": [b, bp, y, yp],
                 "third_neighbours": [ap, q], "literals": [[1, True], [2, False]]},
            ],
        }
        graph_record = {
            "record_type": "case_c_all_matchings_mus_graph",
            "order": 12,
            "graph6": nx.to_graph6_bytes(graph, header=False).decode("ascii").strip(),
            "terminals": [terminal_s, terminal_t],
            "terminal_neighbours": [a, b],
            "matching_results": [{
                "matching_index": 0,
                "matching": matching,
                "anchor_mates": [ap, bp],
                "anchor_mates_adjacent": True,
                "free_variable_edges": free_edges,
                "muses": [mus],
            }],
        }
        summary = {
            "record_type": "case_c_all_matchings_mus_summary",
            "candidate_graphs_seen": 1,
            "case_c_graphs_processed": 1,
            "complete_case_c_input_processed": True,
            "overall": {"perfect_matchings": 1},
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "synthetic-order12.jsonl"
            path.write_text(json.dumps(graph_record) + "\n" + json.dumps(summary) + "\n")
            result = analyse_files([path])

        self.assertTrue(result["census_completeness"]["all_input_files_complete"])
        self.assertEqual(result["target_four_clause_muses"], 1)
        self.assertEqual(result["observed_class_counts"], {"B06": 1})
        self.assertTrue(result["all_observed_instances_pass_provenance"])
        profiles = {x["class_id"]: x for x in result["class_profiles"]}
        self.assertEqual(profiles["B06"]["finite_census_status"], "observed")
        self.assertEqual(profiles["B02"]["finite_census_status"], "not_observed_in_complete_census")
        self.assertEqual(profiles["B02"]["realizability_status"], "undetermined")
        self.assertEqual(profiles["B06"]["realizability_status"], "has_census_witness")
        self.assertFalse(profiles["B02"]["unrealizability_proved"])


if __name__ == "__main__":
    unittest.main()

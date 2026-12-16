from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

EXPERIMENTS = Path(__file__).resolve().parent.parent
if str(EXPERIMENTS) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS))

import case_c_five_clause_obstruction_certificates as certificates
import case_c_five_clause_all_compositions_local_geometry_audit as geometry


class CaseCFiveClauseObstructionCertificateTests(unittest.TestCase):
    def setUp(self) -> None:
        # R AND Q AND (NOT R OR X) AND (NOT X OR Y) AND (NOT Y OR NOT Q)
        # is a genuine five-clause MUS on four variables.  The first two
        # clauses are adjacent-anchor terminal units; the final three are C4
        # clause roles in the abstract over-approximation.
        self.formula = [
            [[0, True]],
            [[1, True]],
            [[0, False], [2, True]],
            [[2, False], [3, True]],
            [[3, False], [1, False]],
        ]
        self.data = {
            "record_type": "case_c_abstract_five_clause_full_composition_search",
            "no_terminal": [],
            "one_terminal_adjacent": [],
            "one_terminal_nonadjacent": [],
            "two_terminals_adjacent": [{
                "variable_count": 4,
                "classes": [{
                    "class_id": "TEST-FIVE-CLAUSE-CHAIN",
                    "canonical_formula": self.formula,
                }],
            }],
            "two_terminals_nonadjacent": [],
        }

    def test_source_formula_is_a_genuine_five_clause_mus(self) -> None:
        valid, reason = geometry.validate_abstract_mus(
            self.formula, 4, "two_terminals_adjacent"
        )
        self.assertTrue(valid, reason)

    def test_audit_extracts_at_least_one_minimal_obstruction_core(self) -> None:
        result = certificates.audit(self.data)
        self.assertEqual(result["counts"]["local_instances"], 1)
        self.assertEqual(result["counts"]["abstract_classes"], 1)
        self.assertGreaterEqual(result["counts"]["minimal_obstruction_cores"], 1)
        self.assertTrue(result["counts"]["all_certificate_trees_replay_verified"])
        self.assertTrue(result["counts"]["all_minimality_deletion_witnesses_verified"])

    def test_every_core_has_a_replayable_exhaustive_tree(self) -> None:
        result = certificates.audit(self.data)
        row = result["classes"][0]
        for core in row["minimal_obstruction_cores"]:
            self.assertTrue(certificates.verify_search_tree(
                self.formula,
                4,
                "two_terminals_adjacent",
                tuple(core["square_clause_indices"]),
                core["exhaustive_search_tree"],
            ))

    def test_removing_each_core_clause_has_a_valid_feasible_witness(self) -> None:
        result = certificates.audit(self.data)
        row = result["classes"][0]
        for core in row["minimal_obstruction_cores"]:
            for deletion in core["minimality_deletion_witnesses"]:
                self.assertTrue(certificates.verify_feasible_witness(
                    self.formula,
                    4,
                    "two_terminals_adjacent",
                    tuple(deletion["remaining_square_clause_indices"]),
                    deletion["feasible_witness"],
                ))

    def test_tree_verifier_rejects_a_missing_branch(self) -> None:
        result = certificates.audit(self.data)
        core = result["classes"][0]["minimal_obstruction_cores"][0]
        tree = copy.deepcopy(core["exhaustive_search_tree"])
        node = tree
        while node.get("kind") == "decision_node":
            if not node["branches"]:
                break
            node["branches"].pop()
            break
        self.assertFalse(certificates.verify_search_tree(
            self.formula, 4, "two_terminals_adjacent",
            tuple(core["square_clause_indices"]), tree,
        ))

    def test_degree_rejection_certificate_names_overloaded_vertices(self) -> None:
        result = certificates.audit(self.data)
        found = False
        for core in result["classes"][0]["minimal_obstruction_cores"]:
            tree = core["exhaustive_search_tree"]
            for branch in tree.get("branches", []):
                if branch.get("reason") == "nonmatching_degree_capacity_exceeded":
                    overloads = branch["details"]["overloaded_vertices"]
                    self.assertTrue(overloads)
                    for overload in overloads:
                        self.assertGreater(overload["nonmatching_degree"], overload["capacity"])
                        self.assertTrue(overload["incident_nonmatching_edges"])
                    found = True
                    break
            if found:
                break
        self.assertTrue(found)

    def test_tree_verifier_rejects_a_forged_degree_witness(self) -> None:
        result = certificates.audit(self.data)
        core = next(
            core for core in result["classes"][0]["minimal_obstruction_cores"]
            if any(branch.get("reason") == "nonmatching_degree_capacity_exceeded"
                   for branch in core["exhaustive_search_tree"].get("branches", []))
        )
        tree = copy.deepcopy(core["exhaustive_search_tree"])
        branch = next(b for b in tree["branches"] if b.get("reason") == "nonmatching_degree_capacity_exceeded")
        branch["details"]["overloaded_vertices"][0]["capacity"] += 10
        self.assertFalse(certificates.verify_search_tree(
            self.formula, 4, "two_terminals_adjacent",
            tuple(core["square_clause_indices"]), tree,
        ))

    def test_tree_verifier_rejects_a_forged_prune_reason(self) -> None:
        result = certificates.audit(self.data)
        core = result["classes"][0]["minimal_obstruction_cores"][0]
        tree = copy.deepcopy(core["exhaustive_search_tree"])

        def corrupt(node: dict) -> bool:
            if node.get("kind") != "decision_node":
                return False
            for branch in node["branches"]:
                if branch.get("outcome") == "pruned":
                    branch["reason"] = "forged_reason"
                    return True
                if corrupt(branch.get("child", {})):
                    return True
            return False

        self.assertTrue(corrupt(tree))
        self.assertFalse(certificates.verify_search_tree(
            self.formula, 4, "two_terminals_adjacent",
            tuple(core["square_clause_indices"]), tree,
        ))

    def test_footprint_domain_verifier_rejects_a_missing_option(self) -> None:
        domains = certificates._build_square_domains(
            self.formula, 4, "two_terminals_adjacent"
        )
        self.assertTrue(certificates.verify_footprint_domains(
            self.formula, 4, "two_terminals_adjacent", domains
        ))
        corrupted = copy.deepcopy(domains)
        for row in corrupted:
            if row["options"]:
                row["options"].pop()
                break
        self.assertFalse(certificates.verify_footprint_domains(
            self.formula, 4, "two_terminals_adjacent", corrupted
        ))

    def test_witness_verifier_rejects_a_changed_forced_edge(self) -> None:
        result = certificates.audit(self.data)
        core = result["classes"][0]["minimal_obstruction_cores"][0]
        deletion = core["minimality_deletion_witnesses"][0]
        witness = copy.deepcopy(deletion["feasible_witness"])
        witness["forced_nonmatching_edges"].append(["forged", "edge"])
        self.assertFalse(certificates.verify_feasible_witness(
            self.formula, 4, "two_terminals_adjacent",
            tuple(deletion["remaining_square_clause_indices"]), witness,
        ))

    def test_base_terminal_edges_are_part_of_every_deletion_witness(self) -> None:
        result = certificates.audit(self.data)
        row = result["classes"][0]
        required = {("A", "B"), ("A", "v0+"), ("B", "v1+")}
        for core in row["minimal_obstruction_cores"]:
            for deletion in core["minimality_deletion_witnesses"]:
                witness_edges = {tuple(edge) for edge in deletion["feasible_witness"]["forced_nonmatching_edges"]}
                self.assertTrue(required.issubset(witness_edges))

    def test_no_terminal_class_is_split_into_both_anchor_branches(self) -> None:
        no_terminal_data = {
            "no_terminal": [{
                "variable_count": 2,
                "classes": [{
                    "class_id": "NT-TEST",
                    "variable_count": 2,
                    "canonical_formula": [
                        [[0, True], [1, True]],
                        [[0, False], [1, True]],
                        [[0, True], [1, False]],
                        [[0, False], [1, False]],
                        [[0, True], [1, True]],
                    ],
                }],
            }],
            "one_terminal_adjacent": [],
            "one_terminal_nonadjacent": [],
            "two_terminals_adjacent": [],
            "two_terminals_nonadjacent": [],
        }
        rows = list(geometry._iter_classes(no_terminal_data))
        self.assertEqual(len(rows), 2)
        self.assertEqual(
            {row["composition"] for row in rows},
            {"no_terminal_adjacent", "no_terminal_nonadjacent"},
        )

    def test_square_clause_index_offsets_preserve_terminal_roles(self) -> None:
        square = [[[2, True], [3, False]]]
        c2, off2 = certificates._selected_square_clauses(
            "two_terminals_adjacent", self.formula
        )
        c1, off1 = certificates._selected_square_clauses(
            "one_terminal_adjacent", [self.formula[0], *square]
        )
        c0, off0 = certificates._selected_square_clauses(
            "no_terminal_adjacent", square
        )
        self.assertEqual(off2, 2)
        self.assertEqual(off1, 1)
        self.assertEqual(off0, 0)
        self.assertEqual(c2, self.formula[2:])
        self.assertEqual(c1, square)
        self.assertEqual(c0, square)

    def test_empty_square_subset_is_feasible_when_terminal_base_is_valid(self) -> None:
        result = certificates._search_subset(
            self.formula, 4, "two_terminals_adjacent", (), keep_tree=False
        )
        self.assertTrue(result["feasible"])
        self.assertEqual(result["witness"]["selected_square_clause_indices"], [])

    def test_all_minimal_cores_are_inclusion_minimal(self) -> None:
        result = certificates.audit(self.data)
        for row in result["classes"]:
            for core in row["minimal_obstruction_cores"]:
                removed = {
                    item["removed_square_clause_index"]
                    for item in core["minimality_deletion_witnesses"]
                }
                self.assertEqual(removed, set(core["square_clause_indices"]))


if __name__ == "__main__":
    unittest.main()

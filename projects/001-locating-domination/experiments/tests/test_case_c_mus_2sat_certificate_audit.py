"""Regression tests for generic Case-C MUS 2-SAT contradiction certificates."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

import networkx as nx

EXPERIMENTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS_DIR))

from case_c_mus_2sat_certificate_audit import analyse_mus, iter_mus_records
from case_c_terminal_obstruction_audit import analyse_matching as analyse_case_c_matching


def clause(clause_id, clause_type, *literals):
    return {
        "id": clause_id,
        "type": clause_type,
        "literals": [list(x) for x in literals],
    }


class CaseCMusTwoSatCertificateTests(unittest.TestCase):
    def test_two_complementary_terminal_units(self):
        mus = {
            "size": 2,
            "clauses": [
                clause("terminal_a", "terminal_a", (0, True)),
                clause("terminal_b", "terminal_b", (0, False)),
            ],
        }
        result = analyse_mus(mus)
        self.assertTrue(result["all_clauses_binary_or_unit"])
        self.assertTrue(result["certificate_complete"])
        self.assertEqual(
            set(result["clauses_used_by_both_paths"]),
            {"terminal_a", "terminal_b"},
        )

    def test_unit_terminals_and_one_binary_c4_clause(self):
        mus = {
            "size": 3,
            "clauses": [
                clause("terminal_a", "terminal_a", (0, False)),
                clause("terminal_b", "terminal_b", (1, True)),
                clause("c4:one", "c4", (0, True), (1, False)),
            ],
        }
        result = analyse_mus(mus)
        self.assertTrue(result["certificate_complete"])
        self.assertEqual(
            set(result["clauses_used_by_both_paths"]),
            {"terminal_a", "terminal_b", "c4:one"},
        )

    def test_two_square_implication_chain(self):
        mus = {
            "size": 4,
            "clauses": [
                clause("terminal_a", "terminal_a", (1, False)),
                clause("terminal_b", "terminal_b", (3, True)),
                clause("c4:first", "c4", (1, True), (2, False)),
                clause("c4:second", "c4", (2, True), (3, False)),
            ],
        }
        result = analyse_mus(mus)
        self.assertTrue(result["certificate_complete"])
        self.assertEqual(
            set(result["clauses_used_by_both_paths"]),
            {"terminal_a", "terminal_b", "c4:first", "c4:second"},
        )

    def test_nonadjacent_anchor_mate_type_iii_fixture_is_a_2sat_mus(self):
        # This pre-existing Case-C regression explicitly refutes the narrower
        # conjecture that both terminal clauses must be units.
        graph = nx.from_graph6_bytes(b"Q??????o@oE_I_F??wCB?OWAA_?")
        matching = (
            (0, 17), (2, 10), (3, 11), (4, 12),
            (5, 13), (6, 14), (7, 16), (8, 15),
        )
        classified = analyse_case_c_matching(
            graph, (1, 9), (16, 0), matching
        )
        self.assertEqual(
            classified["classification"],
            "nonadjacent_anchor_mates_two_c4_clause_obstruction",
        )
        mus_profile = classified["muses"][0]
        exact_clauses = [
            classified["criterion_clauses"][i]
            for i in mus_profile["clause_indices"]
        ]
        result = analyse_mus({
            "size": mus_profile["size"],
            "clauses": exact_clauses,
        })

        self.assertEqual(
            result["clause_type_counts"],
            {"c4": 2, "terminal_a": 1, "terminal_b": 1},
        )
        self.assertTrue(result["all_clauses_binary_or_unit"])
        self.assertTrue(result["certificate_complete"])
        self.assertEqual(len(result["clauses_used_by_both_paths"]), 4)

    def test_four_sign_patterns_on_two_variables_have_contradiction_scc(self):
        mus = {
            "size": 4,
            "clauses": [
                clause("terminal_a", "terminal_a", (0, True), (1, True)),
                clause("terminal_b", "terminal_b", (0, False), (1, False)),
                clause("c4:a", "c4", (0, True), (1, False)),
                clause("c4:b", "c4", (0, False), (1, True)),
            ],
        }
        result = analyse_mus(mus)
        self.assertTrue(result["certificate_complete"])
        self.assertEqual(len(result["variables"]), 2)
        self.assertEqual(
            set(result["clauses_used_by_both_paths"]),
            {"terminal_a", "terminal_b", "c4:a", "c4:b"},
        )
        self.assertTrue(result["positive_to_negative_path"]["clause_ids"])
        self.assertTrue(result["negative_to_positive_path"]["clause_ids"])

    def test_reports_nonbinary_clause(self):
        mus = {
            "size": 3,
            "clauses": [
                clause("terminal_a", "terminal_a", (0, False)),
                clause("terminal_b", "terminal_b", (1, True)),
                clause("c4:wide", "c4", (0, True), (1, False), (2, True)),
            ],
        }
        result = analyse_mus(mus)
        self.assertFalse(result["all_clauses_binary_or_unit"])
        self.assertFalse(result["certificate_complete"])
        self.assertEqual(result["non_2sat_clauses"][0]["width"], 3)

    def test_reports_unsat_subformula_with_an_irrelevant_extra_clause(self):
        # The selected contradictory paths certify a strict subset. This input
        # is intentionally not a MUS, so full clause coverage must fail.
        mus_like = {
            "size": 3,
            "clauses": [
                clause("unit_pos", "terminal_a", (0, True)),
                clause("unit_neg", "terminal_b", (0, False)),
                clause("irrelevant", "c4", (1, True), (2, True)),
            ],
        }
        result = analyse_mus(mus_like)
        self.assertTrue(result["contradiction_certificate_found"])
        self.assertFalse(result["certificate_complete"])
        self.assertEqual(
            result["clauses_not_used_by_selected_paths"], ["irrelevant"]
        )

    def test_reads_legacy_terminal_obstruction_jsonl_and_reconstructs_type_iii_mus(self):
        # The older classifier stores the full clause list and MUS clause indices.
        all_clauses = [
            clause("terminal_a", "terminal_a", (0, True), (1, True)),
            clause("terminal_b", "terminal_b", (0, False), (1, False)),
            clause("c4:a", "c4", (0, True), (1, False)),
            clause("c4:b", "c4", (0, False), (1, True)),
        ]
        legacy_graph_record = {
            "record_type": "case_c_terminal_obstruction_graph",
            "order": 18,
            "graph6": "legacy-type-iii-fixture",
            "failures": [{
                "matching_index": 5,
                "matching": [[0, 1], [2, 3]],
                "criterion_clauses": all_clauses,
                "muses": [{
                    "size": 4,
                    "clause_indices": [0, 1, 2, 3],
                    "clause_ids": ["terminal_a", "terminal_b", "c4:a", "c4:b"],
                }],
            }],
        }

        with tempfile.TemporaryDirectory() as directory:
            legacy_path = Path(directory) / "legacy.jsonl"
            legacy_path.write_text(json.dumps(legacy_graph_record) + "\n", encoding="utf-8")
            records = list(iter_mus_records(legacy_path))

        self.assertEqual(len(records), 1)
        metadata, parsed_mus = records[0]
        self.assertEqual(metadata["source_format"], "case_c_terminal_obstruction_graph")
        self.assertEqual(metadata["matching_index"], 5)
        self.assertEqual(len(parsed_mus["clauses"]), 4)

        result = analyse_mus(parsed_mus, metadata)
        self.assertTrue(result["certificate_complete"])
        self.assertEqual(
            set(result["clauses_used_by_both_paths"]),
            {"terminal_a", "terminal_b", "c4:a", "c4:b"},
        )
    def test_reads_graph_jsonl_and_ignores_summary_record(self):
        mus = {
            "size": 2,
            "clauses": [
                clause("terminal_a", "terminal_a", (0, True)),
                clause("terminal_b", "terminal_b", (0, False)),
            ],
        }
        graph_record = {
            "record_type": "case_c_all_matchings_mus_graph",
            "order": 14,
            "graph6": "fixture-graph6",
            "terminals": [12, 13],
            "terminal_neighbours": [0, 4],
            "matching_results": [{
                "matching_index": 2,
                "matching": [[0, 1]],
                "anchor_mates": [1, 0],
                "muses": [mus],
            }],
        }
        summary_record = {"record_type": "case_c_all_matchings_mus_summary"}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.jsonl"
            path.write_text(
                json.dumps(graph_record) + "\n" + json.dumps(summary_record) + "\n",
                encoding="utf-8",
            )
            records = list(iter_mus_records(path))

        self.assertEqual(len(records), 1)
        metadata, parsed_mus = records[0]
        self.assertEqual(metadata["graph6"], "fixture-graph6")
        self.assertEqual(metadata["matching_index"], 2)
        self.assertEqual(parsed_mus["size"], 2)


if __name__ == "__main__":
    unittest.main()

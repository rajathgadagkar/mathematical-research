"""Regression tests for the generic Case-C MUS implication-path audit."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

EXPERIMENTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS_DIR))

from case_c_mus_implication_path_audit import analyse_mus, iter_mus_records


def clause(clause_id, clause_type, *literals):
    return {
        "id": clause_id,
        "type": clause_type,
        "literals": [list(x) for x in literals],
    }


class CaseCMusImplicationPathAuditTests(unittest.TestCase):
    def test_zero_edge_terminal_complement(self):
        mus = {
            "size": 2,
            "clause_ids": ["terminal_a", "terminal_b"],
            "clauses": [
                clause("terminal_a", "terminal_a", (0, False)),
                clause("terminal_b", "terminal_b", (0, True)),
            ],
        }
        result = analyse_mus(mus)
        self.assertTrue(result["path_certificate_valid"])
        self.assertEqual(result["path_length"], 0)
        self.assertEqual(result["path_literal_text"], ["¬x0"])
        self.assertTrue(result["path_uses_all_c4_clauses"])

    def test_one_edge_c4_implication(self):
        mus = {
            "size": 3,
            "clause_ids": ["terminal_a", "terminal_b", "c4:one"],
            "clauses": [
                clause("terminal_a", "terminal_a", (0, False)),
                clause("terminal_b", "terminal_b", (1, True)),
                clause("c4:one", "c4", (0, True), (1, False)),
            ],
        }
        result = analyse_mus(mus)
        self.assertTrue(result["path_certificate_valid"])
        self.assertEqual(result["path_length"], 1)
        self.assertEqual(result["path_literal_text"], ["¬x0", "¬x1"])
        self.assertEqual(result["path_clause_ids"], ["c4:one"])

    def test_two_edge_c4_implication_chain(self):
        mus = {
            "size": 4,
            "clause_ids": ["terminal_a", "terminal_b", "c4:first", "c4:second"],
            "clauses": [
                clause("terminal_a", "terminal_a", (1, False)),
                clause("terminal_b", "terminal_b", (3, True)),
                clause("c4:first", "c4", (1, True), (2, False)),
                clause("c4:second", "c4", (2, True), (3, False)),
            ],
        }
        result = analyse_mus(mus)
        self.assertTrue(result["path_certificate_valid"])
        self.assertEqual(result["path_length"], 2)
        self.assertEqual(result["path_literal_text"], ["¬x1", "¬x2", "¬x3"])
        self.assertEqual(set(result["path_clause_ids"]), {"c4:first", "c4:second"})

    def test_actual_order16_two_square_pattern(self):
        # One of the six order-16 four-clause MUSes from the exhaustive census.
        mus = {
            "size": 4,
            "clause_ids": ["terminal_a", "terminal_b", "c4:first", "c4:second"],
            "clauses": [
                clause("terminal_a", "terminal_a", (4, False)),
                clause("terminal_b", "terminal_b", (3, True)),
                clause("c4:first", "c4", (2, False), (4, True)),
                clause("c4:second", "c4", (2, True), (3, False)),
            ],
        }
        result = analyse_mus(mus)
        self.assertTrue(result["path_certificate_valid"])
        self.assertEqual(result["path_literal_text"], ["¬x4", "¬x2", "¬x3"])
        self.assertEqual(result["path_length"], 2)

    def test_longer_path_is_supported_without_hardcoded_limit(self):
        mus = {
            "size": 5,
            "clause_ids": ["terminal_a", "terminal_b", "c4:1", "c4:2", "c4:3"],
            "clauses": [
                clause("terminal_a", "terminal_a", (0, False)),
                clause("terminal_b", "terminal_b", (3, True)),
                clause("c4:1", "c4", (0, True), (1, False)),
                clause("c4:2", "c4", (1, True), (2, False)),
                clause("c4:3", "c4", (2, True), (3, False)),
            ],
        }
        result = analyse_mus(mus)
        self.assertTrue(result["path_certificate_valid"])
        self.assertEqual(result["path_length"], 3)

    def test_reports_a_non_path_formula(self):
        mus = {
            "size": 3,
            "clause_ids": ["terminal_a", "terminal_b", "c4:unrelated"],
            "clauses": [
                clause("terminal_a", "terminal_a", (0, False)),
                clause("terminal_b", "terminal_b", (1, True)),
                clause("c4:unrelated", "c4", (2, True), (3, True)),
            ],
        }
        result = analyse_mus(mus)
        self.assertFalse(result["path_found"])
        self.assertFalse(result["path_certificate_valid"])
        self.assertEqual(result["status"], "no_implication_path")
        self.assertTrue(result["anomalies"])

    def test_reports_nonbinary_c4_clause(self):
        mus = {
            "size": 3,
            "clause_ids": ["terminal_a", "terminal_b", "c4:wide"],
            "clauses": [
                clause("terminal_a", "terminal_a", (0, False)),
                clause("terminal_b", "terminal_b", (1, True)),
                clause("c4:wide", "c4", (0, True), (1, False), (2, True)),
            ],
        }
        result = analyse_mus(mus)
        self.assertFalse(result["all_c4_clauses_binary"])
        self.assertFalse(result["path_certificate_valid"])
        self.assertEqual(result["nonbinary_c4_clauses"][0]["literal_count"], 3)

    def test_reports_path_that_does_not_use_every_c4_clause(self):
        mus = {
            "size": 4,
            "clause_ids": ["terminal_a", "terminal_b", "c4:path", "c4:extra"],
            "clauses": [
                clause("terminal_a", "terminal_a", (0, False)),
                clause("terminal_b", "terminal_b", (1, True)),
                clause("c4:path", "c4", (0, True), (1, False)),
                clause("c4:extra", "c4", (2, True), (3, True)),
            ],
        }
        result = analyse_mus(mus)
        self.assertTrue(result["path_found"])
        self.assertFalse(result["path_uses_all_c4_clauses"])
        self.assertFalse(result["path_certificate_valid"])

    def test_reads_graph_level_jsonl_and_skips_summary_line(self):
        mus = {
            "size": 2,
            "clause_ids": ["terminal_a", "terminal_b"],
            "clauses": [
                clause("terminal_a", "terminal_a", (0, False)),
                clause("terminal_b", "terminal_b", (0, True)),
            ],
        }
        graph_record = {
            "record_type": "case_c_all_matchings_mus_graph",
            "order": 14,
            "graph6": "fixture-graph6",
            "terminals": [12, 13],
            "terminal_neighbours": [0, 4],
            "matching_results": [{
                "matching_index": 7,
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
        metadata, recovered_mus = records[0]
        self.assertEqual(metadata["graph6"], "fixture-graph6")
        self.assertEqual(metadata["matching_index"], 7)
        self.assertEqual(metadata["mus_index"], 0)
        self.assertEqual(recovered_mus["size"], 2)


if __name__ == "__main__":
    unittest.main()

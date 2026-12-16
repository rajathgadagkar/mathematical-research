import copy
import unittest

import networkx as nx

from case_c_type3_shared_square_audit import _check_record


GRAPH6 = "Q??????o@oE_I_F??wCB?OWAA_?"
MATCHING = [
    [0, 17], [2, 10], [3, 11], [4, 12],
    [5, 13], [6, 14], [7, 16], [8, 15],
]
FREE_EDGES = [
    [2, 10], [3, 11], [4, 12], [5, 13], [6, 14], [8, 15],
]
MUS = {
    "size": 4,
    "clause_ids": [
        "terminal_a", "terminal_b",
        "c4:7,8,15,16:outside=7,8",
        "c4:0,8,15,17:outside=15,17",
    ],
    "constraint_type_counts": {"c4": 2, "terminal_a": 1, "terminal_b": 1},
    "clauses": [
        {
            "id": "terminal_a", "type": "terminal_a",
            "raw_vertices": [14, 15], "literals": [[4, False], [5, False]],
        },
        {
            "id": "terminal_b", "type": "terminal_b",
            "raw_vertices": [6, 8], "literals": [[4, True], [5, True]],
        },
        {
            "id": "c4:7,8,15,16:outside=7,8", "type": "c4",
            "raw_vertices": [7, 8, 14, 17],
            "outside_pair": [7, 8], "third_neighbours": [14, 17],
            "cycle_vertices": [7, 8, 15, 16],
            "literals": [[4, False], [5, True]],
        },
        {
            "id": "c4:0,8,15,17:outside=15,17", "type": "c4",
            "raw_vertices": [15, 17, 7, 6],
            "outside_pair": [15, 17], "third_neighbours": [7, 6],
            "cycle_vertices": [0, 8, 15, 17],
            "literals": [[4, True], [5, False]],
        },
    ],
}


def fixture():
    graph = nx.from_graph6_bytes(GRAPH6.encode("ascii"))
    graph_record = {
        "record_type": "case_c_all_matchings_mus_graph",
        "graph6": GRAPH6,
        "order": 18,
        "terminal_neighbours": [16, 0],
    }
    matching_result = {
        "matching_index": 16,
        "matching": copy.deepcopy(MATCHING),
        "anchor_mates": [7, 17],
        "free_variable_edges": copy.deepcopy(FREE_EDGES),
    }
    return graph, graph_record, matching_result, copy.deepcopy(MUS)


class Type3SharedSquareAuditTests(unittest.TestCase):
    def test_actual_order18_type3a_fixture_matches_full_geometry(self):
        graph, record, matching, mus = fixture()
        result = _check_record(graph, record, matching, mus)
        self.assertTrue(result["all_checks_pass"], result["checks"])
        self.assertEqual(result["geometry"]["shared_matching_edge"], [8, 15])
        self.assertEqual(result["geometry"]["cross_matching_edge"], [6, 14])

    def test_rejects_when_cross_third_neighbours_are_not_matching_mates(self):
        graph, record, matching, mus = fixture()
        mus["clauses"][3]["third_neighbours"] = [7, 5]
        result = _check_record(graph, record, matching, mus)
        self.assertFalse(result["checks"]["remaining_third_neighbours_form_matching_edge"])
        self.assertFalse(result["all_checks_pass"])

    def test_rejects_wrong_terminal_neighbourhood_clause(self):
        graph, record, matching, mus = fixture()
        mus["clauses"][0]["raw_vertices"] = [14, 8]
        result = _check_record(graph, record, matching, mus)
        self.assertFalse(result["checks"]["terminal_a_raw_vertices_are_p_and_other_shared_endpoint"])
        self.assertFalse(result["all_checks_pass"])

    def test_rejects_wrong_cycle_anchor_pair(self):
        graph, record, matching, mus = fixture()
        mus["clauses"][2]["cycle_vertices"] = [7, 8, 15, 0]
        result = _check_record(graph, record, matching, mus)
        self.assertFalse(result["checks"]["squares_share_exactly_two_vertices"])
        self.assertFalse(result["all_checks_pass"])

    def test_checks_all_four_boolean_sign_patterns(self):
        graph, record, matching, mus = fixture()
        result = _check_record(graph, record, matching, mus)
        self.assertTrue(result["checks"]["all_four_boolean_sign_patterns"])


if __name__ == "__main__":
    unittest.main()

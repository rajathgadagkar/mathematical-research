"""Regression test for a valid orientation rejected by the former 2-SAT encoding."""

import networkx as nx

from case_c_matching_orientation_audit import is_ld_set, try_orientation


def test_previous_false_negative_has_a_verified_orientation():
    graph6 = "I?b@f@WF?"
    graph = nx.from_graph6_bytes(graph6.encode("ascii"))

    terminals = tuple(sorted(v for v, degree in graph.degree() if degree == 2))
    assert terminals == (2, 6)
    s, t = terminals
    a = next(v for v in graph.neighbors(s) if v != t)
    b = next(v for v in graph.neighbors(t) if v != s)
    assert (a, b) == (7, 3)

    matching = ((0, 7), (1, 5), (3, 8), (4, 9))
    core = graph.copy()
    core.remove_nodes_from(terminals)
    assert all(core.has_edge(u, v) for u, v in matching)

    found, selected, checked = try_orientation(graph, matching, (a, b))
    assert found
    assert set(selected) == {1, 3, 4, 7}
    assert checked == 1
    assert is_ld_set(graph, set(selected))
    assert len(selected) == graph.number_of_nodes() // 2 - 1

#!/usr/bin/env python3
"""Audit the shared-square Type-III obstruction in Case-C all-matchings data.

The target is a size-four MUS with one terminal_a, one terminal_b, and two C4
clauses whose cycles overlap.  The audit checks the exact graph configuration
for the Type-III-A shared-matching-edge obstruction; it does not assume that
all overlapping-square MUSes have this form.

Input JSONL is emitted by case_c_all_matchings_mus_audit.py.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

import networkx as nx

TARGET_TYPES = {"c4": 2, "terminal_a": 1, "terminal_b": 1}


def norm_edge(u: int, v: int) -> tuple[int, int]:
    return (u, v) if u < v else (v, u)


def matching_mate(matching: list[list[int]]) -> dict[int, int]:
    mate: dict[int, int] = {}
    for raw in matching:
        if len(raw) != 2:
            raise ValueError(f"invalid matching edge: {raw}")
        u, v = map(int, raw)
        if u in mate or v in mate:
            raise ValueError("matching repeats a vertex")
        mate[u], mate[v] = v, u
    return mate


def raw_vertices(clause: dict[str, Any]) -> set[int]:
    values = clause.get("raw_vertices", clause.get("vertices", []))
    return set(map(int, values))


def outside_to_third(clause: dict[str, Any]) -> dict[int, int] | None:
    outside = clause.get("outside_pair")
    third = clause.get("third_neighbours")
    if not isinstance(outside, list) or not isinstance(third, list):
        return None
    if len(outside) != 2 or len(third) != 2:
        return None
    # In build_clauses, third_neighbours are stored in the same order as
    # outside_pair: [third-neighbour of outside_pair[0], ...].
    return {int(x): int(p) for x, p in zip(outside, third)}


def is_alternating_c4(
    graph: nx.Graph, vertices: set[int], mate: dict[int, int]
) -> bool:
    if len(vertices) != 4:
        return False
    induced = graph.subgraph(vertices)
    if not nx.is_connected(induced) or any(induced.degree(v) != 2 for v in vertices):
        return False
    if any(v not in mate or mate[v] not in vertices for v in vertices):
        return False
    m_edges = {
        norm_edge(v, mate[v]) for v in vertices
        if v < mate[v] and graph.has_edge(v, mate[v])
    }
    return len(m_edges) == 2 and all(induced.has_edge(*e) for e in m_edges)


def _check_record(
    graph: nx.Graph,
    graph_record: dict[str, Any],
    matching_result: dict[str, Any],
    mus: dict[str, Any],
) -> dict[str, Any]:
    clauses = mus.get("clauses", [])
    ta_rows = [c for c in clauses if c.get("type") == "terminal_a"]
    tb_rows = [c for c in clauses if c.get("type") == "terminal_b"]
    c4_rows = [c for c in clauses if c.get("type") == "c4"]
    if len(ta_rows) != 1 or len(tb_rows) != 1 or len(c4_rows) != 2:
        raise ValueError("unexpected clause composition passed to Type-III-A audit")
    ta, tb = ta_rows[0], tb_rows[0]

    matching = [list(map(int, e)) for e in matching_result["matching"]]
    mate = matching_mate(matching)
    m_edges = {norm_edge(u, v) for u, v in matching}

    # Prefer the anchors explicitly stored in the graph-level JSONL record.
    anchors_raw = graph_record.get("terminal_neighbours")
    if isinstance(anchors_raw, list) and len(anchors_raw) == 2:
        a, b = map(int, anchors_raw)
    else:
        terminals = sorted(v for v, degree in graph.degree if degree == 2)
        if len(terminals) != 2 or not graph.has_edge(*terminals):
            raise ValueError("cannot recover the two adjacent Case-C terminals")
        s, t = terminals
        a = next(v for v in graph.neighbors(s) if v != t)
        b = next(v for v in graph.neighbors(t) if v != s)

    a_prime, b_prime = mate[a], mate[b]
    c4_vertex_sets = [set(map(int, c.get("cycle_vertices") or [])) for c in c4_rows]
    overlap = c4_vertex_sets[0] & c4_vertex_sets[1]

    checks: dict[str, bool] = {
        "anchor_mates_nonadjacent": not graph.has_edge(a_prime, b_prime),
        "anchor_edges_in_matching": norm_edge(a, a_prime) in m_edges
        and norm_edge(b, b_prime) in m_edges,
        "squares_share_exactly_two_vertices": len(overlap) == 2,
    }

    if len(overlap) != 2:
        return _finish(graph_record, matching_result, mus, checks, None)

    shared_edges = [e for e in m_edges if set(e).issubset(overlap)]
    checks["shared_vertices_are_one_matching_edge"] = (
        len(shared_edges) == 1 and set(shared_edges[0]) == overlap
    )
    if len(shared_edges) != 1:
        return _finish(graph_record, matching_result, mus, checks, None)

    r, s = shared_edges[0]
    # Identify the a-side and b-side C4 by their respective anchor matching edge.
    a_side = [c for c, vs in zip(c4_rows, c4_vertex_sets) if {a, a_prime}.issubset(vs)]
    b_side = [c for c, vs in zip(c4_rows, c4_vertex_sets) if {b, b_prime}.issubset(vs)]
    checks["one_square_contains_anchor_a_edge"] = len(a_side) == 1
    checks["one_square_contains_anchor_b_edge"] = len(b_side) == 1
    if len(a_side) != 1 or len(b_side) != 1 or a_side[0] is b_side[0]:
        return _finish(graph_record, matching_result, mus, checks, None)
    qa, qb = a_side[0], b_side[0]
    va, vb = set(map(int, qa["cycle_vertices"])), set(map(int, qb["cycle_vertices"]))

    checks["a_square_is_anchor_a_pair_plus_shared_edge"] = va == {a, a_prime, r, s}
    checks["b_square_is_anchor_b_pair_plus_shared_edge"] = vb == {b, b_prime, r, s}
    checks["both_squares_alternate_with_matching"] = (
        is_alternating_c4(graph, va, mate) and is_alternating_c4(graph, vb, mate)
    )

    map_a = outside_to_third(qa)
    map_b = outside_to_third(qb)
    checks["outside_third_neighbour_maps_available"] = map_a is not None and map_b is not None
    if map_a is None or map_b is None:
        return _finish(graph_record, matching_result, mus, checks, None)

    outside_a = set(map_a)
    outside_b = set(map_b)
    checks["a_outside_pair_is_anchor_mate_plus_shared_endpoint"] = (
        a_prime in outside_a and len(outside_a - {a_prime}) == 1
    )
    checks["b_outside_pair_is_anchor_mate_plus_other_shared_endpoint"] = (
        b_prime in outside_b and len(outside_b - {b_prime}) == 1
    )
    if not checks["a_outside_pair_is_anchor_mate_plus_shared_endpoint"] or not checks[
        "b_outside_pair_is_anchor_mate_plus_other_shared_endpoint"
    ]:
        return _finish(graph_record, matching_result, mus, checks, None)

    r_a = next(iter(outside_a - {a_prime}))
    s_b = next(iter(outside_b - {b_prime}))
    checks["the_outside_pair_endpoints_are_opposite_ends_of_shared_edge"] = (
        {r_a, s_b} == overlap
    )
    p = map_a[a_prime]
    b_prime_from_a = map_a[r_a]
    a_prime_from_b = map_b[s_b]
    q = map_b[b_prime]
    checks["cross_anchor_mates_are_third_neighbours"] = (
        b_prime_from_a == b_prime and a_prime_from_b == a_prime
    )
    checks["remaining_third_neighbours_form_matching_edge"] = (
        p != q and norm_edge(p, q) in m_edges
    )

    checks["a_side_C4_raw_clause_is_exact"] = raw_vertices(qa) == {
        a_prime, r_a, p, b_prime
    }
    checks["b_side_C4_raw_clause_is_exact"] = raw_vertices(qb) == {
        b_prime, s_b, a_prime, q
    }
    checks["terminal_a_raw_vertices_are_p_and_other_shared_endpoint"] = (
        raw_vertices(ta) == {p, s_b}
    )
    checks["terminal_b_raw_vertices_are_q_and_first_shared_endpoint"] = (
        raw_vertices(tb) == {q, r_a}
    )
    checks["terminal_a_neighbourhood_matches_graph"] = (
        set(graph.neighbors(a_prime)) - {a} == {p, s_b}
    )
    checks["terminal_b_neighbourhood_matches_graph"] = (
        set(graph.neighbors(b_prime)) - {b} == {q, r_a}
    )

    # The four simplified clauses must use precisely the pq and rs variables
    # and realize all four sign patterns. This is an independent Boolean check.
    free_edges = [norm_edge(*map(int, e)) for e in matching_result.get("free_variable_edges", [])]
    variable_of: dict[int, int] = {}
    for i, e in enumerate(free_edges):
        for vertex in e:
            variable_of[vertex] = i
    expected_variable_edges = {norm_edge(p, q), norm_edge(r, s)}
    actual_variable_edges = {free_edges[i] for i in (variable_of.get(p), variable_of.get(q), variable_of.get(r), variable_of.get(s)) if i is not None}
    checks["two_boolean_variables_are_the_two_support_matching_edges"] = (
        actual_variable_edges == expected_variable_edges
        and all(v in variable_of for v in (p, q, r, s))
    )

    patterns: list[tuple[tuple[int, bool], ...]] = []
    clauses_for_pattern = [ta, tb, qa, qb]
    for clause in clauses_for_pattern:
        literals = clause.get("literals", [])
        if len(literals) != 2:
            patterns = []
            break
        parsed = tuple(sorted((int(v), bool(value)) for v, value in literals))
        if len({v for v, _ in parsed}) != 2:
            patterns = []
            break
        patterns.append(parsed)
    if len(patterns) == 4:
        var_sets = [tuple(v for v, _ in pat) for pat in patterns]
        common = set(var_sets[0])
        for row in var_sets[1:]:
            common &= set(row)
        if len(common) == 2 and all(set(row) == common for row in var_sets):
            vars_sorted = sorted(common)
            signatures = [tuple(dict(pat)[v] for v in vars_sorted) for pat in patterns]
            checks["all_four_boolean_sign_patterns"] = set(signatures) == {
                (False, False), (False, True), (True, False), (True, True)
            }
        else:
            checks["all_four_boolean_sign_patterns"] = False
    else:
        checks["all_four_boolean_sign_patterns"] = False

    geometry = {
        "anchors": [a, b],
        "anchor_mates": [a_prime, b_prime],
        "shared_matching_edge": sorted([r, s]),
        "a_side_outside_pair": sorted(outside_a),
        "b_side_outside_pair": sorted(outside_b),
        "p": p,
        "q": q,
        "cross_matching_edge": sorted([p, q]),
        "a_side_cycle_vertices": sorted(va),
        "b_side_cycle_vertices": sorted(vb),
        "a_side_clause_literals": qa.get("literals"),
        "b_side_clause_literals": qb.get("literals"),
    }
    return _finish(graph_record, matching_result, mus, checks, geometry)


def _finish(
    graph_record: dict[str, Any],
    matching_result: dict[str, Any],
    mus: dict[str, Any],
    checks: dict[str, bool],
    geometry: dict[str, Any] | None,
) -> dict[str, Any]:
    return {
        "graph6": graph_record.get("graph6"),
        "order": graph_record.get("order"),
        "matching_index": matching_result.get("matching_index"),
        "mus_clause_ids": mus.get("clause_ids"),
        "checks": checks,
        "all_checks_pass": bool(checks) and all(checks.values()),
        "geometry": geometry,
    }


def process_file(path: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    details: list[dict[str, Any]] = []
    graph_records = matching_records = 0
    summary_record: dict[str, Any] | None = None

    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            record = json.loads(line)
            kind = record.get("record_type")
            if kind == "case_c_all_matchings_mus_summary":
                summary_record = record
                continue
            if kind != "case_c_all_matchings_mus_graph":
                continue
            graph_records += 1
            graph = nx.from_graph6_bytes(record["graph6"].encode("ascii"))
            for mr in record.get("matching_results", []):
                matching_records += 1
                if mr.get("status") != "baseline_failure":
                    continue
                for mus in mr.get("muses", []):
                    if mus.get("size") != 4 or mus.get("constraint_type_counts") != TARGET_TYPES:
                        continue
                    c4 = [c for c in mus.get("clauses", []) if c.get("type") == "c4"]
                    if len(c4) != 2:
                        continue
                    cycles = [set(map(int, c.get("cycle_vertices") or [])) for c in c4]
                    # Type III-A candidate: the two C4 cycles overlap. Record
                    # overlapping candidates even if they fail the exact form.
                    if len(cycles[0]) == 4 and len(cycles[1]) == 4 and cycles[0] & cycles[1]:
                        details.append(_check_record(graph, record, mr, mus))

    complete = False
    if summary_record is not None:
        complete = (
            summary_record.get("complete_case_c_input_processed") is True
            and graph_records == summary_record.get("case_c_graphs_processed")
            and graph_records == summary_record.get("candidate_graphs_seen")
        )
    return details, {
        "file": str(path),
        "graph_records": graph_records,
        "matching_records": matching_records,
        "complete": complete,
    }


def build_summary(details: list[dict[str, Any]], files: list[dict[str, Any]]) -> dict[str, Any]:
    check_names = sorted({key for d in details for key in d["checks"]})
    return {
        "record_type": "case_c_type3_shared_square_audit_summary",
        "overlapping_square_type3_muses": len(details),
        "distinct_graphs": len({d["graph6"] for d in details}),
        "all_input_files_complete": bool(files) and all(f["complete"] for f in files),
        "input_files": files,
        "check_true_counts": {
            name: sum(bool(d["checks"].get(name)) for d in details)
            for name in check_names
        },
        "check_false_counts": {
            name: sum(not bool(d["checks"].get(name)) for d in details)
            for name in check_names
        },
        "all_cases_match_shared_square_obstruction": bool(details) and all(
            d["all_checks_pass"] for d in details
        ),
        "scope": (
            "Only size-four MUSes with one terminal_a, one terminal_b, two C4 clauses, "
            "and overlapping C4 vertex sets are included. The checks test a sufficient "
            "shared-matching-edge configuration; finite verification is not a converse "
            "or an arbitrary-order classification theorem."
        ),
    }


def render_report(summary: dict[str, Any], details: list[dict[str, Any]]) -> str:
    lines = [
        "CASE-C TYPE-III-A SHARED-SQUARE AUDIT",
        "=" * 76,
        f"Overlapping-square Type-III MUSes: {summary['overlapping_square_type3_muses']}",
        f"Distinct graphs: {summary['distinct_graphs']}",
        f"All input files complete: {summary['all_input_files_complete']}",
        f"All cases match the proposed configuration: {summary['all_cases_match_shared_square_obstruction']}",
        "",
        "STRUCTURAL CHECKS",
        "-" * 76,
    ]
    for name in summary["check_true_counts"]:
        lines.append(
            f"{name}: {summary['check_true_counts'][name]} true / "
            f"{summary['check_false_counts'][name]} false"
        )
    lines.extend(["", "CASE DETAILS", "=" * 76])
    for i, d in enumerate(details, 1):
        lines.extend([
            "",
            f"Case {i}: graph6={d['graph6']} order={d['order']} matching_index={d['matching_index']}",
            f"  clauses={d['mus_clause_ids']}",
            f"  geometry={d['geometry']}",
            f"  checks={d['checks']}",
        ])
    lines.extend(["", "INPUT COMPLETENESS", "=" * 76])
    for f in summary["input_files"]:
        lines.append(
            f"{f['file']}: graphs={f['graph_records']} "
            f"matchings={f['matching_records']} complete={f['complete']}"
        )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", nargs="+", required=True, type=Path)
    parser.add_argument("--details-json", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()

    details: list[dict[str, Any]] = []
    file_stats: list[dict[str, Any]] = []
    for raw_path in args.files:
        path = raw_path.expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError(path)
        current, stats = process_file(path)
        details.extend(current)
        file_stats.append(stats)

    summary = build_summary(details, file_stats)
    args.details_json.expanduser().parent.mkdir(parents=True, exist_ok=True)
    args.report.expanduser().parent.mkdir(parents=True, exist_ok=True)
    args.details_json.expanduser().write_text(
        json.dumps({"summary": summary, "details": details}, indent=2) + "\n",
        encoding="utf-8",
    )
    args.report.expanduser().write_text(render_report(summary, details), encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    print(f"\nDetails JSON: {args.details_json.expanduser()}")
    print(f"Report: {args.report.expanduser()}")
    return 0 if summary["all_input_files_complete"] and summary["all_cases_match_shared_square_obstruction"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

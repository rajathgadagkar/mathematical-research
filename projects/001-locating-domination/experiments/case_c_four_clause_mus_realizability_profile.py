#!/usr/bin/env python3
"""Build a graph-provenance profile for four-clause Case-C MUSes.

The abstract classifier has 24 canonical role-labelled Boolean classes.  This
experiment maps every census occurrence of a target MUS back to its actual
Case-C graph, perfect matching, raw clause vertices, selected-endpoint literals,
and alternating-square geometry.

Important: absence from the supplied finite censuses is reported as
"not_observed_in_complete_census", never as mathematical impossibility.
"""
from __future__ import annotations

import argparse
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import networkx as nx

from case_c_four_clause_mus_boolean_classifier import (
    canonical_signature,
    enumerate_boolean_classes,
    is_minimal_unsatisfiable,
)

TARGET_TYPES = {"c4": 2, "terminal_a": 1, "terminal_b": 1}


def norm_edge(u: int, v: int) -> tuple[int, int]:
    return (u, v) if u < v else (v, u)


def matching_maps(matching: list[list[int]]) -> tuple[dict[int, int], set[tuple[int, int]]]:
    mate: dict[int, int] = {}
    edges: set[tuple[int, int]] = set()
    for raw in matching:
        if len(raw) != 2:
            raise ValueError(f"invalid matching edge: {raw}")
        u, v = map(int, raw)
        if u == v or u in mate or v in mate:
            raise ValueError("matching is not a vertex-disjoint set of edges")
        mate[u], mate[v] = v, u
        edges.add(norm_edge(u, v))
    return mate, edges


def clause_rows_and_formula(mus: dict[str, Any]):
    """Return clauses in Ta,Tb,C4,C4 order and their literal formula."""
    clauses = mus.get("clauses", [])
    by_type = {
        kind: [c for c in clauses if c.get("type") == kind]
        for kind in ("terminal_a", "terminal_b", "c4")
    }
    if (len(clauses) != 4 or len(by_type["terminal_a"]) != 1
            or len(by_type["terminal_b"]) != 1 or len(by_type["c4"]) != 2):
        raise ValueError("MUS does not have composition Ta + Tb + 2*C4")

    def parse(row: dict[str, Any]):
        raw = row.get("literals", [])
        if not isinstance(raw, list) or not 1 <= len(raw) <= 2:
            raise ValueError(f"invalid clause width in {row.get('id')}")
        lits = tuple(sorted((int(v), bool(value)) for v, value in raw))
        if len({v for v, _ in lits}) != len(lits):
            raise ValueError(f"repeated variable in {row.get('id')}")
        return lits

    ta, tb = by_type["terminal_a"][0], by_type["terminal_b"][0]
    c4_rows = sorted(by_type["c4"], key=lambda row: parse(row))
    rows = [ta, tb, *c4_rows]
    formula = tuple(parse(row) for row in rows)
    return rows, formula


def canonical_witness(formula):
    """Canonical signature plus a witness mapping canonical vars to input vars.

    This mirrors canonical_signature from the abstract classifier, while
    retaining the permutation and complementation needed for graph provenance.
    """
    used = sorted({var for clause in formula for var, _ in clause})
    compact = {old: new for new, old in enumerate(used)}
    compact_formula = tuple(
        tuple(sorted((compact[var], value) for var, value in clause))
        for clause in formula
    )
    n = len(used)
    best_key = None
    best = None
    for perm in itertools.permutations(range(n)):
        for flips in itertools.product((False, True), repeat=n):
            transformed = [
                tuple(sorted((perm[var], value ^ flips[var]) for var, value in clause))
                for clause in compact_formula
            ]
            # Terminal roles remain fixed; C4 rows are sorted as an unordered pair.
            c4_with_source = sorted([(transformed[2], 2), (transformed[3], 3)])
            signature = (transformed[0], transformed[1], c4_with_source[0][0], c4_with_source[1][0])
            key = (signature, perm, flips, tuple(x[1] for x in c4_with_source))
            if best_key is None or key < best_key:
                best_key = key
                best = (signature, perm, flips, tuple(x[1] for x in c4_with_source))
    if best is None:
        raise AssertionError("canonical search did not produce a candidate")
    signature, perm, flips, c4_source_order = best
    canonical_to_input = {perm[i]: used[i] for i in range(n)}
    canonical_flip = {perm[i]: flips[i] for i in range(n)}
    # Confirm compatibility with the production canonicalizer.
    expected, expected_n = canonical_signature(formula)
    if (signature, n) != (expected, expected_n):
        raise AssertionError("canonical witness disagrees with canonical_signature")
    row_order = (0, 1, c4_source_order[0], c4_source_order[1])
    return {
        "signature": signature,
        "variable_count": n,
        # The census stores variable indices in the full matching's global
        # free-edge list. A four-clause MUS usually uses only a sparse subset
        # of those indices. Keep this compact formula for SAT/MUS rechecking;
        # retain the original indices separately for graph provenance below.
        "compact_formula": compact_formula,
        "input_variables": used,
        "canonical_to_input_variable": canonical_to_input,
        "canonical_variable_flip": canonical_flip,
        "canonical_clause_source_order": list(row_order),
    }


def _all_four_cycles(graph: nx.Graph) -> set[frozenset[int]]:
    """Enumerate vertex sets supporting a 4-cycle, once per set."""
    found: set[frozenset[int]] = set()
    vertices = sorted(graph.nodes())
    neighbours = {v: set(graph.neighbors(v)) for v in vertices}
    for u, v in itertools.combinations(vertices, 2):
        common = sorted(neighbours[u] & neighbours[v])
        for x, y in itertools.combinations(common, 2):
            found.add(frozenset((u, v, x, y)))
    return found


def _has_twins(graph: nx.Graph) -> bool:
    vertices = sorted(graph.nodes())
    for u, v in itertools.combinations(vertices, 2):
        nu, nv = set(graph.neighbors(u)), set(graph.neighbors(v))
        if nu == nv or (nu | {u}) == (nv | {v}):
            return True
    return False


def _has_triangle(graph: nx.Graph) -> bool:
    return any(set(graph.neighbors(u)) & set(graph.neighbors(v)) for u, v in graph.edges())


def case_c_graph_checks(
    graph: nx.Graph, graph_record: dict[str, Any], anchors: tuple[int, int],
    terminals: tuple[int, int], matching: list[list[int]],
    free_variable_edges: list[list[int]], matching_result: dict[str, Any],
) -> dict[str, bool]:
    """Recheck the Case-C hypotheses relevant to this occurrence."""
    s, t = terminals
    a, b = anchors
    degree_two = sorted(v for v, d in graph.degree() if d == 2)
    core = graph.copy()
    core.remove_nodes_from((s, t))
    all_four = _all_four_cycles(graph)
    core_four = _all_four_cycles(core)
    mate, matching_edges = matching_maps(matching)
    core_vertices = set(core.nodes())
    expected_anchors = (
        s in graph and t in graph and graph.has_edge(s, t)
        and len(set(graph.neighbors(s)) - {t}) == 1
        and len(set(graph.neighbors(t)) - {s}) == 1
        and next(iter(set(graph.neighbors(s)) - {t}), None) == a
        and next(iter(set(graph.neighbors(t)) - {s}), None) == b
    )
    covered = set(mate)
    anchor_edges = {norm_edge(a, mate[a]), norm_edge(b, mate[b])} if a in mate and b in mate else set()
    expected_free_edges = matching_edges - anchor_edges
    actual_free_edges = {norm_edge(*map(int, edge)) for edge in free_variable_edges}
    recorded_anchor_mates = list(map(int, matching_result.get("anchor_mates", [])))
    return {
        "connected": graph.number_of_nodes() > 0 and nx.is_connected(graph),
        "exact_two_degree_two_vertices": len(degree_two) == 2,
        "all_other_vertices_degree_three": sorted(dict(graph.degree()).values()) == [2, 2] + [3] * (graph.number_of_nodes() - 2),
        "recorded_terminals_are_degree_two_vertices": set(degree_two) == {s, t},
        "terminals_adjacent": graph.has_edge(s, t),
        "recorded_anchors_are_terminal_other_neighbours": bool(expected_anchors),
        "anchors_distinct": a != b,
        "anchors_nonadjacent": not graph.has_edge(a, b),
        "triangle_free": not _has_triangle(graph),
        "twin_free": not _has_twins(graph),
        "at_least_one_core_four_cycle": bool(core_four),
        "no_four_cycle_contains_a_terminal": all(not ({s, t} & set(cycle)) for cycle in all_four),
        "core_anchor_degrees_are_two": a in core and b in core and core.degree(a) == 2 and core.degree(b) == 2,
        "all_other_core_vertices_degree_three": all(core.degree(v) == 3 for v in core if v not in {a, b}),
        "matching_covers_core_exactly": covered == core_vertices,
        "matching_edges_exist_in_graph": all(graph.has_edge(u, v) for u, v in matching_edges),
        "matching_contains_both_anchor_edges": a in mate and b in mate and norm_edge(a, mate[a]) in matching_edges and norm_edge(b, mate[b]) in matching_edges,
        "recorded_anchor_mates_match_matching": recorded_anchor_mates == [mate.get(a), mate.get(b)],
        "recorded_anchor_mate_adjacency_matches_graph": (
            bool(matching_result.get("anchor_mates_adjacent"))
            == (mate.get(a) is not None and mate.get(b) is not None and graph.has_edge(mate[a], mate[b]))
        ),
        "free_variable_edges_match_matching_minus_anchor_edges": (
            len(free_variable_edges) == len(expected_free_edges)
            and actual_free_edges == expected_free_edges
        ),
    }


def _vertex_selection_source(
    vertex: int, anchors: tuple[int, int], mate: dict[int, int],
    free_edges: list[list[int]], free_var_by_vertex: dict[int, int],
) -> dict[str, Any]:
    a, b = anchors
    if vertex in {a, b}:
        return {"vertex": vertex, "source": "forced_selected_anchor", "selection_truth_value": True}
    if vertex in {mate[a], mate[b]}:
        return {"vertex": vertex, "source": "forced_unselected_anchor_mate", "selection_truth_value": False}
    if vertex not in free_var_by_vertex:
        return {"vertex": vertex, "source": "not_in_matching_model", "selection_truth_value": None}
    var = free_var_by_vertex[vertex]
    edge = list(map(int, free_edges[var]))
    return {
        "vertex": vertex,
        "source": "free_matching_edge_endpoint",
        "variable": var,
        "matching_edge": edge,
        "selection_truth_value": vertex == edge[0],
    }


def _reconstruct_simplified_clause(
    raw_vertices: list[int], vertex_sources: list[dict[str, Any]],
) -> tuple[list[list[Any]] | None, bool]:
    """Recreate the simplified clause; second result flags a fixed-true clause."""
    if len(set(raw_vertices)) != len(raw_vertices):
        raise ValueError("raw clause repeats a vertex")
    if any(row["source"] == "not_in_matching_model" for row in vertex_sources):
        raise ValueError("raw clause vertex is absent from matching model")
    if any(row["source"] == "forced_selected_anchor" for row in vertex_sources):
        return None, True
    literals = set()
    for row in vertex_sources:
        if row["source"] == "free_matching_edge_endpoint":
            literals.add((int(row["variable"]), bool(row["selection_truth_value"])))
    for var, value in literals:
        if (var, not value) in literals:
            return None, False
    return [list(x) for x in sorted(literals)], False


def _square_profile(
    graph: nx.Graph, core: nx.Graph, clause: dict[str, Any], mate: dict[int, int],
    matching_edges: set[tuple[int, int]], anchors: tuple[int, int],
) -> dict[str, Any]:
    cycle = set(map(int, clause.get("cycle_vertices") or []))
    outside = list(map(int, clause.get("outside_pair") or []))
    third = list(map(int, clause.get("third_neighbours") or []))
    cycle_subgraph = graph.subgraph(cycle)
    cycle_is_c4 = (
        len(cycle) == 4 and nx.is_connected(cycle_subgraph)
        and all(cycle_subgraph.degree(v) == 2 for v in cycle)
    ) if cycle else False
    cycle_edges = sorted(norm_edge(int(u), int(v)) for u, v in cycle_subgraph.edges())
    cycle_matching_edges = sorted(
        edge for edge in matching_edges if set(edge).issubset(cycle)
    )
    alternating = (
        cycle_is_c4 and len(cycle_matching_edges) == 2
        and all(v in mate and mate[v] in cycle for v in cycle)
        and all(graph.has_edge(v, mate[v]) for v in cycle)
    )
    outside_ok = len(outside) == 2 and len(set(outside)) == 2 and set(outside).issubset(cycle)
    outside_mates_ok = outside_ok and all(mate.get(v) in cycle for v in outside)
    exact_cycle_vertices = outside_mates_ok and set(outside) | {mate[v] for v in outside} == cycle
    third_map_ok = len(outside) == len(third) == 2 and len(set(third)) == 2
    neighbour_checks = False
    if third_map_ok and outside_ok and outside_mates_ok:
        neighbour_checks = all(
            third[i] in core and core.has_edge(outside[i], third[i])
            and third[i] not in cycle
            and set(core.neighbors(outside[i])) - {mate[outside[i]], mate[outside[1 - i]]} == {third[i]}
            for i in range(2)
        )
    a, b = anchors
    a_edge = {a, mate.get(a)}
    b_edge = {b, mate.get(b)}
    return {
        "clause_id": clause.get("id"),
        "cycle_vertices": sorted(cycle),
        "cycle_edges": [list(e) for e in cycle_edges],
        "cycle_is_induced_c4": bool(cycle_is_c4),
        "cycle_matching_edges": [list(e) for e in cycle_matching_edges],
        "alternating_with_matching": bool(alternating),
        "outside_pair": outside,
        "outside_pair_is_two_cycle_vertices": bool(outside_ok),
        "outside_pair_disjoint_from_anchors": not (set(outside) & set(anchors)),
        "outside_pair_mates_complete_the_cycle": bool(exact_cycle_vertices),
        "third_neighbours_in_outside_pair_order": third,
        "third_neighbour_data_matches_graph": bool(neighbour_checks),
        "raw_clause_vertex_set_matches_outside_plus_third": set(map(int, clause.get("raw_vertices", []))) == set(outside) | set(third),
        "contains_anchor_a_matching_edge": a_edge.issubset(cycle) if None not in a_edge else False,
        "contains_anchor_b_matching_edge": b_edge.issubset(cycle) if None not in b_edge else False,
        "outside_pair_contains_anchor_a_mate": mate.get(a) in outside,
        "outside_pair_contains_anchor_b_mate": mate.get(b) in outside,
        "third_neighbours_contain_anchor_a_mate": mate.get(a) in third,
        "third_neighbours_contain_anchor_b_mate": mate.get(b) in third,
    }


def _cycle_relation(
    first: dict[str, Any], second: dict[str, Any], mate: dict[int, int],
) -> dict[str, Any]:
    c1, c2 = set(first["cycle_vertices"]), set(second["cycle_vertices"])
    overlap = c1 & c2
    shared_matching = sorted(norm_edge(v, mate[v]) for v in overlap if v < mate.get(v, v) and mate.get(v) in overlap)
    e1 = {tuple(e) for e in first["cycle_edges"]}
    e2 = {tuple(e) for e in second["cycle_edges"]}
    shared_edges = sorted(e1 & e2)
    if c1 == c2:
        relation = "same_vertex_set"
    elif not overlap:
        relation = "vertex_disjoint"
    elif len(overlap) == 1:
        relation = "share_one_vertex"
    elif len(overlap) == 2 and shared_matching:
        relation = "share_one_matching_edge"
    elif len(overlap) == 2:
        relation = "share_two_nonmatching_vertices"
    elif len(overlap) == 3:
        relation = "share_three_vertices"
    else:
        relation = "other_four_vertex_overlap"
    return {
        "relation": relation,
        "shared_vertices": sorted(overlap),
        "shared_vertex_count": len(overlap),
        "shared_matching_edges": [list(e) for e in shared_matching],
        "shared_matching_edge_count": len(shared_matching),
        "shared_cycle_edges": [list(e) for e in shared_edges],
        "shared_cycle_edge_count": len(shared_edges),
    }


def analyse_instance(
    graph: nx.Graph, graph_record: dict[str, Any], matching_result: dict[str, Any],
    mus: dict[str, Any], class_by_signature: dict[tuple[Any, int], str],
) -> dict[str, Any]:
    rows, formula = clause_rows_and_formula(mus)
    witness = canonical_witness(formula)
    signature_key = (witness["signature"], witness["variable_count"])
    class_id = class_by_signature.get(signature_key)
    if class_id is None:
        raise AssertionError("observed MUS has no abstract Boolean class")
    # `formula` retains the original matching-variable indices so that each
    # literal can be traced to `free_edges[var]`. Those indices can be sparse
    # (for example, {3, 11, 17}) while variable_count is only 3. The brute-force
    # checker expects compact indices 0..n-1, so recheck the compact copy while
    # preserving the original formula for all provenance reporting.
    if not is_minimal_unsatisfiable(witness["compact_formula"], witness["variable_count"]):
        raise ValueError("recorded four-clause formula failed independent MUS recheck")

    terminals = tuple(map(int, graph_record["terminals"]))
    anchors = tuple(map(int, graph_record["terminal_neighbours"]))
    matching = matching_result["matching"]
    mate, matching_edges = matching_maps(matching)
    free_edges = [list(map(int, e)) for e in matching_result["free_variable_edges"]]
    free_var_by_vertex = {v: i for i, e in enumerate(free_edges) for v in e}
    graph_checks = case_c_graph_checks(
        graph, graph_record, anchors, terminals, matching, free_edges, matching_result
    )

    clause_profiles = []
    for row, literals in zip(rows, formula):
        raw = list(map(int, row.get("raw_vertices", row.get("vertices", []))))
        vertex_sources = [
            _vertex_selection_source(v, anchors, mate, free_edges, free_var_by_vertex)
            for v in raw
        ]
        reconstructed, fixed_true = _reconstruct_simplified_clause(raw, vertex_sources)
        terminal_neighbourhood_match = None
        if row.get("type") == "terminal_a":
            terminal_neighbourhood_match = set(raw) == set(graph.neighbors(mate[anchors[0]])) - {anchors[0]}
        elif row.get("type") == "terminal_b":
            terminal_neighbourhood_match = set(raw) == set(graph.neighbors(mate[anchors[1]])) - {anchors[1]}
        stored_literals = [list(x) for x in literals]
        literal_rows = []
        for var, value in literals:
            edge = free_edges[var]
            literal_rows.append({
                "variable": var,
                "matching_edge": edge,
                "endpoint_selected_when_true": edge[0],
                "endpoint_selected_when_false": edge[1],
                "literal_satisfied_by_value": bool(value),
                "canonical_variable": next(
                    (cv for cv, iv in witness["canonical_to_input_variable"].items() if iv == var),
                    None,
                ),
            })
        clause_profiles.append({
            "clause_id": row.get("id"),
            "type": row.get("type"),
            "raw_vertices": raw,
            "raw_vertex_selection_sources": vertex_sources,
            "stored_literals": stored_literals,
            "reconstructed_literals": reconstructed,
            "fixed_true_by_anchor": fixed_true,
            "literal_reconstruction_matches": (not fixed_true and reconstructed == stored_literals),
            "terminal_raw_neighbourhood_matches_graph": terminal_neighbourhood_match,
            "literal_matching_edge_provenance": literal_rows,
            "outside_pair": row.get("outside_pair"),
            "cycle_vertices": row.get("cycle_vertices"),
            "third_neighbours": row.get("third_neighbours"),
        })

    c4_rows = [row for row in rows if row.get("type") == "c4"]
    squares = [
        _square_profile(graph, graph.copy().subgraph(set(graph.nodes()) - set(terminals)), row,
                        mate, matching_edges, anchors)
        for row in c4_rows
    ]
    relation = _cycle_relation(squares[0], squares[1], mate)

    canonical_vars = []
    for canonical_var in range(witness["variable_count"]):
        input_var = witness["canonical_to_input_variable"][canonical_var]
        edge = free_edges[input_var]
        canonical_vars.append({
            "canonical_variable": canonical_var,
            "input_variable": input_var,
            "matching_edge": edge,
            "complemented_in_canonicalization": witness["canonical_variable_flip"][canonical_var],
        })
    canonical_clauses = []
    for canonical_index, source_index in enumerate(witness["canonical_clause_source_order"]):
        row = rows[source_index]
        transformed = []
        for input_var, value in formula[source_index]:
            # Recover the canonical variable and its polarity change.
            canonical_var = next(
                cv for cv, iv in witness["canonical_to_input_variable"].items() if iv == input_var
            )
            flip = witness["canonical_variable_flip"][canonical_var]
            transformed.append([canonical_var, bool(value) ^ bool(flip)])
        canonical_clauses.append({
            "canonical_clause_index": canonical_index,
            "source_clause_id": row.get("id"),
            "source_clause_type": row.get("type"),
            "canonical_literals": sorted(transformed),
        })

    graph6 = graph_record.get("graph6")
    return {
        "order": int(graph_record.get("order", graph.number_of_nodes())),
        "graph6": graph6,
        "matching_index": matching_result.get("matching_index"),
        "mus_clause_ids": [row.get("id") for row in rows],
        "class_id": class_id,
        "anchor_vertices": list(anchors),
        "terminals": list(terminals),
        "anchor_mates": [mate[anchors[0]], mate[anchors[1]]],
        "anchor_mates_adjacent": graph.has_edge(mate[anchors[0]], mate[anchors[1]]),
        "matching_edges": [list(e) for e in sorted(matching_edges)],
        "free_variable_edges": free_edges,
        "canonical_variable_to_matching_edge": canonical_vars,
        "canonical_clause_provenance": canonical_clauses,
        "clause_provenance": clause_profiles,
        "square_profiles": squares,
        "square_intersection": relation,
        "graph_case_c_checks": graph_checks,
        "all_raw_literals_reconstructed": all(x["literal_reconstruction_matches"] for x in clause_profiles),
        "all_terminal_neighbourhoods_reconstructed": all(
            x["terminal_raw_neighbourhood_matches_graph"] is True
            for x in clause_profiles if x["type"] in {"terminal_a", "terminal_b"}
        ),
        "all_square_provenance_checks_pass": all(
            x["cycle_is_induced_c4"] and x["alternating_with_matching"]
            and x["outside_pair_is_two_cycle_vertices"]
            and x["outside_pair_disjoint_from_anchors"]
            and x["outside_pair_mates_complete_the_cycle"]
            and x["third_neighbour_data_matches_graph"]
            and x["raw_clause_vertex_set_matches_outside_plus_third"]
            for x in squares
        ),
        "all_case_c_graph_checks_pass": all(graph_checks.values()),
    }


def _class_index(abstract: dict[str, Any]):
    by_signature = {}
    for item in abstract["classes"]:
        formula = tuple(
            tuple((int(v), bool(value)) for v, value in clause)
            for clause in item["canonical_formula"]
        )
        by_signature[(formula, int(item["variable_count"]))] = item["class_id"]
    return by_signature


def analyse_files(paths: list[Path]) -> dict[str, Any]:
    abstract = enumerate_boolean_classes()
    class_by_signature = _class_index(abstract)
    instances: list[dict[str, Any]] = []
    input_summaries = []
    all_inputs_complete = True
    target_count = invalid_target_count = 0

    seen_paths: set[Path] = set()
    for path in paths:
        resolved = path.expanduser().resolve()
        if resolved in seen_paths:
            raise ValueError(f"duplicate input path: {path}")
        seen_paths.add(resolved)
        if not resolved.is_file():
            raise FileNotFoundError(resolved)
        graph_count = matching_count = file_targets = 0
        summary = None
        with resolved.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                record = json.loads(line)
                if record.get("record_type") == "case_c_all_matchings_mus_summary":
                    summary = record
                    continue
                if record.get("record_type") != "case_c_all_matchings_mus_graph":
                    continue
                graph_count += 1
                graph = nx.from_graph6_bytes(record["graph6"].encode("ascii"))
                if graph.number_of_nodes() != int(record.get("order", -1)):
                    raise ValueError(f"graph6 order mismatch in {resolved}:{line_number}")
                for matching_result in record.get("matching_results", []):
                    matching_count += 1
                    for mus in matching_result.get("muses", []):
                        if mus.get("size") != 4 or mus.get("constraint_type_counts") != TARGET_TYPES:
                            continue
                        file_targets += 1
                        target_count += 1
                        try:
                            instances.append(analyse_instance(
                                graph, record, matching_result, mus, class_by_signature
                            ))
                        except (KeyError, TypeError, ValueError, AssertionError):
                            invalid_target_count += 1
                            raise

        summary_matchings = None
        if summary:
            summary_matchings = summary.get("overall", {}).get("perfect_matchings")
        matching_complete = (
            summary_matchings is not None and summary_matchings == matching_count
        )
        complete = bool(
            summary
            and summary.get("complete_case_c_input_processed") is True
            and summary.get("case_c_graphs_processed") == graph_count
            and summary.get("candidate_graphs_seen") == graph_count
            and matching_complete
        )
        all_inputs_complete = all_inputs_complete and complete
        input_summaries.append({
            "file": str(resolved),
            "graph_records": graph_count,
            "matching_records": matching_count,
            "summary_perfect_matchings": summary_matchings,
            "matching_records_complete": matching_complete,
            "target_four_clause_muses": file_targets,
            "complete": complete,
        })

    by_class: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for instance in instances:
        by_class[instance["class_id"]].append(instance)

    class_profiles = []
    for item in abstract["classes"]:
        cid = item["class_id"]
        rows = by_class.get(cid, [])
        adjacency = Counter("adjacent" if x["anchor_mates_adjacent"] else "nonadjacent" for x in rows)
        relations = Counter(x["square_intersection"]["relation"] for x in rows)
        order_counts = Counter(str(x["order"]) for x in rows)
        class_profiles.append({
            "class_id": cid,
            "abstract_family": item["observed_family_label"],
            "variable_count": item["variable_count"],
            "clause_widths": item["clause_widths"],
            "canonical_formula": item["canonical_formula"],
            "census_occurrences": len(rows),
            "orders": dict(sorted(order_counts.items(), key=lambda z: int(z[0]))),
            "anchor_mate_adjacency": dict(sorted(adjacency.items())),
            "square_intersection_types": dict(sorted(relations.items())),
            "finite_census_status": "observed" if rows else (
                "not_observed_in_complete_census" if all_inputs_complete else "not_observed_in_inputs"
            ),
            "realizability_status": "has_census_witness" if rows else "undetermined",
            "unrealizability_proved": False,
            "interpretation": (
                "At least one graph realization occurs in the supplied input census."
                if rows else
                "No realization occurs in the supplied input files; this is not a proof of impossibility."
            ),
        })

    graph_check_counts: Counter[str] = Counter()
    square_check_counts: Counter[str] = Counter()
    for instance in instances:
        graph_check_counts.update({k: bool(v) for k, v in instance["graph_case_c_checks"].items()})
        for square in instance["square_profiles"]:
            for key in (
                "cycle_is_induced_c4", "alternating_with_matching", "outside_pair_is_two_cycle_vertices",
                "outside_pair_disjoint_from_anchors", "outside_pair_mates_complete_the_cycle", "third_neighbour_data_matches_graph",
                "raw_clause_vertex_set_matches_outside_plus_third",
            ):
                square_check_counts[key] += bool(square[key])

    return {
        "record_type": "case_c_four_clause_mus_realizability_profile",
        "abstract_boolean_class_count": len(abstract["classes"]),
        "equivalence": abstract["equivalence"],
        "scope": (
            "All size-four MUSes with exactly one terminal_a clause, one terminal_b clause, "
            "and two C4 clauses in the supplied complete all-matchings Case-C census files. "
            "Every observed literal is mapped back to a matching edge and graph vertex; "
            "the two C4s are profiled by their actual graph intersection."
        ),
        "census_completeness": {
            "all_input_files_complete": all_inputs_complete,
            "input_files": input_summaries,
        },
        "target_four_clause_muses": target_count,
        "invalid_target_records": invalid_target_count,
        "observed_class_counts": dict(sorted(Counter(x["class_id"] for x in instances).items())),
        "graph_case_c_check_true_counts": dict(sorted(graph_check_counts.items())),
        "graph_case_c_check_false_counts": {
            key: len(instances) - count for key, count in sorted(graph_check_counts.items())
        },
        "square_provenance_check_true_counts": dict(sorted(square_check_counts.items())),
        "square_provenance_check_false_counts": {
            key: 2 * len(instances) - count for key, count in sorted(square_check_counts.items())
        },
        "all_observed_instances_pass_provenance": bool(instances) and all(
            x["all_raw_literals_reconstructed"] and x["all_terminal_neighbourhoods_reconstructed"]
            and x["all_square_provenance_checks_pass"] and x["all_case_c_graph_checks_pass"]
            for x in instances
        ),
        "class_profiles": class_profiles,
        "instances": instances,
        "logical_caution": (
            "A class absent from these finite censuses is unobserved, not proved unrealizable. "
            "A universal exclusion theorem requires a separate argument from Case-C graph constraints."
        ),
    }


def render_report(result: dict[str, Any]) -> str:
    lines = [
        "CASE-C FOUR-CLAUSE MUS REALIZABILITY PROFILE",
        "=" * 88,
        f"Abstract Boolean classes: {result['abstract_boolean_class_count']}",
        f"Target four-clause MUSes: {result['target_four_clause_muses']}",
        f"All input files complete: {result['census_completeness']['all_input_files_complete']}",
        f"All provenance checks pass: {result['all_observed_instances_pass_provenance']}",
        "",
        "CLASS PROFILE",
        "-" * 88,
        "class | family | variables | widths | occurrences | order distribution | square relations",
        "-" * 88,
    ]
    for p in result["class_profiles"]:
        lines.append(
            f"{p['class_id']} | {p['abstract_family']} | {p['variable_count']} | "
            f"{p['clause_widths']} | {p['census_occurrences']} | {p['orders']} | "
            f"{p['square_intersection_types']}"
        )
    lines.extend(["", "GRAPH-C STRUCTURAL CHECKS", "-" * 88])
    for key, count in result["graph_case_c_check_true_counts"].items():
        lines.append(f"{key}: {count} true / {result['graph_case_c_check_false_counts'][key]} false")
    lines.extend(["", "SQUARE PROVENANCE CHECKS", "-" * 88])
    for key, count in result["square_provenance_check_true_counts"].items():
        lines.append(f"{key}: {count} true / {result['square_provenance_check_false_counts'][key]} false")
    lines.extend(["", "INPUT COMPLETENESS", "-" * 88])
    for src in result["census_completeness"]["input_files"]:
        lines.append(
            f"{src['file']}: graphs={src['graph_records']}, matchings={src['matching_records']}, "
            f"target_muses={src['target_four_clause_muses']}, complete={src['complete']}"
        )
    lines.extend(["", "INSTANCE-LEVEL GRAPH PROVENANCE", "=" * 88])
    for i, x in enumerate(result["instances"], 1):
        lines.extend([
            f"Instance {i}: class={x['class_id']} order={x['order']} matching_index={x['matching_index']}",
            f"  graph6={x['graph6']}",
            f"  anchors={x['anchor_vertices']} anchor_mates={x['anchor_mates']} adjacent={x['anchor_mates_adjacent']}",
            f"  square relation={x['square_intersection']}",
            f"  canonical variables={x['canonical_variable_to_matching_edge']}",
        ])
        for clause in x["clause_provenance"]:
            lines.append(
                f"  {clause['clause_id']} ({clause['type']}): raw={clause['raw_vertices']} "
                f"literals={clause['stored_literals']} provenance={clause['literal_matching_edge_provenance']} "
                f"reconstructs={clause['literal_reconstruction_matches']} "
                f"terminal_neighbourhood_ok={clause['terminal_raw_neighbourhood_matches_graph']}"
            )
        for square in x["square_profiles"]:
            lines.append(
                f"  square {square['clause_id']}: cycle={square['cycle_vertices']} "
                f"M-edges={square['cycle_matching_edges']} outside={square['outside_pair']} "
                f"third={square['third_neighbours_in_outside_pair_order']} "
                f"alternating={square['alternating_with_matching']}"
            )
        lines.append(f"  graph Case-C checks all pass={x['all_case_c_graph_checks_pass']}")
    lines.extend([
        "", "INTERPRETATION", "-" * 88,
        result["logical_caution"],
    ])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", nargs="+", required=True, type=Path)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()

    result = analyse_files(args.files)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    args.report.write_text(render_report(result), encoding="utf-8")
    print(json.dumps({
        "abstract_boolean_class_count": result["abstract_boolean_class_count"],
        "target_four_clause_muses": result["target_four_clause_muses"],
        "all_input_files_complete": result["census_completeness"]["all_input_files_complete"],
        "observed_class_counts": result["observed_class_counts"],
        "all_observed_instances_pass_provenance": result["all_observed_instances_pass_provenance"],
        "output_json": str(args.output_json),
        "report": str(args.report),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

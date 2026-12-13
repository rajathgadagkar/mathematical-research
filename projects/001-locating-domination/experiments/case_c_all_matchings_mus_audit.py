#!/usr/bin/env python3
"""Enumerate every core perfect matching and all MUSes for Case-C graphs.

Unlike case_c_terminal_obstruction_audit.py, this experiment does not assume
any pre-existing obstruction trichotomy. It reconstructs the exact
terminal/C4 formula, checks it against direct LD testing for every anchored
orientation, and records every inclusion-minimal unsatisfiable subfamily.

Input files are graph6 streams produced by the existing two-terminal census
pipeline. Non-Case-C records are skipped using case_c_terminals().
"""
from __future__ import annotations

import argparse
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import networkx as nx

from case_c_bridge_profile import case_c_terminals
from case_c_matching_orientation_audit import all_perfect_matchings, matching_key
from case_c_terminal_obstruction_audit import (
    all_muses,
    build_clauses,
    is_ld_set,
    mate_map,
    satisfying_assignments,
)

DEFAULT_OUTPUT = None


def _clause_profile(clause: dict[str, Any]) -> dict[str, Any]:
    """Keep the exact raw and simplified form of one criterion clause."""
    return {
        "id": clause["id"],
        "type": clause["type"],
        "raw_vertices": list(clause["vertices"]),
        "literals": clause["literals"],
        "outside_pair": clause.get("outside_pair"),
        "cycle_vertices": clause.get("cycle_vertices"),
        "third_neighbours": clause.get("third_neighbours"),
    }


def _muses_for_formula(
    clauses: list[dict[str, Any]],
    model: Any,
    anchors: tuple[int, int],
    matching: tuple[tuple[int, int], ...],
) -> list[dict[str, Any]]:
    """Return all MUSes with their raw matching-edge support."""
    indices_by_mus = all_muses(clauses, len(model.variable_edges))
    mate = mate_map(matching)
    a, b = anchors
    output = []

    for indices in indices_by_mus:
        selected_clauses = [clauses[i] for i in indices]
        raw_vertices = {a, b}
        for clause in selected_clauses:
            raw_vertices.update(int(v) for v in clause["vertices"])
        support = sorted({
            tuple(sorted((v, mate[v]))) for v in raw_vertices
        })
        type_counts = Counter(c["type"] for c in selected_clauses)
        output.append({
            "clause_indices": list(indices),
            "clause_ids": [c["id"] for c in selected_clauses],
            "size": len(selected_clauses),
            "constraint_type_counts": dict(sorted(type_counts.items())),
            "raw_vertices": sorted(raw_vertices),
            "support_matching_edges": [list(e) for e in support],
            "clauses": [_clause_profile(c) for c in selected_clauses],
        })
    return output


def analyse_matching(
    H: nx.Graph,
    terminals: tuple[int, int],
    anchors: tuple[int, int],
    matching,
    matching_index: int,
) -> dict[str, Any]:
    """Verify one matching formula and, if unsatisfiable, enumerate all MUSes."""
    M = matching_key(matching)
    core, model, clauses = build_clauses(H, terminals, anchors, M)

    assignments = list(itertools.product(
        (False, True), repeat=len(model.variable_edges)
    ))
    formula_solutions = satisfying_assignments(clauses, len(model.variable_edges))
    direct_solutions = [
        bits for bits in assignments
        if is_ld_set(H, model.selected_set(bits))
    ]
    if set(formula_solutions) != set(direct_solutions):
        raise AssertionError(
            "exact terminal/C4 formula disagrees with direct LD verification"
        )

    a, b = anchors
    mate = mate_map(M)
    terminal_clauses = [c for c in clauses if c["type"] in {"terminal_a", "terminal_b"}]
    c4_clauses = [c for c in clauses if c["type"] == "c4"]
    terminal_solutions = satisfying_assignments(
        terminal_clauses, len(model.variable_edges)
    )
    terminal_and_c4_solutions = satisfying_assignments(
        clauses, len(model.variable_edges)
    )

    result: dict[str, Any] = {
        "matching_index": matching_index,
        "matching": [list(e) for e in M],
        "anchor_mates": [mate[a], mate[b]],
        "anchor_mates_adjacent": H.has_edge(mate[a], mate[b]),
        "free_variable_edges": [list(e) for e in model.variable_edges],
        "criterion_clause_count": len(clauses),
        "criterion_clause_type_counts": dict(sorted(
            Counter(c["type"] for c in clauses).items()
        )),
        "orientation_assignments_checked": len(assignments),
        "baseline_ld_orientations": len(direct_solutions),
        "formula_ld_orientations": len(formula_solutions),
        "terminal_clause_count": len(terminal_clauses),
        "terminal_clauses_satisfiable": bool(terminal_solutions),
        "terminal_satisfying_assignments": [list(bits) for bits in terminal_solutions],
        "status": "baseline_success" if direct_solutions else "baseline_failure",
    }

    if direct_solutions:
        result["ld_witness"] = sorted(model.selected_set(direct_solutions[0]))
        result["muses"] = []
        return result

    if not terminal_solutions:
        # Retain the exact terminal-only blocker without assuming its shape.
        result["terminal_only_unsatisfiable"] = True
    else:
        result["terminal_only_unsatisfiable"] = False
        # Record which C4 clauses individually reject which terminal-feasible
        # assignments. This makes multi-clause interactions inspectable.
        rejected_by_clause = {}
        for clause in c4_clauses:
            rejected = [
                list(bits) for bits in terminal_solutions
                if not any(
                    bool(bits[int(var)]) == bool(value)
                    for var, value in clause["literals"]
                )
            ]
            if rejected:
                rejected_by_clause[clause["id"]] = rejected
        result["terminal_assignments_rejected_by_c4_clause"] = rejected_by_clause

    muses = _muses_for_formula(clauses, model, anchors, M)
    if not muses:
        raise AssertionError("unsatisfiable formula has no inclusion-minimal core")
    result["muses"] = muses
    result["criterion_clauses"] = [_clause_profile(c) for c in clauses]
    return result


def analyse_graph(H: nx.Graph, graph6: str) -> dict[str, Any]:
    """Enumerate every core PM of one Case-C graph and analyse every formula."""
    terminal_data = case_c_terminals(H)
    if terminal_data is None:
        raise ValueError("analyse_graph called on a graph outside Case C")
    s, t, a, b = terminal_data
    terminals, anchors = (s, t), (a, b)

    core = H.copy()
    core.remove_nodes_from(terminals)
    matching_results = []
    seen: set[tuple[tuple[int, int], ...]] = set()
    for matching_index, raw_matching in enumerate(all_perfect_matchings(core)):
        M = matching_key(raw_matching)
        if M in seen:
            raise AssertionError("perfect-matching enumerator emitted a duplicate")
        seen.add(M)
        matching_results.append(
            analyse_matching(H, terminals, anchors, M, matching_index)
        )

    if not matching_results:
        raise AssertionError("Case-C core unexpectedly has no perfect matching")

    failures = [r for r in matching_results if r["status"] == "baseline_failure"]
    return {
        "record_type": "case_c_all_matchings_mus_graph",
        "order": H.number_of_nodes(),
        "graph6": graph6,
        "terminals": list(terminals),
        "terminal_neighbours": list(anchors),
        "perfect_matchings_enumerated": len(seen),
        "baseline_successes": len(matching_results) - len(failures),
        "baseline_failures": len(failures),
        "matching_results": matching_results,
    }


def build_summary(
    graph_results: list[dict[str, Any]],
    candidate_graphs_seen: int,
    duplicate_graph6_records: int,
) -> dict[str, Any]:
    """Aggregate graph, matching, obstruction and MUS statistics."""
    matches = [m for g in graph_results for m in g["matching_results"]]
    failures = [m for m in matches if m["status"] == "baseline_failure"]
    muses = [mus for failure in failures for mus in failure["muses"]]

    per_order_graphs: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for graph in graph_results:
        per_order_graphs[str(graph["order"])].append(graph)

    def aggregate(items: list[dict[str, Any]]) -> dict[str, Any]:
        matching_rows = [m for g in items for m in g["matching_results"]]
        failing_rows = [m for m in matching_rows if m["status"] == "baseline_failure"]
        core_rows = [u for m in failing_rows for u in m["muses"]]
        size_counts = Counter(str(u["size"]) for u in core_rows)
        composition_counts = Counter(
            "+".join(f"{k}x{v}" for k, v in u["constraint_type_counts"].items())
            for u in core_rows
        )
        per_matching_mus_counts = Counter(str(len(m["muses"])) for m in failing_rows)
        adjacent_counts = Counter(
            "adjacent" if m["anchor_mates_adjacent"] else "nonadjacent"
            for m in failing_rows
        )
        terminal_sat_counts = Counter(
            "satisfiable" if m["terminal_clauses_satisfiable"] else "unsatisfiable"
            for m in failing_rows
        )
        return {
            "graphs": len(items),
            "perfect_matchings": len(matching_rows),
            "baseline_successes": len(matching_rows) - len(failing_rows),
            "baseline_failures": len(failing_rows),
            "anchor_mate_adjacency_among_failures": dict(sorted(adjacent_counts.items())),
            "terminal_clause_status_among_failures": dict(sorted(terminal_sat_counts.items())),
            "muses": len(core_rows),
            "mus_size_histogram": dict(sorted(size_counts.items(), key=lambda x: int(x[0]))),
            "mus_constraint_composition_histogram": dict(sorted(composition_counts.items())),
            "muses_per_failing_matching_histogram": dict(sorted(
                per_matching_mus_counts.items(), key=lambda x: int(x[0])
            )),
            "max_clause_count_in_a_matching_formula": max(
                (m["criterion_clause_count"] for m in matching_rows), default=0
            ),
        }

    return {
        "record_type": "case_c_all_matchings_mus_summary",
        "candidate_graphs_seen": candidate_graphs_seen,
        "case_c_graphs_processed": len(graph_results),
        "duplicate_graph6_records": duplicate_graph6_records,
        "overall": aggregate(graph_results),
        "per_order": {
            order: aggregate(items)
            for order, items in sorted(per_order_graphs.items(), key=lambda x: int(x[0]))
        },
        "scope": (
            "Every core perfect matching of every processed Case-C graph was "
            "enumerated. Every anchored orientation was checked against both "
            "the exact terminal/C4 formula and direct LD verification in H. "
            "Every inclusion-minimal unsatisfiable clause subfamily was "
            "enumerated, subject to the exact MUS enumerator's 20-clause cap. "
            "This is finite evidence and does not imply an arbitrary-order theorem."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", nargs="+", required=True, type=Path)
    parser.add_argument("--limit-graphs", type=int, default=None,
                        help="process at most this many Case-C graphs (smoke tests)")
    args = parser.parse_args()

    if args.limit_graphs is not None and args.limit_graphs < 1:
        parser.error("--limit-graphs must be positive")

    graph_results = []
    seen_graph6: set[str] = set()
    candidate_graphs_seen = 0
    duplicate_graph6_records = 0
    seen_paths: set[Path] = set()

    for path in args.files:
        if not path.exists():
            raise FileNotFoundError(path)
        resolved = path.resolve()
        if resolved in seen_paths:
            raise ValueError(f"duplicate input path: {path}")
        seen_paths.add(resolved)

        with path.open("r", encoding="ascii") as stream:
            for raw in stream:
                graph6 = raw.strip()
                if not graph6:
                    continue
                if graph6.startswith(">>graph6<<"):
                    graph6 = graph6[len(">>graph6<<"):]
                if graph6 in seen_graph6:
                    duplicate_graph6_records += 1
                    continue
                seen_graph6.add(graph6)
                H = nx.from_graph6_bytes(graph6.encode("ascii"))
                if case_c_terminals(H) is None:
                    continue
                candidate_graphs_seen += 1
                result = analyse_graph(H, graph6)
                graph_results.append(result)
                print(json.dumps(result, sort_keys=True), flush=True)
                if args.limit_graphs is not None and len(graph_results) >= args.limit_graphs:
                    summary = build_summary(
                        graph_results, candidate_graphs_seen, duplicate_graph6_records
                    )
                    summary["complete_case_c_input_processed"] = False
                    print(json.dumps(summary, sort_keys=True), flush=True)
                    return 0

    summary = build_summary(
        graph_results, candidate_graphs_seen, duplicate_graph6_records
    )
    summary["complete_case_c_input_processed"] = True
    print(json.dumps(summary, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

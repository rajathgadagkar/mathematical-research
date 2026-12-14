#!/usr/bin/env python3
"""Aggregate the complete MUS landscape from Case-C all-matchings JSONL files.

This consumes the outputs of case_c_all_matchings_mus_audit.py. It does not
rerun graph enumeration or matching enumeration. Every stored MUS is
independently checked for unsatisfiability and inclusion-minimality.

The report distinguishes occurrence counts (a MUS in a particular graph and
matching) from graph/matching counts. Boolean variable indices are local to a
matching and are never compared across distinct matching records.
"""
from __future__ import annotations

import argparse
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable


def _composition_key(type_counts: dict[str, int]) -> str:
    return "+".join(f"{kind}x{count}" for kind, count in sorted(type_counts.items()))


def _normalised_type_counts(clauses: list[dict[str, Any]]) -> dict[str, int]:
    return dict(sorted(Counter(str(c.get("type", "<missing>")) for c in clauses).items()))


def formula_satisfiable(clauses: Iterable[dict[str, Any]], variable_count: int) -> bool:
    clauses = list(clauses)
    for assignment in itertools.product((False, True), repeat=variable_count):
        if all(
            any(assignment[int(var)] == bool(value) for var, value in clause.get("literals", []))
            for clause in clauses
        ):
            return True
    return False


def validate_mus(mus: dict[str, Any], free_variable_count: int) -> dict[str, Any]:
    """Independently check shape, index range, UNSAT and clause minimality."""
    clauses = mus.get("clauses")
    if not isinstance(clauses, list) or not clauses:
        return {"valid": False, "reason": "missing_or_empty_clause_list"}
    if int(mus.get("size", -1)) != len(clauses):
        return {"valid": False, "reason": "stored_size_does_not_match_clause_count"}

    ids = [c.get("id") for c in clauses]
    if any(x is None for x in ids) or len(set(ids)) != len(ids):
        return {"valid": False, "reason": "missing_or_duplicate_clause_ids"}

    for clause in clauses:
        literals = clause.get("literals")
        if not isinstance(literals, list) or len(literals) > 4:
            return {"valid": False, "reason": "invalid_clause_width_or_literals"}
        seen_vars = set()
        for literal in literals:
            if not isinstance(literal, (list, tuple)) or len(literal) != 2:
                return {"valid": False, "reason": "malformed_literal"}
            if (
                not isinstance(literal[0], int) or isinstance(literal[0], bool)
                or not isinstance(literal[1], bool)
            ):
                return {"valid": False, "reason": "malformed_literal"}
            var = literal[0]
            if var < 0 or var >= free_variable_count:
                return {"valid": False, "reason": "literal_variable_out_of_range"}
            if var in seen_vars:
                return {"valid": False, "reason": "repeated_variable_in_clause"}
            seen_vars.add(var)

    if formula_satisfiable(clauses, free_variable_count):
        return {"valid": False, "reason": "formula_is_satisfiable"}
    for index in range(len(clauses)):
        reduced = clauses[:index] + clauses[index + 1 :]
        if not formula_satisfiable(reduced, free_variable_count):
            return {"valid": False, "reason": f"clause_{index}_is_redundant"}
    return {"valid": True, "reason": "independently_verified_mus"}


def _cycle_intersection_profile(
    clauses: list[dict[str, Any]], matching: list[list[int]]
) -> list[dict[str, Any]]:
    c4 = [c for c in clauses if c.get("type") == "c4"]
    mate_edges = {frozenset(map(int, e)) for e in matching}
    profiles = []
    for i, j in itertools.combinations(range(len(c4)), 2):
        left = set(map(int, c4[i].get("cycle_vertices") or []))
        right = set(map(int, c4[j].get("cycle_vertices") or []))
        if len(left) != 4 or len(right) != 4:
            kind = "cycle_data_missing_or_malformed"
            overlap: set[int] = set()
            shared_matching_edges: list[list[int]] = []
        else:
            overlap = left & right
            shared_matching_edges = [
                sorted(edge) for edge in mate_edges if edge.issubset(overlap)
            ]
            if len(overlap) == 0:
                kind = "vertex_disjoint"
            elif len(overlap) == 1:
                kind = "one_shared_vertex"
            elif len(overlap) == 2 and len(shared_matching_edges) == 1:
                kind = "one_shared_matching_edge"
            elif len(overlap) == 2:
                kind = "two_shared_vertices_not_matching_edge"
            elif len(overlap) == 3:
                kind = "three_shared_vertices"
            else:
                kind = "same_four_vertices"
        profiles.append({
            "c4_clause_ids": [c4[i].get("id"), c4[j].get("id")],
            "intersection_size": len(overlap),
            "intersection_vertices": sorted(overlap),
            "shared_matching_edges": shared_matching_edges,
            "kind": kind,
        })
    return profiles


def _witness(
    graph: dict[str, Any], matching_result: dict[str, Any], mus: dict[str, Any],
    used_vars: list[int],
) -> dict[str, Any]:
    free_edges = matching_result.get("free_variable_edges", [])
    variable_support_edges = [free_edges[v] for v in used_vars if v < len(free_edges)]
    return {
        "order": graph.get("order"),
        "graph6": graph.get("graph6"),
        "terminals": graph.get("terminals"),
        "terminal_neighbours": graph.get("terminal_neighbours"),
        "matching_index": matching_result.get("matching_index"),
        "matching": matching_result.get("matching"),
        "anchor_mates": matching_result.get("anchor_mates"),
        "anchor_mates_adjacent": matching_result.get("anchor_mates_adjacent"),
        "mus_size": mus.get("size"),
        "constraint_type_counts": mus.get("constraint_type_counts"),
        "clause_ids": [c.get("id") for c in mus.get("clauses", [])],
        "clauses": mus.get("clauses", []),
        "used_boolean_variables": used_vars,
        "variable_support_matching_edges": variable_support_edges,
        "support_matching_edges": mus.get("support_matching_edges"),
    }


def analyse_files(paths: list[Path], witness_limit: int = 5) -> dict[str, Any]:
    if witness_limit < 0:
        raise ValueError("witness_limit must be nonnegative")
    resolved_paths = [p.expanduser().resolve() for p in paths]
    if len(set(resolved_paths)) != len(resolved_paths):
        raise ValueError("duplicate input path")

    graph6_seen: set[str] = set()
    per_file: list[dict[str, Any]] = []
    global_matching_count = 0
    global_failure_count = 0
    global_graph_count = 0
    graph_orders: Counter[str] = Counter()
    matching_status: Counter[str] = Counter()
    mus_sizes: Counter[str] = Counter()
    compositions: Counter[str] = Counter()
    composition_sizes: dict[str, Counter[str]] = defaultdict(Counter)
    sizes_by_order: dict[str, Counter[str]] = defaultdict(Counter)
    compositions_by_order: dict[str, Counter[str]] = defaultdict(Counter)
    anchor_adjacency: dict[str, Counter[str]] = defaultdict(Counter)
    variable_count_hist: Counter[str] = Counter()
    support_edge_hist: Counter[str] = Counter()
    clause_widths_by_type: dict[str, Counter[str]] = defaultdict(Counter)
    c4_count_hist: Counter[str] = Counter()
    square_pair_kinds: Counter[str] = Counter()
    muses_per_failing_matching: Counter[str] = Counter()
    graphs_with_mus: set[str] = set()
    matching_keys_with_mus: set[tuple[str, int]] = set()
    invalid_checks: Counter[str] = Counter()
    witnesses_by_composition: dict[str, list[dict[str, Any]]] = defaultdict(list)
    witnesses_by_size: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for path in resolved_paths:
        graph_count = matching_count = failure_count = mus_count = 0
        summary = None
        input_orders: Counter[str] = Counter()
        file_mus_sizes: Counter[str] = Counter()
        file_compositions: Counter[str] = Counter()
        file_validation_errors: Counter[str] = Counter()
        with path.open("r", encoding="ascii") as stream:
            for line_number, raw in enumerate(stream, 1):
                if not raw.strip():
                    continue
                record = json.loads(raw)
                record_type = record.get("record_type")
                if record_type == "case_c_all_matchings_mus_summary":
                    if summary is not None:
                        raise ValueError(f"multiple summary records in {path}")
                    summary = record
                    continue
                if record_type != "case_c_all_matchings_mus_graph":
                    raise ValueError(f"unexpected record_type at {path}:{line_number}: {record_type!r}")

                graph6 = str(record.get("graph6", ""))
                if not graph6:
                    raise ValueError(f"missing graph6 at {path}:{line_number}")
                if graph6 in graph6_seen:
                    raise ValueError(f"duplicate graph6 across input files: {graph6}")
                graph6_seen.add(graph6)
                graph_count += 1
                global_graph_count += 1
                order = str(record.get("order"))
                input_orders[order] += 1
                graph_orders[order] += 1
                graph_has_mus = False

                matching_results = record.get("matching_results")
                if not isinstance(matching_results, list):
                    raise ValueError(f"missing matching_results at {path}:{line_number}")
                if record.get("perfect_matchings_enumerated") != len(matching_results):
                    raise ValueError(f"matching count mismatch for graph6={graph6}")

                for matching_result in matching_results:
                    matching_count += 1
                    global_matching_count += 1
                    status = str(matching_result.get("status", "<missing>"))
                    matching_status[status] += 1
                    muses = matching_result.get("muses", [])
                    if status == "baseline_failure":
                        failure_count += 1
                        global_failure_count += 1
                        muses_per_failing_matching[str(len(muses))] += 1
                    if muses:
                        graph_has_mus = True
                        matching_keys_with_mus.add((graph6, int(matching_result.get("matching_index", -1))))

                    free_edges = matching_result.get("free_variable_edges", [])
                    if not isinstance(free_edges, list):
                        raise ValueError("free_variable_edges must be a list")

                    for mus in muses:
                        mus_count += 1
                        clauses = mus.get("clauses", [])
                        type_counts = _normalised_type_counts(clauses)
                        if mus.get("constraint_type_counts") != type_counts:
                            invalid_checks["stored_constraint_type_counts_mismatch"] += 1
                            file_validation_errors["stored_constraint_type_counts_mismatch"] += 1
                        composition = _composition_key(type_counts)
                        if int(mus.get("size", -1)) != len(clauses):
                            invalid_checks["stored_size_mismatch"] += 1
                            file_validation_errors["stored_size_mismatch"] += 1
                        check = validate_mus(mus, len(free_edges))
                        if not check["valid"]:
                            invalid_checks[check["reason"]] += 1
                            file_validation_errors[check["reason"]] += 1
                        if check["valid"]:
                            used_vars = sorted({
                                int(var) for clause in clauses
                                for var, _ in clause.get("literals", [])
                            })
                        else:
                            used_vars = sorted({
                                int(var) for clause in clauses
                                for var, _ in clause.get("literals", [])
                                if isinstance(var, int) and 0 <= var < len(free_edges)
                            })

                        size = str(mus.get("size", len(clauses)))
                        mus_sizes[size] += 1
                        file_mus_sizes[size] += 1
                        compositions[composition] += 1
                        file_compositions[composition] += 1
                        composition_sizes[composition][size] += 1
                        sizes_by_order[order][size] += 1
                        compositions_by_order[order][composition] += 1
                        adjacency = "adjacent" if matching_result.get("anchor_mates_adjacent") else "nonadjacent"
                        anchor_adjacency[composition][adjacency] += 1
                        variable_count_hist[str(len(used_vars))] += 1
                        support_edges = mus.get("support_matching_edges", [])
                        support_edge_hist[str(len(support_edges))] += 1
                        c4_clauses = [c for c in clauses if c.get("type") == "c4"]
                        c4_count_hist[str(len(c4_clauses))] += 1
                        for clause in clauses:
                            clause_widths_by_type[str(clause.get("type", "<missing>"))][
                                str(len(clause.get("literals", [])))
                            ] += 1
                        pair_profiles = _cycle_intersection_profile(clauses, matching_result.get("matching", []))
                        square_pair_kinds.update(p["kind"] for p in pair_profiles)

                        witness = _witness(record, matching_result, mus, used_vars)
                        if len(witnesses_by_composition[composition]) < witness_limit:
                            witnesses_by_composition[composition].append(witness)
                        if len(witnesses_by_size[size]) < witness_limit:
                            witnesses_by_size[size].append(witness)
                    
                if graph_has_mus:
                    graphs_with_mus.add(graph6)

        summary_overall = summary.get("overall", {}) if isinstance(summary, dict) else {}
        matching_records_complete = summary_overall.get("perfect_matchings") == matching_count
        mus_records_complete = summary_overall.get("muses") == mus_count
        summary_graph_count_matches = summary_overall.get("graphs") == graph_count
        graph_records_complete = bool(
            summary
            and summary.get("complete_case_c_input_processed") is True
            and summary.get("case_c_graphs_processed") == graph_count
            and summary.get("candidate_graphs_seen") == graph_count
            and summary_graph_count_matches
        )
        input_complete = graph_records_complete and matching_records_complete and mus_records_complete

        # Reconcile the detailed rows against the summary's own histograms.
        summary_size_hist = {
            str(k): int(v) for k, v in summary_overall.get("mus_size_histogram", {}).items()
        } if summary else {}
        computed_size_hist = dict(sorted(file_mus_sizes.items(), key=lambda x: int(x[0])))
        size_hist_matches = summary_size_hist == computed_size_hist
        summary_comp_hist = {
            str(k): int(v) for k, v in summary_overall.get(
                "mus_constraint_composition_histogram", {}
            ).items()
        } if summary else {}
        computed_comp_hist = dict(sorted(file_compositions.items()))
        composition_hist_matches = summary_comp_hist == computed_comp_hist
        summary_failure_count = summary_overall.get("baseline_failures") if summary else None
        failure_count_matches = summary_failure_count == failure_count
        input_complete = (
            graph_records_complete and matching_records_complete and mus_records_complete
            and size_hist_matches and composition_hist_matches and failure_count_matches
        )
        input_orders_map = dict(input_orders)
        per_file.append({
            "file": str(path),
            "graph_records": graph_count,
            "matching_records": matching_count,
            "baseline_failures": failure_count,
            "mus_occurrences": mus_count,
            "summary_graph_records": summary.get("case_c_graphs_processed") if summary else None,
            "summary_graph_count_matches_file_rows": summary_graph_count_matches,
            "summary_matching_records": summary_overall.get("perfect_matchings") if summary else None,
            "summary_mus_occurrences": summary_overall.get("muses") if summary else None,
            "graph_records_complete": graph_records_complete,
            "matching_records_complete": matching_records_complete,
            "mus_record_count_matches_summary": mus_records_complete,
            "summary_size_histogram_matches_file_rows": size_hist_matches,
            "summary_composition_histogram_matches_file_rows": composition_hist_matches,
            "summary_failure_count_matches_file_rows": failure_count_matches,
            "mus_validation_errors": dict(sorted(file_validation_errors.items())),
            "all_mus_rows_valid": not file_validation_errors,
            "complete": input_complete,
            "orders": input_orders_map,
        })

    # Global composition/size outputs are occurrence-level, not deduplicated.
    result = {
        "record_type": "case_c_global_mus_landscape",
        "input_files": per_file,
        "all_input_files_complete": bool(per_file) and all(x["complete"] for x in per_file),
        "all_mus_rows_valid": not invalid_checks,
        "analysis_integrity_passed": (
            bool(per_file) and all(x["complete"] for x in per_file) and not invalid_checks
        ),
        "global_counts": {
            "case_c_graphs": global_graph_count,
            "perfect_matching_records": global_matching_count,
            "baseline_failure_matching_records": global_failure_count,
            "graphs_with_at_least_one_mus": len(graphs_with_mus),
            "failing_graph_matching_pairs_with_mus": len(matching_keys_with_mus),
            "mus_occurrences": sum(mus_sizes.values()),
        },
        "graph_count_by_order": dict(sorted(graph_orders.items(), key=lambda x: int(x[0]))),
        "matching_status_histogram": dict(sorted(matching_status.items())),
        "mus_size_histogram": dict(sorted(mus_sizes.items(), key=lambda x: int(x[0]))),
        "composition_histogram": dict(sorted(compositions.items())),
        "composition_by_size": {
            k: dict(sorted(v.items(), key=lambda x: int(x[0])))
            for k, v in sorted(composition_sizes.items())
        },
        "mus_size_by_order": {
            k: dict(sorted(v.items(), key=lambda x: int(x[0])))
            for k, v in sorted(sizes_by_order.items(), key=lambda x: int(x[0]))
        },
        "composition_by_order": {
            k: dict(sorted(v.items())) for k, v in sorted(compositions_by_order.items(), key=lambda x: int(x[0]))
        },
        "anchor_adjacency_by_composition": {
            k: dict(sorted(v.items())) for k, v in sorted(anchor_adjacency.items())
        },
        "boolean_variable_support_histogram": dict(sorted(variable_count_hist.items(), key=lambda x: int(x[0]))),
        "raw_matching_edge_support_histogram": dict(sorted(support_edge_hist.items(), key=lambda x: int(x[0]))),
        "clause_width_histograms_by_type": {
            k: dict(sorted(v.items(), key=lambda x: int(x[0])))
            for k, v in sorted(clause_widths_by_type.items())
        },
        "c4_clause_count_histogram": dict(sorted(c4_count_hist.items(), key=lambda x: int(x[0]))),
        "pairwise_c4_cycle_intersection_histogram": dict(sorted(square_pair_kinds.items())),
        "muses_per_failing_matching_histogram": dict(sorted(muses_per_failing_matching.items(), key=lambda x: int(x[0]))),
        "independent_mus_validation_errors": dict(sorted(invalid_checks.items())),
        "witness_limit_per_category": witness_limit,
        "witnesses_by_composition": dict(sorted(witnesses_by_composition.items())),
        "witnesses_by_size": dict(sorted(witnesses_by_size.items(), key=lambda x: int(x[0]))),
        "interpretation": (
            "All counts are occurrence-level unless explicitly labelled as graph or matching counts. "
            "A MUS occurrence is a minimal unsatisfiable clause subset within one graph and one core matching. "
            "The same abstract pattern may occur in many graph/matching records. Boolean variable indices are local to each matching. "
            "Unobserved size/composition patterns are not thereby impossible at arbitrary order."
        ),
    }
    return result


def render_report(result: dict[str, Any]) -> str:
    lines = [
        "GLOBAL CASE-C MUS LANDSCAPE",
        "=" * 82,
        "Counts are MUS occurrences across graph/matching records, unless stated otherwise.",
        "Every stored MUS is independently checked for UNSAT and inclusion-minimality.",
        "",
        "GLOBAL COUNTS",
        "-" * 82,
    ]
    for key, value in result["global_counts"].items():
        lines.append(f"{key}: {value}")
    lines.extend(["", "INPUT COMPLETENESS", "-" * 82])
    for item in result["input_files"]:
        lines.append(
            f"{item['file']}: graphs={item['graph_records']}, matchings={item['matching_records']}, "
            f"failures={item['baseline_failures']}, MUSes={item['mus_occurrences']}, complete={item['complete']}"
        )
    lines.extend(["", "MUS SIZE HISTOGRAM", "-" * 82])
    for size, count in result["mus_size_histogram"].items():
        lines.append(f"size {size}: {count}")
    lines.extend(["", "CLAUSE COMPOSITION HISTOGRAM", "-" * 82])
    for composition, count in result["composition_histogram"].items():
        lines.append(f"{composition}: {count}")
    lines.extend(["", "COMPOSITION BY MUS SIZE", "-" * 82])
    for composition, by_size in result["composition_by_size"].items():
        lines.append(f"{composition}: {by_size}")
    lines.extend(["", "MUS SIZE BY ORDER", "-" * 82])
    for order, by_size in result["mus_size_by_order"].items():
        lines.append(f"order {order}: {by_size}")
    lines.extend(["", "ANCHOR-MATE ADJACENCY BY COMPOSITION", "-" * 82])
    for composition, counts in result["anchor_adjacency_by_composition"].items():
        lines.append(f"{composition}: {counts}")
    lines.extend(["", "BOOLEAN SUPPORT HISTOGRAMS", "-" * 82])
    lines.append(f"variables: {result['boolean_variable_support_histogram']}")
    lines.append(f"raw matching edges: {result['raw_matching_edge_support_histogram']}")
    lines.append(f"C4 clause counts: {result['c4_clause_count_histogram']}")
    lines.extend(["", "CLAUSE WIDTHS BY TYPE", "-" * 82])
    for kind, widths in result["clause_width_histograms_by_type"].items():
        lines.append(f"{kind}: {widths}")
    lines.extend(["", "PAIRWISE C4 SQUARE INTERSECTIONS", "-" * 82])
    lines.append(str(result["pairwise_c4_cycle_intersection_histogram"]))
    lines.extend(["", "MUSES PER FAILING MATCHING", "-" * 82])
    lines.append(str(result["muses_per_failing_matching_histogram"]))
    lines.extend(["", "INDEPENDENT VALIDATION ERRORS", "-" * 82])
    lines.append(str(result["independent_mus_validation_errors"]))
    lines.extend(["", "WITNESSES BY COMPOSITION", "-" * 82])
    for composition, witnesses in result["witnesses_by_composition"].items():
        lines.append(f"{composition}: {len(witnesses)} stored witness(es)")
        for witness in witnesses:
            lines.append(
                f"  order={witness['order']} matching_index={witness['matching_index']} "
                f"adjacent={witness['anchor_mates_adjacent']} graph6={witness['graph6']}"
            )
            lines.append(f"    matching={witness['matching']}")
            lines.append(f"    clauses={witness['clauses']}")
    lines.extend(["", "SCOPE NOTE", "-" * 82, result["interpretation"]])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", nargs="+", required=True, type=Path)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--witness-limit", type=int, default=5)
    args = parser.parse_args()
    result = analyse_files(args.files, args.witness_limit)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    args.report.write_text(render_report(result), encoding="utf-8")
    print(json.dumps({
        "record_type": result["record_type"],
        "global_counts": result["global_counts"],
        "all_input_files_complete": result["all_input_files_complete"],
        "all_mus_rows_valid": result["all_mus_rows_valid"],
        "analysis_integrity_passed": result["analysis_integrity_passed"],
        "mus_size_histogram": result["mus_size_histogram"],
        "composition_histogram": result["composition_histogram"],
        "independent_mus_validation_errors": result["independent_mus_validation_errors"],
        "output_json": str(args.output_json.expanduser()),
        "report": str(args.report.expanduser()),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

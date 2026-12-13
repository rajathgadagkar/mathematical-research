#!/usr/bin/env python3
"""Audit one-cycle repair for every core perfect matching in the 160 Case-C recoveries.

The input is the JSON aggregate emitted by
case_c_terminal_clean_all_matchings.py.  Unlike the preceding one-cycle audit,
which fixed one stored initial matching per graph, this program enumerates
*every* core perfect matching of each recovery graph.

For each perfect matching it checks every anchored endpoint orientation
(containing both terminal-neighbours) directly in the original graph H.  If
at least one orientation is an LD-set, no exchange is needed.  Otherwise it
enumerates every simple alternating cycle relative to that matching, flips
each cycle individually, and checks every anchored orientation of every
resulting matching.  It never stops at the first successful cycle.

The output is finite computational evidence only.  It concerns the 160
recovery graphs supplied by the input; it does not establish an arbitrary-
order theorem or say anything about perfect matchings of the other graphs
whose first deterministic matching already worked.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import networkx as nx

from case_c_matching_orientation_audit import all_perfect_matchings, matching_key
from case_c_one_cycle_exchange_audit import (
    enumerate_simple_alternating_cycles,
    flip_one_alternating_cycle,
    validate_perfect_matching,
)
from case_c_terminal_clean_audit import profile_one_matching

DEFAULT_INPUT = (
    Path.home() / "graph-census-data"
    / "case-c-terminal-clean-all-matchings.json"
)


def _profile_counts(
    H: nx.Graph,
    completion: nx.Graph,
    matching: tuple[tuple[int, int], ...],
    anchors: tuple[int, int],
) -> dict[str, Any]:
    """Return an exact matching profile and cross-check its two LD counts."""
    profile = profile_one_matching(H, completion, matching, anchors, anchors)
    counts = profile["counts"]
    direct_h_ld = int(counts.get("original_H_ld", 0))
    terminal_clean = int(counts.get("terminal_clean_completion_ld", 0))
    if direct_h_ld != terminal_clean:
        raise AssertionError(
            "direct H-LD count disagrees with terminal-clean completion count"
        )
    return profile


def _cycle_witness(cycle: dict[str, Any], switched: tuple[tuple[int, int], ...],
                   profile: dict[str, Any]) -> dict[str, Any]:
    """Compact, directly checkable certificate for a successful cycle switch."""
    return {
        "cycle_length": int(cycle["length"]),
        "matching_edges_replaced": len(cycle["matching_edges"]),
        "cycle_vertices": cycle["vertices"],
        "matching_edges_removed": cycle["matching_edges"],
        "nonmatching_edges_added": cycle["nonmatching_edges"],
        "switched_matching": [list(edge) for edge in switched],
        "locating_dominating_witness": profile["original_H_ld_witness"],
        "terminal_clean_orientations_found": int(
            profile["counts"].get("terminal_clean_completion_ld", 0)
        ),
    }


def analyse_one_starting_matching(
    H: nx.Graph,
    completion: nx.Graph,
    core: nx.Graph,
    matching: tuple[tuple[int, int], ...],
    anchors: tuple[int, int],
    matching_index: int,
    include_cycle_details: bool = False,
) -> dict[str, Any]:
    """Check a PM directly, then exhaust its complete one-cycle neighbourhood if needed."""
    matching = validate_perfect_matching(core, matching)
    baseline = _profile_counts(H, completion, matching, anchors)
    baseline_counts = baseline["counts"]
    baseline_orientations = int(baseline_counts.get("orientations", 0))
    baseline_ld = int(baseline_counts.get("original_H_ld", 0))

    result: dict[str, Any] = {
        "matching_index": matching_index,
        "matching": [list(edge) for edge in matching],
        "baseline_orientation_assignments_checked": baseline_orientations,
        "baseline_ld_orientations": baseline_ld,
        "baseline_witness": baseline["original_H_ld_witness"],
        "one_cycle_neighbourhood_examined": baseline_ld == 0,
        "alternating_cycles_examined": 0,
        "successful_single_cycle_switches": 0,
        "cycle_orientation_assignments_checked": 0,
        "cycle_length_histogram": {},
        "successful_cycle_length_histogram": {},
        "one_cycle_repair_found": None if baseline_ld else False,
        "shortest_successful_cycle_length": None,
        "shortest_successful_matching_edges_replaced": None,
        "shortest_successful_switches": [],
    }

    if baseline_ld:
        result["status"] = "baseline_success"
        return result

    cycles = enumerate_simple_alternating_cycles(core, matching)
    cycle_lengths: Counter[str] = Counter()
    successful_lengths: Counter[str] = Counter()
    successful_switches: list[dict[str, Any]] = []
    cycle_details: list[dict[str, Any]] = []
    switched_matchings: set[tuple[tuple[int, int], ...]] = set()
    total_cycle_orientations = 0

    for cycle_index, cycle in enumerate(cycles):
        cycle_length = int(cycle["length"])
        cycle_lengths[str(cycle_length)] += 1
        switched = flip_one_alternating_cycle(matching, cycle)
        validate_perfect_matching(core, switched)
        if switched in switched_matchings:
            raise AssertionError(
                "two distinct enumerated alternating cycles produced the same switched matching"
            )
        switched_matchings.add(switched)

        profile = _profile_counts(H, completion, switched, anchors)
        counts = profile["counts"]
        orientations = int(counts.get("orientations", 0))
        ld_orientations = int(counts.get("original_H_ld", 0))
        total_cycle_orientations += orientations
        successful = ld_orientations > 0

        detail = {
            "cycle_index": cycle_index,
            "cycle_length": cycle_length,
            "matching_edges_replaced": len(cycle["matching_edges"]),
            "orientation_assignments_checked": orientations,
            "ld_orientations_found": ld_orientations,
            "successful": successful,
        }
        if successful:
            successful_lengths[str(cycle_length)] += 1
            certificate = _cycle_witness(cycle, switched, profile)
            successful_switches.append(certificate)
            if include_cycle_details:
                detail["witness"] = certificate
        elif include_cycle_details:
            detail["cycle_vertices"] = cycle["vertices"]
            detail["matching_edges_removed"] = cycle["matching_edges"]
            detail["nonmatching_edges_added"] = cycle["nonmatching_edges"]

        if include_cycle_details:
            cycle_details.append(detail)

    shortest_length = min(
        (int(length) for length in successful_lengths), default=None
    )
    shortest_switches = [
        witness for witness in successful_switches
        if witness["cycle_length"] == shortest_length
    ]

    result.update({
        "status": "one_cycle_repaired" if shortest_length is not None
                  else "no_one_cycle_repair",
        "one_cycle_repair_found": shortest_length is not None,
        "alternating_cycles_examined": len(cycles),
        "successful_single_cycle_switches": len(successful_switches),
        "cycle_orientation_assignments_checked": total_cycle_orientations,
        "cycle_length_histogram": dict(
            sorted(cycle_lengths.items(), key=lambda item: int(item[0]))
        ),
        "successful_cycle_length_histogram": dict(
            sorted(successful_lengths.items(), key=lambda item: int(item[0]))
        ),
        "shortest_successful_cycle_length": shortest_length,
        "shortest_successful_matching_edges_replaced": (
            shortest_switches[0]["matching_edges_replaced"]
            if shortest_switches else None
        ),
        "shortest_successful_switches": shortest_switches,
    })
    if include_cycle_details:
        result["cycle_details"] = cycle_details
    return result


def analyse_recovery_record(
    record: dict[str, Any], include_cycle_details: bool = False
) -> dict[str, Any]:
    """Enumerate and audit every core PM of one stored recovery graph."""
    graph6 = str(record["graph6"])
    H = nx.from_graph6_bytes(graph6.encode("ascii"))
    expected_order = int(record["order"])
    if H.number_of_nodes() != expected_order:
        raise ValueError("graph6 order does not match the stored record")
    if not nx.is_connected(H):
        raise ValueError("recovery graph is not connected")

    terminals = tuple(int(v) for v in record["terminals"])
    anchors = tuple(int(v) for v in record["terminal_neighbours"])
    if len(terminals) != 2 or len(anchors) != 2:
        raise ValueError("each Case-C record must contain two terminals and two anchors")
    s, t = terminals
    a, b = anchors
    if s == t or a == b or not H.has_edge(s, t):
        raise ValueError("invalid terminal or anchor data")
    if H.degree(s) != 2 or H.degree(t) != 2:
        raise ValueError("stored terminals do not both have degree two")
    if set(H.neighbors(s)) - {t} != {a}:
        raise ValueError("first stored anchor is not the other neighbour of first terminal")
    if set(H.neighbors(t)) - {s} != {b}:
        raise ValueError("second stored anchor is not the other neighbour of second terminal")
    if H.has_edge(a, b):
        raise ValueError("Case-C cubic completion edge ab is already present")

    core = H.copy()
    core.remove_nodes_from((s, t))
    completion = core.copy()
    completion.add_edge(a, b)
    if not nx.is_connected(completion):
        raise ValueError("cubic completion is disconnected")
    if any(degree != 3 for _, degree in completion.degree()):
        raise ValueError("cubic completion is not cubic")

    initial = validate_perfect_matching(
        core, (tuple(edge) for edge in record["initial_matching"])
    )
    initial_profile = _profile_counts(H, completion, initial, (a, b))
    if int(initial_profile["counts"].get("original_H_ld", 0)) != 0:
        raise ValueError("recovery record's initial matching already has an H-LD transversal")

    search = record.get("search", {})
    if search and search.get("status") != "alternate_matching_found":
        raise ValueError("input recovery record is not marked alternate_matching_found")
    known_witness_raw = search.get("witness_matching") if search else None
    known_witness = (
        matching_key(tuple(edge) for edge in known_witness_raw)
        if known_witness_raw else None
    )

    matching_results: list[dict[str, Any]] = []
    seen_matchings: set[tuple[tuple[int, int], ...]] = set()
    direct_successes = 0
    baseline_failures = 0
    repaired_failures = 0
    unrepaired_failures = 0
    baseline_orientations = 0
    cycle_orientations = 0
    cycles_examined = 0
    successful_switches = 0
    shortest_repair_lengths: Counter[str] = Counter()
    all_cycle_lengths: Counter[str] = Counter()
    all_successful_cycle_lengths: Counter[str] = Counter()
    known_witness_seen = False
    known_witness_profiled = False

    for matching_index, raw_matching in enumerate(all_perfect_matchings(core)):
        matching = validate_perfect_matching(
            core, (tuple(edge) for edge in raw_matching)
        )
        if matching in seen_matchings:
            raise AssertionError("perfect-matching enumerator emitted a duplicate")
        seen_matchings.add(matching)
        result = analyse_one_starting_matching(
            H, completion, core, matching, (a, b), matching_index,
            include_cycle_details=include_cycle_details,
        )
        matching_results.append(result)

        baseline_orientations += int(result["baseline_orientation_assignments_checked"])
        if result["status"] == "baseline_success":
            direct_successes += 1
        else:
            baseline_failures += 1
            repaired = bool(result["one_cycle_repair_found"])
            if repaired:
                repaired_failures += 1
                shortest_repair_lengths[str(result["shortest_successful_cycle_length"])] += 1
            else:
                unrepaired_failures += 1
            cycles_examined += int(result["alternating_cycles_examined"])
            successful_switches += int(result["successful_single_cycle_switches"])
            cycle_orientations += int(result["cycle_orientation_assignments_checked"])
            for length, count in result["cycle_length_histogram"].items():
                all_cycle_lengths[length] += int(count)
            for length, count in result["successful_cycle_length_histogram"].items():
                all_successful_cycle_lengths[length] += int(count)

        if known_witness is not None and matching == known_witness:
            known_witness_seen = True
            known_witness_profiled = (
                int(result["baseline_ld_orientations"]) > 0
            )

    if not matching_results:
        raise ValueError("recovery graph has no core perfect matching")
    if initial not in seen_matchings:
        raise AssertionError("stored initial matching was not emitted by the PM enumerator")
    if known_witness is not None and not known_witness_seen:
        raise AssertionError("stored alternate witness is not among the enumerated perfect matchings")
    if known_witness is not None and not known_witness_profiled:
        raise AssertionError("stored alternate witness failed independent direct LD verification")

    return {
        "record_type": "case_c_all_starting_matchings_graph",
        "order": expected_order,
        "graph6": graph6,
        "terminals": list(terminals),
        "terminal_neighbours": list(anchors),
        "perfect_matchings_enumerated": len(seen_matchings),
        "initial_matching": [list(edge) for edge in initial],
        "stored_alternate_witness_validated": known_witness is not None,
        "stored_alternate_witness_matching": (
            [list(edge) for edge in known_witness] if known_witness is not None else None
        ),
        "matchings_with_baseline_ld_transversal": direct_successes,
        "matchings_failing_at_baseline": baseline_failures,
        "baseline_failures_repaired_by_one_cycle": repaired_failures,
        "baseline_failures_without_one_cycle_repair": unrepaired_failures,
        "all_starting_matchings_work_or_have_one_cycle_repair": unrepaired_failures == 0,
        "baseline_orientation_assignments_checked": baseline_orientations,
        "alternating_cycles_examined_across_failing_matchings": cycles_examined,
        "successful_single_cycle_switches": successful_switches,
        "cycle_orientation_assignments_checked": cycle_orientations,
        "shortest_repair_cycle_length_histogram": dict(
            sorted(shortest_repair_lengths.items(), key=lambda item: int(item[0]))
        ),
        "all_examined_cycle_length_histogram": dict(
            sorted(all_cycle_lengths.items(), key=lambda item: int(item[0]))
        ),
        "successful_cycle_length_histogram": dict(
            sorted(all_successful_cycle_lengths.items(), key=lambda item: int(item[0]))
        ),
        "matching_results": matching_results,
    }


def _add_histogram(target: Counter[str], source: dict[str, Any]) -> None:
    for key, value in source.items():
        target[str(key)] += int(value)


def build_summary(graph_results: list[dict[str, Any]], input_graph_count: int,
                  complete_input_processed: bool) -> dict[str, Any]:
    """Aggregate exhaustive per-graph / per-matching results."""
    per_order: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for result in graph_results:
        per_order[str(result["order"])].append(result)

    def summarize(items: list[dict[str, Any]]) -> dict[str, Any]:
        totals = {
            "graphs": len(items),
            "perfect_matchings_enumerated": sum(
                int(item["perfect_matchings_enumerated"]) for item in items
            ),
            "matchings_with_baseline_ld_transversal": sum(
                int(item["matchings_with_baseline_ld_transversal"]) for item in items
            ),
            "matchings_failing_at_baseline": sum(
                int(item["matchings_failing_at_baseline"]) for item in items
            ),
            "baseline_failures_repaired_by_one_cycle": sum(
                int(item["baseline_failures_repaired_by_one_cycle"]) for item in items
            ),
            "baseline_failures_without_one_cycle_repair": sum(
                int(item["baseline_failures_without_one_cycle_repair"]) for item in items
            ),
            "graphs_with_at_least_one_unrepaired_matching": sum(
                int(item["baseline_failures_without_one_cycle_repair"] > 0)
                for item in items
            ),
            "graphs_where_every_starting_matching_works_or_is_repaired": sum(
                int(item["all_starting_matchings_work_or_have_one_cycle_repair"])
                for item in items
            ),
            "baseline_orientation_assignments_checked": sum(
                int(item["baseline_orientation_assignments_checked"]) for item in items
            ),
            "alternating_cycles_examined": sum(
                int(item["alternating_cycles_examined_across_failing_matchings"])
                for item in items
            ),
            "successful_single_cycle_switches": sum(
                int(item["successful_single_cycle_switches"]) for item in items
            ),
            "cycle_orientation_assignments_checked": sum(
                int(item["cycle_orientation_assignments_checked"]) for item in items
            ),
        }
        shortest: Counter[str] = Counter()
        cycle_lengths: Counter[str] = Counter()
        successful_lengths: Counter[str] = Counter()
        for item in items:
            _add_histogram(shortest, item["shortest_repair_cycle_length_histogram"])
            _add_histogram(cycle_lengths, item["all_examined_cycle_length_histogram"])
            _add_histogram(successful_lengths, item["successful_cycle_length_histogram"])
        totals["shortest_repair_cycle_length_histogram"] = dict(
            sorted(shortest.items(), key=lambda pair: int(pair[0]))
        )
        totals["all_examined_cycle_length_histogram"] = dict(
            sorted(cycle_lengths.items(), key=lambda pair: int(pair[0]))
        )
        totals["successful_cycle_length_histogram"] = dict(
            sorted(successful_lengths.items(), key=lambda pair: int(pair[0]))
        )
        return totals

    summary = summarize(graph_results)
    summary.update({
        "record_type": "case_c_all_starting_matchings_summary",
        "input_recovery_graphs": input_graph_count,
        "graphs_processed": len(graph_results),
        "complete_input_processed": complete_input_processed,
        "per_order": {
            order: summarize(items)
            for order, items in sorted(per_order.items(), key=lambda pair: int(pair[0]))
        },
        "interpretation": {
            "positive_result": (
                "For every enumerated core perfect matching, either its baseline "
                "anchored orientation search found an LD-set of H, or at least "
                "one simple alternating-cycle switch was individually verified "
                "to yield a perfect matching with an anchored LD transversal."
            ),
            "negative_result": (
                "A baseline-failing perfect matching with no successful one-cycle "
                "switch is a counterexample to the all-starting-matchings one-cycle "
                "property for that graph. It is not a counterexample to existence "
                "of an LD-set or to the existence of another successful perfect matching."
            ),
            "scope": (
                "Exhaustive only for the recovery graphs supplied by the prior "
                "all-matchings audit, and for every core perfect matching of each "
                "processed graph. The preceding census had 160 such graphs. This "
                "does not test all perfect matchings of the other 13,965 graphs, "
                "nor graphs beyond the finite order-10-through-18 census."
            ),
        },
    })
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input", type=Path, default=DEFAULT_INPUT,
        help=f"JSON output from case_c_terminal_clean_all_matchings.py (default: {DEFAULT_INPUT})",
    )
    parser.add_argument(
        "--limit-graphs", type=int, default=None,
        help="process only the first N recovery graphs (marks the output partial)",
    )
    parser.add_argument(
        "--progress-every", type=int, default=10,
        help="write progress to stderr after each N graphs (0 disables; default: 10)",
    )
    parser.add_argument(
        "--include-cycle-details", action="store_true",
        help="include every cycle switch in the output (can make JSONL large)",
    )
    args = parser.parse_args()
    if args.limit_graphs is not None and args.limit_graphs < 1:
        parser.error("--limit-graphs must be positive")
    if args.progress_every < 0:
        parser.error("--progress-every cannot be negative")

    data = json.loads(args.input.read_text(encoding="utf-8"))
    if data.get("record_type") != "case_c_terminal_clean_all_matching_audit":
        raise ValueError("input is not a case_c_terminal_clean_all_matching_audit JSON file")
    records = data.get("recovery_analysis", {}).get("recovery_records")
    if not isinstance(records, list) or not records:
        raise ValueError("input JSON has no nonempty recovery_analysis.recovery_records list")

    chosen = records[:args.limit_graphs] if args.limit_graphs else records
    graph_results: list[dict[str, Any]] = []
    seen_graphs: set[str] = set()
    for index, record in enumerate(chosen, start=1):
        if record.get("search", {}).get("status") != "alternate_matching_found":
            raise ValueError("recovery_records contains a non-recovered graph")
        graph6 = str(record["graph6"])
        if graph6 in seen_graphs:
            raise ValueError(f"duplicate recovery graph6 record: {graph6}")
        seen_graphs.add(graph6)

        result = analyse_recovery_record(
            record, include_cycle_details=args.include_cycle_details
        )
        graph_results.append(result)
        print(json.dumps(result, sort_keys=True))
        if args.progress_every and index % args.progress_every == 0:
            print(
                f"processed {index}/{len(chosen)} recovery graphs; "
                f"perfect matchings so far: "
                f"{sum(item['perfect_matchings_enumerated'] for item in graph_results)}",
                file=sys.stderr,
                flush=True,
            )

    complete = len(chosen) == len(records)
    print(json.dumps(
        build_summary(graph_results, len(records), complete), sort_keys=True
    ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

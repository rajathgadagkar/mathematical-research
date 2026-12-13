#!/usr/bin/env python3
"""Exhaust the one-cycle exchange neighbourhood of failed Case-C matchings.

The input is the JSON aggregate produced by
case_c_terminal_clean_all_matchings.py.  For each graph whose first
deterministic core perfect matching failed, this audit enumerates every
simple alternating cycle relative to that *starting matching*, flips that
cycle alone, and checks every anchored endpoint orientation directly in H.

A successful result is a one-cycle repair of that particular starting
matching.  A failure only rules out its one-cycle exchange neighbourhood;
it is not a counterexample to the locating-domination bound or to the
existence of a suitable matching elsewhere in the perfect-matching space.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

import networkx as nx

from case_c_matching_orientation_audit import matching_key
from case_c_terminal_clean_audit import profile_one_matching


DEFAULT_INPUT = (
    Path.home() / "graph-census-data"
    / "case-c-terminal-clean-all-matchings.json"
)


def validate_perfect_matching(graph: nx.Graph, matching: Iterable[tuple[int, int]]) -> tuple[tuple[int, int], ...]:
    """Normalize and verify that matching is perfect in graph."""
    normalized = matching_key(matching)
    flattened = [vertex for edge in normalized for vertex in edge]

    if len(normalized) * 2 != graph.number_of_nodes():
        raise ValueError("matching does not have the required cardinality")
    if len(flattened) != len(set(flattened)):
        raise ValueError("matching contains a repeated vertex")
    if set(flattened) != set(graph.nodes()):
        raise ValueError("matching does not cover exactly the core vertices")
    if any(not graph.has_edge(u, v) for u, v in normalized):
        raise ValueError("matching contains an edge absent from the core")

    return normalized


def enumerate_simple_alternating_cycles(
    core: nx.Graph,
    matching: Iterable[tuple[int, int]],
) -> list[dict[str, object]]:
    """Enumerate every simple M-alternating cycle exactly once.

    A DFS state x means: enter the matching edge at x, traverse M to mate[x],
    then take a nonmatching edge from mate[x] to the next state y.  A cycle
    uses each matched pair at most once.  Requiring its least matching-edge
    index to be the root removes rotational duplicates; a canonical edge-set
    key identifies the two traversal directions as the same undirected cycle.
    """
    normalized = validate_perfect_matching(core, matching)
    mate: dict[int, int] = {}
    pair_index: dict[int, int] = {}

    for index, (u, v) in enumerate(normalized):
        mate[u] = v
        mate[v] = u
        pair_index[u] = index
        pair_index[v] = index

    matching_edges = set(normalized)
    found: dict[tuple[tuple[int, int], ...], dict[str, object]] = {}

    for root_index, root_edge in enumerate(normalized):
        for start in root_edge:
            path = [start]
            used_pairs = {root_index}

            def extend(current: int) -> None:
                exit_vertex = mate[current]

                for next_enter in sorted(core.neighbors(exit_vertex)):
                    cross_edge = tuple(sorted((exit_vertex, next_enter)))

                    # Do not immediately traverse the matching edge backwards.
                    if cross_edge in matching_edges:
                        continue

                    if next_enter == start:
                        if len(path) < 2:
                            continue

                        states = list(path)
                        cycle_vertices: list[int] = []
                        cycle_matching_edges: list[tuple[int, int]] = []
                        cycle_nonmatching_edges: list[tuple[int, int]] = []

                        for position, state in enumerate(states):
                            partner = mate[state]
                            following = states[(position + 1) % len(states)]
                            cycle_vertices.extend((state, partner))
                            cycle_matching_edges.append(
                                tuple(sorted((state, partner)))
                            )
                            cycle_nonmatching_edges.append(
                                tuple(sorted((partner, following)))
                            )

                        if len(cycle_vertices) != len(set(cycle_vertices)):
                            raise AssertionError("enumerated alternating cycle is not simple")

                        edge_key = tuple(sorted(
                            cycle_matching_edges + cycle_nonmatching_edges
                        ))
                        found.setdefault(edge_key, {
                            "length": len(cycle_vertices),
                            "vertices": cycle_vertices,
                            "matching_edges": sorted(cycle_matching_edges),
                            "nonmatching_edges": sorted(cycle_nonmatching_edges),
                            "edges": [list(edge) for edge in edge_key],
                        })
                        continue

                    next_pair = pair_index[next_enter]
                    if next_pair <= root_index or next_pair in used_pairs:
                        continue

                    used_pairs.add(next_pair)
                    path.append(next_enter)
                    extend(next_enter)
                    path.pop()
                    used_pairs.remove(next_pair)

            extend(start)

    return sorted(
        found.values(),
        key=lambda cycle: (
            int(cycle["length"]),
            tuple(tuple(edge) for edge in cycle["edges"]),
        ),
    )


def flip_one_alternating_cycle(
    matching: Iterable[tuple[int, int]],
    cycle: dict[str, object],
) -> tuple[tuple[int, int], ...]:
    """Return the perfect matching obtained by flipping exactly this cycle."""
    original = set(matching_key(matching))
    removed = {
        tuple(edge) for edge in cycle["matching_edges"]
    }
    added = {
        tuple(edge) for edge in cycle["nonmatching_edges"]
    }

    if not removed or len(removed) != len(added):
        raise ValueError("cycle must exchange equally many matching and nonmatching edges")
    if not removed.issubset(original):
        raise ValueError("cycle contains an edge absent from the starting matching")
    if added & original:
        raise ValueError("cycle's nonmatching edges must not already belong to the matching")

    switched = original - removed | added
    if len(switched) != len(original):
        raise AssertionError("cycle switch changed the matching cardinality")

    return matching_key(switched)


def analyse_recovery_record(record: dict[str, object]) -> dict[str, object]:
    """Audit all single-cycle switches for one previously failed matching."""
    graph6 = str(record["graph6"])
    H = nx.from_graph6_bytes(graph6.encode("ascii"))

    expected_order = int(record["order"])
    if H.number_of_nodes() != expected_order:
        raise ValueError("graph6 order does not match the stored record")

    terminals = tuple(int(v) for v in record["terminals"])
    anchors = tuple(int(v) for v in record["terminal_neighbours"])
    if len(terminals) != 2 or len(anchors) != 2:
        raise ValueError("each Case-C record must contain two terminals and two anchors")

    s, t = terminals
    a, b = anchors
    if not H.has_edge(s, t):
        raise ValueError("stored terminals are not adjacent")
    if H.degree(s) != 2 or H.degree(t) != 2:
        raise ValueError("stored terminals do not both have degree two")
    if set(H.neighbors(s)) - {t} != {a}:
        raise ValueError("first stored anchor is not the other neighbour of the first terminal")
    if set(H.neighbors(t)) - {s} != {b}:
        raise ValueError("second stored anchor is not the other neighbour of the second terminal")
    if H.has_edge(a, b):
        raise ValueError("Case-C cubic completion edge ab is already present")

    core = H.copy()
    core.remove_nodes_from((s, t))
    initial_matching = validate_perfect_matching(
        core,
        (tuple(edge) for edge in record["initial_matching"]),
    )

    completion = core.copy()
    completion.add_edge(a, b)
    if not nx.is_connected(completion):
        raise ValueError("cubic completion is disconnected")
    if any(degree != 3 for _, degree in completion.degree()):
        raise ValueError("cubic completion is not cubic")

    baseline = profile_one_matching(
        H, completion, initial_matching, (a, b), (a, b)
    )
    baseline_counts = baseline["counts"]
    if baseline_counts.get("original_H_ld", 0) != 0:
        raise ValueError(
            "input recovery record is inconsistent: its initial matching already works"
        )

    cycles = enumerate_simple_alternating_cycles(core, initial_matching)
    cycle_results: list[dict[str, object]] = []
    total_orientations = 0
    successful_cycles: list[dict[str, object]] = []

    for cycle_index, cycle in enumerate(cycles):
        switched_matching = flip_one_alternating_cycle(
            initial_matching, cycle
        )
        # This independent validation guards the cycle enumerator and switcher.
        validate_perfect_matching(core, switched_matching)

        profile = profile_one_matching(
            H, completion, switched_matching, (a, b), (a, b)
        )
        counts = profile["counts"]
        orientations = int(counts.get("orientations", 0))
        ld_orientations = int(counts.get("original_H_ld", 0))
        total_orientations += orientations

        terminal_clean = int(counts.get("terminal_clean_completion_ld", 0))
        if terminal_clean != ld_orientations:
            raise AssertionError(
                "direct H-LD count disagrees with terminal-clean completion count"
            )

        successful = ld_orientations > 0
        cycle_result: dict[str, object] = {
            "cycle_index": cycle_index,
            "cycle_length": int(cycle["length"]),
            "matching_edges_replaced": len(cycle["matching_edges"]),
            "cycle_vertices": cycle["vertices"],
            "matching_edges_removed": cycle["matching_edges"],
            "nonmatching_edges_added": cycle["nonmatching_edges"],
            "successful": successful,
            "orientation_assignments_checked": orientations,
            "terminal_clean_orientations_found": terminal_clean,
            "terminal_failure_a": int(counts.get("terminal_failure_a", 0)),
            "terminal_failure_b": int(counts.get("terminal_failure_b", 0)),
        }

        if successful:
            cycle_result["switched_matching"] = [
                list(edge) for edge in switched_matching
            ]
            cycle_result["locating_dominating_witness"] = (
                profile["original_H_ld_witness"]
            )
            successful_cycles.append(cycle_result)

        cycle_results.append(cycle_result)

    shortest_length = (
        min(int(item["cycle_length"]) for item in successful_cycles)
        if successful_cycles else None
    )
    shortest_successes = [
        item for item in successful_cycles
        if item["cycle_length"] == shortest_length
    ]

    return {
        "record_type": "case_c_one_cycle_exchange_graph",
        "order": expected_order,
        "graph6": graph6,
        "terminals": list(terminals),
        "terminal_neighbours": list(anchors),
        "initial_matching": [list(edge) for edge in initial_matching],
        "baseline_orientation_assignments_checked": int(
            baseline_counts.get("orientations", 0)
        ),
        "baseline_terminal_clean_orientations": 0,
        "alternating_cycles_examined": len(cycles),
        "successful_single_cycle_switches": len(successful_cycles),
        "one_cycle_repair_found": bool(successful_cycles),
        "shortest_successful_cycle_length": shortest_length,
        "shortest_successful_matching_edges_replaced": (
            len(shortest_successes[0]["matching_edges_removed"])
            if shortest_successes else None
        ),
        "shortest_successful_switches": shortest_successes,
        "orientation_assignments_checked_across_all_cycles": total_orientations,
        "cycles": cycle_results,
    }


def build_summary(graph_results: list[dict[str, object]]) -> dict[str, object]:
    """Aggregate per-graph cycle-neighbourhood results."""
    per_order: dict[str, list[dict[str, object]]] = defaultdict(list)
    for result in graph_results:
        per_order[str(result["order"])].append(result)

    def summarize(items: list[dict[str, object]]) -> dict[str, object]:
        shortest_lengths = Counter()
        shortest_edge_changes = Counter()
        successful_cycle_lengths = Counter()
        for item in items:
            if item["one_cycle_repair_found"]:
                shortest_lengths[str(item["shortest_successful_cycle_length"])] += 1
                shortest_edge_changes[
                    str(item["shortest_successful_matching_edges_replaced"])
                ] += 1
            for cycle in item["cycles"]:
                if cycle["successful"]:
                    successful_cycle_lengths[str(cycle["cycle_length"])] += 1

        return {
            "recovery_graphs": len(items),
            "graphs_with_one_cycle_repair": sum(
                bool(item["one_cycle_repair_found"]) for item in items
            ),
            "graphs_without_one_cycle_repair": sum(
                not bool(item["one_cycle_repair_found"]) for item in items
            ),
            "total_alternating_cycles_examined": sum(
                int(item["alternating_cycles_examined"]) for item in items
            ),
            "successful_single_cycle_switches": sum(
                int(item["successful_single_cycle_switches"]) for item in items
            ),
            "orientation_assignments_checked": sum(
                int(item["orientation_assignments_checked_across_all_cycles"])
                for item in items
            ),
            "shortest_successful_cycle_length_histogram": dict(
                sorted(shortest_lengths.items(), key=lambda pair: int(pair[0]))
            ),
            "shortest_successful_matching_edges_replaced_histogram": dict(
                sorted(shortest_edge_changes.items(), key=lambda pair: int(pair[0]))
            ),
            "successful_cycle_length_histogram": dict(
                sorted(successful_cycle_lengths.items(), key=lambda pair: int(pair[0]))
            ),
        }

    all_results = summarize(graph_results)
    all_results["record_type"] = "case_c_one_cycle_exchange_summary"
    all_results["per_order"] = {
        order: summarize(items)
        for order, items in sorted(per_order.items(), key=lambda pair: int(pair[0]))
    }
    all_results["interpretation"] = {
        "positive_result": (
            "A graph has a one-cycle repair if at least one simple alternating "
            "cycle of its stored initial matching can be flipped alone to obtain "
            "a perfect matching with an anchored orientation directly verified "
            "as an LD-set of the original graph H."
        ),
        "negative_result": (
            "No successful single-cycle switch was found in the one-cycle "
            "exchange neighbourhood of this stored initial matching. This is "
            "not a counterexample to the locating-domination bound, nor does it "
            "rule out a successful matching requiring multiple cycle switches "
            "or a matching outside this neighbourhood."
        ),
        "scope": (
            "The input consists of the 160 graphs whose first deterministic "
            "matching failed in the preceding all-matchings audit. Every simple "
            "alternating cycle relative to that stored initial matching is "
            "enumerated exactly once; every anchored orientation of each "
            "single-cycle switch is checked directly in H."
        ),
    }
    return all_results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help=f"JSON output from the all-matchings audit (default: {DEFAULT_INPUT})",
    )
    args = parser.parse_args()

    data = json.loads(args.input.read_text(encoding="utf-8"))
    if data.get("record_type") != "case_c_terminal_clean_all_matching_audit":
        raise ValueError("input is not a case_c_terminal_clean_all_matching_audit JSON file")

    records = data.get("recovery_analysis", {}).get("recovery_records")
    if not isinstance(records, list):
        raise ValueError("input JSON has no recovery_analysis.recovery_records list")

    graph_results = []
    seen_graphs = set()
    for record in records:
        if record.get("search", {}).get("status") != "alternate_matching_found":
            raise ValueError("recovery_records contains a non-recovered graph")
        graph6 = str(record["graph6"])
        if graph6 in seen_graphs:
            raise ValueError(f"duplicate recovery graph6 record: {graph6}")
        seen_graphs.add(graph6)
        result = analyse_recovery_record(record)
        print(json.dumps(result, sort_keys=True))
        graph_results.append(result)

    print(json.dumps(build_summary(graph_results), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Stream a short-cycle/bridge census for twin-free two-terminal subcubic graphs.

Input streams are usually generated with:
    geng -cq -d2 -D3 18 > /tmp/two-terminal-18.g6

The script filters to connected graphs with degree sequence (2,2,3,...,3),
then to twin-free graphs. It classifies each graph by triangles, 4-cycles,
and bridges, and records how many degree-2 terminals occur on a triangle or
4-cycle. A 4-cycle is counted whether or not it has a chord.

This is a structural census helper; it does not compute gamma_LD.
"""

from __future__ import annotations

import argparse
import itertools
import json
from collections import Counter
from pathlib import Path
from typing import Any

import networkx as nx


def has_twins(adj: tuple[int, ...], n: int) -> bool:
    """Return True if the graph has open or closed twins."""
    for u, v in itertools.combinations(range(n), 2):
        if adj[u] == adj[v]:
            return True
        if (adj[u] | (1 << u)) == (adj[v] | (1 << v)):
            return True
    return False


def iter_bits(mask: int):
    """Yield set-bit indices in increasing order."""
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def bridge_count(adj: tuple[int, ...], n: int) -> int:
    """Tarjan low-link bridge count for a connected simple graph."""
    tin = [-1] * n
    low = [0] * n
    timer = 0
    bridges = 0

    def dfs(v: int, parent: int) -> None:
        nonlocal timer, bridges
        tin[v] = low[v] = timer
        timer += 1
        for u in iter_bits(adj[v]):
            if u == parent:
                continue
            if tin[u] != -1:
                low[v] = min(low[v], tin[u])
            else:
                dfs(u, v)
                low[v] = min(low[v], low[u])
                if low[u] > tin[v]:
                    bridges += 1

    dfs(0, -1)
    return bridges


def short_cycle_profile(
    adj: tuple[int, ...],
    terminals: tuple[int, int],
    n: int,
) -> dict[str, Any]:
    """Detect triangles and 4-cycles and count terminal participation."""
    terminal_set = set(terminals)
    has_triangle = False
    has_four_cycle = False
    max_terminals_on_triangle = 0
    max_terminals_on_four_cycle = 0

    for u, v in itertools.combinations(range(n), 2):
        common = adj[u] & adj[v]
        if not common:
            continue

        if adj[u] & (1 << v):
            has_triangle = True
            for w in iter_bits(common):
                count = int(u in terminal_set) + int(v in terminal_set) + int(w in terminal_set)
                max_terminals_on_triangle = max(max_terminals_on_triangle, count)

        common_vertices = list(iter_bits(common))
        if len(common_vertices) >= 2:
            has_four_cycle = True
            for x, y in itertools.combinations(common_vertices, 2):
                count = sum(z in terminal_set for z in (u, v, x, y))
                max_terminals_on_four_cycle = max(max_terminals_on_four_cycle, count)

    return {
        "has_triangle": has_triangle,
        "has_four_cycle": has_four_cycle,
        "max_terminals_on_triangle": max_terminals_on_triangle,
        "max_terminals_on_four_cycle": max_terminals_on_four_cycle,
    }


def classify(profile: dict[str, Any], bridges: int) -> str:
    if profile["has_triangle"]:
        return "contains_triangle"
    if profile["has_four_cycle"]:
        return "triangle_free_with_four_cycle"
    if bridges:
        return "girth_at_least_five_with_bridges"
    return "bridgeless_girth_at_least_five"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", nargs="+", type=Path, required=True)
    parser.add_argument(
        "--examples-per-class",
        type=int,
        default=8,
        help="Maximum number of graph6 examples to emit per structural class",
    )
    args = parser.parse_args()

    totals: Counter[str] = Counter()
    per_order: dict[str, Counter[str]] = {}
    examples: dict[str, list[dict[str, Any]]] = {}
    terminal_cycle_histograms: dict[str, dict[str, Counter[str]]] = {}
    terminal_cycle_histograms_by_class: dict[str, dict[str, dict[str, Counter[str]]]] = {}
    bridge_counts_by_class: dict[str, dict[str, Counter[str]]] = {}

    seen_paths: set[Path] = set()
    for path in args.files:
        if not path.exists():
            raise FileNotFoundError(path)
        resolved = path.resolve()
        if resolved in seen_paths:
            raise ValueError(f"duplicate input path: {path}")
        seen_paths.add(resolved)

        with path.open("r", encoding="ascii") as stream:
            for raw_line in stream:
                graph6 = raw_line.strip()
                if not graph6:
                    continue
                if graph6.startswith(">>graph6<<"):
                    graph6 = graph6[len(">>graph6<<") :]

                totals["geng_records_read"] += 1
                graph = nx.from_graph6_bytes(graph6.encode("ascii"))
                n = graph.number_of_nodes()
                order_counts = per_order.setdefault(str(n), Counter())
                order_counts["geng_records_read"] += 1

                if n < 4 or n % 2 or not nx.is_connected(graph):
                    continue

                degrees = tuple(dict(graph.degree()).get(v, 0) for v in range(n))
                if sorted(degrees) != [2, 2] + [3] * (n - 2):
                    continue

                totals["exact_two_terminal_degree_sequence"] += 1
                order_counts["exact_two_terminal_degree_sequence"] += 1

                adj = tuple(
                    sum(1 << u for u in graph.neighbors(v))
                    for v in range(n)
                )
                if has_twins(adj, n):
                    totals["graphs_with_twins"] += 1
                    order_counts["graphs_with_twins"] += 1
                    continue

                totals["twin_free_two_terminal_graphs"] += 1
                order_counts["twin_free_two_terminal_graphs"] += 1
                terminals = tuple(v for v in range(n) if degrees[v] == 2)

                cycle_profile = short_cycle_profile(adj, terminals, n)
                bridges = bridge_count(adj, n)
                category = classify(cycle_profile, bridges)

                totals[category] += 1
                order_counts[category] += 1
                if bridges:
                    totals["twin_free_graphs_with_bridges"] += 1
                    order_counts["twin_free_graphs_with_bridges"] += 1

                histogram = terminal_cycle_histograms.setdefault(
                    str(n),
                    {
                        "max_terminals_on_triangle": Counter(),
                        "max_terminals_on_four_cycle": Counter(),
                    },
                )
                histogram["max_terminals_on_triangle"][
                    str(cycle_profile["max_terminals_on_triangle"])
                ] += 1
                histogram["max_terminals_on_four_cycle"][
                    str(cycle_profile["max_terminals_on_four_cycle"])
                ] += 1

                class_histograms = terminal_cycle_histograms_by_class.setdefault(
                    str(n), {}
                ).setdefault(category, {
                    "max_terminals_on_triangle": Counter(),
                    "max_terminals_on_four_cycle": Counter(),
                })
                class_histograms["max_terminals_on_triangle"][
                    str(cycle_profile["max_terminals_on_triangle"])
                ] += 1
                class_histograms["max_terminals_on_four_cycle"][
                    str(cycle_profile["max_terminals_on_four_cycle"])
                ] += 1
                bridge_counts_by_class.setdefault(str(n), {}).setdefault(
                    category, Counter()
                )[str(bridges)] += 1

                if len(examples.setdefault(category, [])) < args.examples_per_class:
                    examples[category].append({
                        "order": n,
                        "graph6": graph6,
                        "terminals": list(terminals),
                        "bridge_count": bridges,
                        **cycle_profile,
                    })

    structural_classes = (
        "bridgeless_girth_at_least_five",
        "girth_at_least_five_with_bridges",
        "triangle_free_with_four_cycle",
        "contains_triangle",
    )
    for category in structural_classes:
        totals.setdefault(category, 0)
        examples.setdefault(category, [])
        for order_counts in per_order.values():
            order_counts.setdefault(category, 0)

    for category, records in sorted(examples.items()):
        for record in records:
            print(json.dumps({
                "record_type": "example",
                "structural_class": category,
                **record,
            }, sort_keys=True))

    print(json.dumps({
        "record_type": "summary",
        "counts": dict(sorted(totals.items())),
        "per_order_counts": {
            order: dict(sorted(counter.items()))
            for order, counter in sorted(per_order.items(), key=lambda item: int(item[0]))
        },
        "terminal_cycle_histograms": {
            order: {
                key: dict(sorted(counter.items(), key=lambda item: int(item[0])))
                for key, counter in sorted(histograms.items())
            }
            for order, histograms in sorted(
                terminal_cycle_histograms.items(), key=lambda item: int(item[0])
            )
        },
        "terminal_cycle_histograms_by_class": {
            order: {
                category: {
                    key: dict(sorted(counter.items(), key=lambda item: int(item[0])))
                    for key, counter in sorted(histograms.items())
                }
                for category, histograms in sorted(classes.items())
            }
            for order, classes in sorted(
                terminal_cycle_histograms_by_class.items(), key=lambda item: int(item[0])
            )
        },
        "bridge_counts_by_class": {
            order: {
                category: dict(sorted(counter.items(), key=lambda item: int(item[0])))
                for category, counter in sorted(classes.items())
            }
            for order, classes in sorted(
                bridge_counts_by_class.items(), key=lambda item: int(item[0])
            )
        },
        "examples_emitted": {
            category: len(records) for category, records in sorted(examples.items())
        },
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

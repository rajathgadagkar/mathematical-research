#!/usr/bin/env python3
"""Profile extremal connected twin-free cubic graphs from ld_audit JSONL files.

An extremal record at order n is twin-free and has gamma_LD = n/2 - 1.
The script reports graph invariants for comparing such examples across orders.

Requires NetworkX. Run from the repository root, for example:

  .venv/bin/python projects/001-locating-domination/experiments/structural_profile.py \
    projects/001-locating-domination/experiments/results/cubic-10-analysis.jsonl \
    projects/001-locating-domination/experiments/results/cubic-12-analysis.jsonl \
    projects/001-locating-domination/experiments/results/cubic-14-analysis.jsonl \
    projects/001-locating-domination/experiments/results/cubic-16-analysis.jsonl
"""

from __future__ import annotations

import argparse
import functools
import itertools
import json
from collections import Counter
from pathlib import Path
from typing import Any

import networkx as nx


def graph_girth(graph: nx.Graph) -> int | None:
    """Return the length of a shortest cycle, or None if the graph is acyclic."""
    best: int | None = None
    for u, v in list(graph.edges()):
        graph.remove_edge(u, v)
        try:
            distance = nx.shortest_path_length(graph, u, v)
        except nx.NetworkXNoPath:
            distance = None
        finally:
            graph.add_edge(u, v)

        if distance is not None:
            candidate = distance + 1
            if best is None or candidate < best:
                best = candidate
    return best


def count_four_cycles(graph: nx.Graph) -> int:
    """Count all simple 4-cycles, including cycles with chords."""
    total = 0
    vertices = list(graph.nodes())
    for u, v in itertools.combinations(vertices, 2):
        common = len(set(graph.neighbors(u)) & set(graph.neighbors(v)))
        total += common * (common - 1) // 2

    # Each 4-cycle is counted once for each of its two pairs of opposite vertices.
    if total % 2:
        raise RuntimeError("internal error: 4-cycle count was not even")
    return total // 2


def count_perfect_matchings(graph: nx.Graph) -> int:
    """Count perfect matchings exactly by memoized vertex-subset recursion."""
    vertices = sorted(graph.nodes())
    index = {vertex: i for i, vertex in enumerate(vertices)}
    adjacency_masks = [
        sum(1 << index[neighbor] for neighbor in graph.neighbors(vertex))
        for vertex in vertices
    ]

    @functools.lru_cache(maxsize=None)
    def count(remaining: int) -> int:
        if remaining == 0:
            return 1

        lowest_bit = remaining & -remaining
        vertex_index = lowest_bit.bit_length() - 1
        after_vertex = remaining ^ lowest_bit
        candidates = adjacency_masks[vertex_index] & after_vertex

        total = 0
        while candidates:
            partner_bit = candidates & -candidates
            candidates ^= partner_bit
            total += count(after_vertex ^ partner_bit)
        return total

    return count((1 << len(vertices)) - 1)


def count_automorphisms(graph: nx.Graph) -> int:
    """Count graph automorphisms using NetworkX's VF2 isomorphism iterator."""
    matcher = nx.algorithms.isomorphism.GraphMatcher(graph, graph)
    return sum(1 for _ in matcher.isomorphisms_iter())


def profile_graph(graph6: str, gamma_ld: int) -> dict[str, Any]:
    graph = nx.from_graph6_bytes(graph6.encode("ascii"))
    if graph.is_directed() or graph.is_multigraph():
        raise ValueError("graph6 record did not decode to a simple undirected graph")
    if not nx.is_connected(graph):
        raise ValueError("extremal input graph is not connected")
    if any(degree != 3 for _, degree in graph.degree()):
        raise ValueError("extremal input graph is not cubic")

    return {
        "n": graph.number_of_nodes(),
        "m": graph.number_of_edges(),
        "gamma_LD": gamma_ld,
        "graph6": graph6,
        "girth": graph_girth(graph),
        "diameter": nx.diameter(graph),
        "vertex_connectivity": nx.node_connectivity(graph),
        "edge_connectivity": nx.edge_connectivity(graph),
        "bridges": sum(1 for _ in nx.bridges(graph)),
        "articulation_points": sum(1 for _ in nx.articulation_points(graph)),
        "triangles": sum(nx.triangles(graph).values()) // 3,
        "four_cycles": count_four_cycles(graph),
        "perfect_matchings": count_perfect_matchings(graph),
        "automorphisms": count_automorphisms(graph),
    }


def process_file(path: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    records = 0

    with path.open("r", encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc

            # Summary records are written to stderr by ld_audit.py, but skip
            # them defensively in case a combined output file is supplied.
            if "graph6" not in row:
                continue
            records += 1
            n = int(row["n"])
            gamma_ld = int(row["gamma_LD"])
            if row.get("twin_free") and gamma_ld == n // 2 - 1:
                profile = profile_graph(str(row["graph6"]), gamma_ld)
                profile["source"] = path.name
                selected.append(profile)

    metrics = (
        "girth",
        "diameter",
        "vertex_connectivity",
        "edge_connectivity",
        "bridges",
        "articulation_points",
        "triangles",
        "four_cycles",
        "perfect_matchings",
        "automorphisms",
    )
    distributions: dict[str, dict[str, int]] = {}
    for metric in metrics:
        distributions[metric] = dict(
            sorted(Counter(str(item[metric]) for item in selected).items())
        )

    summary = {
        "source": path.name,
        "records_read": records,
        "extremal_graphs_profiled": len(selected),
        "invariant_distributions": distributions,
    }
    return selected, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path, help="ld_audit JSONL result files")
    args = parser.parse_args()

    total = 0
    for path in args.files:
        if not path.is_file():
            parser.error(f"file not found: {path}")
        profiles, summary = process_file(path)
        for profile in profiles:
            print(json.dumps({"extremal_graph": profile}, sort_keys=True))
        print(json.dumps({"summary": summary}, sort_keys=True), flush=True)
        total += len(profiles)

    print(json.dumps({"total_extremal_graphs_profiled": total}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

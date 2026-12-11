#!/usr/bin/env python3
"""Exact base-case audit for connected order-8 two-terminal graphs.

Generate input with:
    geng -cq -d2 -D3 8 > /tmp/two-terminal-8.g6

The script filters connected graphs to degree sequence (2,2,3,3,3,3,3,3),
retains twin-free graphs whose two degree-2 terminals are adjacent, and
computes gamma_LD exactly by exhaustive subset search.

This is intended to verify the order-8 base needed by
proofs/adjacent-terminal-four-cycle-reduction.md.
"""

from __future__ import annotations

import argparse
import itertools
import json
from collections import Counter
from pathlib import Path

import networkx as nx


def has_twins(adj: tuple[int, ...], n: int) -> bool:
    for u, v in itertools.combinations(range(n), 2):
        if adj[u] == adj[v]:
            return True
        if (adj[u] | (1 << u)) == (adj[v] | (1 << v)):
            return True
    return False


def is_ld(adj: tuple[int, ...], selected: int, n: int) -> bool:
    signatures: set[int] = set()
    for v in range(n):
        if selected & (1 << v):
            continue
        sig = adj[v] & selected
        if not sig or sig in signatures:
            return False
        signatures.add(sig)
    return True


def gamma_ld(adj: tuple[int, ...], n: int) -> tuple[int, int]:
    for k in range(n + 1):
        count = 0
        for chosen in itertools.combinations(range(n), k):
            selected = sum(1 << v for v in chosen)
            if is_ld(adj, selected, n):
                count += 1
        if count:
            return k, count
    raise AssertionError("Every finite graph has an LD-set (the full vertex set)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", required=True, type=Path)
    args = parser.parse_args()
    if not args.file.exists():
        raise FileNotFoundError(args.file)

    counts: Counter[str] = Counter()
    gamma_distribution: Counter[int] = Counter()
    tight_examples: list[dict[str, object]] = []

    with args.file.open("r", encoding="ascii") as stream:
        for raw in stream:
            graph6 = raw.strip()
            if not graph6:
                continue
            if graph6.startswith(">>graph6<<"):
                graph6 = graph6[len(">>graph6<<"):]
            counts["geng_records_read"] += 1
            G = nx.from_graph6_bytes(graph6.encode("ascii"))
            n = G.number_of_nodes()
            if n != 8 or not nx.is_connected(G):
                continue
            degrees = tuple(dict(G.degree()).get(v, 0) for v in range(n))
            if sorted(degrees) != [2, 2] + [3] * 6:
                continue
            counts["exact_degree_sequence"] += 1
            adj = tuple(sum(1 << u for u in G.neighbors(v)) for v in range(n))
            if has_twins(adj, n):
                counts["graphs_with_twins"] += 1
                continue
            counts["twin_free"] += 1
            terminals = tuple(v for v, d in enumerate(degrees) if d == 2)
            if not G.has_edge(*terminals):
                counts["twin_free_nonadjacent_terminals"] += 1
                continue
            counts["twin_free_adjacent_terminals"] += 1
            gamma, number = gamma_ld(adj, n)
            gamma_distribution[gamma] += 1
            record = {
                "record_type": "adjacent_terminal_graph",
                "graph6": graph6,
                "terminals": list(terminals),
                "gamma_LD": gamma,
                "minimum_set_count": number,
            }
            print(json.dumps(record, sort_keys=True))
            if gamma == n // 2:
                tight_examples.append(record)

    print(json.dumps({
        "record_type": "summary",
        "counts": dict(sorted(counts.items())),
        "gamma_distribution": {
            str(k): v for k, v in sorted(gamma_distribution.items())
        },
        "tight_adjacent_terminal_examples": tight_examples,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Independent set-based cross-check for Project 001 (requires NetworkX).

Usage:
  python3 crosscheck_networkx.py cubic-12.g6 --expected-count 85
"""

from __future__ import annotations

import argparse
import itertools
import json
from collections import Counter
from pathlib import Path

import networkx as nx


def twin_free(g: nx.Graph) -> bool:
    vertices = list(g.nodes)
    for i, u in enumerate(vertices):
        for v in vertices[i + 1:]:
            if set(g.neighbors(u)) == set(g.neighbors(v)):
                return False
            if (set(g.neighbors(u)) | {u}) == (set(g.neighbors(v)) | {v}):
                return False
    return True


def is_ld_set(g: nx.Graph, selected: frozenset[int]) -> bool:
    signatures: set[frozenset[int]] = set()
    for v in g.nodes:
        if v in selected:
            continue
        signature = frozenset(set(g.neighbors(v)) & selected)
        if not signature or signature in signatures:
            return False
        signatures.add(signature)
    return True


def gamma_ld(g: nx.Graph) -> tuple[int, tuple[int, ...]]:
    vertices = tuple(g.nodes)
    for k in range(len(vertices) + 1):
        for subset in itertools.combinations(vertices, k):
            if is_ld_set(g, frozenset(subset)):
                return k, subset
    raise RuntimeError("The full vertex set must be locating-dominating")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph6_file", type=Path)
    parser.add_argument("--expected-count", type=int, default=None)
    args = parser.parse_args()

    counts = Counter()
    by_gamma = Counter()
    records = 0

    with args.graph6_file.open("rb") as source:
        for line_number, raw in enumerate(source, start=1):
            raw = raw.strip()
            if not raw:
                continue
            if raw == b">>graph6<<":
                continue
            if raw.startswith(b">>graph6<<"):
                raw = raw[len(b">>graph6<<"):]
            g = nx.from_graph6_bytes(raw)
            if g.is_directed() or g.is_multigraph():
                raise ValueError(f"record {line_number}: expected a simple undirected graph")
            if not nx.is_connected(g):
                raise ValueError(f"record {line_number}: graph is disconnected")
            if not all(degree == 3 for _, degree in g.degree()):
                raise ValueError(f"record {line_number}: graph is not cubic")

            tf = twin_free(g)
            value, witness = gamma_ld(g)
            records += 1
            counts["connected_cubic"] += 1
            counts["twin_free"] += int(tf)
            counts["has_twins"] += int(not tf)
            by_gamma[value] += 1
            if tf:
                counts[f"twin_free_gamma_{value}"] += 1
            print(json.dumps({
                "n": g.number_of_nodes(),
                "graph6": raw.decode("ascii"),
                "twin_free": tf,
                "gamma_LD": value,
                "minimum_witness": list(witness),
            }, sort_keys=True))

    summary = {
        "records": records,
        "counts": dict(counts),
        "gamma_distribution_all": dict(sorted(by_gamma.items())),
        "expected_count": args.expected_count,
        "count_matches_expected": (
            None if args.expected_count is None else records == args.expected_count
        ),
    }
    print(json.dumps({"summary": summary}, sort_keys=True))
    if args.expected_count is not None and records != args.expected_count:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

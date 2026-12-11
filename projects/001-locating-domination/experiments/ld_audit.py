#!/usr/bin/env python3
"""Exact, dependency-free locating-domination audit for graph6 cubic graphs.

Input:
  geng -cq -d3 -D3 12 | python3 ld_audit.py --stdin --expected-count 85

This script verifies graph6 encodings, connectedness, cubicity, twin-freeness,
and computes the exact locating-domination number by exhaustive subset search.
It does not generate graphs; completeness depends on the external generator.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Graph:
    n: int
    adj: tuple[int, ...]
    graph6: str

    @property
    def edge_count(self) -> int:
        return sum(mask.bit_count() for mask in self.adj) // 2


def _decode_order(data: bytes) -> tuple[int, int]:
    if not data:
        raise ValueError("empty graph6 record")
    first = data[0]
    if first != 126:
        n = first - 63
        if not 0 <= n <= 62:
            raise ValueError("invalid graph6 order byte")
        return n, 1
    if len(data) < 4:
        raise ValueError("truncated extended graph6 order")
    second = data[1]
    if second != 126:
        n = ((data[1] - 63) << 12) | ((data[2] - 63) << 6) | (data[3] - 63)
        return n, 4
    if len(data) < 8:
        raise ValueError("truncated long graph6 order")
    n = 0
    for value in data[2:8]:
        if not 0 <= value - 63 < 64:
            raise ValueError("invalid graph6 order encoding")
        n = (n << 6) | (value - 63)
    return n, 8


def parse_graph6(line: str) -> Graph:
    raw = line.strip().encode("ascii")
    if not raw:
        raise ValueError("empty graph6 line")
    if raw.startswith(b">>graph6<<"):
        raw = raw[len(b">>graph6<<"):]
    if raw.startswith(b">>sparse6<<") or raw.startswith(b":"):
        raise ValueError("sparse6 is not supported; provide graph6")
    n, offset = _decode_order(raw)
    needed_bits = n * (n - 1) // 2
    needed_chars = (needed_bits + 5) // 6
    payload = raw[offset:]
    if len(payload) != needed_chars:
        raise ValueError(
            f"wrong graph6 payload length for n={n}: "
            f"expected {needed_chars}, received {len(payload)}"
        )
    bits: list[int] = []
    for char in payload:
        value = char - 63
        if not 0 <= value < 64:
            raise ValueError("invalid graph6 character")
        bits.extend((value >> shift) & 1 for shift in range(5, -1, -1))
    bits = bits[:needed_bits]

    adj = [0] * n
    k = 0
    # graph6 orders pairs by increasing larger endpoint:
    # (0,1), (0,2),(1,2), (0,3),(1,3),(2,3), ...
    for j in range(1, n):
        for i in range(j):
            if bits[k]:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
            k += 1
    return Graph(n=n, adj=tuple(adj), graph6=line.strip())


def is_connected(g: Graph) -> bool:
    if g.n == 0:
        return False
    seen = 1
    frontier = 1
    while frontier:
        vbit = frontier & -frontier
        frontier ^= vbit
        v = vbit.bit_length() - 1
        new = g.adj[v] & ~seen
        seen |= new
        frontier |= new
    return seen == (1 << g.n) - 1


def is_cubic(g: Graph) -> bool:
    return all(mask.bit_count() == 3 for mask in g.adj)


def is_twin_free(g: Graph) -> bool:
    closed = tuple(g.adj[v] | (1 << v) for v in range(g.n))
    for u in range(g.n):
        for v in range(u + 1, g.n):
            if g.adj[u] == g.adj[v] or closed[u] == closed[v]:
                return False
    return True


def is_locating_dominating(g: Graph, dmask: int) -> bool:
    """Check domination and pairwise distinct open-neighbourhood signatures."""
    outside = ((1 << g.n) - 1) ^ dmask
    signatures: set[int] = set()
    while outside:
        bit = outside & -outside
        outside ^= bit
        v = bit.bit_length() - 1
        signature = g.adj[v] & dmask
        if signature == 0 or signature in signatures:
            return False
        signatures.add(signature)
    return True


def exact_gamma_ld(g: Graph) -> tuple[int, int, list[int]]:
    """Return (minimum size, number of subsets tested, one witness)."""
    all_vertices = (1 << g.n) - 1
    tested = 0
    vertices = range(g.n)
    for size in range(g.n + 1):
        for chosen in itertools.combinations(vertices, size):
            tested += 1
            dmask = 0
            for v in chosen:
                dmask |= 1 << v
            if is_locating_dominating(g, dmask):
                return size, tested, list(chosen)
    raise RuntimeError("V(G) itself must be a locating-dominating set")


def analyze(g: Graph) -> dict:
    gamma, tested, witness = exact_gamma_ld(g)
    return {
        "n": g.n,
        "m": g.edge_count,
        "graph6": g.graph6,
        "connected": is_connected(g),
        "cubic": is_cubic(g),
        "twin_free": is_twin_free(g),
        "gamma_LD": gamma,
        "half_order_deficit": g.n // 2 - gamma,
        "minimum_witness_zero_based": witness,
        "subsets_tested": tested,
    }


def read_records(lines: Iterable[str]) -> Iterable[str]:
    for line in lines:
        item = line.strip()
        if item and not item.startswith("#") and item != ">>graph6<<":
            yield item


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--stdin", action="store_true", help="read one graph6 record per stdin line")
    group.add_argument("--file", help="read graph6 records from a file")
    parser.add_argument("--expected-count", type=int, default=None,
                        help="fail unless this many input graphs are validated")
    parser.add_argument("--require-connected-cubic", action="store_true",
                        help="fail if any input is not connected and cubic")
    parser.add_argument("--twin-free-only", action="store_true",
                        help="only emit records for twin-free graphs")
    args = parser.parse_args()

    stream = sys.stdin if args.stdin else open(args.file, "r", encoding="ascii")
    count = 0
    twin_free_count = 0
    tight_count = 0
    try:
        for line_number, record in enumerate(read_records(stream), start=1):
            try:
                g = parse_graph6(record)
                connected = is_connected(g)
                cubic = is_cubic(g)
                if args.require_connected_cubic and not (connected and cubic):
                    raise ValueError(f"record {line_number} is not connected cubic")
                result = analyze(g)
                count += 1
                if result["twin_free"]:
                    twin_free_count += 1
                    if result["gamma_LD"] * 2 == result["n"]:
                        tight_count += 1
                if not args.twin_free_only or result["twin_free"]:
                    print(json.dumps(result, sort_keys=True))
            except Exception as exc:
                print(f"ERROR at input record {line_number}: {exc}", file=sys.stderr)
                return 2
    finally:
        if stream is not sys.stdin:
            stream.close()

    summary = {
        "input_graphs": count,
        "twin_free_graphs": twin_free_count,
        "tight_twin_free_graphs": tight_count,
        "expected_count": args.expected_count,
        "count_matches_expected": (
            None if args.expected_count is None else count == args.expected_count
        ),
    }
    print(json.dumps({"summary": summary}, sort_keys=True), file=sys.stderr)
    if args.expected_count is not None and count != args.expected_count:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Exhaustively test endpoint orientations of sampled core perfect matchings.

Case C consists of connected, twin-free, triangle-free two-terminal graphs
with adjacent degree-2 terminals s,t, at least one 4-cycle, and no 4-cycle
containing s or t.

Let a be the other neighbour of s and b the other neighbour of t. If the
core H-{s,t} has a perfect matching M, select a,b and exactly one endpoint
of each edge of M. The resulting set has size n/2-1.

For each sampled perfect matching, this script exhaustively enumerates every
endpoint orientation consistent with selecting both a and b, and checks the
locating-dominating property directly. This avoids an earlier, overly strong
2-SAT encoding which incorrectly rejected some valid orientations: a 4-cycle
with two opposite matching edges does not automatically create a signature
collision, because the third neighbours can distinguish the two signatures.

A failed search over sampled perfect matchings is not a counterexample to the
bound or to the existence of another suitable matching.
"""

from __future__ import annotations

import argparse
import itertools
import json
import random
from collections import Counter
from pathlib import Path
from typing import Iterable

import networkx as nx


def has_twins(G: nx.Graph) -> bool:
    vertices = sorted(G.nodes())
    for u, v in itertools.combinations(vertices, 2):
        if set(G.neighbors(u)) == set(G.neighbors(v)):
            return True
        if set(G.neighbors(u)) | {u} == set(G.neighbors(v)) | {v}:
            return True
    return False


def has_triangle(G: nx.Graph) -> bool:
    for u, v in G.edges():
        if set(G.neighbors(u)) & set(G.neighbors(v)):
            return True
    return False


def canonical_cycle(cycle: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    variants = []
    for seq in (cycle, tuple(reversed(cycle))):
        for i in range(4):
            variants.append(seq[i:] + seq[:i])
    return min(variants)


def four_cycles(G: nx.Graph) -> list[tuple[int, int, int, int]]:
    """Enumerate simple 4-cycles, including those with chords, once each."""
    adj = {v: set(G.neighbors(v)) for v in G.nodes()}
    cycles: set[tuple[int, int, int, int]] = set()
    vertices = sorted(G.nodes())
    for u, v in itertools.combinations(vertices, 2):
        common = sorted(adj[u] & adj[v])
        for x, y in itertools.combinations(common, 2):
            cycles.add(canonical_cycle((u, x, v, y)))
    return sorted(cycles)


def is_ld_set(G: nx.Graph, D: set[int]) -> bool:
    signatures: set[frozenset[int]] = set()
    for v in G.nodes():
        if v in D:
            continue
        sig = frozenset(set(G.neighbors(v)) & D)
        if not sig or sig in signatures:
            return False
        signatures.add(sig)
    return True


def matching_key(matching: Iterable[tuple[int, int]]) -> tuple[tuple[int, int], ...]:
    return tuple(sorted(tuple(sorted(edge)) for edge in matching))


def try_orientation(
    H: nx.Graph,
    matching: tuple[tuple[int, int], ...],
    terminal_neighbours: tuple[int, int],
):
    """Exhaustively search all orientations of one matching.

    Exactly one endpoint of each matching edge is selected. The two
    terminal-neighbours a,b are forced into the set, so their two matching
    variables are fixed and only the remaining variables are enumerated.
    Every candidate is checked using the exact LD predicate.
    """
    edges = tuple(sorted(tuple(sorted(edge)) for edge in matching))
    edge_id: dict[int, int] = {}
    for i, (u, v) in enumerate(edges):
        edge_id[u] = i
        edge_id[v] = i

    forced: dict[int, int] = {}
    for vertex in terminal_neighbours:
        var = edge_id[vertex]
        value = 0 if edges[var][0] == vertex else 1
        if var in forced and forced[var] != value:
            return False, None, 0
        forced[var] = value

    free_vars = [i for i in range(len(edges)) if i not in forced]
    checked = 0
    for choices in itertools.product((0, 1), repeat=len(free_vars)):
        assignment = dict(forced)
        assignment.update(zip(free_vars, choices))
        selected = {
            edges[i][assignment[i]]
            for i in range(len(edges))
        }
        checked += 1
        if (
            len(selected) == H.number_of_nodes() // 2 - 1
            and is_ld_set(H, selected)
        ):
            return True, sorted(selected), checked
    return False, None, checked


def random_perfect_matching(
    core: nx.Graph,
    seed: int,
):
    rng = random.Random(seed)
    weighted = nx.Graph()
    weighted.add_nodes_from(core.nodes())
    for u, v in core.edges():
        weighted.add_edge(u, v, weight=rng.randrange(1, 2**31))
    matching = nx.max_weight_matching(weighted, maxcardinality=True, weight="weight")
    if len(matching) * 2 != core.number_of_nodes():
        return None
    return matching_key(matching)


def all_perfect_matchings(G: nx.Graph):
    """Yield every perfect matching of G exactly once.

    The recursion always pairs the least remaining vertex with one of its
    remaining neighbours. A maximum-cardinality matching check prunes a
    remainder as soon as it is known to have no perfect matching.
    """
    initial = frozenset(G.nodes())

    def recurse(remaining: frozenset[int]):
        if not remaining:
            yield ()
            return
        v = min(remaining)
        neighbours = sorted(set(G.neighbors(v)) & remaining)
        for w in neighbours:
            next_remaining = remaining - {v, w}
            if next_remaining:
                subgraph = G.subgraph(next_remaining)
                bound = nx.max_weight_matching(subgraph, maxcardinality=True)
                if 2 * len(bound) != len(next_remaining):
                    continue
            for rest in recurse(next_remaining):
                yield matching_key(((v, w),) + rest)

    yield from recurse(initial)


def analyse_case_c(H: nx.Graph, graph6: str, trials: int, exhaustive_matchings: bool = False):
    n = H.number_of_nodes()
    degrees = dict(H.degree())
    terminals = tuple(sorted(v for v, d in degrees.items() if d == 2))
    s, t = terminals
    if not H.has_edge(s, t):
        return None
    a = next(v for v in H.neighbors(s) if v != t)
    b = next(v for v in H.neighbors(t) if v != s)
    if a == b:
        return None
    # If a-b is an edge, s-t-a-b-s is a 4-cycle containing both terminals,
    # which belongs to Case B, not the terminal-avoiding Case C.
    if H.has_edge(a, b):
        return None

    core = H.copy()
    core.remove_nodes_from(terminals)
    cycles = four_cycles(core)
    if not cycles:
        return None
    # Case C: no 4-cycle of H contains either degree-2 terminal. For
    # adjacent terminals this is equivalent to the core containing all C4s.
    matching0 = nx.max_weight_matching(core, maxcardinality=True)
    core_has_pm = len(matching0) * 2 == core.number_of_nodes()

    reduced = core.copy()
    reduced.remove_nodes_from((a, b))
    reduced_matching = nx.max_weight_matching(reduced, maxcardinality=True)
    core_minus_ab_has_pm = len(reduced_matching) * 2 == reduced.number_of_nodes()

    result = {
        "order": n,
        "graph6": graph6,
        "terminals": [s, t],
        "terminal_neighbours": [a, b],
        "four_cycle_count": len(cycles),
        "core_has_perfect_matching": core_has_pm,
        "core_minus_terminal_neighbours_has_perfect_matching": core_minus_ab_has_pm,
        "core_pm_matching_trials": 0,
        "all_perfect_matchings_exhausted": False,
        "orientation_satisfiable": False,
        "direct_ld_verification": False,
        "orientation_assignments_checked": 0,
        "matching_examples_tried": [],
    }

    if not core_has_pm:
        return result

    base = matching_key(matching0)
    matching_candidates = [base]
    seed = sum((i + 1) * ord(ch) for i, ch in enumerate(graph6))
    seen = {base}
    for attempt in range(trials - 1):
        candidate = random_perfect_matching(core, seed + attempt + 1)
        if candidate is not None and candidate not in seen:
            seen.add(candidate)
            matching_candidates.append(candidate)

    def test_matching(matching):
        result["core_pm_matching_trials"] += 1
        sat, selected, orientations_checked = try_orientation(
            H, matching, (a, b)
        )
        result["orientation_assignments_checked"] += orientations_checked
        if len(result["matching_examples_tried"]) < 5:
            result["matching_examples_tried"].append({
                "matching": [list(edge) for edge in matching],
                "satisfiable": sat,
                "selected_set": selected if sat else None,
                "orientations_checked": orientations_checked,
            })
        if sat:
            result["orientation_satisfiable"] = True
            result["direct_ld_verification"] = True
            return True
        return False

    for matching in matching_candidates:
        if test_matching(matching):
            return result

    if exhaustive_matchings:
        # Enumerate all perfect matchings, skipping those already tested.
        # This fallback is reached only when the sampled matchings failed.
        for matching in all_perfect_matchings(core):
            if matching in seen:
                continue
            seen.add(matching)
            if test_matching(matching):
                return result
        result["all_perfect_matchings_exhausted"] = True

    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", nargs="+", required=True, type=Path)
    parser.add_argument("--matching-trials", type=int, default=4)
    parser.add_argument(
        "--exhaustive-matchings",
        action="store_true",
        help="after sampled matchings fail, enumerate every remaining core perfect matching",
    )
    parser.add_argument("--examples-per-class", type=int, default=5)
    args = parser.parse_args()
    if args.matching_trials < 1:
        parser.error("--matching-trials must be at least 1")

    totals: Counter[str] = Counter()
    per_order: dict[str, Counter[str]] = {}
    examples: dict[str, list[dict[str, object]]] = {}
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
                totals["geng_records_read"] += 1
                H = nx.from_graph6_bytes(graph6.encode("ascii"))
                n = H.number_of_nodes()
                oc = per_order.setdefault(str(n), Counter())
                oc["geng_records_read"] += 1
                if n < 10 or n % 2 or not nx.is_connected(H):
                    continue
                degrees = dict(H.degree())
                if sorted(degrees.values()) != [2, 2] + [3] * (n - 2):
                    continue
                totals["exact_two_terminal_degree_sequence"] += 1
                oc["exact_two_terminal_degree_sequence"] += 1
                if has_twins(H):
                    totals["graphs_with_twins"] += 1
                    oc["graphs_with_twins"] += 1
                    continue
                totals["twin_free"] += 1
                oc["twin_free"] += 1
                if has_triangle(H):
                    totals["contains_triangle"] += 1
                    oc["contains_triangle"] += 1
                    continue
                totals["triangle_free"] += 1
                oc["triangle_free"] += 1
                terminals = tuple(sorted(v for v, d in degrees.items() if d == 2))
                s, t = terminals
                if not H.has_edge(s, t):
                    totals["nonadjacent_terminals"] += 1
                    oc["nonadjacent_terminals"] += 1
                    continue
                totals["adjacent_terminals"] += 1
                oc["adjacent_terminals"] += 1
                result = analyse_case_c(
                    H, graph6, args.matching_trials, args.exhaustive_matchings
                )
                if result is None:
                    continue
                totals["case_c_graphs"] += 1
                oc["case_c_graphs"] += 1
                if result["core_has_perfect_matching"]:
                    totals["core_has_perfect_matching"] += 1
                    oc["core_has_perfect_matching"] += 1
                if result["core_minus_terminal_neighbours_has_perfect_matching"]:
                    totals["core_minus_terminal_neighbours_has_perfect_matching"] += 1
                    oc["core_minus_terminal_neighbours_has_perfect_matching"] += 1
                if result["orientation_satisfiable"]:
                    totals["orientation_satisfiable"] += 1
                    oc["orientation_satisfiable"] += 1
                else:
                    category = (
                        "core_no_perfect_matching"
                        if not result["core_has_perfect_matching"]
                        else "no_satisfying_orientation_found"
                    )
                    if len(examples.setdefault(category, [])) < args.examples_per_class:
                        examples[category].append(result)
                print(json.dumps({"record_type": "case_c_profile", **result}, sort_keys=True))

    for key in (
        "core_has_perfect_matching",
        "core_minus_terminal_neighbours_has_perfect_matching",
        "orientation_satisfiable",
        "case_c_graphs",
    ):
        totals.setdefault(key, 0)
        for order_counts in per_order.values():
            order_counts.setdefault(key, 0)

    print(json.dumps({
        "record_type": "summary",
        "counts": dict(sorted(totals.items())),
        "per_order_counts": {
            order: dict(sorted(counter.items()))
            for order, counter in sorted(per_order.items(), key=lambda item: int(item[0]))
        },
        "matching_trials_per_graph_max": args.matching_trials,
        "exhaustive_matching_fallback": args.exhaustive_matchings,
        "examples": examples,
        "orientation_method": (
            "exhaustive endpoint orientations for each tested perfect matching; "
            "optionally exhaust all perfect matchings after sampled failures"
        ),
        "interpretation": (
            "An orientation_satisfiable result is accompanied by a directly verified "
            "locating-dominating set of size n/2-1. All orientations consistent with "
            "selecting the two terminal-neighbours are checked for each tested matching. "
            "When exhaustive_matching_fallback is enabled, a negative result means every "
            "core perfect matching was tested for this particular construction."
        ),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

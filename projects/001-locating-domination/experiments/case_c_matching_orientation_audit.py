#!/usr/bin/env python3
"""Test a matching-orientation 2-SAT construction on adjacent-terminal Case C.

Case C consists of connected, twin-free, triangle-free two-terminal graphs
with adjacent degree-2 terminals s,t, at least one 4-cycle, and no 4-cycle
containing s or t.

Let a be the other neighbour of s and b the other neighbour of t. If the
core H-{s,t} has a perfect matching M, we try to select a,b and exactly one
endpoint of each edge of M. The resulting set has size n/2-1.

For a fixed perfect matching:
- a 4-cycle whose two opposite cycle-edges lie in M creates a collision
  exactly when the selected endpoints are opposite on that cycle. These
  forbidden endpoint choices become 2-SAT clauses.
- The terminal s has signature {a}; to prevent its matching mate from
  having the same signature, at least one of that mate's other two
  neighbours must be selected. The same condition is imposed at b.

A satisfying 2-SAT assignment is materialized as a vertex set and checked
directly by the locating-dominating predicate. This is a construction
diagnostic, not an all-orders theorem. A failure to find a satisfying
orientation for sampled matchings is not a counterexample to the desired
bound; other matchings or other constructions may work.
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


def literal_node(lit: tuple[int, int]) -> int:
    var, value = lit
    return 2 * var + value


def solve_2sat(num_vars: int, clauses: list[tuple[tuple[int, int], tuple[int, int]]]):
    """Return one satisfying Boolean assignment, or None if unsatisfiable.

    A literal (i, 1) means variable i is true; (i, 0) means it is false.
    """
    size = 2 * num_vars
    graph = [[] for _ in range(size)]
    reverse = [[] for _ in range(size)]

    def add_implication(u: int, v: int) -> None:
        graph[u].append(v)
        reverse[v].append(u)

    for left, right in clauses:
        nl = literal_node((left[0], 1 - left[1]))
        nr = literal_node((right[0], 1 - right[1]))
        lnode = literal_node(left)
        rnode = literal_node(right)
        add_implication(nl, rnode)
        add_implication(nr, lnode)

    seen = [False] * size
    order: list[int] = []

    def dfs1(v: int) -> None:
        seen[v] = True
        for w in graph[v]:
            if not seen[w]:
                dfs1(w)
        order.append(v)

    for v in range(size):
        if not seen[v]:
            dfs1(v)

    component = [-1] * size

    def dfs2(v: int, comp_id: int) -> None:
        component[v] = comp_id
        for w in reverse[v]:
            if component[w] == -1:
                dfs2(w, comp_id)

    comp_id = 0
    for v in reversed(order):
        if component[v] == -1:
            dfs2(v, comp_id)
            comp_id += 1

    assignment = []
    for var in range(num_vars):
        false_node = 2 * var
        true_node = false_node + 1
        if component[false_node] == component[true_node]:
            return None
        assignment.append(component[true_node] > component[false_node])
    return assignment


def matching_key(matching: Iterable[tuple[int, int]]) -> tuple[tuple[int, int], ...]:
    return tuple(sorted(tuple(sorted(edge)) for edge in matching))


def make_orientation_formula(
    core: nx.Graph,
    matching: tuple[tuple[int, int], ...],
    terminals: tuple[int, int],
    terminal_neighbours: tuple[int, int],
    cycles: list[tuple[int, int, int, int]],
):
    """Build a 2-SAT formula for a locating-dominating orientation."""
    edges = tuple(sorted(tuple(sorted(edge)) for edge in matching))
    edge_id = {edge: i for i, edge in enumerate(edges)}
    vertex_edge: dict[int, int] = {}
    for i, (u, v) in enumerate(edges):
        vertex_edge[u] = i
        vertex_edge[v] = i

    def selected_literal(vertex: int) -> tuple[int, int]:
        var = vertex_edge[vertex]
        # Boolean 0 selects the smaller endpoint; Boolean 1 selects larger.
        return (var, 0 if edges[var][0] == vertex else 1)

    clauses: list[tuple[tuple[int, int], tuple[int, int]]] = []

    def add_clause(left: tuple[int, int], right: tuple[int, int]) -> None:
        clauses.append((left, right))

    # Both non-terminal neighbours of s and t must be selected, so the
    # terminal signatures are the distinct singletons {a} and {b}.
    a, b = terminal_neighbours
    add_clause(selected_literal(a), selected_literal(a))
    add_clause(selected_literal(b), selected_literal(b))

    # If a is selected, its matching mate x is outside. To avoid x having
    # signature {a}, at least one of x's other two neighbours must be selected.
    for terminal_neighbour in (a, b):
        mate_edge = edges[vertex_edge[terminal_neighbour]]
        mate = mate_edge[1] if mate_edge[0] == terminal_neighbour else mate_edge[0]
        other = sorted(set(core.neighbors(mate)) - {terminal_neighbour})
        if len(other) != 2:
            raise AssertionError("The matching mate must have two other core neighbours")
        add_clause(selected_literal(other[0]), selected_literal(other[1]))

    # Every duplicate signature among ordinary matched-outside vertices
    # would produce a C4 whose two opposite cycle edges are matching edges.
    c4_constraints = 0
    for cycle in cycles:
        cycle_edges = {
            tuple(sorted((cycle[i], cycle[(i + 1) % 4])))
            for i in range(4)
        }
        matching_edges_on_cycle = sorted(edge_id[e] for e in cycle_edges if e in edge_id)
        if len(matching_edges_on_cycle) != 2:
            continue
        i, j = matching_edges_on_cycle
        e1, e2 = edges[i], edges[j]
        for value1, value2 in itertools.product((0, 1), repeat=2):
            p = e1[0] if value1 == 0 else e1[1]
            q = e2[0] if value2 == 0 else e2[1]
            positions = {v: k for k, v in enumerate(cycle)}
            distance = (positions[p] - positions[q]) % 4
            if distance == 2:
                # Forbid x_i=value1 and x_j=value2.
                add_clause((i, 1 - value1), (j, 1 - value2))
                c4_constraints += 1

    return edges, clauses, c4_constraints


def try_orientation(
    H: nx.Graph,
    core: nx.Graph,
    matching: tuple[tuple[int, int], ...],
    terminals: tuple[int, int],
    terminal_neighbours: tuple[int, int],
    cycles: list[tuple[int, int, int, int]],
):
    edges, clauses, c4_constraints = make_orientation_formula(
        core, matching, terminals, terminal_neighbours, cycles
    )
    assignment = solve_2sat(len(edges), clauses)
    if assignment is None:
        return False, None, len(clauses), c4_constraints

    selected = set()
    for i, (u, v) in enumerate(edges):
        selected.add(u if not assignment[i] else v)
    valid = len(selected) == H.number_of_nodes() // 2 - 1 and is_ld_set(H, selected)
    if not valid:
        return False, sorted(selected), len(clauses), c4_constraints
    return True, sorted(selected), len(clauses), c4_constraints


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


def analyse_case_c(H: nx.Graph, graph6: str, trials: int):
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
        "orientation_satisfiable": False,
        "direct_ld_verification": False,
        "orientation_clause_count": None,
        "c4_orientation_constraints": None,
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

    result["core_pm_matching_trials"] = len(matching_candidates)
    for matching in matching_candidates:
        sat, selected, clause_count, c4_constraints = try_orientation(
            H, core, matching, terminals, (a, b), cycles
        )
        result["matching_examples_tried"].append({
            "matching": [list(edge) for edge in matching],
            "satisfiable": sat,
            "selected_set": selected if sat else None,
            "clause_count": clause_count,
            "c4_orientation_constraints": c4_constraints,
        })
        if sat:
            result["orientation_satisfiable"] = True
            result["direct_ld_verification"] = True
            result["orientation_clause_count"] = clause_count
            result["c4_orientation_constraints"] = c4_constraints
            return result
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", nargs="+", required=True, type=Path)
    parser.add_argument("--matching-trials", type=int, default=4)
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
                result = analyse_case_c(H, graph6, args.matching_trials)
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
        "examples": examples,
        "interpretation": (
            "An orientation_satisfiable result is accompanied by a directly verified "
            "locating-dominating set of size n/2-1. Failure within the sampled "
            "perfect matchings is not a counterexample to the bound or to the existence "
            "of another suitable matching."
        ),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

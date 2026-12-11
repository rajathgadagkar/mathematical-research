#!/usr/bin/env python3
"""Exhaustive audit of boundary states in tight two-terminal subcubic graphs.

Input graph6 files should be generated, for example, with:
    geng -cq -d2 -D3 8 > /tmp/two-terminal-8.g6

The program filters to connected graphs with exactly two degree-2 vertices
and all other vertices degree 3, then retains twin-free graphs that are
tight at |V|/2. It uses the published n/2 upper bound and tests only for an
LD-set of size n/2-1; by monotonicity, this suffices to decide strictness.
For tight graphs it then enumerates all minimum sets of size n/2.

For each tight graph it tests:
  R_i: a minimum LD-set can contain terminal i but neither terminal j,
       and deleting i leaves a side-admissible set of size n/2-1 when the
       external mate of i is selected;
  P: a set S of size n/2-1 avoiding both terminals is side-admissible when
     both external mates are selected, and both terminals have nonempty
     local signatures into S;
  Q: some minimum LD-set contains both terminals.

P and Q together give a rigorous one-unit-saving composition lemma, recorded
in proofs/tight-two-terminal-component-gluing.md.

Run from the repository root:
  .venv/bin/python projects/001-locating-domination/experiments/terminal_removal_audit.py \
    --files /tmp/two-terminal-4.g6 /tmp/two-terminal-6.g6 /tmp/two-terminal-8.g6 \
            /tmp/two-terminal-10.g6 /tmp/two-terminal-12.g6 \
    > projects/001-locating-domination/experiments/results/terminal-removal-audit.jsonl

Requires NetworkX. This is exhaustive for the supplied graph6 files only.
"""

from __future__ import annotations

import argparse
import itertools
import json
from collections import Counter
from pathlib import Path
from typing import Any

import networkx as nx


def has_twins(adj: tuple[int, ...], n: int) -> tuple[bool, bool]:
    """Return (has_open_twins, has_closed_twins)."""
    open_twins = False
    closed_twins = False
    for u, v in itertools.combinations(range(n), 2):
        if adj[u] == adj[v]:
            open_twins = True
        if (adj[u] | (1 << u)) == (adj[v] | (1 << v)):
            closed_twins = True
    return open_twins, closed_twins


def is_ld_mask(adj: tuple[int, ...], selected: int, n: int) -> bool:
    """Exact locating-domination test using integer neighbourhood masks."""
    seen: set[int] = set()
    for v in range(n):
        if selected & (1 << v):
            continue
        signature = adj[v] & selected
        if signature == 0 or signature in seen:
            return False
        seen.add(signature)
    return True


def ld_masks_of_size(adj: tuple[int, ...], n: int, size: int,
                     stop_after_first: bool = False) -> list[int]:
    """Return LD sets of one prescribed size as integer bitmasks."""
    solutions: list[int] = []
    for chosen in itertools.combinations(range(n), size):
        mask = 0
        for v in chosen:
            mask |= 1 << v
        if is_ld_mask(adj, mask, n):
            solutions.append(mask)
            if stop_after_first:
                return solutions
    return solutions


def tight_minimum_ld_masks(adj: tuple[int, ...], n: int) -> list[int]:
    """Enumerate all minimum sets after proving no set of size n/2-1 exists.

    We use the published upper bound gamma_LD(H) <= n/2 for twin-free
    subcubic graphs without isolated vertices. Locating-domination is
    monotone under adding selected vertices: every old signature remains
    distinguishable after restriction to the old selected set. Therefore,
    if any LD-set of size below n/2 exists, one also exists at size n/2-1.
    If none exists, the published upper bound forces gamma_LD(H)=n/2.
    """
    threshold = n // 2 - 1
    if ld_masks_of_size(adj, n, threshold, stop_after_first=True):
        return []
    minimum_sets = ld_masks_of_size(adj, n, n // 2)
    if not minimum_sets:
        raise AssertionError(
            "No LD-set of size n/2-1 found, but the published n/2 upper bound "
            "requires an LD-set of size n/2"
        )
    return minimum_sets


def side_admissible(
    adj: tuple[int, ...],
    selected: int,
    terminals: tuple[int, int],
    external_mask: int,
    n: int,
) -> bool:
    """Check local signatures after adding selected opposite terminals.

    External mates are represented by two fresh bits n and n+1, distinct from
    all vertices in this component. Bit i is added only to terminal i.
    """
    seen: set[int] = set()
    for v in range(n):
        if selected & (1 << v):
            continue
        signature = adj[v] & selected
        if v == terminals[0] and external_mask & 1:
            signature |= 1 << n
        if v == terminals[1] and external_mask & 2:
            signature |= 1 << (n + 1)
        if signature == 0 or signature in seen:
            return False
        seen.add(signature)
    return True


def terminal_empty_mask(adj: tuple[int, ...], selected: int,
                        terminals: tuple[int, int]) -> int:
    """Bits for terminals with empty local signature before external mates."""
    return sum(
        1 << i
        for i, terminal in enumerate(terminals)
        if (adj[terminal] & selected) == 0
    )


def singleton_witness_mask(
    adj: tuple[int, ...],
    selected: int,
    terminals: tuple[int, int],
    n: int,
) -> int:
    """For selected terminals, mark an internal vertex with signature {t_i}."""
    terminal_set = set(terminals)
    result = 0
    for i, terminal in enumerate(terminals):
        if not (selected & (1 << terminal)):
            continue
        target = 1 << terminal
        for v in range(n):
            if v in terminal_set or selected & (1 << v):
                continue
            if (adj[v] & selected) == target:
                result |= 1 << i
                break
    return result


def analyze_graph(graph: nx.Graph, graph6: str) -> dict[str, Any] | None:
    n = graph.number_of_nodes()
    if n < 4 or n % 2:
        return None
    if not nx.is_connected(graph):
        return None

    degrees = tuple(dict(graph.degree()).get(v, 0) for v in range(n))
    if sorted(degrees) != [2, 2] + [3] * (n - 2):
        return None

    adj = tuple(
        sum(1 << u for u in graph.neighbors(v))
        for v in range(n)
    )
    open_twins, closed_twins = has_twins(adj, n)
    if open_twins or closed_twins:
        return {
            "graph6": graph6,
            "order": n,
            "twin_free": False,
            "open_twins": open_twins,
            "closed_twins": closed_twins,
        }

    terminals = tuple(v for v in range(n) if degrees[v] == 2)
    if len(terminals) != 2:
        raise AssertionError("degree-sequence filter must identify two terminals")

    # For twin-free subcubic H without isolated vertices, the published
    # theorem gives gamma_LD(H) <= n/2. If there were a smaller LD-set,
    # monotonicity would extend it to size n/2-1. Thus a single exact-size
    # search decides whether H is strict or tight at half-order.
    threshold_sets = ld_masks_of_size(adj, n, n // 2 - 1, stop_after_first=True)
    if threshold_sets:
        return {
            "graph6": graph6,
            "order": n,
            "terminals": list(terminals),
            "terminals_adjacent": bool(adj[terminals[0]] & (1 << terminals[1])),
            "twin_free": True,
            "tight_at_half": False,
            "has_ld_set_of_size_n_over_2_minus_1": True,
        }

    minimum_sets = ld_masks_of_size(adj, n, n // 2)
    if not minimum_sets:
        raise AssertionError(
            "Published n/2 upper bound was violated: no LD-set of size n/2"
        )
    gamma = n // 2
    base: dict[str, Any] = {
        "graph6": graph6,
        "order": n,
        "terminals": list(terminals),
        "terminals_adjacent": bool(adj[terminals[0]] & (1 << terminals[1])),
        "twin_free": True,
        "gamma_LD": gamma,
        "tight_at_half": True,
    }

    minimum_set_lookup = set(minimum_sets)
    min_terminal_distribution = Counter(
        sum(1 << i for i, t in enumerate(terminals) if D & (1 << t))
        for D in minimum_sets
    )

    internal_vertices = [v for v in range(n) if v not in terminals]
    candidate_size = gamma - 1
    removal_counts = [0, 0]
    removal_examples: list[list[list[int]]] = [[], []]
    cheap_mask3_count = 0
    robust_mask3_count = 0
    empty_mask_histogram: Counter[int] = Counter()

    for chosen in itertools.combinations(internal_vertices, candidate_size):
        S = 0
        for v in chosen:
            S |= 1 << v
        empty_mask = terminal_empty_mask(adj, S, terminals)

        if side_admissible(adj, S, terminals, 3, n):
            cheap_mask3_count += 1
            empty_mask_histogram[empty_mask] += 1
            if empty_mask == 0:
                robust_mask3_count += 1

        for i, terminal in enumerate(terminals):
            candidate_minimum_set = S | (1 << terminal)
            if candidate_minimum_set not in minimum_set_lookup:
                continue
            if side_admissible(adj, S, terminals, 1 << i, n):
                removal_counts[i] += 1
                if len(removal_examples[i]) < 5:
                    removal_examples[i].append(list(chosen))

    both_terminal_minimum_sets = [
        D for D in minimum_sets
        if (D & (1 << terminals[0])) and (D & (1 << terminals[1]))
    ]
    both_terminal_witness_histogram = Counter(
        singleton_witness_mask(adj, D, terminals, n)
        for D in both_terminal_minimum_sets
    )

    return {
        **base,
        "minimum_set_count": len(minimum_sets),
        "minimum_terminal_selection_histogram": {
            str(k): v for k, v in sorted(min_terminal_distribution.items())
        },
        "terminal_removal_candidate_counts": {
            str(i): removal_counts[i] for i in range(2)
        },
        "terminal_removal_examples": {
            str(i): removal_examples[i] for i in range(2)
        },
        "terminal_removal_property": all(c > 0 for c in removal_counts),
        "cheap_external_mask_3_count": cheap_mask3_count,
        "robust_cheap_external_mask_3_count": robust_mask3_count,
        "cheap_external_mask_3_empty_terminal_histogram": {
            str(k): v for k, v in sorted(empty_mask_histogram.items())
        },
        "robust_cheap_boundary_state_property": robust_mask3_count > 0,
        "minimum_sets_containing_both_terminals": len(both_terminal_minimum_sets),
        "both_terminal_minimum_property": bool(both_terminal_minimum_sets),
        "both_terminal_singleton_witness_histogram": {
            str(k): v for k, v in sorted(both_terminal_witness_histogram.items())
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", nargs="+", type=Path, required=True,
                        help="graph6 streams generated by geng -cq -d2 -D3 n")
    args = parser.parse_args()

    counters: Counter[str] = Counter()
    per_order: dict[str, Counter[str]] = {}
    tight_profiles: list[dict[str, Any]] = []
    failure_examples: dict[str, list[str]] = {
        "terminal_removal": [],
        "robust_cheap_boundary": [],
        "both_terminal_minimum": [],
    }
    all_graph6_seen: set[str] = set()

    for path in args.files:
        if not path.exists():
            raise FileNotFoundError(path)
        for raw_line in path.read_text(encoding="ascii").splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith(">>graph6<<"):
                line = line[len(">>graph6<<"):]
            if line in all_graph6_seen:
                counters["duplicate_graph6_records"] += 1
                continue
            all_graph6_seen.add(line)
            counters["geng_records_read"] += 1

            graph = nx.from_graph6_bytes(line.encode("ascii"))
            n = graph.number_of_nodes()
            order_counts = per_order.setdefault(str(n), Counter())
            order_counts["geng_records_read"] += 1
            if n % 2 or n < 4 or not nx.is_connected(graph):
                continue
            degrees = sorted(dict(graph.degree()).values())
            if degrees != [2, 2] + [3] * (n - 2):
                continue
            counters["exact_two_terminal_degree_sequence"] += 1
            order_counts["exact_two_terminal_degree_sequence"] += 1

            profile = analyze_graph(graph, line)
            if profile is None:
                continue
            if not profile["twin_free"]:
                counters["graphs_with_twins"] += 1
                order_counts["graphs_with_twins"] += 1
                continue

            counters["twin_free_two_terminal_graphs"] += 1
            order_counts["twin_free_two_terminal_graphs"] += 1
            if not profile["tight_at_half"]:
                counters["non_tight_twin_free_graphs"] += 1
                order_counts["non_tight_twin_free_graphs"] += 1
                continue

            counters["tight_twin_free_graphs"] += 1
            order_counts["tight_twin_free_graphs"] += 1
            tight_profiles.append(profile)

            if not profile["terminal_removal_property"]:
                counters["terminal_removal_failures"] += 1
                order_counts["terminal_removal_failures"] += 1
                if len(failure_examples["terminal_removal"]) < 20:
                    failure_examples["terminal_removal"].append(line)
            if not profile["robust_cheap_boundary_state_property"]:
                counters["robust_cheap_boundary_failures"] += 1
                order_counts["robust_cheap_boundary_failures"] += 1
                if len(failure_examples["robust_cheap_boundary"]) < 20:
                    failure_examples["robust_cheap_boundary"].append(line)
            if not profile["both_terminal_minimum_property"]:
                counters["both_terminal_minimum_failures"] += 1
                order_counts["both_terminal_minimum_failures"] += 1
                if len(failure_examples["both_terminal_minimum"]) < 20:
                    failure_examples["both_terminal_minimum"].append(line)

            print(json.dumps({"record_type": "tight_component", **profile},
                             sort_keys=True))

    cheap_profiles = [
        p for p in tight_profiles if p["robust_cheap_boundary_state_property"]
    ]
    large_profiles = [
        p for p in tight_profiles if p["both_terminal_minimum_property"]
    ]
    pair_count = len(cheap_profiles) * len(large_profiles)
    print(json.dumps({
        "record_type": "summary",
        "counts": dict(sorted(counters.items())),
        "per_order_counts": {
            order: dict(sorted(order_counter.items()))
            for order, order_counter in sorted(per_order.items(), key=lambda item: int(item[0]))
        },
        "tight_profile_count": len(tight_profiles),
        "graphs_with_robust_cheap_state": len(cheap_profiles),
        "graphs_with_minimum_set_containing_both_terminals": len(large_profiles),
        "ordered_component_pairs_covered_by_sufficient_state": pair_count,
        "first_failure_examples": failure_examples,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

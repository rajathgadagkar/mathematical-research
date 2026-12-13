#!/usr/bin/env python3
"""Compare anchored locating transversals in the cubic completion and Case-C graph."""

from __future__ import annotations

import argparse
import itertools
import json
from collections import Counter
from pathlib import Path

import networkx as nx

from case_c_bridge_profile import case_c_terminals, cubic_completion_profile
from case_c_matching_orientation_audit import (
    has_twins,
    is_ld_set,
    matching_key,
)


def anchored_transversals(matching, anchors):
    """Yield every choice of one endpoint per matching edge, containing anchors."""
    edges = tuple(sorted(tuple(sorted(edge)) for edge in matching))
    edge_id = {vertex: i for i, edge in enumerate(edges) for vertex in edge}
    forced = {}
    for anchor in anchors:
        if anchor not in edge_id:
            raise AssertionError(f"anchor {anchor} is not matched")
        i = edge_id[anchor]
        if i in forced and forced[i] != anchor:
            return
        forced[i] = anchor

    free = [i for i in range(len(edges)) if i not in forced]
    for choices in itertools.product((0, 1), repeat=len(free)):
        selected_endpoint = dict(forced)
        selected_endpoint.update({
            i: edges[i][choice] for i, choice in zip(free, choices)
        })
        yield {
            edges[i][selected_endpoint[i] == edges[i][1]]
            for i in range(len(edges))
        }


def matching_mate_map(matching):
    mate = {}
    for u, v in matching:
        mate[u] = v
        mate[v] = u
    return mate


def profile_one_matching(H, G, matching, anchors, terminal_neighbours):
    """Count all anchored transversals and compare LD in G versus H."""
    a, b = terminal_neighbours
    mate = matching_mate_map(matching)
    ma, mb = mate[a], mate[b]

    counts = Counter()
    witness_G = None
    witness_H = None

    for D in anchored_transversals(matching, anchors):
        counts["orientations"] += 1
        ld_G = is_ld_set(G, D)
        ld_H = is_ld_set(H, D)
        if ld_G:
            counts["completion_ld"] += 1
            if witness_G is None:
                witness_G = sorted(D)

            sig_a = frozenset(set(H.neighbors(ma)) & D)
            sig_b = frozenset(set(H.neighbors(mb)) & D)
            fail_a = sig_a == frozenset({a})
            fail_b = sig_b == frozenset({b})
            if fail_a and fail_b:
                counts["terminal_failure_both"] += 1
            elif fail_a:
                counts["terminal_failure_a"] += 1
            elif fail_b:
                counts["terminal_failure_b"] += 1
            else:
                counts["terminal_clean_completion_ld"] += 1

        if ld_H:
            counts["original_H_ld"] += 1
            if witness_H is None:
                witness_H = sorted(D)

        if ld_G != ld_H:
            # Since a,b are selected, the core signatures are unchanged by
            # replacing ab with a-s-t-b. This assertion checks the terminal
            # singleton explanation independently.
            if ld_G and not ld_H:
                sig_a = frozenset(set(H.neighbors(ma)) & D)
                sig_b = frozenset(set(H.neighbors(mb)) & D)
                assert sig_a == frozenset({a}) or sig_b == frozenset({b})
            else:
                raise AssertionError(
                    "An H-LD transversal failed in its cubic completion; "
                    "the claimed signature correspondence is inconsistent."
                )

    return {
        "matching": [list(edge) for edge in matching],
        "counts": dict(sorted(counts.items())),
        "completion_ld_witness": witness_G,
        "original_H_ld_witness": witness_H,
    }


def analyze_graph(H, graph6):
    terminals = tuple(sorted(v for v, degree in H.degree() if degree == 2))
    s, t, a, b = case_c_terminals(H)
    core = H.copy()
    core.remove_nodes_from((s, t))
    completion = core.copy()
    completion.add_edge(a, b)

    if not nx.is_connected(completion):
        raise AssertionError("Cubic completion is disconnected")
    if not all(degree == 3 for _, degree in completion.degree()):
        raise AssertionError("Cubic completion is not cubic")

    raw_matching = nx.max_weight_matching(core, maxcardinality=True)
    if 2 * len(raw_matching) != core.number_of_nodes():
        raise AssertionError("Case-C core has no perfect matching")
    matching = matching_key(raw_matching)

    profile = cubic_completion_profile(H, s, t, a, b)
    matching_profile = profile_one_matching(
        H, completion, matching, (a, b), (a, b)
    )
    counts = matching_profile["counts"]
    return {
        "order": H.number_of_nodes(),
        "graph6": graph6,
        "terminals": [s, t],
        "terminal_neighbours": [a, b],
        "completion_twin_free": profile["twin_free"],
        "completion_twin_pairs": profile["twin_pairs"],
        **matching_profile,
        "has_completion_ld_transversal": counts.get("completion_ld", 0) > 0,
        "has_terminal_clean_transversal": counts.get("terminal_clean_completion_ld", 0) > 0,
        "has_H_ld_transversal": counts.get("original_H_ld", 0) > 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", nargs="+", required=True, type=Path)
    parser.add_argument("--examples-per-class", type=int, default=10)
    args = parser.parse_args()

    totals = Counter()
    per_order = {}
    examples = {}
    seen_paths = set()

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
                H = nx.from_graph6_bytes(graph6.encode("ascii"))
                terminal_data = case_c_terminals(H)
                if terminal_data is None:
                    continue

                result = analyze_graph(H, graph6)
                order = str(result["order"])
                counts = result["counts"]
                oc = per_order.setdefault(order, Counter())
                totals["case_c_graphs"] += 1
                oc["case_c_graphs"] += 1

                for name in (
                    "completion_twin_free",
                    "has_completion_ld_transversal",
                    "has_terminal_clean_transversal",
                    "has_H_ld_transversal",
                ):
                    totals[name] += int(result[name])
                    oc[name] += int(result[name])

                for name, value in counts.items():
                    totals[f"orientation_{name}"] += value
                    oc[f"orientation_{name}"] += value

                if not result["has_terminal_clean_transversal"]:
                    category = (
                        "twin_free_completion_no_terminal_clean"
                        if result["completion_twin_free"]
                        else "twinful_completion_no_terminal_clean"
                    )
                    if len(examples.setdefault(category, [])) < args.examples_per_class:
                        examples[category].append(result)
                elif not result["completion_twin_free"]:
                    category = "twinful_completion_with_terminal_clean"
                    if len(examples.setdefault(category, [])) < args.examples_per_class:
                        examples[category].append(result)

    print(json.dumps({
        "record_type": "case_c_terminal_clean_matching_audit",
        "counts": dict(sorted(totals.items())),
        "per_order_counts": {
            order: dict(sorted(counter.items()))
            for order, counter in sorted(per_order.items(), key=lambda item: int(item[0]))
        },
        "examples": examples,
        "matching_scope": (
            "Exactly one deterministic maximum-cardinality core matching per graph; "
            "all endpoint orientations of that matching containing a,b are enumerated."
        ),
        "interpretation": {
            "completion_ld": "Anchored matching transversals that locate-dominate the cubic completion G.",
            "terminal_clean_completion_ld": "Completion LD-transversals whose two terminal-mate signatures are not the singleton sets {a} or {b}.",
            "original_H_ld": "Transversals directly verified as LD-sets of the original graph H.",
            "limitation": "A graph with no terminal-clean transversal for the one tested matching may have one for another perfect matching. This is a diagnostic for the extra terminal constraints, not a graph-level counterexample.",
        },
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Search alternate core perfect matchings for terminal-clean LD transversals.

The first terminal-clean audit tested one deterministic perfect matching of
K = H - {s,t} per Case-C graph.  This follow-up only expands the search for
graphs where that first matching has no anchored LD transversal of H.

For each such graph, every remaining perfect matching of K is enumerated,
and every endpoint orientation selecting both terminal-neighbours a,b is
checked directly in H and in the cubic completion G = K + ab.

An exhausted search rules out this particular anchored perfect-matching
construction for that H; it is NOT a counterexample to the locating-
domination bound, since an LD-set need not be a matching transversal.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import networkx as nx

from case_c_bridge_profile import case_c_terminals
from case_c_matching_orientation_audit import (
    all_perfect_matchings,
    matching_key,
)
from case_c_terminal_clean_audit import profile_one_matching


def search_alternative_matchings(
    H: nx.Graph,
    G: nx.Graph,
    core: nx.Graph,
    initial_matching,
    anchors: tuple[int, int],
):
    """Search all other core perfect matchings after the initial one failed."""
    initial = matching_key(initial_matching)
    tested = {initial}
    additional_matchings = 0
    orientations_checked = 0

    for raw_matching in all_perfect_matchings(core):
        matching = matching_key(raw_matching)
        if matching in tested:
            continue
        tested.add(matching)
        additional_matchings += 1

        profile = profile_one_matching(
            H, G, matching, anchors, anchors
        )
        counts = profile["counts"]
        orientations_checked += counts.get("orientations", 0)

        if counts.get("terminal_clean_completion_ld", 0) > 0:
            return {
                "status": "alternate_matching_found",
                "all_perfect_matchings_exhausted": False,
                "perfect_matchings_tested_including_initial": len(tested),
                "additional_perfect_matchings_tested": additional_matchings,
                "additional_orientation_assignments_checked": orientations_checked,
                "witness_matching": [list(edge) for edge in matching],
                "witness": profile["original_H_ld_witness"],
                "completion_witness": profile["completion_ld_witness"],
            }

    return {
        "status": "all_matchings_exhausted_no_transversal",
        "all_perfect_matchings_exhausted": True,
        "perfect_matchings_tested_including_initial": len(tested),
        "additional_perfect_matchings_tested": additional_matchings,
        "additional_orientation_assignments_checked": orientations_checked,
        "witness_matching": None,
        "witness": None,
        "completion_witness": None,
    }


def analyse_graph(H: nx.Graph, graph6: str):
    terminal_data = case_c_terminals(H)
    if terminal_data is None:
        return None
    s, t, a, b = terminal_data

    core = H.copy()
    core.remove_nodes_from((s, t))
    G = core.copy()
    G.add_edge(a, b)

    raw_initial = nx.max_weight_matching(core, maxcardinality=True)
    if 2 * len(raw_initial) != core.number_of_nodes():
        raise AssertionError("Case-C core unexpectedly has no perfect matching")
    initial = matching_key(raw_initial)

    initial_profile = profile_one_matching(
        H, G, initial, (a, b), (a, b)
    )
    initial_counts = initial_profile["counts"]
    initial_success = initial_counts.get("terminal_clean_completion_ld", 0) > 0

    result = {
        "order": H.number_of_nodes(),
        "graph6": graph6,
        "terminals": [s, t],
        "terminal_neighbours": [a, b],
        "initial_matching": [list(edge) for edge in initial],
        "initial_orientation_counts": initial_counts,
        "initial_has_terminal_clean_transversal": initial_success,
    }

    if initial_success:
        result["search"] = {
            "status": "initial_matching_succeeded",
            "all_perfect_matchings_exhausted": False,
            "perfect_matchings_tested_including_initial": 1,
            "additional_perfect_matchings_tested": 0,
            "additional_orientation_assignments_checked": 0,
            "witness_matching": [list(edge) for edge in initial],
            "witness": initial_profile["original_H_ld_witness"],
            "completion_witness": initial_profile["completion_ld_witness"],
        }
    else:
        result["search"] = search_alternative_matchings(
            H, G, core, initial, (a, b)
        )

    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", nargs="+", required=True, type=Path)
    parser.add_argument("--examples-per-class", type=int, default=20)
    args = parser.parse_args()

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
                H = nx.from_graph6_bytes(graph6.encode("ascii"))
                result = analyse_graph(H, graph6)
                if result is None:
                    continue

                order = str(result["order"])
                oc = per_order.setdefault(order, Counter())
                search = result["search"]

                totals["case_c_graphs"] += 1
                oc["case_c_graphs"] += 1
                totals["initial_matching_successes"] += int(
                    result["initial_has_terminal_clean_transversal"]
                )
                oc["initial_matching_successes"] += int(
                    result["initial_has_terminal_clean_transversal"]
                )

                if search["status"] != "initial_matching_succeeded":
                    totals["initial_matching_failures"] += 1
                    oc["initial_matching_failures"] += 1
                    totals["graphs_searched_over_alternate_matchings"] += 1
                    oc["graphs_searched_over_alternate_matchings"] += 1

                if search["status"] == "alternate_matching_found":
                    totals["recovered_by_alternate_matching"] += 1
                    oc["recovered_by_alternate_matching"] += 1
                elif search["status"] == "all_matchings_exhausted_no_transversal":
                    totals["exhausted_without_transversal"] += 1
                    oc["exhausted_without_transversal"] += 1
                    if len(examples.setdefault("exhausted_without_transversal", [])) < args.examples_per_class:
                        examples["exhausted_without_transversal"].append(result)

                totals["perfect_matchings_tested_including_initial"] += int(
                    search["perfect_matchings_tested_including_initial"]
                )
                oc["perfect_matchings_tested_including_initial"] += int(
                    search["perfect_matchings_tested_including_initial"]
                )
                totals["additional_orientation_assignments_checked"] += int(
                    search["additional_orientation_assignments_checked"]
                )
                oc["additional_orientation_assignments_checked"] += int(
                    search["additional_orientation_assignments_checked"]
                )

    for key in (
        "initial_matching_successes",
        "initial_matching_failures",
        "graphs_searched_over_alternate_matchings",
        "recovered_by_alternate_matching",
        "exhausted_without_transversal",
        "perfect_matchings_tested_including_initial",
        "additional_orientation_assignments_checked",
    ):
        totals.setdefault(key, 0)
        for counts in per_order.values():
            counts.setdefault(key, 0)

    print(json.dumps({
        "record_type": "case_c_terminal_clean_all_matching_audit",
        "counts": dict(sorted(totals.items())),
        "per_order_counts": {
            order: dict(sorted(counts.items()))
            for order, counts in sorted(per_order.items(), key=lambda item: int(item[0]))
        },
        "examples": examples,
        "search_scope": (
            "For graphs whose first deterministic core perfect matching fails, "
            "enumerate every remaining core perfect matching and every anchored "
            "endpoint orientation for each matching."
        ),
        "interpretation": {
            "recovered_by_alternate_matching": (
                "The first matching failed, but a different perfect matching "
                "has an anchored transversal directly verified as an LD-set of H."
            ),
            "exhausted_without_transversal": (
                "Every core perfect matching and every anchored orientation was "
                "checked, with no LD transversal of this matching-transversal form. "
                "This is not a counterexample to the general LD bound."
            ),
            "initial_matching_successes": (
                "The deterministic matching from the preceding audit already "
                "provided a terminal-clean transversal."
            ),
        },
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

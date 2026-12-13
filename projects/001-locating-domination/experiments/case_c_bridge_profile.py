#!/usr/bin/env python3
"""Classify bridges in the triangle-free adjacent-terminal Case-C census."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import networkx as nx

from case_c_matching_orientation_audit import four_cycles, has_triangle, has_twins


def case_c_terminals(H: nx.Graph):
    """Return (s,t,a,b) if H belongs to the audited Case-C class."""
    n = H.number_of_nodes()
    if n < 10 or n % 2 or not nx.is_connected(H):
        return None
    degrees = dict(H.degree())
    if sorted(degrees.values()) != [2, 2] + [3] * (n - 2):
        return None
    if has_twins(H) or has_triangle(H):
        return None

    terminals = tuple(sorted(v for v, degree in degrees.items() if degree == 2))
    s, t = terminals
    if not H.has_edge(s, t):
        return None

    a = next(v for v in H.neighbors(s) if v != t)
    b = next(v for v in H.neighbors(t) if v != s)
    if a == b or H.has_edge(a, b):
        return None

    core = H.copy()
    core.remove_nodes_from(terminals)
    if not four_cycles(core):
        return None
    return s, t, a, b


def twin_pairs(G: nx.Graph):
    """Return all open- or closed-twin pairs."""
    pairs = []
    vertices = sorted(G.nodes())
    for i, u in enumerate(vertices):
        Nu = set(G.neighbors(u))
        for v in vertices[i + 1:]:
            Nv = set(G.neighbors(v))
            open_twins = Nu == Nv
            closed_twins = Nu | {u} == Nv | {v}
            if open_twins or closed_twins:
                pairs.append({
                    "vertices": [u, v],
                    "open_twins": open_twins,
                    "closed_twins": closed_twins,
                })
    return pairs


def cubic_completion_profile(H: nx.Graph, s: int, t: int, a: int, b: int):
    """Construct G=(H-{s,t})+ab and profile properties relevant to cubic matching."""
    G = H.copy()
    G.remove_nodes_from((s, t))
    if G.has_edge(a, b):
        raise AssertionError("Case-C completion edge ab is already present")
    G.add_edge(a, b)
    if set(dict(G.degree()).values()) != {3}:
        raise AssertionError("Cubic completion does not have degree 3 everywhere")
    core_pairs = twin_pairs(H.subgraph(set(H.nodes()) - {s, t}).copy())
    pairs = twin_pairs(G)
    common_ab = sorted(set(G.neighbors(a)) & set(G.neighbors(b)))
    return {
        "order": G.number_of_nodes(),
        "connected": nx.is_connected(G),
        "cubic": all(degree == 3 for _, degree in G.degree()),
        "core_twin_free": not core_pairs,
        "core_twin_pairs": core_pairs,
        "twin_free": not pairs,
        "twin_pairs": pairs,
        "triangle_count": len(common_ab),
        "triangle_free": not common_ab,
        "common_neighbours_of_a_b": common_ab,
    }


def one_leaf_component_profile(H: nx.Graph, s: int, t: int):
    """Check the structural form of components of H-st when st is a bridge."""
    cut = H.copy()
    cut.remove_edge(s, t)
    components = []
    for vertices in nx.connected_components(cut):
        F = cut.subgraph(vertices)
        terminals = set(vertices) & {s, t}
        degrees = sorted(dict(F.degree()).values())
        expected = [1] + [3] * (len(vertices) - 1)
        components.append({
            "order": len(vertices),
            "terminal": next(iter(terminals)) if len(terminals) == 1 else None,
            "degree_sequence_valid": degrees == expected,
        })
    return sorted(components, key=lambda item: item["order"])


def profile_graph(H: nx.Graph, graph6: str):
    terminals = case_c_terminals(H)
    if terminals is None:
        return None
    s, t, a, b = terminals

    bridges = sorted(
        tuple(sorted(edge))
        for edge in nx.bridges(H)
    )
    st_edge = tuple(sorted((s, t)))
    st_is_bridge = st_edge in bridges

    if not bridges:
        category = "bridgeless"
    elif st_is_bridge and len(bridges) == 1:
        category = "st_unique_bridge"
    elif st_is_bridge:
        category = "st_bridge_with_other_bridges"
    else:
        category = "other_bridge"

    completion = cubic_completion_profile(H, s, t, a, b)
    result = {
        "order": H.number_of_nodes(),
        "graph6": graph6,
        "terminals": [s, t],
        "terminal_neighbours": [a, b],
        "bridge_count": len(bridges),
        "bridges": [list(edge) for edge in bridges],
        "st_is_bridge": st_is_bridge,
        "category": category,
        "cubic_completion": completion,
    }
    if st_is_bridge:
        result["components_after_deleting_st"] = one_leaf_component_profile(H, s, t)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", nargs="+", required=True, type=Path)
    parser.add_argument("--examples-per-class", type=int, default=10)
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
                result = profile_graph(H, graph6)
                if result is None:
                    continue

                category = str(result["category"])
                order = str(result["order"])
                totals["case_c_graphs"] += 1
                totals[category] += 1
                oc = per_order.setdefault(order, Counter())
                oc["case_c_graphs"] += 1
                oc[category] += 1
                completion = result["cubic_completion"]
                totals["core_twin_free"] += int(completion["core_twin_free"])
                totals["core_has_twins"] += int(bool(completion["core_twin_pairs"]))
                totals["completion_twin_free"] += int(completion["twin_free"])
                totals["completion_has_twins"] += int(bool(completion["twin_pairs"]))
                totals["completion_triangle_free"] += int(completion["triangle_free"])
                totals["completion_has_triangles"] += int(completion["triangle_count"] > 0)
                totals["completion_twin_free_triangle_free"] += int(
                    completion["twin_free"] and completion["triangle_free"]
                )
                oc["core_twin_free"] += int(completion["core_twin_free"])
                oc["core_has_twins"] += int(bool(completion["core_twin_pairs"]))
                oc["completion_twin_free"] += int(completion["twin_free"])
                oc["completion_has_twins"] += int(bool(completion["twin_pairs"]))
                oc["completion_triangle_free"] += int(completion["triangle_free"])
                oc["completion_has_triangles"] += int(completion["triangle_count"] > 0)
                oc["completion_twin_free_triangle_free"] += int(
                    completion["twin_free"] and completion["triangle_free"]
                )
                if len(examples.setdefault(category, [])) < args.examples_per_class:
                    examples[category].append(result)

    print(json.dumps({
        "record_type": "summary",
        "counts": dict(sorted(totals.items())),
        "per_order_counts": {
            order: dict(sorted(counts.items()))
            for order, counts in sorted(per_order.items(), key=lambda item: int(item[0]))
        },
        "completion_interpretation": {
            "core_twin_free": "Cores K=H-{s,t} with no open or closed twins.",
            "core_has_twins": "Cores K=H-{s,t} containing twins; only the pair a,b can newly become twins after deleting s,t.",
            "completion_twin_free": "Cubic completions satisfying the twin-free hypothesis of Foucaud-Henning (2016).",
            "completion_has_twins": "Cubic completions where that theorem's twin-free hypothesis is not met.",
            "completion_triangle_count": "Triangles in the cubic completion; these can only use the new edge ab because H is triangle-free.",
        },
        "examples": examples,
        "interpretation": {
            "bridgeless": "The bridgeless-core perfect-matching lemma applies.",
            "other_bridge": "The strict n/2-1 bound follows from the odd-component bridge reduction.",
            "st_bridge_with_other_bridges": "The strict n/2-1 bound follows by applying the bridge reduction to a bridge other than st.",
            "st_unique_bridge": "This is the residual case: deleting st gives two even-order one-leaf fragments, each with all other vertices cubic.",
        },
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

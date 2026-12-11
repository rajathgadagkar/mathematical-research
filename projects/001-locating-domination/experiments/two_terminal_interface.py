#!/usr/bin/env python3
"""Exhaustive two-terminal interface profiler for cubic graphs with a 2-edge cut.

For each manifest entry, remove the specified two cut edges, enumerate every
vertex subset in both resulting components, and evaluate the locating-
domination constraints for all four external-terminal selection masks.
Then combine component configurations and recheck signatures in the original
whole graph.

Requires NetworkX. Run from the repository root:

  .venv/bin/python projects/001-locating-domination/experiments/two_terminal_interface.py \
    > projects/001-locating-domination/experiments/results/two-terminal-interface-profiles.jsonl

The manifest is two-edge-cut-cases.json in this directory.
"""

from __future__ import annotations

import argparse
import itertools
import json
from collections import Counter
from pathlib import Path
from typing import Any

import networkx as nx


def ld_signatures(graph: nx.Graph, selected: set[int]) -> dict[int, frozenset[int]] | None:
    """Return outside signatures iff selected is an LD-set; otherwise None."""
    signatures: dict[int, frozenset[int]] = {}
    seen: set[frozenset[int]] = set()
    for vertex in graph.nodes:
        if vertex in selected:
            continue
        signature = frozenset(set(graph.neighbors(vertex)) & selected)
        if not signature or signature in seen:
            return None
        seen.add(signature)
        signatures[vertex] = signature
    return signatures


def terminal_mask(selected: set[int], terminals: tuple[int, int]) -> int:
    return sum(1 << i for i, terminal in enumerate(terminals) if terminal in selected)


def all_ld_conflicts(
    graph: nx.Graph, selected: set[int]
) -> list[dict[str, Any]]:
    """Return every undominated vertex and every pair of equal outside signatures."""
    by_signature: dict[frozenset[int], list[int]] = {}
    conflicts: list[dict[str, Any]] = []

    for vertex in graph.nodes:
        if vertex in selected:
            continue
        signature = frozenset(set(graph.neighbors(vertex)) & selected)
        if not signature:
            conflicts.append({
                "kind": "undominated",
                "vertex": vertex,
                "signature": [],
            })
        else:
            by_signature.setdefault(signature, []).append(vertex)

    for signature, vertices in by_signature.items():
        if len(vertices) > 1:
            for u, v in itertools.combinations(vertices, 2):
                conflicts.append({
                    "kind": "duplicate",
                    "vertices": [u, v],
                    "signature": sorted(signature),
                })
    return conflicts


def component_configurations(
    component: nx.Graph,
    terminals: tuple[int, int],
    mates: tuple[int, int],
) -> dict[str, Any]:
    """Enumerate all local selections and their validity under each external mask."""
    vertices = tuple(sorted(component.nodes()))
    valid_by_external: dict[int, list[dict[str, Any]]] = {mask: [] for mask in range(4)}

    for size in range(len(vertices) + 1):
        for chosen in itertools.combinations(vertices, size):
            selected = set(chosen)
            selected_terminals = terminal_mask(selected, terminals)
            local_signatures = {
                vertex: frozenset(set(component.neighbors(vertex)) & selected)
                for vertex in component.nodes
                if vertex not in selected
            }

            for external_mask in range(4):
                signatures: dict[int, frozenset[int]] = {}
                seen: set[frozenset[int]] = set()
                valid = True
                for vertex in component.nodes:
                    if vertex in selected:
                        continue
                    signature = set(local_signatures[vertex])
                    for i, terminal in enumerate(terminals):
                        if vertex == terminal and (external_mask & (1 << i)):
                            signature.add(mates[i])
                    frozen = frozenset(signature)
                    if not frozen or frozen in seen:
                        valid = False
                        break
                    seen.add(frozen)
                    signatures[vertex] = frozen

                if valid:
                    valid_by_external[external_mask].append({
                        "selected": selected,
                        "size": size,
                        "terminal_mask": selected_terminals,
                        "signatures": signatures,
                    })

    profiles: dict[int, dict[str, Any]] = {}
    for external_mask, configs in valid_by_external.items():
        if not configs:
            profiles[external_mask] = {
                "valid_configuration_count": 0,
                "minimum_internal_size": None,
                "minimum_configuration_count": 0,
                "minimum_terminal_selection_distribution": {},
            }
            continue

        minimum = min(config["size"] for config in configs)
        minimizers = [config for config in configs if config["size"] == minimum]
        profiles[external_mask] = {
            "valid_configuration_count": len(configs),
            "minimum_internal_size": minimum,
            "minimum_configuration_count": len(minimizers),
            "minimum_terminal_selection_distribution": {
                str(mask): count
                for mask, count in sorted(Counter(
                    config["terminal_mask"] for config in minimizers
                ).items())
            },
        }

    return {"valid_by_external": valid_by_external, "profiles": profiles}


def rooted_isomorphic(
    first: nx.Graph, first_terminals: tuple[int, int],
    second: nx.Graph, second_terminals: tuple[int, int],
) -> bool:
    """Isomorphism preserving the unordered pair of marked terminals."""
    a = first.copy()
    b = second.copy()
    nx.set_node_attributes(a, False, "is_terminal")
    nx.set_node_attributes(b, False, "is_terminal")
    for vertex in first_terminals:
        a.nodes[vertex]["is_terminal"] = True
    for vertex in second_terminals:
        b.nodes[vertex]["is_terminal"] = True
    return nx.is_isomorphic(
        a, b,
        node_match=lambda x, y: x["is_terminal"] == y["is_terminal"],
    )


def rooted_girth(graph: nx.Graph) -> int | None:
    """Compute girth without depending on a NetworkX-version-specific API."""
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
            best = candidate if best is None else min(best, candidate)
    return best


def component_summary(
    component: nx.Graph,
    terminals: tuple[int, int],
    interface: dict[str, Any],
    rooted_type: str,
) -> dict[str, Any]:
    standalone = interface["profiles"][0]
    terminal_degree_two = [v for v in terminals if component.degree(v) == 2]
    return {
        "rooted_type": rooted_type,
        "order": component.number_of_nodes(),
        "size": component.number_of_edges(),
        "terminals_in_cut_order": list(terminals),
        "degree_two_terminals": terminal_degree_two,
        "standalone_gamma_LD": standalone["minimum_internal_size"],
        "standalone_minimum_set_count": standalone["minimum_configuration_count"],
        "standalone_minimum_terminal_selection_distribution":
            standalone["minimum_terminal_selection_distribution"],
        "external_mask_profiles": {
            str(mask): data for mask, data in sorted(interface["profiles"].items())
        },
        "girth": rooted_girth(component),
        "diameter": nx.diameter(component),
        "articulation_points": len(list(nx.articulation_points(component))),
        "vertex_connectivity": nx.node_connectivity(component),
        "edge_connectivity": nx.edge_connectivity(component),
        "twin_free": all(
            set(component.neighbors(u)) != set(component.neighbors(v))
            and (set(component.neighbors(u)) | {u}) !=
                (set(component.neighbors(v)) | {v})
            for u, v in itertools.combinations(component.nodes, 2)
        ),
    }


def process_case(
    case: dict[str, Any],
    rooted_types: list[tuple[nx.Graph, tuple[int, int], str]],
) -> dict[str, Any]:
    graph = nx.from_graph6_bytes(case["graph6"].encode("ascii"))
    cut = [tuple(edge) for edge in case["cut"]]
    if graph.number_of_nodes() != case["order"]:
        raise ValueError("manifest order does not match graph6 order")
    if len(cut) != 2 or len({tuple(sorted(edge)) for edge in cut}) != 2:
        raise ValueError("the cut must contain two distinct edges")
    if any(not graph.has_edge(*edge) for edge in cut):
        raise ValueError("each specified cut edge must exist")

    cut_graph = graph.copy()
    cut_graph.remove_edges_from(cut)
    components = [
        graph.subgraph(nodes).copy()
        for nodes in nx.connected_components(cut_graph)
    ]
    if len(components) != 2:
        raise ValueError(f"deleting the cut produced {len(components)} components, not 2")
    components.sort(key=lambda h: (len(h), tuple(sorted(h.nodes()))))
    first, second = components

    first_terminals: list[int | None] = [None, None]
    second_terminals: list[int | None] = [None, None]
    for index, (u, v) in enumerate(cut):
        if u in first and v in second:
            first_terminals[index], second_terminals[index] = u, v
        elif v in first and u in second:
            first_terminals[index], second_terminals[index] = v, u
        else:
            raise ValueError(f"cut edge {u, v} does not cross the two components")
    t_first = tuple(int(v) for v in first_terminals)
    t_second = tuple(int(v) for v in second_terminals)

    expected_cross_edges = {tuple(sorted(edge)) for edge in cut}
    for u, v in graph.edges:
        if (u in first and v in second) or (u in second and v in first):
            if tuple(sorted((u, v))) not in expected_cross_edges:
                raise ValueError(f"unexpected additional cross-edge {(u, v)}")

    def assign_rooted_type(component: nx.Graph, terminals: tuple[int, int]) -> str:
        for existing_graph, existing_terminals, label in rooted_types:
            if rooted_isomorphic(component, terminals, existing_graph, existing_terminals):
                return label
        label = chr(ord("P") + len(rooted_types))
        rooted_types.append((component.copy(), terminals, label))
        return label

    type_first = assign_rooted_type(first, t_first)
    type_second = assign_rooted_type(second, t_second)

    interface_first = component_configurations(first, t_first, t_second)
    interface_second = component_configurations(second, t_second, t_first)

    standalone_first = interface_first["profiles"][0]
    standalone_second = interface_second["profiles"][0]

    locally_compatible_pairs = 0
    globally_valid_pairs = 0
    invalid_configuration_pairs = 0
    collision_pair_count = 0
    collision_multiplicity: Counter[int] = Counter()
    multiple_collision_examples: list[dict[str, Any]] = []
    conflict_categories: Counter[str] = Counter()
    conflict_examples: dict[str, dict[str, Any]] = {}
    best_total: int | None = None
    minimum_set_count = 0
    split_distribution: Counter[tuple[int, int]] = Counter()
    terminal_mask_distribution: Counter[tuple[int, int]] = Counter()

    for mask_first in range(4):
        for mask_second in range(4):
            first_configs = [
                config for config in interface_first["valid_by_external"][mask_second]
                if config["terminal_mask"] == mask_first
            ]
            second_configs = [
                config for config in interface_second["valid_by_external"][mask_first]
                if config["terminal_mask"] == mask_second
            ]
            for config_first in first_configs:
                for config_second in second_configs:
                    locally_compatible_pairs += 1
                    selected = config_first["selected"] | config_second["selected"]
                    conflicts = all_ld_conflicts(graph, selected)
                    if conflicts:
                        invalid_configuration_pairs += 1
                        collision_multiplicity[len(conflicts)] += 1
                        if len(conflicts) > 1 and len(multiple_collision_examples) < 5:
                            multiple_collision_examples.append({
                                "selected_terminal_masks_A_B": [
                                    config_first["terminal_mask"],
                                    config_second["terminal_mask"],
                                ],
                                "external_masks_A_B": [mask_second, mask_first],
                                "selected_A": sorted(config_first["selected"]),
                                "selected_B": sorted(config_second["selected"]),
                                "conflicts": conflicts,
                            })
                        for conflict in conflicts:
                            if conflict["kind"] != "duplicate":
                                raise RuntimeError(
                                    "unexpected undominated vertex after both component "
                                    "configurations passed local validation: "
                                    + repr(conflict)
                                )
                            u, v = conflict["vertices"]
                            if (u in first) == (v in first):
                                raise RuntimeError(
                                    "unexpected within-component collision after local "
                                    "validation: " + repr(conflict)
                                )
                            if u in first:
                                a_vertex, b_vertex = u, v
                            else:
                                a_vertex, b_vertex = v, u
                            a_role = (
                                "A_terminal" if a_vertex in set(t_first) else "A_internal"
                            )
                            b_role = (
                                "B_terminal" if b_vertex in set(t_second) else "B_internal"
                            )
                            category = a_role + "_vs_" + b_role
                            conflict_categories[category] += 1
                            collision_pair_count += 1
                            if category not in conflict_examples:
                                signature = set(conflict["signature"])
                                conflict_examples[category] = {
                                    "vertices_A_B": [a_vertex, b_vertex],
                                    "signature": conflict["signature"],
                                    "signature_in_A": sorted(signature & set(first.nodes)),
                                    "signature_in_B": sorted(signature & set(second.nodes)),
                                    "selected_terminal_masks_A_B": [
                                        config_first["terminal_mask"],
                                        config_second["terminal_mask"],
                                    ],
                                    "external_masks_A_B": [mask_second, mask_first],
                                }
                        continue

                    globally_valid_pairs += 1
                    total = len(selected)
                    split = (config_first["size"], config_second["size"])
                    if best_total is None or total < best_total:
                        best_total = total
                        minimum_set_count = 0
                        split_distribution.clear()
                        terminal_mask_distribution.clear()
                    if total == best_total:
                        minimum_set_count += 1
                        split_distribution[split] += 1
                        terminal_mask_distribution[(mask_first, mask_second)] += 1

    minimum_first = [
        config for config in interface_first["valid_by_external"][0]
        if config["size"] == standalone_first["minimum_internal_size"]
    ]
    minimum_second = [
        config for config in interface_second["valid_by_external"][0]
        if config["size"] == standalone_second["minimum_internal_size"]
    ]
    standalone_pair_count = len(minimum_first) * len(minimum_second)
    standalone_pair_unions_valid = sum(
        ld_signatures(graph, a["selected"] | b["selected"]) is not None
        for a in minimum_first for b in minimum_second
    )

    return {
        "order": case["order"],
        "graph6": case["graph6"],
        "cut_edges_in_input_order": [list(edge) for edge in cut],
        "component_first": component_summary(first, t_first, interface_first, type_first),
        "component_second": component_summary(second, t_second, interface_second, type_second),
        "standalone_gamma_sum": (
            standalone_first["minimum_internal_size"]
            + standalone_second["minimum_internal_size"]
        ),
        "standalone_minimum_set_pair_count": standalone_pair_count,
        "standalone_minimum_pair_unions_valid": standalone_pair_unions_valid,
        "locally_compatible_configuration_pairs": locally_compatible_pairs,
        "globally_valid_configuration_pairs": globally_valid_pairs,
        "invalid_configuration_pairs": invalid_configuration_pairs,
        "cross_component_signature_conflicts": collision_pair_count,
        "cross_component_conflict_categories": dict(sorted(conflict_categories.items())),
        "collision_multiplicity_histogram": {
            str(multiplicity): count
            for multiplicity, count in sorted(collision_multiplicity.items())
        },
        "multiple_collision_examples": multiple_collision_examples,
        "conflict_examples_by_category": conflict_examples,
        "whole_graph_gamma_LD": best_total,
        "whole_graph_minimum_set_count": minimum_set_count,
        "whole_graph_minimum_component_size_distribution": {
            f"{a},{b}": count for (a, b), count in sorted(split_distribution.items())
        },
        "whole_graph_minimum_terminal_mask_distribution": {
            f"{a},{b}": count for (a, b), count in sorted(terminal_mask_distribution.items())
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path(__file__).with_name("two-edge-cut-cases.json"),
        help="JSON manifest with graph6 records and their two-edge cuts",
    )
    args = parser.parse_args()
    cases = json.loads(args.manifest.read_text(encoding="utf-8"))
    rooted_types: list[tuple[nx.Graph, tuple[int, int], str]] = []
    for case in cases:
        result = process_case(case, rooted_types)
        print(json.dumps(result, sort_keys=True))
    print(json.dumps({
        "rooted_component_type_count": len(rooted_types),
        "rooted_component_types": [
            {"label": label, "order": graph.number_of_nodes()}
            for graph, _terminals, label in rooted_types
        ],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Independently validate the compressed two-terminal interface criterion.

This script deliberately does not import two_terminal_interface.py. It builds
component configurations, compresses each into the proved boundary state, and
uses Types I--III from proofs/two-edge-cut-interface-criterion.md to predict
all cross-side duplicate-signature pairs. It then compares those predictions
against signatures recomputed directly in each original glued graph.

Run from the repository root:

  .venv/bin/python projects/001-locating-domination/experiments/two_terminal_interface_state_check.py \
    > projects/001-locating-domination/experiments/results/two-terminal-interface-state-check.jsonl

Requires NetworkX. The checker is exhaustive for the cases in
two-edge-cut-cases.json; it is not itself a proof of a general bound.
"""

from __future__ import annotations

import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import networkx as nx

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "two-edge-cut-cases.json"

# Encodings of the three local-signature classes for an unselected terminal.
EMPTY = 0
OTHER_TERMINAL_ONLY = 1
CONTAINS_INTERNAL_SELECTED = 2


def selected_mask(selected: set[int], terminals: tuple[int, int]) -> int:
    """Two-bit mask indicating which marked terminals are selected."""
    return sum(1 << i for i, t in enumerate(terminals) if t in selected)


def local_signature(component: nx.Graph, vertex: int, selected: set[int]) -> frozenset[int]:
    return frozenset(set(component.neighbors(vertex)) & selected)


def derive_boundary_state(
    component: nx.Graph,
    terminals: tuple[int, int],
    selected: set[int],
) -> tuple[tuple[int | None, int | None], int]:
    """Return (unselected-terminal classes, selected-terminal witness mask)."""
    terminal_set = set(terminals)
    terminal_selection = selected_mask(selected, terminals)
    classes: list[int | None] = []
    witness_mask = 0

    for i, terminal in enumerate(terminals):
        if terminal_selection & (1 << i):
            classes.append(None)
            witnesses = [
                v for v in component.nodes
                if v not in terminal_set and v not in selected
                and local_signature(component, v, selected) == frozenset({terminal})
            ]
            # Side-admissibility implies local signatures are unique, so at
            # most one internal vertex can witness this singleton signature.
            if len(witnesses) > 1:
                raise AssertionError(
                    f"multiple singleton witnesses for terminal {terminal}: {witnesses}"
                )
            if witnesses:
                witness_mask |= 1 << i
        else:
            local = local_signature(component, terminal, selected)
            other = terminals[1 - i]
            if not local:
                classes.append(EMPTY)
            elif (other in selected) and local == frozenset({other}):
                classes.append(OTHER_TERMINAL_ONLY)
            else:
                classes.append(CONTAINS_INTERNAL_SELECTED)

    return (classes[0], classes[1]), witness_mask


def enumerate_side_configurations(
    component: nx.Graph,
    terminals: tuple[int, int],
    opposite_terminals: tuple[int, int],
) -> dict[int, dict[tuple[Any, ...], list[dict[str, Any]]]]:
    """Enumerate side-admissible configurations and group them by compressed state.

    The outer key is the external selection mask. Each group key is
    (own-terminal mask, terminal classes, singleton-witness mask, internal cost).
    The list in each group is the multiplicity: concrete selected sets realizing
    that state.
    """
    vertices = tuple(sorted(component.nodes))
    terminal_set = set(terminals)
    grouped: dict[int, dict[tuple[Any, ...], list[dict[str, Any]]]] = {
        mask: defaultdict(list) for mask in range(4)
    }

    for chosen_bits in range(1 << len(vertices)):
        selected = {
            vertices[i] for i in range(len(vertices))
            if chosen_bits & (1 << i)
        }
        own_mask = selected_mask(selected, terminals)
        internal_cost = len(selected - terminal_set)

        for external_mask in range(4):
            seen: set[frozenset[int]] = set()
            valid = True
            for vertex in vertices:
                if vertex in selected:
                    continue
                signature = set(local_signature(component, vertex, selected))
                if vertex == terminals[0] and external_mask & 1:
                    signature.add(opposite_terminals[0])
                elif vertex == terminals[1] and external_mask & 2:
                    signature.add(opposite_terminals[1])
                frozen = frozenset(signature)
                if not frozen or frozen in seen:
                    valid = False
                    break
                seen.add(frozen)

            if valid:
                # Derive the compressed state only after local admissibility is
                # established. Non-admissible subsets can have repeated
                # singleton witnesses and are not states covered by the theorem.
                classes, witness_mask = derive_boundary_state(
                    component, terminals, selected
                )
                state_key = (own_mask, classes, witness_mask, internal_cost)
                grouped[external_mask][state_key].append({
                    "selected": frozenset(selected),
                })

    return {mask: dict(groups) for mask, groups in grouped.items()}


def class_matches_other_terminal_part(
    terminal_class: int | None,
    other_terminal_selected: bool,
) -> bool:
    """Test L_i = D_side intersect {the other terminal}."""
    expected = OTHER_TERMINAL_ONLY if other_terminal_selected else EMPTY
    return terminal_class == expected


def compose_boundary_states(
    state_a: tuple[Any, ...],
    state_b: tuple[Any, ...],
) -> list[tuple[Any, ...]]:
    """Return collision descriptors predicted by the exact Types I--III.

    A state key is (terminal_mask, classes, witness_mask, internal_cost).
    Descriptors encode a collision type and its cut-edge indices. Costs do not
    affect the collision decision but remain part of the grouped state key.
    """
    mask_a, classes_a, witnesses_a, _cost_a = state_a
    mask_b, classes_b, witnesses_b, _cost_b = state_b
    predicted: list[tuple[Any, ...]] = []

    for i in range(2):
        bit = 1 << i
        a_selected = bool(mask_a & bit)
        b_selected = bool(mask_b & bit)

        # Type I: A terminal vs B-internal singleton witness.
        if (
            not a_selected
            and b_selected
            and classes_a[i] == EMPTY
            and (witnesses_b & bit)
        ):
            predicted.append(("I", i))

        # Type II: A-internal singleton witness vs B terminal.
        if (
            a_selected
            and not b_selected
            and classes_b[i] == EMPTY
            and (witnesses_a & bit)
        ):
            predicted.append(("II", i))

    # Type III: terminal x_i in A collides with terminal y_j in B, i != j.
    for i, j in ((0, 1), (1, 0)):
        if (mask_a & (1 << i)) or (mask_b & (1 << j)):
            continue
        if not class_matches_other_terminal_part(
            classes_a[i], bool(mask_a & (1 << j))
        ):
            continue
        if not class_matches_other_terminal_part(
            classes_b[j], bool(mask_b & (1 << i))
        ):
            continue
        predicted.append(("III", i, j))

    return predicted


def find_singleton_witness(
    component: nx.Graph,
    terminals: tuple[int, int],
    selected: set[int],
    terminal: int,
) -> int:
    """Materialize the unique witness represented by a true W-bit."""
    terminal_set = set(terminals)
    candidates = [
        v for v in component.nodes
        if v not in terminal_set and v not in selected
        and local_signature(component, v, selected) == frozenset({terminal})
    ]
    if len(candidates) != 1:
        raise AssertionError(
            f"expected exactly one singleton witness for {terminal}, found {candidates}"
        )
    return candidates[0]


def materialize_predicted_pairs(
    descriptors: list[tuple[Any, ...]],
    graph: nx.Graph,
    component_a: nx.Graph,
    component_b: nx.Graph,
    terminals_a: tuple[int, int],
    terminals_b: tuple[int, int],
    selected_a: set[int],
    selected_b: set[int],
) -> dict[frozenset[int], frozenset[int]]:
    """Turn criterion events into concrete vertex-pair/signature predictions."""
    selected = selected_a | selected_b
    predicted: dict[frozenset[int], frozenset[int]] = {}

    for event in descriptors:
        kind = event[0]
        if kind == "I":
            i = event[1]
            u = terminals_a[i]
            v = find_singleton_witness(
                component_b, terminals_b, selected_b, terminals_b[i]
            )
        elif kind == "II":
            i = event[1]
            u = find_singleton_witness(
                component_a, terminals_a, selected_a, terminals_a[i]
            )
            v = terminals_b[i]
        elif kind == "III":
            i, j = event[1], event[2]
            u, v = terminals_a[i], terminals_b[j]
        else:
            raise AssertionError(f"unknown collision descriptor: {event}")

        pair = frozenset((u, v))
        if len(pair) != 2 or pair in predicted:
            raise AssertionError(f"repeated or malformed predicted collision pair: {event}")
        sig_u = frozenset(set(graph.neighbors(u)) & selected)
        sig_v = frozenset(set(graph.neighbors(v)) & selected)
        if not sig_u or sig_u != sig_v:
            raise AssertionError(
                f"criterion event {event} did not materialize as equal nonempty signatures: "
                f"{u}:{sorted(sig_u)} vs {v}:{sorted(sig_v)}"
            )
        predicted[pair] = sig_u

    return predicted


def direct_duplicate_pairs(
    graph: nx.Graph,
    selected: set[int],
) -> tuple[dict[frozenset[int], frozenset[int]], list[int]]:
    """Independently recompute every outside signature in the original graph."""
    by_signature: dict[frozenset[int], list[int]] = defaultdict(list)
    undominated: list[int] = []
    for vertex in graph.nodes:
        if vertex in selected:
            continue
        signature = frozenset(set(graph.neighbors(vertex)) & selected)
        if not signature:
            undominated.append(vertex)
        else:
            by_signature[signature].append(vertex)

    duplicates: dict[frozenset[int], frozenset[int]] = {}
    for signature, vertices in by_signature.items():
        for u, v in itertools.combinations(vertices, 2):
            duplicates[frozenset((u, v))] = signature
    return duplicates, undominated


def prepare_case(case: dict[str, Any]) -> tuple[
    nx.Graph, nx.Graph, nx.Graph, tuple[int, int], tuple[int, int]
]:
    graph = nx.from_graph6_bytes(case["graph6"].encode("ascii"))
    if graph.number_of_nodes() != case["order"]:
        raise AssertionError("manifest order does not match graph6 order")
    cut = [tuple(edge) for edge in case["cut"]]
    if len(cut) != 2 or any(not graph.has_edge(*edge) for edge in cut):
        raise AssertionError("manifest cut must consist of two existing edges")

    cut_graph = graph.copy()
    cut_graph.remove_edges_from(cut)
    components = [
        graph.subgraph(nodes).copy()
        for nodes in nx.connected_components(cut_graph)
    ]
    if len(components) != 2:
        raise AssertionError(f"cut removal produced {len(components)} components")
    components.sort(key=lambda h: (h.number_of_nodes(), tuple(sorted(h.nodes))))
    component_a, component_b = components

    terminals_a: list[int | None] = [None, None]
    terminals_b: list[int | None] = [None, None]
    for i, (u, v) in enumerate(cut):
        if u in component_a and v in component_b:
            terminals_a[i], terminals_b[i] = u, v
        elif v in component_a and u in component_b:
            terminals_a[i], terminals_b[i] = v, u
        else:
            raise AssertionError(f"cut edge {(u, v)} does not cross the components")

    return (
        graph,
        component_a,
        component_b,
        (int(terminals_a[0]), int(terminals_a[1])),
        (int(terminals_b[0]), int(terminals_b[1])),
    )


def check_case(case: dict[str, Any]) -> dict[str, Any]:
    graph, a, b, terminals_a, terminals_b = prepare_case(case)
    grouped_a = enumerate_side_configurations(a, terminals_a, terminals_b)
    grouped_b = enumerate_side_configurations(b, terminals_b, terminals_a)

    local_pairs = 0
    state_pairs = 0
    invalid_by_criterion = 0
    invalid_by_direct = 0
    predicted_collision_pairs = 0
    direct_collision_pairs = 0
    multiplicity: Counter[int] = Counter()
    collision_categories: Counter[str] = Counter()
    gamma: int | None = None
    gamma_set_count = 0
    state_counts: dict[str, dict[str, int]] = {"A": {}, "B": {}}

    for side, grouped in (("A", grouped_a), ("B", grouped_b)):
        for external_mask in range(4):
            state_counts[side][str(external_mask)] = len(grouped[external_mask])

    # The selected-terminal mask on each side is the other side's external mask.
    for mask_a in range(4):
        for mask_b in range(4):
            groups_a = [
                (key, configs) for key, configs in grouped_a[mask_b].items()
                if key[0] == mask_a
            ]
            groups_b = [
                (key, configs) for key, configs in grouped_b[mask_a].items()
                if key[0] == mask_b
            ]
            for state_a, configs_a in groups_a:
                for state_b, configs_b in groups_b:
                    state_pairs += 1
                    descriptors = compose_boundary_states(state_a, state_b)
                    predicted_bad = bool(descriptors)
                    weight = len(configs_a) * len(configs_b)
                    local_pairs += weight

                    if predicted_bad:
                        invalid_by_criterion += weight
                        predicted_collision_pairs += weight * len(descriptors)
                        multiplicity[len(descriptors)] += weight
                        for event in descriptors:
                            if event[0] == "I":
                                collision_categories["A_terminal_vs_B_internal"] += weight
                            elif event[0] == "II":
                                collision_categories["A_internal_vs_B_terminal"] += weight
                            else:
                                collision_categories["A_terminal_vs_B_terminal"] += weight

                    total_cost = (
                        state_a[3] + state_a[0].bit_count()
                        + state_b[3] + state_b[0].bit_count()
                    )

                    # Check every concrete configuration pair, not merely one
                    # representative for each compressed-state pair.
                    for config_a in configs_a:
                        selected_a = set(config_a["selected"])
                        for config_b in configs_b:
                            selected_b = set(config_b["selected"])
                            selected = selected_a | selected_b
                            predicted = materialize_predicted_pairs(
                                descriptors, graph, a, b, terminals_a, terminals_b,
                                selected_a, selected_b,
                            )
                            direct, undominated = direct_duplicate_pairs(graph, selected)
                            if undominated:
                                raise AssertionError(
                                    "side-admissible pair had undominated vertices: "
                                    f"{undominated}"
                                )
                            if predicted != direct:
                                raise AssertionError(
                                    "compressed criterion disagrees with direct graph check; "
                                    f"state_A={state_a}, state_B={state_b}, "
                                    f"predicted={predicted}, direct={direct}"
                                )
                            if bool(direct) != predicted_bad:
                                raise AssertionError("criterion decision mismatch")
                            if direct:
                                invalid_by_direct += 1
                                direct_collision_pairs += len(direct)

                            # Count all valid unions to recover the exact optimum.
                            if not direct:
                                if gamma is None or total_cost < gamma:
                                    gamma = total_cost
                                    gamma_set_count = 0
                                if total_cost == gamma:
                                    gamma_set_count += 1

    if invalid_by_criterion != invalid_by_direct:
        raise AssertionError(
            f"invalid-pair totals differ: criterion={invalid_by_criterion}, "
            f"direct={invalid_by_direct}"
        )
    if predicted_collision_pairs != direct_collision_pairs:
        raise AssertionError(
            f"collision-pair totals differ: criterion={predicted_collision_pairs}, "
            f"direct={direct_collision_pairs}"
        )

    return {
        "order": case["order"],
        "graph6": case["graph6"],
        "component_orders": [a.number_of_nodes(), b.number_of_nodes()],
        "locally_compatible_configuration_pairs": local_pairs,
        "compressed_state_pairs_checked": state_pairs,
        "compressed_states_by_external_mask": state_counts,
        "invalid_pairs_predicted": invalid_by_criterion,
        "invalid_pairs_direct": invalid_by_direct,
        "collision_pairs_predicted": predicted_collision_pairs,
        "collision_pairs_direct": direct_collision_pairs,
        "collision_multiplicity_histogram": {
            str(k): v for k, v in sorted(multiplicity.items())
        },
        "collision_categories_predicted": dict(sorted(collision_categories.items())),
        "whole_graph_gamma_LD": gamma,
        "whole_graph_minimum_set_count": gamma_set_count,
        "status": "PASS",
    }


def main() -> int:
    cases = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for case in cases:
        print(json.dumps(check_case(case), sort_keys=True))
    print(json.dumps({"cases_checked": len(cases), "overall_status": "PASS"}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

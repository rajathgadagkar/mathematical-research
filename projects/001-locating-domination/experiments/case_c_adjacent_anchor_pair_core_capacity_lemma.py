#!/usr/bin/env python3
"""Audit the repeated terminal-complement endpoint obstruction for adjacent anchors.

The audit targets the 22 two-square minimal local-obstruction cores in the
two-terminal / adjacent-anchor part of the complete five-clause certificate
census.  It checks that one width-two square clause forces a unique footprint
which gives a terminal-complement endpoint z two nonmatching neighbours;
the other square clause contains z but omits both of those neighbours, so it
must add a third nonmatching neighbour at z.

The finite audit is evidence for the stated graph-theoretic lemma.  It is not
a full graph-realizability theorem, and it is explicitly limited to the
two-terminal adjacent-anchor branch of the five-clause abstract census.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

try:
    import case_c_five_clause_all_compositions_local_geometry_audit as geometry
    import case_c_five_clause_obstruction_certificates as certificates
except ImportError:  # direct execution from repository root
    EXPERIMENTS = Path(__file__).resolve().parent
    if str(EXPERIMENTS) not in sys.path:
        sys.path.insert(0, str(EXPERIMENTS))
    import case_c_five_clause_all_compositions_local_geometry_audit as geometry
    import case_c_five_clause_obstruction_certificates as certificates

Edge = tuple[str, str]


def _edge_set(raw_edges: Iterable[Iterable[str]]) -> set[Edge]:
    return {geometry.norm_edge(str(edge[0]), str(edge[1])) for edge in raw_edges}


def _terminal_data(formula: list[list[list[Any]]]) -> dict[str, str]:
    if len(formula) != 5 or len(formula[0]) != 1 or len(formula[1]) != 1:
        raise ValueError("expected two unit terminal clauses and three C4 clauses")
    if int(formula[0][0][0]) == int(formula[1][0][0]):
        raise ValueError("the two terminal clauses must use distinct matching variables")
    r_a = geometry.literal_vertex(formula[0][0])
    r_b = geometry.literal_vertex(formula[1][0])
    return {
        "r_a": r_a,
        "r_b": r_b,
        "z_a": geometry.mate_vertex(r_a),
        "z_b": geometry.mate_vertex(r_b),
    }


def _third_edge_at_raw_vertex(option: dict[str, Any], vertex: str) -> Edge:
    """Return the unique x-p_x / y-p_y edge incident with a raw vertex."""
    x, y = option["outside_pair"]
    p_x, p_y = option["third_neighbours_in_outside_order"]
    third_edges = (geometry.norm_edge(x, p_x), geometry.norm_edge(y, p_y))
    hits = [edge for edge in third_edges if vertex in edge]
    if len(hits) != 1:
        raise ValueError(
            f"raw vertex {vertex} must lie in exactly one third-neighbour edge; "
            f"got {hits} for option {option.get('option_id')}"
        )
    return hits[0]


def _option_is_base_feasible(
    option: dict[str, Any],
    base_edges: set[Edge],
    matching_edges: set[Edge],
    forbidden_edges: set[Edge],
    caps: dict[str, int],
) -> tuple[bool, str | None]:
    return geometry._partial_valid(
        base_edges | _edge_set(option["nonmatching_edges"]),
        matching_edges,
        forbidden_edges,
        caps,
    )


def _analyse_pair_core(
    class_row: dict[str, Any],
    core: dict[str, Any],
) -> dict[str, Any]:
    """Verify and analyse one two-square core using the terminal-complement lemma."""
    composition = class_row.get("composition")
    if composition != "two_terminals_adjacent":
        raise ValueError("pair-core lemma requires two_terminals_adjacent composition")

    formula = class_row["formula"]
    variable_count = int(class_row["variable_count"])
    valid_mus, error = geometry.validate_abstract_mus(
        formula, variable_count, composition
    )
    if not valid_mus:
        raise ValueError(f"source formula is not a five-clause MUS: {error}")

    square_clauses = formula[2:]
    indices = core.get("square_clause_indices", [])
    if len(indices) != 2 or len(set(indices)) != 2:
        raise ValueError("expected an inclusion-minimal two-square core")
    indices = [int(i) for i in indices]
    if any(i < 0 or i >= len(square_clauses) for i in indices):
        raise ValueError("square-clause index outside source formula")
    if core.get("square_clauses") != [square_clauses[i] for i in indices]:
        raise ValueError("certificate core clauses do not match source formula")
    if core.get("obstruction_kind") != "degree_capacity_only":
        raise ValueError("expected a degree-capacity-only two-square core")
    if core.get("tree_replay_verified") is not True or core.get("minimality_verified") is not True:
        raise ValueError("pair core lacks verified exhaustive/minimality flags")

    if not certificates.verify_search_tree(
        formula, variable_count, composition, tuple(indices),
        core.get("exhaustive_search_tree", {}),
    ):
        raise ValueError("stored exhaustive pair-core search tree failed replay")

    deletion_rows = core.get("minimality_deletion_witnesses", [])
    if len(deletion_rows) != 2:
        raise ValueError("a two-square MUS core needs two deletion witnesses")
    for removed, deletion in zip(indices, deletion_rows):
        remaining = [i for i in indices if i != removed]
        if (
            deletion.get("removed_square_clause_index") != removed
            or deletion.get("remaining_square_clause_indices") != remaining
            or not certificates.verify_feasible_witness(
                formula, variable_count, composition,
                tuple(remaining), deletion.get("feasible_witness", {}),
            )
        ):
            raise ValueError("a pair-core minimality deletion witness failed replay")

    domains_ok = certificates.verify_footprint_domains(
        formula, variable_count, composition, class_row.get("footprint_domains", [])
    )
    if not domains_ok:
        raise ValueError("stored square-footprint domains failed independent reconstruction")
    domains = {
        int(domain["square_clause_index"]): domain["options"]
        for domain in class_row["footprint_domains"]
    }
    if core.get("option_counts") != [len(domains[i]) for i in indices]:
        raise ValueError("certificate option counts do not match reconstructed domains")

    terminal = _terminal_data(formula)
    r_a, r_b = terminal["r_a"], terminal["r_b"]
    z_a, z_b = terminal["z_a"], terminal["z_b"]
    terminal_variables = {int(formula[0][0][0]), int(formula[1][0][0])}

    base_edges, forbidden_edges, base_error = geometry._terminal_base_edges(
        composition, formula
    )
    if base_error:
        raise ValueError(base_error)
    matching_edges = geometry.base_matching(variable_count)
    caps = geometry.nonmatching_caps(variable_count)
    base_ok, base_reason = geometry._partial_valid(
        set(base_edges), matching_edges, forbidden_edges, caps
    )
    if not base_ok:
        raise ValueError(f"terminal base itself is invalid: {base_reason}")

    # The seed is a width-two C4 clause containing the mate of exactly one
    # terminal-neighbour endpoint.  In four cores both clauses have width two;
    # either is a valid seed, and choosing the smaller source index is stable.
    width_two_positions = [
        position for position, index in enumerate(indices)
        if len(square_clauses[index]) == 2
    ]
    if not width_two_positions:
        raise ValueError("pair core has no width-two terminal-complement seed clause")
    seed_position = width_two_positions[0]
    other_position = 1 - seed_position
    seed_index = indices[seed_position]
    other_index = indices[other_position]
    seed_clause = square_clauses[seed_index]
    other_clause = square_clauses[other_index]

    seed_vertices = {geometry.literal_vertex(literal) for literal in seed_clause}
    terminal_complements = {z_a, z_b}
    shared_terminal_complements = seed_vertices & terminal_complements
    if len(shared_terminal_complements) != 1:
        raise ValueError("width-two seed must contain exactly one terminal-complement endpoint")
    z = next(iter(shared_terminal_complements))
    side = "A" if z == z_a else "B"
    anchor = side
    other_anchor = "B" if side == "A" else "A"
    terminal_leaf = "a" if side == "A" else "b"
    terminal_mate = r_a if side == "A" else r_b
    terminal_variable = int(formula[0][0][0]) if side == "A" else int(formula[1][0][0])

    other_seed_vertices = seed_vertices - {z}
    if len(other_seed_vertices) != 1:
        raise ValueError("width-two seed must have exactly one other literal endpoint")
    w = next(iter(other_seed_vertices))
    seed_variables = {int(literal[0]) for literal in seed_clause}
    if seed_variables & ({int(formula[0][0][0]), int(formula[1][0][0])} - {terminal_variable}):
        raise ValueError("seed clause unexpectedly uses the other terminal matching variable")
    if len(seed_variables & terminal_variables) != 1:
        raise ValueError("seed clause must use exactly one terminal matching variable")

    raw_seed_sets = geometry.c4_raw_vertex_sets(seed_clause)
    raw_other_sets = geometry.c4_raw_vertex_sets(other_clause)
    if len(raw_seed_sets) != 1 or len(raw_other_sets) != 1:
        raise ValueError("width-two/three/four raw-set count is outside this pair-lemma pattern")
    raw_seed = set(raw_seed_sets[0])
    raw_other = set(raw_other_sets[0])
    if raw_seed != {"A", "B", z, w}:
        raise ValueError("seed raw set is not exactly {A,B,z,w}")
    if z not in raw_other:
        raise ValueError("the second square raw set does not contain the repeated endpoint z")
    if {terminal_leaf, w} & raw_other:
        raise ValueError("the second square raw set contains a neighbour already forced at z")
    if {r_a, r_b} & raw_other:
        raise ValueError("the second square raw set unexpectedly contains a terminal mate")
    # The only free raw-set overlap is z; when both clauses have width two,
    # the anchors A,B are also common padding vertices.
    if (raw_seed & raw_other) - {"A", "B"} != {z}:
        raise ValueError("the two raw sets do not have exactly the common free endpoint z")

    seed_options = domains[seed_index]
    other_options = domains[other_index]
    valid_seed_options = [
        option for option in seed_options
        if _option_is_base_feasible(
            option, set(base_edges), matching_edges, forbidden_edges, caps
        )[0]
    ]
    if len(valid_seed_options) != 1:
        raise ValueError(
            f"expected one base-feasible seed footprint, found {len(valid_seed_options)}"
        )
    seed_option = valid_seed_options[0]
    expected_outside = {anchor, z}
    expected_third = {other_anchor, w}
    if (
        set(seed_option["outside_pair"]) != expected_outside
        or set(seed_option["third_neighbours_in_outside_order"]) != expected_third
    ):
        raise ValueError("unique seed footprint has an unexpected outside/third-neighbour role")

    seed_edges = set(base_edges) | _edge_set(seed_option["nonmatching_edges"])
    seed_z_neighbours = {
        v for edge in seed_edges if z in edge
        for v in edge if v != z
    }
    if seed_z_neighbours != {terminal_leaf, w}:
        raise ValueError(
            f"seed footprint should give z exactly neighbours {terminal_leaf},{w}; "
            f"got {sorted(seed_z_neighbours)}"
        )
    if len(seed_z_neighbours) != caps[z]:
        raise ValueError("seed footprint does not saturate the nonmatching capacity of z")

    # Every second-square footprint has one third-neighbour edge at z.  Since
    # the second raw set omits a and w, that edge is new relative to the seed.
    second_square_edges_at_z: list[dict[str, Any]] = []
    all_second_square_options_overload_z = True
    for option in other_options:
        third_edge = _third_edge_at_raw_vertex(option, z)
        third_other_endpoint = third_edge[0] if third_edge[1] == z else third_edge[1]
        if third_other_endpoint in {terminal_leaf, w}:
            all_second_square_options_overload_z = False
            raise ValueError(
                f"second-square option {option['option_id']} reuses a seed neighbour of z"
            )
        if third_edge in seed_edges:
            all_second_square_options_overload_z = False
            raise ValueError(
                f"second-square option {option['option_id']} repeats an existing z edge unexpectedly"
            )
        combined = seed_edges | _edge_set(option["nonmatching_edges"])
        combined_z_neighbours = {
            v for edge in combined if z in edge
            for v in edge if v != z
        }
        if len(combined_z_neighbours) <= caps[z]:
            raise ValueError(
                f"second-square option {option['option_id']} did not exceed z's capacity"
            )
        ok, reason = geometry._partial_valid(
            combined, matching_edges, forbidden_edges, caps
        )
        if ok or reason != "nonmatching_degree_capacity_exceeded":
            all_second_square_options_overload_z = False
            raise ValueError(
                f"second-square option {option['option_id']} did not overload z by degree capacity"
            )
        second_square_edges_at_z.append({
            "option_id": option["option_id"],
            "third_neighbour_edge_at_z": list(third_edge),
            "new_neighbour_of_z": third_other_endpoint,
        })

    # Independently replay every product-domain pair.  The stored tree replay
    # is also checked above; this explicit loop verifies the claimed reason.
    full_pair_combinations = 0
    all_full_combinations_degree_rejected = True
    for seed_option_any in seed_options:
        for other_option in other_options:
            full_pair_combinations += 1
            combined = (
                set(base_edges)
                | _edge_set(seed_option_any["nonmatching_edges"])
                | _edge_set(other_option["nonmatching_edges"])
            )
            ok, reason = geometry._partial_valid(
                combined, matching_edges, forbidden_edges, caps
            )
            if ok or reason != "nonmatching_degree_capacity_exceeded":
                all_full_combinations_degree_rejected = False
                raise ValueError(
                    "a product-domain footprint pair was not rejected by degree capacity"
                )

    return {
        "class_key": class_row["class_key"],
        "square_clause_indices": indices,
        "square_clauses": [seed_clause, other_clause],
        "clause_widths": [len(seed_clause), len(other_clause)],
        "seed_square_index": seed_index,
        "other_square_index": other_index,
        "terminal_side": side,
        "terminal_neighbor": terminal_mate,
        "repeated_endpoint": z,
        "seed_other_endpoint": w,
        "seed_raw_set": sorted(raw_seed),
        "other_raw_set": sorted(raw_other),
        "raw_set_intersection": sorted(raw_seed & raw_other),
        "seed_domain_size": len(seed_options),
        "other_domain_size": len(other_options),
        "base_feasible_seed_option_id": seed_option["option_id"],
        "base_feasible_seed_outside_pair": seed_option["outside_pair"],
        "base_feasible_seed_third_neighbours": seed_option["third_neighbours_in_outside_order"],
        "seed_nonmatching_neighbours_of_repeated_endpoint": sorted(seed_z_neighbours),
        "other_square_options": second_square_edges_at_z,
        "full_pair_combinations_checked": full_pair_combinations,
        "all_other_options_overload_repeated_endpoint": all_second_square_options_overload_z,
        "all_product_combinations_degree_rejected": all_full_combinations_degree_rejected,
        "search_tree_replay_verified": True,
        "minimality_deletion_witnesses_verified": True,
        "source_mus_rechecked": True,
    }


def audit(data: dict[str, Any], *, require_complete: bool = False) -> dict[str, Any]:
    if data.get("record_type") != "case_c_five_clause_local_obstruction_certificates":
        raise ValueError("input is not a five-clause local-obstruction certificate file")
    classes = data.get("classes")
    if not isinstance(classes, list):
        raise ValueError("certificate input has no classes array")

    branch_rows = [row for row in classes if row.get("composition") == "two_terminals_adjacent"]
    analysed: list[dict[str, Any]] = []
    branch_core_histogram: Counter[str] = Counter()
    for class_row in branch_rows:
        for core in class_row.get("minimal_obstruction_cores", []):
            indices = core.get("square_clause_indices", [])
            branch_core_histogram[str(len(indices))] += 1
            if len(indices) == 2:
                analysed.append(_analyse_pair_core(class_row, core))
            elif len(indices) not in {1}:
                raise ValueError("unexpected obstruction core size in two-terminal adjacent branch")

    width_pattern_histogram = Counter(
        "+".join(map(str, sorted(row["clause_widths"]))) for row in analysed
    )
    side_histogram = Counter(row["terminal_side"] for row in analysed)
    source_classes = len({row["class_key"] for row in analysed})
    full_combinations = sum(row["full_pair_combinations_checked"] for row in analysed)
    second_options = sum(len(row["other_square_options"]) for row in analysed)

    counts = {
        "two_terminal_adjacent_classes": len(branch_rows),
        "all_two_terminal_adjacent_cores": sum(branch_core_histogram.values()),
        "branch_core_size_histogram": dict(sorted(branch_core_histogram.items(), key=lambda item: int(item[0]))),
        "two_square_cores_explained": len(analysed),
        "source_classes_with_two_square_cores": source_classes,
        "seed_side_histogram": dict(sorted(side_histogram.items())),
        "clause_width_pattern_histogram": dict(sorted(width_pattern_histogram.items())),
        "seed_base_feasible_footprints": len(analysed),
        "second_square_options_checked": second_options,
        "full_pair_combinations_checked": full_combinations,
        "all_second_square_options_overload_repeated_endpoint": all(
            row["all_other_options_overload_repeated_endpoint"] for row in analysed
        ),
        "all_full_pair_combinations_degree_rejected": all(
            row["all_product_combinations_degree_rejected"] for row in analysed
        ),
        "all_search_trees_replay_verified": all(
            row["search_tree_replay_verified"] for row in analysed
        ),
        "all_minimality_deletion_witnesses_verified": all(
            row["minimality_deletion_witnesses_verified"] for row in analysed
        ),
    }

    if require_complete:
        source_counts = data.get("counts", {})
        if (
            len(classes) != 224
            or source_counts.get("local_instances") != 224
            or source_counts.get("abstract_classes") != 212
            or source_counts.get("minimal_obstruction_cores") != 723
        ):
            raise ValueError("expected complete 212-class / 224-instance / 723-core certificate census")
        checks = (
            "all_source_formulas_rechecked_as_mus",
            "all_footprint_domains_replay_verified",
            "all_certificate_trees_replay_verified",
            "all_minimality_deletion_witnesses_verified",
        )
        if any(source_counts.get(key) is not True for key in checks):
            raise ValueError("source certificates do not report all independent checks passed")
        expected = {
            "two_terminal_adjacent_classes": 44,
            "all_two_terminal_adjacent_cores": 95,
            "branch_core_size_histogram": {"1": 73, "2": 22},
            "two_square_cores_explained": 22,
            "source_classes_with_two_square_cores": 15,
            "seed_side_histogram": {"A": 11, "B": 11},
            "clause_width_pattern_histogram": {"2+2": 4, "2+4": 18},
            "seed_base_feasible_footprints": 22,
            "second_square_options_checked": 264,
            "full_pair_combinations_checked": 3168,
        }
        for key, value in expected.items():
            if counts[key] != value:
                raise ValueError(f"expected {key}={value}, got {counts[key]}")
        for key in (
            "all_second_square_options_overload_repeated_endpoint",
            "all_full_pair_combinations_degree_rejected",
            "all_search_trees_replay_verified",
            "all_minimality_deletion_witnesses_verified",
        ):
            if counts[key] is not True:
                raise ValueError(f"expected {key}=true")

    return {
        "record_type": "case_c_adjacent_anchor_pair_core_capacity_lemma_audit",
        "source_record_type": data.get("record_type"),
        "scope": (
            "Reconstructs all two-square minimal obstruction cores in the two-terminal adjacent-anchor branch. "
            "For each, it checks a width-two terminal-complement square with a unique base-feasible footprint, "
            "then verifies that the other square necessarily adds a new nonmatching neighbour to the same "
            "already-saturated endpoint."
        ),
        "lemma_summary": (
            "If N(A)={a,B,r_a}, N(B)={b,A,r_b}, z=m(r_a), and a width-two square has raw set "
            "{A,B,z,w} with w outside both terminal matching pairs, its only degree-feasible footprint is "
            "the alternating square with outside pair {A,z} and third neighbours {B,w}. It forces the "
            "nonmatching edges az and zw. Any second alternating square whose raw set contains z but omits "
            "a and w adds a third nonmatching neighbour at z, and is impossible. The B case is symmetric."
        ),
        "counts": counts,
        "analysed_cores": analysed,
        "logical_caution": (
            "The graph-theoretic argument is a conditional degree-capacity lemma. The audit checks its exact "
            "hypotheses on all 22 two-square cores in the finite abstract five-clause certificate census. "
            "This is not a proof that all Case-C graphs or all five-clause MUS compositions are excluded; "
            "the raw-clause-to-square correspondence and other compositions/core sizes remain separate proof obligations."
        ),
    }


def render_report(result: dict[str, Any]) -> str:
    lines = [
        "ADJACENT-ANCHOR TWO-SQUARE ENDPOINT-SATURATION AUDIT",
        "=" * 88,
        result["lemma_summary"],
        "",
        "COUNTS",
        "-" * 88,
        json.dumps(result["counts"], indent=2, sort_keys=True),
        "",
        "PER-CORE STRUCTURAL DATA",
        "-" * 88,
    ]
    for row in result["analysed_cores"]:
        lines.append(
            f"{row['class_key']}: clauses={row['square_clause_indices']} "
            f"widths={row['clause_widths']} terminal_side={row['terminal_side']} "
            f"z={row['repeated_endpoint']} w={row['seed_other_endpoint']} "
            f"seed_option={row['base_feasible_seed_option_id']} "
            f"product_pairs={row['full_pair_combinations_checked']}"
        )
        lines.append(
            f"  seed_raw={row['seed_raw_set']} other_raw={row['other_raw_set']} "
            f"intersection={row['raw_set_intersection']}"
        )
        for option in row["other_square_options"]:
            lines.append(
                f"  other_option={option['option_id']} third_edge_at_z="
                f"{option['third_neighbour_edge_at_z']} new_neighbour={option['new_neighbour_of_z']}"
            )
    lines.extend([
        "",
        "LOGICAL LIMITATION",
        "-" * 88,
        result["logical_caution"],
    ])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-json", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    data = json.loads(args.input_json.read_text(encoding="utf-8"))
    result = audit(data, require_complete=True)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(
        json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8"
    )
    args.report.write_text(render_report(result), encoding="utf-8")
    print(json.dumps(result["counts"], indent=2, sort_keys=True))
    print(f"JSON: {args.output_json}")
    print(f"Report: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

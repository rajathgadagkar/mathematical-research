#!/usr/bin/env python3
"""Audit the adjacent-anchor single-square dichotomy for five-clause Case-C MUSes.

The audit isolates the 73 singleton local-obstruction cores in the
 two-terminal / adjacent-anchor branch.  It checks the raw-square footprints
against the existing terminal base edges and distinguishes:

* width-three clauses, where each possible raw set contains one isolated
  saturated anchor;
* width-two clauses disjoint from the two terminal matching pairs, where
  every square footprint overloads A or B; and
* width-two clauses containing the complement of exactly one terminal unit,
  for which an explicit admissible footprint is constructed.

This is an audit of the relaxed local-footprint model.  It is not a complete
Case-C graph-realizability theorem.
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
except ImportError:  # pragma: no cover - direct execution from repository root
    EXPERIMENTS = Path(__file__).resolve().parent
    if str(EXPERIMENTS) not in sys.path:
        sys.path.insert(0, str(EXPERIMENTS))
    import case_c_five_clause_all_compositions_local_geometry_audit as geometry
    import case_c_five_clause_obstruction_certificates as certificates

Edge = tuple[str, str]


def _selected_square_clauses(formula: list[list[list[Any]]]) -> tuple[list[list[list[Any]]], int]:
    return formula[2:], 2


def _edge_degrees(edges: Iterable[Edge]) -> Counter[str]:
    degree: Counter[str] = Counter()
    for u, v in edges:
        degree[u] += 1
        degree[v] += 1
    return degree


def _overloaded_vertices(
    nonmatching_edges: set[Edge], caps: dict[str, int]
) -> dict[str, dict[str, int]]:
    degree = _edge_degrees(nonmatching_edges)
    return {
        vertex: {"degree": degree[vertex], "capacity": capacity}
        for vertex, capacity in sorted(caps.items())
        if degree[vertex] > capacity
    }


def _terminal_neighbourhoods(
    formula: list[list[list[Any]]]
) -> tuple[str, str, dict[str, set[str]]]:
    if len(formula) != 5 or len(formula[0]) != 1 or len(formula[1]) != 1:
        raise ValueError("expected two unit terminal clauses and three C4 clauses")
    r_a = geometry.literal_vertex(formula[0][0])
    r_b = geometry.literal_vertex(formula[1][0])
    return r_a, r_b, {
        "A": {"a", "B", r_a},
        "B": {"b", "A", r_b},
    }


def _isolated_anchor(raw_vertices: Iterable[str], anchor: str, neighbours: set[str]) -> bool:
    raw = set(raw_vertices)
    return anchor in raw and raw.difference({anchor}).isdisjoint(neighbours)


def _option_rows_by_raw_set(
    options: list[dict[str, Any]],
) -> dict[tuple[str, ...], list[dict[str, Any]]]:
    grouped: dict[tuple[str, ...], list[dict[str, Any]]] = {}
    for option in options:
        key = tuple(sorted(option["raw_vertices"]))
        grouped.setdefault(key, []).append(option)
    return grouped


def _escape_option_for_terminal_complement(
    clause: list[list[Any]],
    r_a: str,
    r_b: str,
    options: list[dict[str, Any]],
) -> dict[str, Any] | None:
    """Find the explicit A--m(r_a) or B--m(r_b) escape footprint, if present."""
    clause_vertices = {geometry.literal_vertex(literal) for literal in clause}
    mate_ra = geometry.mate_vertex(r_a)
    mate_rb = geometry.mate_vertex(r_b)
    candidates: list[tuple[str, str, str, str]] = []
    if mate_ra in clause_vertices:
        # Outside pair (A, mate(r_a)); third neighbours (B, q).
        q_values = sorted(clause_vertices - {mate_ra})
        for q in q_values:
            candidates.append(("A", mate_ra, "B", q))
    if mate_rb in clause_vertices:
        # Outside pair (B, mate(r_b)); third neighbours (A, q).
        q_values = sorted(clause_vertices - {mate_rb})
        for q in q_values:
            candidates.append(("B", mate_rb, "A", q))

    for x, y, px, py in candidates:
        for option in options:
            if (
                option.get("outside_pair") == [x, y]
                and option.get("third_neighbours_in_outside_order") == [px, py]
            ):
                return option
    return None


def construct_terminal_complement_escape(
    formula: list[list[list[Any]]], variable_count: int, clause: list[list[Any]]
) -> dict[str, Any]:
    """Construct the explicit feasible footprint when a width-two clause
    contains the complement of exactly one terminal unit literal.

    If r_a is a terminal unit literal and its complement r_a_bar occurs in
    the C4 clause (r_a_bar OR q), use outside pair (A, r_a_bar) and third
    neighbours (B, q).  The r_b case is symmetric.
    """
    if len(clause) != 2:
        raise ValueError("terminal-complement escape is stated for a width-two clause")
    r_a, r_b, _ = _terminal_neighbourhoods(formula)
    clause_vertices = {geometry.literal_vertex(literal) for literal in clause}
    mate_ra = geometry.mate_vertex(r_a)
    mate_rb = geometry.mate_vertex(r_b)
    terminal_variables = {int(formula[0][0][0]), int(formula[1][0][0])}
    clause_variables = {int(literal[0]) for literal in clause}
    shared_variables = clause_variables & terminal_variables
    if len(shared_variables) != 1 or (mate_ra in clause_vertices) == (mate_rb in clause_vertices):
        raise ValueError("expected exactly one terminal variable, with its complementary literal")
    _, forbidden_edges, base_error = geometry._terminal_base_edges(
        "two_terminals_adjacent", formula
    )
    if base_error:
        raise ValueError(base_error)
    matching_edges = geometry.base_matching(variable_count)
    options = geometry.square_options(clause, matching_edges, forbidden_edges)
    option = _escape_option_for_terminal_complement(clause, r_a, r_b, options)
    if option is None:
        raise AssertionError("the explicit terminal-complement footprint is absent")
    base_edges, _, base_error = geometry._terminal_base_edges(
        "two_terminals_adjacent", formula
    )
    if base_error:
        raise ValueError(base_error)
    caps = geometry.nonmatching_caps(variable_count)
    merged = set(base_edges) | geometry._normalise_edges(option["nonmatching_edges"])
    valid, reason = geometry._partial_valid(
        merged, matching_edges, forbidden_edges, caps
    )
    if not valid:
        raise AssertionError(f"explicit terminal-complement footprint is invalid: {reason}")
    return {
        "outside_pair": option["outside_pair"],
        "third_neighbours_in_outside_order": option["third_neighbours_in_outside_order"],
        "forced_nonmatching_edges": [list(edge) for edge in sorted(merged)],
        "degree_valid": True,
        "triangle_free": True,
    }


def _analyse_core(
    class_row: dict[str, Any], core: dict[str, Any]
) -> dict[str, Any]:
    composition = class_row.get("composition")
    if composition != "two_terminals_adjacent":
        raise ValueError("single-square analysis requires two_terminals_adjacent composition")

    formula = class_row["formula"]
    variable_count = int(class_row["variable_count"])
    valid_mus, error = geometry.validate_abstract_mus(
        formula, variable_count, composition
    )
    if not valid_mus:
        raise ValueError(f"invalid source MUS {class_row.get('class_key')}: {error}")

    indices = core.get("square_clause_indices", [])
    if len(indices) != 1:
        raise ValueError("core is not a singleton-square core")
    square_clauses, offset = _selected_square_clauses(formula)
    square_index = int(indices[0])
    if square_index < 0 or square_index >= len(square_clauses):
        raise ValueError("square clause index is out of range")
    clause = square_clauses[square_index]
    if core.get("square_clauses") != [clause]:
        raise ValueError("certificate square clause does not match source formula")
    if core.get("obstruction_kind") != "degree_capacity_only":
        raise ValueError("expected a degree-capacity-only singleton obstruction")
    if core.get("tree_replay_verified") is not True or core.get("minimality_verified") is not True:
        raise ValueError("source singleton core lacks verified tree/minimality flags")

    tree_ok = certificates.verify_search_tree(
        formula,
        variable_count,
        composition,
        (square_index,),
        core["exhaustive_search_tree"],
    )
    if not tree_ok:
        raise ValueError(f"certificate tree failed independent replay for {class_row.get('class_key')}")

    deletion_rows = core.get("minimality_deletion_witnesses", [])
    if len(deletion_rows) != 1:
        raise ValueError("singleton core must carry exactly one deletion witness")
    deletion = deletion_rows[0]
    if (
        deletion.get("removed_square_clause_index") != square_index
        or deletion.get("remaining_square_clause_indices") != []
        or not certificates.verify_feasible_witness(
            formula, variable_count, composition, (), deletion.get("feasible_witness", {})
        )
    ):
        raise ValueError(f"singleton-core deletion witness failed replay for {class_row.get('class_key')}")

    r_a, r_b, anchor_neighbours = _terminal_neighbourhoods(formula)
    terminal_variables = {int(formula[0][0][0]), int(formula[1][0][0])}
    clause_variables = {int(literal[0]) for literal in clause}
    base_edges, forbidden_edges, base_error = geometry._terminal_base_edges(
        composition, formula
    )
    if base_error:
        raise ValueError(base_error)
    matching_edges = geometry.base_matching(variable_count)
    caps = geometry.nonmatching_caps(variable_count)
    valid_base, base_reason = geometry._partial_valid(
        set(base_edges), matching_edges, forbidden_edges, caps
    )
    if not valid_base:
        raise ValueError(f"terminal base is itself invalid: {base_reason}")

    raw_sets = geometry.c4_raw_vertex_sets(clause)
    options = geometry.square_options(clause, matching_edges, forbidden_edges)
    options_by_raw = _option_rows_by_raw_set(options)
    raw_rows: list[dict[str, Any]] = []
    all_options_blocked = True
    all_options_blocked_at_anchors = True
    all_options_blocked_at_isolated_anchor = True
    total_options = 0

    for raw in raw_sets:
        raw_key = tuple(sorted(raw))
        raw_options = options_by_raw.get(raw_key, [])
        if not raw_options:
            raise ValueError(f"raw set {raw_key} has no square footprint options")
        isolated = [
            anchor for anchor, neighbours in anchor_neighbours.items()
            if _isolated_anchor(raw, anchor, neighbours)
        ]
        option_details = []
        for option in raw_options:
            total_options += 1
            option_edges = geometry._normalise_edges(option["nonmatching_edges"])
            merged = set(base_edges) | option_edges
            valid, reason = geometry._partial_valid(
                merged, matching_edges, forbidden_edges, caps
            )
            overloaded = _overloaded_vertices(merged, caps)
            overloaded_anchors = sorted(set(overloaded) & {"A", "B"})
            if valid:
                all_options_blocked = False
                all_options_blocked_at_anchors = False
                all_options_blocked_at_isolated_anchor = False
            elif reason != "nonmatching_degree_capacity_exceeded":
                all_options_blocked = False
                all_options_blocked_at_anchors = False
                all_options_blocked_at_isolated_anchor = False
            if not overloaded_anchors:
                all_options_blocked_at_anchors = False
            if not set(isolated).intersection(overloaded):
                all_options_blocked_at_isolated_anchor = False
            option_details.append({
                "outside_pair": option["outside_pair"],
                "third_neighbours_in_outside_order": option["third_neighbours_in_outside_order"],
                "overloaded_vertices": overloaded,
                "overloaded_anchors": overloaded_anchors,
                "valid": valid,
                "rejection_reason": reason,
            })

        raw_rows.append({
            "raw_vertices": list(raw_key),
            "isolated_saturated_anchors": isolated,
            "square_options": len(raw_options),
            "all_options_blocked_at_isolated_anchor": (
                bool(isolated)
                and all(
                    (not item["valid"])
                    and item["rejection_reason"] == "nonmatching_degree_capacity_exceeded"
                    and bool(set(isolated) & set(item["overloaded_vertices"]))
                    for item in option_details
                )
            ),
            "all_options_blocked_at_one_of_A_B": (
                all(
                    (not item["valid"])
                    and item["rejection_reason"] == "nonmatching_degree_capacity_exceeded"
                    and bool(item["overloaded_anchors"])
                    for item in option_details
                )
            ),
            "option_details": option_details,
        })

    width = len(clause)
    if width == 3:
        if len(raw_sets) != 2:
            raise ValueError("width-three C4 clause should have two raw sets")
        if not all(row["all_options_blocked_at_isolated_anchor"] for row in raw_rows):
            raise ValueError("width-three raw set is not uniformly blocked by its isolated anchor")
        pattern = "width3_isolated_anchor"
    elif width == 2:
        if len(raw_sets) != 1 or set(raw_sets[0]) != {"A", "B", *{geometry.literal_vertex(x) for x in clause}}:
            raise ValueError("width-two C4 clause should produce the single {A,B,u,v} raw set")
        if not clause_variables.isdisjoint(terminal_variables):
            raise ValueError("width-two singleton obstruction unexpectedly overlaps a terminal variable")
        if not all(row["all_options_blocked_at_one_of_A_B"] for row in raw_rows):
            raise ValueError("width-two raw set has an option not blocked at A or B")
        pattern = "width2_joint_anchor_saturation"
    else:
        raise ValueError(f"unsupported C4 width {width}")

    if not all_options_blocked:
        raise ValueError("at least one footprint option is not degree-capacity rejected")
    if core.get("option_counts") != [len(options)]:
        raise ValueError("certificate option count differs from recomputed square domain")

    return {
        "class_key": class_row["class_key"],
        "composition": composition,
        "variable_count": variable_count,
        "terminal_literals": {"r_a": r_a, "r_b": r_b},
        "terminal_variables": sorted(terminal_variables),
        "formula_square_index": offset + square_index,
        "square_clause": clause,
        "clause_width": width,
        "pattern": pattern,
        "raw_sets": raw_rows,
        "square_options_checked": total_options,
        "all_options_degree_rejected": all_options_blocked,
        "all_options_rejected_at_A_or_B": all_options_blocked_at_anchors,
        "all_options_rejected_at_isolated_anchor": all_options_blocked_at_isolated_anchor,
    }


def audit(data: dict[str, Any], *, require_complete: bool = False) -> dict[str, Any]:
    if data.get("record_type") != "case_c_five_clause_local_obstruction_certificates":
        raise ValueError("input is not a five-clause local-obstruction certificate file")
    classes = data.get("classes")
    if not isinstance(classes, list):
        raise ValueError("certificate input has no classes array")

    class_rows = [row for row in classes if row.get("composition") == "two_terminals_adjacent"]
    analysed: list[dict[str, Any]] = []
    core_size_histogram: Counter[str] = Counter()
    all_branch_cores = 0
    for class_row in class_rows:
        formula = class_row["formula"]
        if not certificates.verify_footprint_domains(
            formula, int(class_row["variable_count"]),
            "two_terminals_adjacent", class_row.get("footprint_domains", [])
        ):
            raise ValueError(f"stored square-footprint domains failed replay for {class_row.get('class_key')}")
        valid_mus, error = geometry.validate_abstract_mus(
            formula, int(class_row["variable_count"]), "two_terminals_adjacent"
        )
        if not valid_mus:
            raise ValueError(f"invalid source MUS {class_row.get('class_key')}: {error}")
        for core in class_row.get("minimal_obstruction_cores", []):
            all_branch_cores += 1
            core_size = len(core.get("square_clause_indices", []))
            core_size_histogram[str(core_size)] += 1
            if core_size == 1:
                analysed.append(_analyse_core(class_row, core))

    width_histogram = Counter(str(row["clause_width"]) for row in analysed)
    pattern_histogram = Counter(row["pattern"] for row in analysed)
    raw_sets_checked = sum(len(row["raw_sets"]) for row in analysed)
    options_checked = sum(row["square_options_checked"] for row in analysed)
    counts = {
        "two_terminal_adjacent_classes": len(class_rows),
        "all_two_terminal_adjacent_cores": all_branch_cores,
        "all_branch_core_size_histogram": dict(sorted(core_size_histogram.items(), key=lambda item: int(item[0]))),
        "singleton_square_obstruction_cores": len(analysed),
        "singleton_clause_width_histogram": dict(sorted(width_histogram.items())),
        "pattern_histogram": dict(sorted(pattern_histogram.items())),
        "raw_four_sets_checked": raw_sets_checked,
        "square_footprint_options_checked": options_checked,
        "all_width3_raw_sets_blocked_at_isolated_anchor": all(
            row["all_options_rejected_at_isolated_anchor"]
            for row in analysed if row["clause_width"] == 3
        ),
        "all_width2_raw_sets_blocked_at_A_or_B": all(
            row["all_options_rejected_at_A_or_B"]
            for row in analysed if row["clause_width"] == 2
        ),
        "all_singleton_options_rejected_by_degree_capacity": all(
            row["all_options_degree_rejected"] for row in analysed
        ),
        "all_width2_singleton_clauses_disjoint_from_terminal_variables": all(
            set(row["terminal_variables"]).isdisjoint(
                {int(literal[0]) for literal in row["square_clause"]}
            )
            for row in analysed if row["clause_width"] == 2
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
        certificate_checks = (
            "all_source_formulas_rechecked_as_mus",
            "all_footprint_domains_replay_verified",
            "all_certificate_trees_replay_verified",
            "all_minimality_deletion_witnesses_verified",
        )
        if any(source_counts.get(key) is not True for key in certificate_checks):
            raise ValueError("source certificate census does not report all verification checks passed")
        expected = {
            "two_terminal_adjacent_classes": 44,
            "all_two_terminal_adjacent_cores": 95,
            "singleton_square_obstruction_cores": 73,
            "singleton_clause_width_histogram": {"2": 13, "3": 60},
            "raw_four_sets_checked": 133,
            "square_footprint_options_checked": 1596,
        }
        for key, value in expected.items():
            if counts[key] != value:
                raise ValueError(f"expected {key}={value}, got {counts[key]}")
        for key in (
            "all_width3_raw_sets_blocked_at_isolated_anchor",
            "all_width2_raw_sets_blocked_at_A_or_B",
            "all_singleton_options_rejected_by_degree_capacity",
            "all_width2_singleton_clauses_disjoint_from_terminal_variables",
        ):
            if counts[key] is not True:
                raise ValueError(f"expected {key}=true")

    return {
        "record_type": "case_c_adjacent_anchor_single_square_lemma_audit",
        "source_record_type": data.get("record_type"),
        "scope": (
            "Reconstructs every singleton-square obstruction core in the two-terminal adjacent-anchor branch, "
            "rechecks its five-clause source formula, replays its exhaustive certificate tree, and verifies "
            "the raw-square degree-capacity conflict."
        ),
        "lemma_summary": (
            "Width-three clauses are excluded by an isolated saturated anchor in each raw-set choice. "
            "Width-two singleton obstructions are disjoint from the two terminal matching variables; their "
            "raw set contains both adjacent saturated anchors, and every square footprint overloads A or B."
        ),
        "counts": counts,
        "analysed_cores": analysed,
        "logical_caution": (
            "The conclusions concern the exact raw-square footprint model encoded by the matching-transversal "
            "criterion. The finite counts come from the complete abstract five-clause census and its replayable "
            "local certificates; the argument does not address multi-square cores or MUSes of size six or more."
        ),
    }


def render_report(result: dict[str, Any]) -> str:
    lines = [
        "ADJACENT-ANCHOR SINGLE-SQUARE OBSTRUCTION AUDIT",
        "=" * 88,
        result["lemma_summary"],
        "",
        "COUNTS",
        "-" * 88,
        json.dumps(result["counts"], indent=2, sort_keys=True),
        "",
        "PER-CORE ANALYSIS",
        "-" * 88,
    ]
    for row in result["analysed_cores"]:
        lines.append(
            f"{row['class_key']}: width={row['clause_width']} pattern={row['pattern']} "
            f"clause={json.dumps(row['square_clause'], separators=(',', ':'))} "
            f"options={row['square_options_checked']}"
        )
        for raw in row["raw_sets"]:
            lines.append(
                f"  raw={raw['raw_vertices']} isolated={raw['isolated_saturated_anchors']} "
                f"options={raw['square_options']} "
                f"blocked_at_isolated={raw['all_options_blocked_at_isolated_anchor']} "
                f"blocked_at_A_or_B={raw['all_options_blocked_at_one_of_A_B']}"
            )
            for option in raw["option_details"]:
                lines.append(
                    f"    outside={option['outside_pair']} third={option['third_neighbours_in_outside_order']} "
                    f"overloaded={option['overloaded_vertices']} reason={option['rejection_reason']}"
                )
    lines.extend(["", "LOGICAL CAUTION", "-" * 88, result["logical_caution"]])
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
    args.output_json.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    args.report.write_text(render_report(result), encoding="utf-8")
    print(json.dumps(result["counts"], indent=2, sort_keys=True))
    print(f"JSON: {args.output_json}")
    print(f"Report: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

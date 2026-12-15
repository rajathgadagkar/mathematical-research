#!/usr/bin/env python3
"""Audit the saturated-anchor raw-square isolation lemma.

This program checks a simple necessary-condition obstruction extracted from
five-clause local certificates.  It does not search arbitrary graphs: it
verifies that specified singleton C4 obstruction cores contain a saturated
anchor mate isolated inside every admissible raw four-vertex square set.

If z is cubic in the core, its matching mate is z', and its two other
neighbours are S_z, then a raw square set R containing z with
(R - {z}) intersect N(z) = empty cannot be an alternating-square footprint.
The third-neighbour edges of an alternating square attach every raw vertex
to another raw vertex in R, forcing a fourth neighbour at z.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

try:
    import case_c_five_clause_all_compositions_local_geometry_audit as geometry
except ImportError:  # direct execution from repository root
    EXPERIMENTS = Path(__file__).resolve().parent
    if str(EXPERIMENTS) not in sys.path:
        sys.path.insert(0, str(EXPERIMENTS))
    import case_c_five_clause_all_compositions_local_geometry_audit as geometry


def _selected_square_clauses(composition: str, formula: list[list[list[Any]]]):
    if composition.startswith("two_terminals_"):
        return formula[2:], 2
    if composition.startswith("one_terminal_"):
        return formula[1:], 1
    return formula, 0


def saturated_anchor_neighbour_sets(
    composition: str, formula: list[list[list[Any]]]
) -> dict[str, set[str]]:
    """Return the already-fixed nonmatching neighbours of saturated anchors."""
    if composition == "one_terminal_nonadjacent":
        # T_a is binary in the nonadjacent branch; its two literals are
        # exactly the two core neighbours of A other than its mate a.
        return {"A": {geometry.literal_vertex(lit) for lit in formula[0]}}
    if composition == "two_terminals_nonadjacent":
        return {
            "A": {geometry.literal_vertex(lit) for lit in formula[0]},
            "B": {geometry.literal_vertex(lit) for lit in formula[1]},
        }
    raise ValueError(f"unsupported composition: {composition}")


def isolated_saturated_anchors(
    raw_vertices: list[str] | tuple[str, ...],
    saturated_neighbours: dict[str, set[str]],
) -> list[dict[str, Any]]:
    """List anchors in the raw set with no existing neighbour in that set."""
    raw = set(raw_vertices)
    witnesses = []
    for anchor, other_neighbours in sorted(saturated_neighbours.items()):
        if anchor not in raw:
            continue
        matching_mate = geometry.mate_vertex(anchor)
        existing_neighbours = set(other_neighbours) | {matching_mate}
        other_raw = raw - {anchor}
        if other_raw.isdisjoint(existing_neighbours):
            witnesses.append({
                "anchor": anchor,
                "matching_mate": matching_mate,
                "fixed_nonmatching_neighbours": sorted(other_neighbours),
                "raw_vertices": sorted(raw),
                "raw_vertices_other_than_anchor": sorted(other_raw),
            })
    return witnesses


def _degree_overloads_at_anchor(
    option: dict[str, Any],
    base_edges: set[tuple[str, str]],
    matching_edges: set[tuple[str, str]],
    forbidden_edges: set[tuple[str, str]],
    caps: dict[str, int],
    anchor: str,
) -> bool:
    option_edges = geometry._normalise_edges(option["nonmatching_edges"])
    valid, reason = geometry._partial_valid(
        base_edges | option_edges, matching_edges, forbidden_edges, caps
    )
    if valid or reason != "nonmatching_degree_capacity_exceeded":
        return False
    degree = sum(anchor in edge for edge in base_edges | option_edges)
    return degree > caps[anchor]


def audit(data: dict[str, Any], *, require_complete: bool = False) -> dict[str, Any]:
    if data.get("record_type") != "case_c_five_clause_local_obstruction_certificates":
        raise ValueError("input is not a five-clause local-obstruction certificate file")
    classes = data.get("classes")
    if not isinstance(classes, list):
        raise ValueError("certificate input has no classes array")

    rows: list[dict[str, Any]] = []
    covered_core_size = Counter()
    covered_by_composition = Counter()
    width_histogram = Counter()
    raw_clause_overlap_histogram = Counter()
    total_raw_sets = 0
    total_square_options = 0
    all_options_fail_at_isolated_anchor = True

    for class_row in classes:
        composition = str(class_row.get("composition", ""))
        if composition not in {"one_terminal_nonadjacent", "two_terminals_nonadjacent"}:
            continue
        formula = class_row["formula"]
        variable_count = int(class_row["variable_count"])
        valid_mus, error = geometry.validate_abstract_mus(
            formula, variable_count, composition
        )
        if not valid_mus:
            raise ValueError(f"invalid source MUS {class_row.get('class_key')}: {error}")

        saturated = saturated_anchor_neighbour_sets(composition, formula)
        square_clauses, offset = _selected_square_clauses(composition, formula)
        matching_edges = geometry.base_matching(variable_count)
        base_edges, forbidden_edges, base_error = geometry._terminal_base_edges(
            composition, formula
        )
        if base_error:
            raise ValueError(base_error)
        caps = geometry.nonmatching_caps(variable_count)

        for core in class_row.get("minimal_obstruction_cores", []):
            square_indices = core.get("square_clause_indices", [])
            if len(square_indices) != 1:
                continue
            square_index = int(square_indices[0])
            clause = square_clauses[square_index]
            raw_sets = geometry.c4_raw_vertex_sets(clause)
            if not raw_sets:
                continue

            raw_rows = []
            class_covered = True
            option_count_for_core = 0
            for raw in raw_sets:
                witnesses = isolated_saturated_anchors(raw, saturated)
                raw_options = [
                    option for option in geometry.square_options(
                        clause, matching_edges, forbidden_edges
                    )
                    if set(option["raw_vertices"]) == set(raw)
                ]
                option_count_for_core += len(raw_options)
                total_raw_sets += 1
                if not witnesses:
                    class_covered = False
                option_rows = []
                for option in raw_options:
                    total_square_options += 1
                    overloaded_anchors = [
                        witness["anchor"]
                        for witness in witnesses
                        if _degree_overloads_at_anchor(
                            option, base_edges, matching_edges,
                            forbidden_edges, caps, witness["anchor"]
                        )
                    ]
                    if not overloaded_anchors:
                        all_options_fail_at_isolated_anchor = False
                    option_rows.append({
                        "option_id": len(option_rows),
                        "overloaded_isolated_anchors": overloaded_anchors,
                    })
                raw_rows.append({
                    "raw_vertices": sorted(raw),
                    "isolated_anchor_witnesses": witnesses,
                    "square_option_count": len(raw_options),
                    "all_options_overload_an_isolated_anchor": (
                        bool(raw_options) and all(
                            row["overloaded_isolated_anchors"] for row in option_rows
                        )
                    ),
                })

            if class_covered and all(
                row["all_options_overload_an_isolated_anchor"] for row in raw_rows
            ):
                covered_core_size[str(len(square_indices))] += 1
                covered_by_composition[composition] += 1
                width_histogram[str(len(clause))] += 1
                clause_vertices = {geometry.literal_vertex(lit) for lit in clause}
                overlap_profile = ";".join(
                    f"{anchor}={len(clause_vertices & neighbours)}"
                    for anchor, neighbours in sorted(saturated.items())
                )
                raw_clause_overlap_histogram[f"width={len(clause)};{overlap_profile}"] += 1
                rows.append({
                    "class_key": class_row["class_key"],
                    "composition": composition,
                    "square_clause_index": square_index,
                    "formula_clause_index": offset + square_index,
                    "square_clause": clause,
                    "clause_width": len(clause),
                    "raw_set_witnesses": raw_rows,
                    "certificate_core_obstruction_kind": core.get("obstruction_kind"),
                })

    covered = len(rows)
    counts = {
        "isolated_anchor_single_square_cores": covered,
        "one_terminal_nonadjacent": covered_by_composition["one_terminal_nonadjacent"],
        "two_terminals_nonadjacent": covered_by_composition["two_terminals_nonadjacent"],
        "raw_four_sets_checked": total_raw_sets,
        "square_footprint_options_checked": total_square_options,
        "core_size_histogram": dict(sorted(covered_core_size.items())),
        "square_clause_width_histogram": dict(sorted(width_histogram.items())),
        "raw_clause_overlap_histogram": dict(sorted(raw_clause_overlap_histogram.items())),
        "all_options_fail_at_isolated_anchor": all_options_fail_at_isolated_anchor,
    }
    if require_complete:
        source_counts = data.get("counts", {})
        if (
            len(classes) != 224
            or source_counts.get("local_instances") != 224
            or source_counts.get("abstract_classes") != 212
            or source_counts.get("minimal_obstruction_cores") != 723
        ):
            raise ValueError(
                "expected the complete certificate census with 212 abstract classes, "
                "224 local instances, and 723 minimal obstruction cores"
            )
        expected = {
            "isolated_anchor_single_square_cores": 218,
            "one_terminal_nonadjacent": 65,
            "two_terminals_nonadjacent": 153,
        }
        for key, value in expected.items():
            if counts[key] != value:
                raise ValueError(f"expected {key}={value}, got {counts[key]}")
        if not all_options_fail_at_isolated_anchor:
            raise ValueError("at least one generated square footprint did not overload its isolated anchor")

    return {
        "record_type": "case_c_saturated_anchor_raw_square_lemma_audit",
        "source_record_type": data.get("record_type"),
        "scope": (
            "Checks the saturated-anchor raw-square isolation lemma on singleton obstruction cores "
            "from the one-terminal and two-terminal nonadjacent branches. The mathematical lemma is "
            "independent of the five-clause census; the counts are census-specific evidence."
        ),
        "lemma": (
            "If a cubic core vertex z has matching mate z' and its two other neighbours S_z, "
            "and a retained alternating-square raw set R contains z while "
            "(R\\{z}) is disjoint from N(z)={z'} union S_z, then no such square footprint exists: "
            "one of the two third-neighbour edges must join z to another raw vertex, forcing degree 4."
        ),
        "counts": counts,
        "covered_cores": rows,
        "not_covered": (
            "This lemma audit does not explain the 73 singleton cores in the adjacent-terminal branch, "
            "nor any minimal obstruction core involving two or three square clauses."
        ),
        "logical_caution": (
            "The graph-theoretic implication is a direct degree argument. Applying it to locating-domination "
            "clauses still assumes the established raw-clause-to-square correspondence and the stated "
            "terminal-neighbourhood interpretation. This does not exclude all five-clause MUSes by itself."
        ),
    }


def render_report(result: dict[str, Any]) -> str:
    counts = result["counts"]
    lines = [
        "SATURATED-ANCHOR RAW-SQUARE ISOLATION LEMMA AUDIT",
        "=" * 88,
        result["lemma"],
        "",
        "SUMMARY",
        "-" * 88,
    ]
    for key, value in counts.items():
        lines.append(f"{key}: {value}")
    lines.extend([
        "",
        "INTERPRETATION",
        "-" * 88,
        result["not_covered"],
        result["logical_caution"],
        "",
        "COVERED CORES",
        "-" * 88,
    ])
    for row in result["covered_cores"]:
        lines.append(
            f"{row['class_key']} [{row['composition']}] C4-index={row['square_clause_index']} "
            f"width={row['clause_width']} raw_sets={len(row['raw_set_witnesses'])}"
        )
        for raw in row["raw_set_witnesses"]:
            anchors = [w["anchor"] for w in raw["isolated_anchor_witnesses"]]
            lines.append(f"  raw={raw['raw_vertices']} isolated_saturated_anchors={anchors}")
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
    print(json.dumps(result["counts"], indent=2))
    print(f"JSON: {args.output_json}")
    print(f"Report: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

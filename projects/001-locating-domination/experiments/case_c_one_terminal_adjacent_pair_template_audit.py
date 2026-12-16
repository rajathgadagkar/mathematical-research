#!/usr/bin/env python3
"""Canonical template audit for two-square obstruction cores in one-terminal Case-C.

The audit targets the 145 inclusion-minimal two-square cores in the
one_terminal_adjacent branch of the complete five-clause local certificate
census.  It:

* rechecks each source formula as a Boolean MUS;
* replays stored footprint domains, exhaustive obstruction trees, and deletion
  witnesses;
* canonicalizes each pair of square clauses while fixing the distinguished
  terminal variable and allowing permutation/sign flips of the other variables;
* reconstructs all square footprints individually compatible with the terminal
  base; and
* checks every product pair for nonmatching degree-capacity overload.

This is a finite template classification for the enumerated five-clause MUS
classes.  It is not, by itself, a theorem about all Case-C graphs, and it does
not resolve the 32 three-square cores in this composition.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from collections import Counter, defaultdict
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
Signature = tuple[tuple[tuple[int, int], ...], ...]


def _edge_set(raw_edges: Iterable[Iterable[str]]) -> set[Edge]:
    return {geometry.norm_edge(str(edge[0]), str(edge[1])) for edge in raw_edges}


def _degree_overloads(edges: set[Edge], caps: dict[str, int]) -> dict[str, int]:
    degree: Counter[str] = Counter()
    for u, v in edges:
        degree[u] += 1
        degree[v] += 1
    return {
        vertex: degree[vertex] - capacity
        for vertex, capacity in caps.items()
        if degree[vertex] > capacity
    }


def canonical_pair_signature(
    formula: list[list[list[Any]]], square_indices: Iterable[int]
) -> Signature:
    """Canonicalize two clauses; terminal complement is fixed as (0,1).

    The terminal unit's variable is assigned canonical variable 0.  Its
    selected literal is encoded with sign 0 and its complementary endpoint
    with sign 1.  Every other matching variable may be permuted and have its
    endpoints swapped independently.  The two square clauses are unordered.
    """
    indices = tuple(int(i) for i in square_indices)
    if len(indices) != 2 or len(set(indices)) != 2:
        raise ValueError("expected exactly two distinct square-clause indices")
    if not formula or len(formula[0]) != 1:
        raise ValueError("expected one unit terminal clause")
    terminal_variable = int(formula[0][0][0])
    terminal_sign = bool(formula[0][0][1])
    if any(i < 0 or i + 1 >= len(formula) for i in indices):
        raise ValueError("square-clause index outside formula")
    clauses = [formula[i + 1] for i in indices]
    other_variables = sorted({
        int(literal[0])
        for clause in clauses
        for literal in clause
        if int(literal[0]) != terminal_variable
    })
    best: Signature | None = None
    for assigned in itertools.permutations(range(1, len(other_variables) + 1)):
        variable_map = {terminal_variable: 0}
        variable_map.update({old: assigned[pos] for pos, old in enumerate(other_variables)})
        for flips in itertools.product((False, True), repeat=len(other_variables)):
            flip_map = {terminal_variable: False}
            flip_map.update({old: flips[pos] for pos, old in enumerate(other_variables)})
            canonical_clauses = []
            for clause in clauses:
                canonical_literals = []
                for variable, sign in clause:
                    variable = int(variable)
                    sign = bool(sign)
                    if variable == terminal_variable:
                        canonical_sign = int(sign != terminal_sign)
                    else:
                        canonical_sign = int(sign ^ flip_map[variable])
                    canonical_literals.append((variable_map[variable], canonical_sign))
                canonical_clauses.append(tuple(sorted(canonical_literals)))
            candidate = tuple(sorted(canonical_clauses))
            if best is None or candidate < best:
                best = candidate
    if best is None:
        raise AssertionError("canonicalization produced no candidate")
    return best


def signature_text(signature: Signature) -> str:
    names = {0: "Z", 1: "X", 2: "Y", 3: "W", 4: "V", 5: "U"}
    clauses = []
    for clause in signature:
        literals = []
        for variable, sign in clause:
            name = names.get(variable, f"q{variable}")
            literals.append(name + ("+" if sign else "-"))
        clauses.append("(" + " ∨ ".join(literals) + ")")
    return " ; ".join(clauses)


def _validate_source_core(
    class_row: dict[str, Any], core: dict[str, Any]
) -> dict[str, Any]:
    """Recheck source MUS, exact domains, tree, and minimality witnesses."""
    composition = class_row.get("composition")
    if composition != "one_terminal_adjacent":
        raise ValueError("expected one_terminal_adjacent composition")
    formula = class_row["formula"]
    variable_count = int(class_row["variable_count"])
    valid_mus, error = geometry.validate_abstract_mus(
        formula, variable_count, composition
    )
    if not valid_mus:
        raise ValueError(f"source formula is not a five-clause MUS: {error}")
    indices = tuple(int(i) for i in core.get("square_clause_indices", []))
    if len(indices) != 2 or len(set(indices)) != 2:
        raise ValueError("expected a two-square minimal obstruction core")
    square_clauses = formula[1:]
    if any(i < 0 or i >= len(square_clauses) for i in indices):
        raise ValueError("square-clause index outside source formula")
    if core.get("square_clauses") != [square_clauses[i] for i in indices]:
        raise ValueError("core square clauses do not match source formula")
    if core.get("tree_replay_verified") is not True or core.get("minimality_verified") is not True:
        raise ValueError("core is missing verified tree/minimality flags")
    if not certificates.verify_search_tree(
        formula, variable_count, composition, indices,
        core.get("exhaustive_search_tree", {}),
    ):
        raise ValueError("stored exhaustive search tree failed replay")
    deletions = core.get("minimality_deletion_witnesses", [])
    if len(deletions) != 2:
        raise ValueError("two-square core must contain two deletion witnesses")
    for removed, deletion in zip(indices, deletions):
        remaining = tuple(i for i in indices if i != removed)
        if (
            deletion.get("removed_square_clause_index") != removed
            or deletion.get("remaining_square_clause_indices") != list(remaining)
            or not certificates.verify_feasible_witness(
                formula, variable_count, composition, remaining,
                deletion.get("feasible_witness", {}),
            )
        ):
            raise ValueError("a minimality deletion witness failed replay")
    if not certificates.verify_footprint_domains(
        formula, variable_count, composition, class_row.get("footprint_domains", [])
    ):
        raise ValueError("stored footprint domains failed reconstruction")
    return {"formula": formula, "variable_count": variable_count, "indices": indices}


def _analyse_pair_core(
    class_row: dict[str, Any], core: dict[str, Any]
) -> dict[str, Any]:
    checked = _validate_source_core(class_row, core)
    formula, variable_count, indices = (
        checked["formula"], checked["variable_count"], checked["indices"]
    )
    base_edges, forbidden_edges, base_error = geometry._terminal_base_edges(
        "one_terminal_adjacent", formula
    )
    if base_error:
        raise ValueError(base_error)
    matching_edges = geometry.base_matching(variable_count)
    caps = geometry.nonmatching_caps(variable_count)
    base_ok, base_reason = geometry._partial_valid(
        set(base_edges), matching_edges, forbidden_edges, caps
    )
    if not base_ok:
        raise ValueError(f"terminal base is invalid: {base_reason}")

    domains = {
        int(row["square_clause_index"]): row["options"]
        for row in class_row["footprint_domains"]
    }
    if core.get("option_counts") != [len(domains[i]) for i in indices]:
        raise ValueError("core option counts disagree with reconstructed domains")

    individually_admissible: dict[int, list[dict[str, Any]]] = {}
    for index in indices:
        clause = formula[index + 1]
        options = domains[index]
        valid_options = []
        for option in options:
            combined = set(base_edges) | _edge_set(option["nonmatching_edges"])
            okay, _ = geometry._partial_valid(
                combined, matching_edges, forbidden_edges, caps
            )
            if okay:
                valid_options.append(option)
        expected_count = 2 if len(clause) == 2 else 6 if len(clause) == 3 else None
        if expected_count is None:
            raise ValueError("this pair-template audit supports only width-two/three clauses")
        if len(valid_options) != expected_count:
            raise ValueError(
                f"width-{len(clause)} clause has {len(valid_options)} individually admissible "
                f"footprints; expected {expected_count}"
            )
        individually_admissible[index] = valid_options

    product_count = 0
    degree_rejected = 0
    triangle_only = 0
    valid_pairs = 0
    overload_histogram: Counter[str] = Counter()
    pair_rows = []
    left, right = indices
    for first in individually_admissible[left]:
        for second in individually_admissible[right]:
            product_count += 1
            combined = (
                set(base_edges)
                | _edge_set(first["nonmatching_edges"])
                | _edge_set(second["nonmatching_edges"])
            )
            over = _degree_overloads(combined, caps)
            if over:
                degree_rejected += 1
                overload_histogram.update(over.keys())
                pair_rows.append({
                    "first_option_id": first["option_id"],
                    "second_option_id": second["option_id"],
                    "overloaded_vertices": sorted(over),
                })
                continue
            if not geometry.edge_set_is_triangle_free(matching_edges | combined):
                triangle_only += 1
            else:
                valid_pairs += 1
                pair_rows.append({
                    "first_option_id": first["option_id"],
                    "second_option_id": second["option_id"],
                    "overloaded_vertices": [],
                })

    if degree_rejected + triangle_only + valid_pairs != product_count:
        raise AssertionError("footprint-product outcomes do not reconcile")

    signature = canonical_pair_signature(formula, indices)
    widths = sorted(len(formula[i + 1]) for i in indices)
    terminal_literal = geometry.literal_vertex(formula[0][0])
    terminal_complement = geometry.mate_vertex(terminal_literal)
    clauses = [formula[i + 1] for i in indices]
    clause_literals = [
        {geometry.literal_vertex(literal) for literal in clause}
        for clause in clauses
    ]
    return {
        "class_key": class_row.get("class_key", "unknown"),
        "square_clause_indices": list(indices),
        "clause_widths": widths,
        "source_clause_widths": [len(formula[i + 1]) for i in indices],
        "canonical_signature": [
            [list(literal) for literal in clause] for clause in signature
        ],
        "canonical_signature_text": signature_text(signature),
        "terminal_literal": terminal_literal,
        "terminal_complement": terminal_complement,
        "selected_terminal_literal_in_clauses": [
            terminal_literal in literals for literals in clause_literals
        ],
        "terminal_complement_in_clauses": [
            terminal_complement in literals for literals in clause_literals
        ],
        "base_admissible_option_counts": [
            len(individually_admissible[i]) for i in indices
        ],
        "product_footprints_checked": product_count,
        "degree_rejected_pairs": degree_rejected,
        "triangle_only_pairs": triangle_only,
        "locally_valid_pairs": valid_pairs,
        "overloaded_vertex_event_histogram": dict(sorted(overload_histogram.items())),
        "source_certificate_obstruction_kind": core.get("obstruction_kind"),
        "source_tree_replay_verified": True,
        "source_deletion_witnesses_verified": True,
        "source_formula_rechecked_as_mus": True,
        "all_individually_admissible_pairs_degree_rejected": (
            degree_rejected == product_count and triangle_only == 0 and valid_pairs == 0
        ),
        "pair_outcomes": pair_rows,
    }


def _signature_tuple(row: dict[str, Any]) -> Signature:
    return tuple(
        tuple((int(lit[0]), int(lit[1])) for lit in clause)
        for clause in row["canonical_signature"]
    )


def audit(data: dict[str, Any], *, require_complete: bool = False) -> dict[str, Any]:
    if data.get("record_type") != "case_c_five_clause_local_obstruction_certificates":
        raise ValueError("input is not a five-clause local-obstruction certificate file")
    class_rows = data.get("classes")
    if not isinstance(class_rows, list):
        raise ValueError("certificate input has no classes array")

    branch_rows = [
        row for row in class_rows
        if row.get("composition") == "one_terminal_adjacent"
    ]
    analyzed: list[dict[str, Any]] = []
    core_size_histogram: Counter[str] = Counter()
    source_kind_histogram: Counter[str] = Counter()
    pair_source_kind_histogram: Counter[str] = Counter()
    for class_row in branch_rows:
        valid_mus, error = geometry.validate_abstract_mus(
            class_row["formula"], int(class_row["variable_count"]),
            "one_terminal_adjacent",
        )
        if not valid_mus:
            raise ValueError(f"source formula {class_row.get('class_key')} failed MUS check: {error}")
        if not certificates.verify_footprint_domains(
            class_row["formula"], int(class_row["variable_count"]),
            "one_terminal_adjacent", class_row.get("footprint_domains", []),
        ):
            raise ValueError(f"stored footprint domains failed for {class_row.get('class_key')}")
        for core in class_row.get("minimal_obstruction_cores", []):
            indices = core.get("square_clause_indices", [])
            core_size_histogram[str(len(indices))] += 1
            source_kind_histogram[str(core.get("obstruction_kind", "unknown"))] += 1
            if len(indices) == 2:
                pair_source_kind_histogram[str(core.get("obstruction_kind", "unknown"))] += 1
                analyzed.append(_analyse_pair_core(class_row, core))

    signature_groups: dict[Signature, dict[str, Any]] = {}
    width_histogram: Counter[str] = Counter()
    base_option_histogram: Counter[str] = Counter()
    total_products = 0
    total_degree = 0
    total_triangle_only = 0
    total_valid = 0
    selected_terminal_literal_occurrences = 0
    for row in analyzed:
        signature = _signature_tuple(row)
        group = signature_groups.setdefault(signature, {
            "signature": row["canonical_signature"],
            "signature_text": row["canonical_signature_text"],
            "occurrences": 0,
            "width_pattern": "+".join(map(str, row["clause_widths"])),
            "source_certificate_obstruction_kinds": Counter(),
            "base_admissible_option_counts": row["base_admissible_option_counts"],
            "product_footprints_checked_per_occurrence": row["product_footprints_checked"],
            "degree_rejected_pairs_per_occurrence": row["degree_rejected_pairs"],
            "triangle_only_pairs_per_occurrence": row["triangle_only_pairs"],
            "locally_valid_pairs_per_occurrence": row["locally_valid_pairs"],
            "examples": [],
        })
        group["occurrences"] += 1
        group["source_certificate_obstruction_kinds"][row["source_certificate_obstruction_kind"]] += 1
        if len(group["examples"]) < 5:
            group["examples"].append({
                "class_key": row["class_key"],
                "square_clause_indices": row["square_clause_indices"],
            })
        width_histogram["+".join(map(str, row["clause_widths"]))] += 1
        for width, count in zip(row["source_clause_widths"], row["base_admissible_option_counts"]):
            base_option_histogram[f"width_{width}_options_{count}"] += 1
        total_products += row["product_footprints_checked"]
        total_degree += row["degree_rejected_pairs"]
        total_triangle_only += row["triangle_only_pairs"]
        total_valid += row["locally_valid_pairs"]
        selected_terminal_literal_occurrences += sum(row["selected_terminal_literal_in_clauses"])

    templates = []
    for signature, group in sorted(
        signature_groups.items(), key=lambda item: (-item[1]["occurrences"], item[0])
    ):
        templates.append({
            **{key: value for key, value in group.items() if key != "source_certificate_obstruction_kinds"},
            "source_certificate_obstruction_kinds": dict(
                sorted(group["source_certificate_obstruction_kinds"].items())
            ),
        })

    counts = {
        "one_terminal_adjacent_classes": len(branch_rows),
        "all_branch_minimal_obstruction_cores": sum(core_size_histogram.values()),
        "branch_core_size_histogram": dict(
            sorted(core_size_histogram.items(), key=lambda item: int(item[0]))
        ),
        "two_square_cores_analyzed": len(analyzed),
        "three_square_cores_not_targeted": core_size_histogram.get("3", 0),
        "canonical_pair_templates": len(signature_groups),
        "branch_all_core_source_obstruction_kind_histogram": dict(sorted(source_kind_histogram.items())),
        "pair_core_source_obstruction_kind_histogram": dict(sorted(pair_source_kind_histogram.items())),
        "width_pattern_histogram": dict(sorted(width_histogram.items())),
        "base_admissible_option_histogram": dict(sorted(base_option_histogram.items())),
        "product_footprints_checked": total_products,
        "degree_rejected_product_pairs": total_degree,
        "triangle_only_product_pairs": total_triangle_only,
        "locally_valid_product_pairs": total_valid,
        "selected_terminal_literal_occurrences_in_pair_clauses": selected_terminal_literal_occurrences,
        "all_pair_clauses_omit_selected_terminal_literal": selected_terminal_literal_occurrences == 0,
        "all_product_pairs_degree_rejected": (
            total_degree == total_products and total_triangle_only == 0 and total_valid == 0
        ),
        "all_source_trees_replay_verified": all(row["source_tree_replay_verified"] for row in analyzed),
        "all_deletion_witnesses_verified": all(row["source_deletion_witnesses_verified"] for row in analyzed),
        "all_source_formulas_rechecked_as_mus": all(row["source_formula_rechecked_as_mus"] for row in analyzed),
    }

    if require_complete:
        source_counts = data.get("counts", {})
        checks = (
            "all_source_formulas_rechecked_as_mus",
            "all_footprint_domains_replay_verified",
            "all_certificate_trees_replay_verified",
            "all_minimality_deletion_witnesses_verified",
        )
        if (
            len(class_rows) != 224
            or source_counts.get("local_instances") != 224
            or source_counts.get("abstract_classes") != 212
            or source_counts.get("minimal_obstruction_cores") != 723
            or any(source_counts.get(key) is not True for key in checks)
        ):
            raise ValueError("expected the complete replay-verified 212-class / 224-instance / 723-core census")
        expected = {
            "one_terminal_adjacent_classes": 54,
            "all_branch_minimal_obstruction_cores": 177,
            "branch_core_size_histogram": {"2": 145, "3": 32},
            "two_square_cores_analyzed": 145,
            "three_square_cores_not_targeted": 32,
            "canonical_pair_templates": 15,
            "width_pattern_histogram": {"2+2": 41, "2+3": 53, "3+3": 51},
            "product_footprints_checked": 2636,
            "degree_rejected_product_pairs": 2636,
            "triangle_only_product_pairs": 0,
            "locally_valid_product_pairs": 0,
            "selected_terminal_literal_occurrences_in_pair_clauses": 0,
        }
        for key, value in expected.items():
            if counts.get(key) != value:
                raise ValueError(f"expected {key}={value}, got {counts.get(key)}")
        if not counts["all_pair_clauses_omit_selected_terminal_literal"]:
            raise ValueError("a pair-core clause contains the selected terminal literal")
        if not counts["all_product_pairs_degree_rejected"]:
            raise ValueError("at least one individually admissible pair did not fail by degree capacity")

    return {
        "record_type": "case_c_one_terminal_adjacent_pair_template_audit",
        "source_record_type": data.get("record_type"),
        "scope": (
            "Canonical template census of the 145 two-square minimal obstruction cores in the "
            "one_terminal_adjacent branch. The distinguished terminal variable is fixed, while all "
            "other matching variables may be renamed and their endpoints swapped. For each source core, "
            "all footprints individually compatible with the terminal base are paired exhaustively."
        ),
        "notation": (
            "Z+ denotes the endpoint complementary to the selected literal in the one terminal unit. "
            "Other variables X,Y,W,... are canonical matching-pair labels; + and - distinguish their endpoints."
        ),
        "counts": counts,
        "canonical_templates": templates,
        "core_rows": analyzed,
        "interpretation": (
            "Across the 15 observed canonical templates, every pair of square footprints that is "
            "individually compatible with the terminal base overloads a nonmatching degree capacity. "
            "The certificate generator labels 30 source cores mixed degree/triangle because some search "
            "branches are triangle-pruned before reaching a full pair. After restricting each clause to "
            "its individually admissible footprints, all complete pair combinations fail by degree alone."
        ),
        "logical_caution": (
            "This is an exhaustive finite template audit of the recorded five-clause abstract MUS census. "
            "It is not yet an arbitrary-order Case-C graph theorem. The raw-clause-to-alternating-square "
            "correspondence and all surrounding graph hypotheses remain separate proof obligations. "
            "The 32 three-square cores in this composition are not treated here."
        ),
    }


def render_report(result: dict[str, Any]) -> str:
    counts = result["counts"]
    lines = [
        "ONE-TERMINAL ADJACENT CASE-C: TWO-SQUARE PAIR TEMPLATE AUDIT",
        "=" * 96,
        result["scope"],
        result["notation"],
        "",
        "SUMMARY",
        "-" * 96,
        json.dumps(counts, indent=2, sort_keys=True),
        "",
        "CANONICAL PAIR TEMPLATES",
        "-" * 96,
    ]
    for index, group in enumerate(result["canonical_templates"], 1):
        lines.append(
            f"T{index:02d}: occurrences={group['occurrences']}; "
            f"widths={group['width_pattern']}; "
            f"base_options={group['base_admissible_option_counts']}; "
            f"product={group['product_footprints_checked_per_occurrence']}; "
            f"degree_rejected={group['degree_rejected_pairs_per_occurrence']}; "
            f"source_tree_kinds={group['source_certificate_obstruction_kinds']}"
        )
        lines.append("  " + group["signature_text"])
        lines.append("  examples=" + json.dumps(group["examples"], sort_keys=True))
    lines.extend([
        "",
        "INTERPRETATION",
        "-" * 96,
        result["interpretation"],
        "",
        "LOGICAL LIMITATION",
        "-" * 96,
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
    print(json.dumps({"counts": result["counts"], "output_json": str(args.output_json),
                      "report": str(args.report)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

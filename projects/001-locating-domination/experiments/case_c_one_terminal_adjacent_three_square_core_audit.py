#!/usr/bin/env python3
"""Exhaustive footprint analysis of three-square cores in one-terminal adjacent Case-C.

This audit isolates the 32 inclusion-minimal three-square obstruction cores in the
complete five-clause certificate census. It rechecks each source formula, stored
footprint domain, exhaustive search tree, and deletion witness. It then filters
each square's footprint domain against the fixed one-terminal base and examines
every Cartesian product of three individually admissible footprints.

The purpose is diagnostic: determine which degree/triangle conflicts occur and
which vertices/sets of square clauses witness overloads. The output is a
finite classification of the certificate census, not a universal Case-C theorem.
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
except ImportError:  # pragma: no cover - direct execution from repository root
    EXPERIMENTS = Path(__file__).resolve().parent
    if str(EXPERIMENTS) not in sys.path:
        sys.path.insert(0, str(EXPERIMENTS))
    import case_c_five_clause_all_compositions_local_geometry_audit as geometry
    import case_c_five_clause_obstruction_certificates as certificates

Edge = tuple[str, str]
Signature = tuple[tuple[tuple[int, int], ...], ...]


def _edge_set(raw_edges: Iterable[Iterable[str]]) -> set[Edge]:
    return {
        geometry.norm_edge(str(edge[0]), str(edge[1]))
        for edge in raw_edges
    }


def _degree_overloads(edges: set[Edge], caps: dict[str, int]) -> dict[str, dict[str, Any]]:
    degree: Counter[str] = Counter()
    incident: dict[str, list[Edge]] = defaultdict(list)
    for u, v in edges:
        degree[u] += 1
        degree[v] += 1
        incident[u].append((u, v))
        incident[v].append((u, v))
    return {
        vertex: {
            "degree": degree[vertex],
            "capacity": capacity,
            "excess": degree[vertex] - capacity,
            "incident_edges": [list(edge) for edge in sorted(incident[vertex])],
        }
        for vertex, capacity in sorted(caps.items())
        if degree[vertex] > capacity
    }


def _triangles(edges: set[Edge]) -> list[list[str]]:
    adjacency: dict[str, set[str]] = defaultdict(set)
    for u, v in edges:
        adjacency[u].add(v)
        adjacency[v].add(u)
    found: list[list[str]] = []
    for u in sorted(adjacency):
        for v in sorted(x for x in adjacency[u] if x > u):
            for w in sorted(x for x in adjacency[u] & adjacency[v] if x > v):
                found.append([u, v, w])
    return found


def _vertex_role(vertex: str) -> str:
    if vertex == "A":
        return "terminal_anchor_mate"
    if vertex == "B":
        return "other_anchor_mate"
    if vertex == "a":
        return "terminal_leaf"
    if vertex == "b":
        return "other_anchor_leaf"
    if vertex.startswith("v") and (vertex.endswith("+") or vertex.endswith("-")):
        return "free_matching_endpoint"
    return "other"


def _conflict_profile(
    base_edges: set[Edge],
    matching_edges: set[Edge],
    caps: dict[str, int],
    options: tuple[dict[str, Any], ...],
    clause_indices: tuple[int, ...],
) -> dict[str, Any]:
    """Classify one full footprint product without short-circuiting checks."""
    option_edges = [
        _edge_set(option["nonmatching_edges"])
        for option in options
    ]
    merged = set(base_edges)
    for edges in option_edges:
        merged.update(edges)

    overloads = _degree_overloads(merged, caps)
    triangles = _triangles(matching_edges | merged)
    has_degree = bool(overloads)
    has_triangle = bool(triangles)
    if has_degree and has_triangle:
        outcome = "mixed_degree_and_triangle"
    elif has_degree:
        outcome = "degree_capacity_only"
    elif has_triangle:
        outcome = "triangle_only"
    else:
        outcome = "locally_valid"

    overload_contributors: dict[str, list[int]] = {}
    for vertex in overloads:
        positions = [
            clause_indices[position]
            for position, edges in enumerate(option_edges)
            if any(vertex in edge for edge in edges)
        ]
        overload_contributors[vertex] = positions

    return {
        "outcome": outcome,
        "overloaded_vertices": overloads,
        "triangles": triangles,
        "overload_contributing_square_clauses": overload_contributors,
        "forced_nonmatching_edges": [list(edge) for edge in sorted(merged)],
    }


def canonical_three_clause_signature(
    formula: list[list[list[Any]]],
    square_indices: Iterable[int],
) -> Signature:
    """Canonicalize three square clauses, fixing the distinguished terminal variable.

    The terminal unit's selected endpoint is canonical literal (0,0), its mate
    is (0,1), and the other matching variables may be permuted and independently
    complemented. The three square clauses are treated as an unordered family.
    """
    indices = tuple(int(index) for index in square_indices)
    if len(indices) != 3 or len(set(indices)) != 3:
        raise ValueError("expected exactly three distinct square-clause indices")
    if not formula or len(formula[0]) != 1:
        raise ValueError("expected a single unit terminal clause")
    terminal_variable = int(formula[0][0][0])
    terminal_sign = bool(formula[0][0][1])
    if any(index < 0 or index + 1 >= len(formula) for index in indices):
        raise ValueError("square-clause index outside formula")

    clauses = [formula[index + 1] for index in indices]
    other_variables = sorted({
        int(literal[0])
        for clause in clauses
        for literal in clause
        if int(literal[0]) != terminal_variable
    })
    best: Signature | None = None
    for assigned in itertools.permutations(range(1, len(other_variables) + 1)):
        variable_map = {terminal_variable: 0}
        variable_map.update({
            old: assigned[position]
            for position, old in enumerate(other_variables)
        })
        for flips in itertools.product((False, True), repeat=len(other_variables)):
            flip_map = {terminal_variable: False}
            flip_map.update({
                old: flips[position]
                for position, old in enumerate(other_variables)
            })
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
    class_row: dict[str, Any],
    core: dict[str, Any],
) -> tuple[list[list[list[Any]]], int, tuple[int, ...]]:
    if class_row.get("composition") != "one_terminal_adjacent":
        raise ValueError("expected one_terminal_adjacent composition")
    formula = class_row["formula"]
    variable_count = int(class_row["variable_count"])
    valid_mus, error = geometry.validate_abstract_mus(
        formula, variable_count, "one_terminal_adjacent"
    )
    if not valid_mus:
        raise ValueError(f"source formula is not a five-clause MUS: {error}")

    indices = tuple(int(index) for index in core.get("square_clause_indices", []))
    if len(indices) != 3 or len(set(indices)) != 3:
        raise ValueError("expected a three-square minimal obstruction core")
    square_clauses = formula[1:]
    if any(index < 0 or index >= len(square_clauses) for index in indices):
        raise ValueError("square-clause index outside source formula")
    if core.get("square_clauses") != [square_clauses[index] for index in indices]:
        raise ValueError("core square clauses do not match source formula")
    if core.get("tree_replay_verified") is not True:
        raise ValueError("core is missing exhaustive-tree verification flag")
    if core.get("minimality_verified") is not True:
        raise ValueError("core is missing minimality verification flag")
    if not certificates.verify_search_tree(
        formula,
        variable_count,
        "one_terminal_adjacent",
        indices,
        core.get("exhaustive_search_tree", {}),
    ):
        raise ValueError("stored exhaustive three-square search tree failed replay")

    deletions = core.get("minimality_deletion_witnesses", [])
    if len(deletions) != 3:
        raise ValueError("three-square core must contain three deletion witnesses")
    for removed, deletion in zip(indices, deletions):
        remaining = tuple(index for index in indices if index != removed)
        if (
            deletion.get("removed_square_clause_index") != removed
            or deletion.get("remaining_square_clause_indices") != list(remaining)
            or not certificates.verify_feasible_witness(
                formula,
                variable_count,
                "one_terminal_adjacent",
                remaining,
                deletion.get("feasible_witness", {}),
            )
        ):
            raise ValueError("a three-square minimality deletion witness failed replay")

    if not certificates.verify_footprint_domains(
        formula,
        variable_count,
        "one_terminal_adjacent",
        class_row.get("footprint_domains", []),
    ):
        raise ValueError("stored footprint domains failed reconstruction")
    return formula, variable_count, indices


def _analyse_three_square_core(
    class_row: dict[str, Any],
    core: dict[str, Any],
) -> dict[str, Any]:
    formula, variable_count, indices = _validate_source_core(class_row, core)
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
    if core.get("option_counts") != [len(domains[index]) for index in indices]:
        raise ValueError("core option counts disagree with reconstructed domains")

    admissible: dict[int, list[dict[str, Any]]] = {}
    for index in indices:
        options = domains[index]
        accepted = []
        for option in options:
            combined = set(base_edges) | _edge_set(option["nonmatching_edges"])
            valid, _ = geometry._partial_valid(
                combined, matching_edges, forbidden_edges, caps
            )
            if valid:
                accepted.append(option)
        if not accepted:
            raise ValueError(
                f"square clause {index} has no individually base-admissible footprint"
            )
        admissible[index] = accepted

    product_count = 0
    outcome_histogram: Counter[str] = Counter()
    overload_vertex_histogram: Counter[str] = Counter()
    overload_role_histogram: Counter[str] = Counter()
    contributor_count_histogram: Counter[str] = Counter()
    common_overloaded: set[str] | None = None
    union_overloaded: set[str] = set()
    representative_conflicts: list[dict[str, Any]] = []
    per_clause_option_counts = [len(admissible[index]) for index in indices]
    canonical_option_counts = sorted(per_clause_option_counts)

    option_rows = [admissible[index] for index in indices]
    for option_tuple in itertools.product(*option_rows):
        profile = _conflict_profile(
            set(base_edges),
            matching_edges,
            caps,
            option_tuple,
            indices,
        )
        product_count += 1
        outcome_histogram[profile["outcome"]] += 1
        vertices = set(profile["overloaded_vertices"])
        if profile["outcome"] == "locally_valid":
            raise AssertionError(
                f"minimal obstruction core {class_row.get('class_key')} {indices} "
                "has a locally valid full footprint"
            )
        union_overloaded.update(vertices)
        common_overloaded = vertices if common_overloaded is None else common_overloaded & vertices
        for vertex, witness in profile["overloaded_vertices"].items():
            overload_vertex_histogram[vertex] += 1
            overload_role_histogram[_vertex_role(vertex)] += 1
            contributor_positions = profile["overload_contributing_square_clauses"][vertex]
            contributor_count_histogram[str(len(contributor_positions))] += 1
        if len(representative_conflicts) < 12:
            representative_conflicts.append({
                "option_ids": [option["option_id"] for option in option_tuple],
                "outcome": profile["outcome"],
                "overloaded_vertices": profile["overloaded_vertices"],
                "triangles": profile["triangles"],
                "overload_contributing_square_clauses": profile["overload_contributing_square_clauses"],
            })

    if sum(outcome_histogram.values()) != product_count:
        raise AssertionError("three-square product outcomes do not reconcile")

    signature = canonical_three_clause_signature(formula, indices)
    widths = sorted(len(formula[index + 1]) for index in indices)
    return {
        "class_key": class_row.get("class_key", "unknown"),
        "square_clause_indices": list(indices),
        "clause_widths": widths,
        "source_clause_widths": [len(formula[index + 1]) for index in indices],
        "canonical_signature": [
            [list(literal) for literal in clause]
            for clause in signature
        ],
        "canonical_signature_text": signature_text(signature),
        "base_admissible_option_counts": canonical_option_counts,
        "source_order_admissible_option_counts": per_clause_option_counts,
        "product_footprints_checked": product_count,
        "outcome_histogram": dict(sorted(outcome_histogram.items())),
        "overloaded_vertex_histogram": dict(sorted(overload_vertex_histogram.items())),
        "overloaded_vertex_role_histogram": dict(sorted(overload_role_histogram.items())),
        "overload_contributing_clause_count_histogram": dict(
            sorted(contributor_count_histogram.items(), key=lambda item: int(item[0]))
        ),
        "common_overloaded_vertices": sorted(common_overloaded or set()),
        "union_overloaded_vertices": sorted(union_overloaded),
        "source_certificate_obstruction_kind": core.get("obstruction_kind"),
        "source_search_tree_replay_verified": True,
        "source_minimality_witnesses_verified": True,
        "source_formula_rechecked_as_mus": True,
        "representative_conflicts": representative_conflicts,
    }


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
    analysed: list[dict[str, Any]] = []
    branch_core_histogram: Counter[str] = Counter()
    branch_source_kind_histogram: Counter[str] = Counter()
    for class_row in branch_rows:
        valid, error = geometry.validate_abstract_mus(
            class_row["formula"],
            int(class_row["variable_count"]),
            "one_terminal_adjacent",
        )
        if not valid:
            raise ValueError(f"source class {class_row.get('class_key')} failed MUS recheck: {error}")
        if not certificates.verify_footprint_domains(
            class_row["formula"],
            int(class_row["variable_count"]),
            "one_terminal_adjacent",
            class_row.get("footprint_domains", []),
        ):
            raise ValueError(f"footprint domains failed for {class_row.get('class_key')}")
        for core in class_row.get("minimal_obstruction_cores", []):
            indices = core.get("square_clause_indices", [])
            branch_core_histogram[str(len(indices))] += 1
            branch_source_kind_histogram[str(core.get("obstruction_kind", "unknown"))] += 1
            if len(indices) == 3:
                analysed.append(_analyse_three_square_core(class_row, core))
            elif len(indices) not in {1, 2}:
                raise ValueError("unexpected local obstruction core size in one-terminal adjacent branch")

    template_groups: dict[Signature, dict[str, Any]] = {}
    width_histogram: Counter[str] = Counter()
    option_histogram: Counter[str] = Counter()
    outcome_histogram: Counter[str] = Counter()
    source_kind_histogram: Counter[str] = Counter()
    total_products = 0
    for row in analysed:
        signature: Signature = tuple(
            tuple((int(literal[0]), int(literal[1])) for literal in clause)
            for clause in row["canonical_signature"]
        )
        group = template_groups.setdefault(signature, {
            "signature": row["canonical_signature"],
            "signature_text": row["canonical_signature_text"],
            "occurrences": 0,
            "width_pattern": "+".join(map(str, row["clause_widths"])),
            "per_occurrence_option_counts": row["base_admissible_option_counts"],
            "per_occurrence_product_count": row["product_footprints_checked"],
            "outcome_histogram": Counter(),
            "source_obstruction_kinds": Counter(),
            "examples": [],
        })
        if group["per_occurrence_option_counts"] != row["base_admissible_option_counts"]:
            raise AssertionError("canonical template has inconsistent option-domain sizes")
        if group["per_occurrence_product_count"] != row["product_footprints_checked"]:
            raise AssertionError("canonical template has inconsistent product-domain size")
        group["occurrences"] += 1
        group["outcome_histogram"].update(row["outcome_histogram"])
        group["source_obstruction_kinds"][row["source_certificate_obstruction_kind"]] += 1
        if len(group["examples"]) < 5:
            group["examples"].append({
                "class_key": row["class_key"],
                "square_clause_indices": row["square_clause_indices"],
            })

        width_histogram["+".join(map(str, row["clause_widths"]))] += 1
        for width, count in zip(row["clause_widths"], row["base_admissible_option_counts"]):
            option_histogram[f"width_{width}_options_{count}"] += 1
        outcome_histogram.update(row["outcome_histogram"])
        source_kind_histogram[str(row["source_certificate_obstruction_kind"])] += 1
        total_products += row["product_footprints_checked"]

    templates = []
    for signature, group in sorted(
        template_groups.items(),
        key=lambda item: (-item[1]["occurrences"], item[0]),
    ):
        templates.append({
            **{
                key: value
                for key, value in group.items()
                if key not in {"outcome_histogram", "source_obstruction_kinds"}
            },
            "outcome_histogram": dict(sorted(group["outcome_histogram"].items())),
            "source_obstruction_kinds": dict(sorted(group["source_obstruction_kinds"].items())),
        })

    counts = {
        "one_terminal_adjacent_classes": len(branch_rows),
        "all_branch_minimal_obstruction_cores": sum(branch_core_histogram.values()),
        "branch_core_size_histogram": dict(
            sorted(branch_core_histogram.items(), key=lambda item: int(item[0]))
        ),
        "three_square_cores_analyzed": len(analysed),
        "canonical_three_square_templates": len(template_groups),
        "width_pattern_histogram": dict(sorted(width_histogram.items())),
        "base_admissible_option_histogram": dict(sorted(option_histogram.items())),
        "product_footprints_checked": total_products,
        "product_outcome_histogram": dict(sorted(outcome_histogram.items())),
        "source_obstruction_kind_histogram_for_three_square_cores": dict(sorted(source_kind_histogram.items())),
        "all_product_footprints_excluded": (
            outcome_histogram.get("locally_valid", 0) == 0
            and sum(outcome_histogram.values()) == total_products
            and total_products > 0
        ),
        "all_source_search_trees_replay_verified": all(
            row["source_search_tree_replay_verified"] for row in analysed
        ),
        "all_source_minimality_witnesses_verified": all(
            row["source_minimality_witnesses_verified"] for row in analysed
        ),
        "all_source_formulas_rechecked_as_mus": all(
            row["source_formula_rechecked_as_mus"] for row in analysed
        ),
    }

    if require_complete:
        source_counts = data.get("counts", {})
        if (
            len(class_rows) != 224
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
            raise ValueError("source certificate summary does not report all replay/minimality checks passed")
        if len(branch_rows) != 54 or branch_core_histogram != Counter({"2": 145, "3": 32}):
            raise ValueError(
                "one-terminal adjacent branch should have 54 classes and core histogram {2:145,3:32}; "
                f"got classes={len(branch_rows)}, cores={dict(branch_core_histogram)}"
            )
        if len(analysed) != 32 or not counts["all_product_footprints_excluded"]:
            raise ValueError("expected all 32 three-square cores to have no locally valid footprint product")

    return {
        "record_type": "case_c_one_terminal_adjacent_three_square_core_audit",
        "source_record_type": data.get("record_type"),
        "scope": (
            "Exhaustive product-domain analysis of the 32 inclusion-minimal three-square obstruction cores "
            "in the one-terminal adjacent branch. Each source MUS, domain, tree and deletion witness is replayed. "
            "Only per-square footprints individually compatible with the fixed terminal base are combined. "
            "This is a finite local-certificate classification, not a full Case-C graph theorem."
        ),
        "counts": counts,
        "canonical_templates": templates,
        "cores": analysed,
        "interpretation": (
            "The product audit records all degree and triangle conflicts without short-circuiting. A source "
            "certificate labelled mixed_degree_and_triangle may nonetheless have all individually base-admissible "
            "full products fail by degree alone; the report separates these classifications."
        ),
        "logical_caution": (
            "No finite abstract-template census proves a universal statement for arbitrary Case-C graphs. "
            "A graph-level deduction additionally requires a proof that every locating-domination C4 clause "
            "corresponds to exactly one of the enumerated alternating-square footprints under the fixed matching, "
            "including the terminal-neighbourhood encoding."
        ),
    }


def render_report(result: dict[str, Any]) -> str:
    counts = result["counts"]
    lines = [
        "ONE-TERMINAL ADJACENT: THREE-SQUARE LOCAL OBSTRUCTION AUDIT",
        "=" * 88,
        result["scope"],
        "",
        "COUNTS",
        "-" * 88,
        json.dumps(counts, indent=2, sort_keys=True),
        "",
        "CANONICAL THREE-SQUARE TEMPLATES",
        "-" * 88,
    ]
    for template in result["canonical_templates"]:
        lines.append(
            f"{template['signature_text']}: occurrences={template['occurrences']}; "
            f"widths={template['width_pattern']}; "
            f"per_occurrence_options={template['per_occurrence_option_counts']}; "
            f"products={template['per_occurrence_product_count']}; "
            f"outcomes={template['outcome_histogram']}; "
            f"source_kinds={template['source_obstruction_kinds']}"
        )
        for example in template["examples"]:
            lines.append(f"  example={example}")
    lines.extend(["", "PER-CORE OVERLOAD PROFILES", "-" * 88])
    for row in result["cores"]:
        lines.append(
            f"{row['class_key']} core={row['square_clause_indices']} widths={row['clause_widths']} "
            f"products={row['product_footprints_checked']} outcomes={row['outcome_histogram']} "
            f"common_overloads={row['common_overloaded_vertices']} "
            f"union_overloads={row['union_overloaded_vertices']}"
        )
        lines.append(
            f"  overloaded_roles={row['overloaded_vertex_role_histogram']}; "
            f"contributor_counts={row['overload_contributing_clause_count_histogram']}"
        )
        for sample in row["representative_conflicts"][:3]:
            lines.append(f"  sample={json.dumps(sample, sort_keys=True)}")
    lines.extend([
        "",
        "INTERPRETATION",
        "-" * 88,
        result["interpretation"],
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
    data = json.loads(args.input_json.expanduser().read_text(encoding="utf-8"))
    result = audit(data, require_complete=True)
    output_json = args.output_json.expanduser()
    report_path = args.report.expanduser()
    output_json.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    report_path.write_text(render_report(result), encoding="utf-8")
    print(json.dumps({
        "counts": result["counts"],
        "canonical_template_count": len(result["canonical_templates"]),
        "output_json": str(output_json),
        "report": str(report_path),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

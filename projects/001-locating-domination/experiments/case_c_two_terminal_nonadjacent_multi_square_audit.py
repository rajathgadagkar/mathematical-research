#!/usr/bin/env python3
"""Exhaustive local-footprint audit of the seven multi-square cores in the
 two-terminal / nonadjacent-anchor branch of the five-clause certificate census.

The program independently rechecks the source MUSes, exact square-footprint
 domains, exhaustive obstruction trees, and minimality deletion witnesses. It
 then enumerates every tuple of individually terminal-base-admissible square
 footprints for each 2- or 3-square core, recording degree overloads and
 triangles separately, with their contributing clauses.

This is a finite diagnostic/classification tool for the stored relaxed local
 model. It deliberately does not claim a universal graph-theoretic lemma or a
 full Case-C graph-realizability theorem.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

Edge = tuple[str, str]
Signature = tuple[tuple[tuple[int, int], ...], ...]


def _load_dependencies():
    """Load the repository geometry/certificate modules only for census audits.

    Keeping these imports lazy lets the small pure helper tests run in isolation.
    """
    experiments = Path(__file__).resolve().parent
    if str(experiments) not in sys.path:
        sys.path.insert(0, str(experiments))
    try:
        import case_c_five_clause_all_compositions_local_geometry_audit as geometry_module
        import case_c_five_clause_obstruction_certificates as certificates_module
    except ImportError as exc:  # pragma: no cover - depends on repository layout
        raise ImportError(
            "run this audit from the repository experiments directory, alongside "
            "case_c_five_clause_all_compositions_local_geometry_audit.py and "
            "case_c_five_clause_obstruction_certificates.py"
        ) from exc
    return geometry_module, certificates_module


def _norm_edge(u: str, v: str) -> Edge:
    return (u, v) if u < v else (v, u)
def _edge_set(raw_edges: Iterable[Iterable[str]]) -> set[Edge]:
    return {_norm_edge(str(edge[0]), str(edge[1])) for edge in raw_edges}


def _degree_overloads(edges: set[Edge], caps: dict[str, int]) -> dict[str, dict[str, Any]]:
    degree: Counter[str] = Counter()
    incident: dict[str, list[Edge]] = defaultdict(list)
    for u, v in edges:
        degree[u] += 1
        degree[v] += 1
        incident[u].append((u, v))
        incident[v].append((u, v))
    result: dict[str, dict[str, Any]] = {}
    for vertex, capacity in sorted(caps.items()):
        if degree[vertex] > capacity:
            result[vertex] = {
                "degree": degree[vertex],
                "capacity": capacity,
                "excess": degree[vertex] - capacity,
                "incident_edges": [list(edge) for edge in sorted(incident[vertex])],
            }
    return result


def _triangles(edges: set[Edge]) -> list[list[str]]:
    adjacency: dict[str, set[str]] = defaultdict(set)
    for u, v in edges:
        if u == v:
            continue
        adjacency[u].add(v)
        adjacency[v].add(u)
    found: list[list[str]] = []
    for u in sorted(adjacency):
        for v in sorted(x for x in adjacency[u] if x > u):
            for w in sorted(x for x in adjacency[u] & adjacency[v] if x > v):
                found.append([u, v, w])
    return found


def _vertex_role(vertex: str) -> str:
    return {
        "A": "a_anchor_mate",
        "B": "b_anchor_mate",
        "a": "a_terminal_leaf",
        "b": "b_terminal_leaf",
    }.get(vertex, "free_matching_endpoint" if vertex.startswith("v") else "other")


def classify_product(
    base_edges: set[Edge],
    matching_edges: set[Edge],
    caps: dict[str, int],
    options: tuple[dict[str, Any], ...],
    square_indices: tuple[int, ...],
) -> dict[str, Any]:
    """Return independent degree/triangle witnesses for one footprint tuple."""
    option_edges = [_edge_set(option["nonmatching_edges"]) for option in options]
    merged = set(base_edges)
    for edges in option_edges:
        merged.update(edges)

    overloads = _degree_overloads(merged, caps)
    triangles = _triangles(matching_edges | merged)
    has_degree, has_triangle = bool(overloads), bool(triangles)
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
        overload_contributors[vertex] = [
            square_indices[position]
            for position, edges in enumerate(option_edges)
            if any(vertex in edge for edge in edges)
        ]

    triangle_rows = []
    for triangle in triangles:
        tri_edges = {
            _norm_edge(triangle[0], triangle[1]),
            _norm_edge(triangle[0], triangle[2]),
            _norm_edge(triangle[1], triangle[2]),
        }
        contributors = [
            square_indices[position]
            for position, edges in enumerate(option_edges)
            if edges & tri_edges
        ]
        triangle_rows.append({"vertices": triangle, "contributing_square_clauses": contributors})

    return {
        "outcome": outcome,
        "overloaded_vertices": overloads,
        "overload_contributing_square_clauses": overload_contributors,
        "triangles": triangle_rows,
        "forced_nonmatching_edges": [list(edge) for edge in sorted(merged)],
    }


def canonical_multi_square_signature(
    formula: list[list[list[Any]]], square_indices: Iterable[int]
) -> Signature:
    """Canonicalize the two role-labelled binary terminal clauses and squares.

    In the nonadjacent-anchor branch, *both* terminal clauses have width two.
    They need not use the same pair of Boolean variables: they may share zero,
    one, or two variables.  Therefore the variables cannot be fixed by reading
    one literal from each terminal clause (the earlier unit-clause assumption
    was incorrect for this branch).

    We retain the order of the first two clauses (T_a, then T_b), sort literals
    within every clause, and treat the selected square clauses as an unordered
    family.  We then minimize over all renamings and independent sign flips of
    the variables appearing in this subformula.  The returned signature stores
    T_a and T_b in its first two positions, followed by the sorted C4 clauses.
    """
    indices = tuple(int(index) for index in square_indices)
    if len(indices) not in {2, 3} or len(set(indices)) != len(indices):
        raise ValueError("expected two or three distinct square-clause indices")
    if len(formula) < 4 or len(formula[0]) != 2 or len(formula[1]) != 2:
        raise ValueError("expected two binary terminal clauses")

    terminal_clauses = [formula[0], formula[1]]
    for clause in terminal_clauses:
        variables_in_clause = [int(literal[0]) for literal in clause]
        if len(set(variables_in_clause)) != 2:
            raise ValueError("each terminal clause must use two distinct variables")

    square_clauses = formula[2:]
    if any(index < 0 or index >= len(square_clauses) for index in indices):
        raise ValueError("square-clause index outside formula")
    clauses = [square_clauses[index] for index in indices]
    relevant_clauses = terminal_clauses + clauses
    variables = sorted({int(literal[0]) for clause in relevant_clauses for literal in clause})
    if not variables:
        raise ValueError("terminal and square clauses contain no variables")

    best: Signature | None = None
    canonical_names = range(len(variables))
    for assigned in itertools.permutations(canonical_names):
        variable_map = {old: assigned[position] for position, old in enumerate(variables)}
        for flips in itertools.product((False, True), repeat=len(variables)):
            flip_map = {old: flips[position] for position, old in enumerate(variables)}

            def transform(clause: list[list[Any]]) -> tuple[tuple[int, int], ...]:
                return tuple(sorted(
                    (
                        variable_map[int(raw_variable)],
                        int(bool(raw_sign) ^ flip_map[int(raw_variable)]),
                    )
                    for raw_variable, raw_sign in clause
                ))

            canonical_terminal_a = transform(terminal_clauses[0])
            canonical_terminal_b = transform(terminal_clauses[1])
            canonical_squares = tuple(sorted(transform(clause) for clause in clauses))
            candidate = (canonical_terminal_a, canonical_terminal_b, *canonical_squares)
            if best is None or candidate < best:
                best = candidate

    if best is None:
        raise AssertionError("canonicalization produced no candidate")
    return best


def signature_text(signature: Signature) -> str:
    """Render a signature with T_a/T_b roles explicit and variables generic."""
    names = {0: "x", 1: "y", 2: "z", 3: "w", 4: "u", 5: "v"}

    def render(clause: tuple[tuple[int, int], ...]) -> str:
        literals = []
        for variable, sign in clause:
            name = names.get(variable, f"q{variable}")
            literals.append(name + ("+" if sign == 0 else "-"))
        return "(" + " ∨ ".join(literals) + ")"

    if len(signature) < 4:
        raise ValueError("signature must contain two terminal and at least two square clauses")
    rows = [f"T_a: {render(signature[0])}", f"T_b: {render(signature[1])}"]
    rows.extend(f"C4_{index}: {render(clause)}" for index, clause in enumerate(signature[2:], 1))
    return " ; ".join(rows)


def _validate_core(
    class_row: dict[str, Any], core: dict[str, Any]
) -> tuple[list[list[list[Any]]], int, tuple[int, ...], dict[int, list[dict[str, Any]]]]:
    geometry, certificates = _load_dependencies()
    if class_row.get("composition") != "two_terminals_nonadjacent":
        raise ValueError("expected two_terminals_nonadjacent composition")
    formula = class_row["formula"]
    variable_count = int(class_row["variable_count"])
    valid, error = geometry.validate_abstract_mus(
        formula, variable_count, "two_terminals_nonadjacent"
    )
    if not valid:
        raise ValueError(f"source formula is not a five-clause MUS: {error}")
    indices = tuple(int(index) for index in core.get("square_clause_indices", []))
    if len(indices) not in {2, 3} or len(set(indices)) != len(indices):
        raise ValueError("expected a two- or three-square minimal obstruction core")
    square_clauses = formula[2:]
    if any(index < 0 or index >= len(square_clauses) for index in indices):
        raise ValueError("square-clause index outside formula")
    if core.get("square_clauses") != [square_clauses[index] for index in indices]:
        raise ValueError("certificate core clauses do not match source formula")
    if core.get("tree_replay_verified") is not True or core.get("minimality_verified") is not True:
        raise ValueError("core lacks verified exhaustive-tree/minimality flags")
    if not certificates.verify_search_tree(
        formula, variable_count, "two_terminals_nonadjacent", indices,
        core.get("exhaustive_search_tree", {}),
    ):
        raise ValueError("stored exhaustive obstruction tree failed replay")

    deletions = core.get("minimality_deletion_witnesses", [])
    if len(deletions) != len(indices):
        raise ValueError("wrong number of minimality deletion witnesses")
    for removed, deletion in zip(indices, deletions):
        remaining = tuple(index for index in indices if index != removed)
        if (
            deletion.get("removed_square_clause_index") != removed
            or deletion.get("remaining_square_clause_indices") != list(remaining)
            or not certificates.verify_feasible_witness(
                formula, variable_count, "two_terminals_nonadjacent", remaining,
                deletion.get("feasible_witness", {}),
            )
        ):
            raise ValueError("a minimality deletion witness failed replay")

    if not certificates.verify_footprint_domains(
        formula, variable_count, "two_terminals_nonadjacent",
        class_row.get("footprint_domains", []),
    ):
        raise ValueError("stored footprint domains failed independent reconstruction")
    domains = {
        int(row["square_clause_index"]): row["options"]
        for row in class_row["footprint_domains"]
    }
    if core.get("option_counts") != [len(domains[index]) for index in indices]:
        raise ValueError("stored option counts disagree with reconstructed domains")
    return formula, variable_count, indices, domains


def _analyse_core(class_row: dict[str, Any], core: dict[str, Any]) -> dict[str, Any]:
    geometry, _ = _load_dependencies()
    formula, variable_count, indices, domains = _validate_core(class_row, core)
    base_edges, forbidden_edges, error = geometry._terminal_base_edges(
        "two_terminals_nonadjacent", formula
    )
    if error:
        raise ValueError(error)
    matching_edges = geometry.base_matching(variable_count)
    caps = geometry.nonmatching_caps(variable_count)
    base_ok, reason = geometry._partial_valid(
        set(base_edges), matching_edges, forbidden_edges, caps
    )
    if not base_ok:
        raise ValueError(f"terminal base is invalid: {reason}")

    admissible: dict[int, list[dict[str, Any]]] = {}
    for index in indices:
        accepted = []
        for option in domains[index]:
            combined = set(base_edges) | _edge_set(option["nonmatching_edges"])
            ok, _ = geometry._partial_valid(combined, matching_edges, forbidden_edges, caps)
            if ok:
                accepted.append(option)
        if not accepted:
            raise ValueError(f"core clause {index} has no individually base-admissible footprint")
        admissible[index] = accepted

    outcomes: Counter[str] = Counter()
    overload_vertices: Counter[str] = Counter()
    overload_roles: Counter[str] = Counter()
    contributing_clause_sets: Counter[str] = Counter()
    product_count = 0
    examples: list[dict[str, Any]] = []
    indices_in_order = tuple(indices)
    option_rows = [admissible[index] for index in indices_in_order]

    for option_tuple in itertools.product(*option_rows):
        profile = classify_product(
            set(base_edges), matching_edges, caps, option_tuple, indices_in_order
        )
        product_count += 1
        outcome = profile["outcome"]
        outcomes[outcome] += 1
        if outcome == "locally_valid":
            raise AssertionError(
                f"minimal obstruction core {class_row.get('class_key')} {indices} has a locally valid footprint"
            )
        for vertex, witness in profile["overloaded_vertices"].items():
            overload_vertices[vertex] += 1
            overload_roles[_vertex_role(vertex)] += 1
            contributing_clause_sets["+".join(map(str, profile["overload_contributing_square_clauses"][vertex]))] += 1
        if len(examples) < 16:
            examples.append({
                "option_ids": [option.get("option_id") for option in option_tuple],
                "profile": profile,
            })

    if sum(outcomes.values()) != product_count:
        raise AssertionError("product outcome counts do not reconcile")
    if product_count == 0:
        raise AssertionError("empty product domain for a multi-square minimal obstruction core")

    signature = canonical_multi_square_signature(formula, indices)
    widths = sorted(len(formula[index + 2]) for index in indices)
    return {
        "class_key": class_row.get("class_key", "unknown"),
        "square_clause_indices": list(indices),
        "clause_widths": widths,
        "source_clause_widths": [len(formula[index + 2]) for index in indices],
        "canonical_signature": [[list(literal) for literal in clause] for clause in signature],
        "canonical_signature_text": signature_text(signature),
        "individually_admissible_option_counts": [len(admissible[index]) for index in indices],
        "product_footprints_checked": product_count,
        "product_outcome_histogram": dict(sorted(outcomes.items())),
        "overloaded_vertex_event_histogram": dict(sorted(overload_vertices.items())),
        "overloaded_vertex_role_event_histogram": dict(sorted(overload_roles.items())),
        "contributing_square_clause_set_histogram": dict(sorted(contributing_clause_sets.items())),
        "source_obstruction_kind": core.get("obstruction_kind"),
        "source_tree_replay_verified": True,
        "source_deletion_witnesses_verified": True,
        "source_formula_rechecked_as_mus": True,
        "all_products_excluded": outcomes.get("locally_valid", 0) == 0,
        "representative_products": examples,
    }


def audit(data: dict[str, Any], *, require_complete: bool = False) -> dict[str, Any]:
    geometry, certificates = _load_dependencies()
    if data.get("record_type") != "case_c_five_clause_local_obstruction_certificates":
        raise ValueError("input is not a five-clause local-obstruction certificate file")
    rows = data.get("classes")
    if not isinstance(rows, list):
        raise ValueError("certificate input has no classes array")
    branch_rows = [row for row in rows if row.get("composition") == "two_terminals_nonadjacent"]

    branch_core_sizes: Counter[str] = Counter()
    branch_kinds: Counter[str] = Counter()
    target_kind_histogram: Counter[str] = Counter()
    analysed = []
    for class_row in branch_rows:
        formula = class_row["formula"]
        variable_count = int(class_row["variable_count"])
        valid, error = geometry.validate_abstract_mus(
            formula, variable_count, "two_terminals_nonadjacent"
        )
        if not valid:
            raise ValueError(f"source class {class_row.get('class_key')} failed MUS check: {error}")
        if not certificates.verify_footprint_domains(
            formula, variable_count, "two_terminals_nonadjacent",
            class_row.get("footprint_domains", []),
        ):
            raise ValueError(f"source domains failed for {class_row.get('class_key')}")
        for core in class_row.get("minimal_obstruction_cores", []):
            size = len(core.get("square_clause_indices", []))
            branch_core_sizes[str(size)] += 1
            kind = str(core.get("obstruction_kind", "unknown"))
            branch_kinds[kind] += 1
            if size >= 2:
                target_kind_histogram[kind] += 1
                analysed.append(_analyse_core(class_row, core))

    signature_groups: dict[Signature, dict[str, Any]] = {}
    product_outcomes: Counter[str] = Counter()
    width_patterns: Counter[str] = Counter()
    domain_patterns: Counter[str] = Counter()
    total_products = 0
    for row in analysed:
        signature = tuple(
            tuple((int(lit[0]), int(lit[1])) for lit in clause)
            for clause in row["canonical_signature"]
        )
        group = signature_groups.setdefault(signature, {
            "signature": row["canonical_signature"],
            "signature_text": row["canonical_signature_text"],
            "occurrences": 0,
            "source_obstruction_kinds": Counter(),
            "product_outcome_histogram": Counter(),
            "examples": [],
        })
        group["occurrences"] += 1
        group["source_obstruction_kinds"][row["source_obstruction_kind"]] += 1
        group["product_outcome_histogram"].update(row["product_outcome_histogram"])
        if len(group["examples"]) < 5:
            group["examples"].append({
                "class_key": row["class_key"],
                "square_clause_indices": row["square_clause_indices"],
                "clause_widths": row["clause_widths"],
            })
        width_patterns["+".join(map(str, row["clause_widths"]))] += 1
        domain_patterns["x".join(map(str, row["individually_admissible_option_counts"]))] += 1
        product_outcomes.update(row["product_outcome_histogram"])
        total_products += row["product_footprints_checked"]

    templates = []
    for signature, group in sorted(
        signature_groups.items(), key=lambda item: (-item[1]["occurrences"], item[0])
    ):
        templates.append({
            **{key: value for key, value in group.items() if key not in {"source_obstruction_kinds", "product_outcome_histogram"}},
            "source_obstruction_kinds": dict(sorted(group["source_obstruction_kinds"].items())),
            "product_outcome_histogram": dict(sorted(group["product_outcome_histogram"].items())),
        })

    counts = {
        "two_terminals_nonadjacent_classes": len(branch_rows),
        "all_branch_minimal_obstruction_cores": sum(branch_core_sizes.values()),
        "branch_core_size_histogram": dict(sorted(branch_core_sizes.items(), key=lambda item: int(item[0]))),
        "branch_source_obstruction_kind_histogram": dict(sorted(branch_kinds.items())),
        "target_multi_square_cores": len(analysed),
        "target_source_obstruction_kind_histogram": dict(sorted(target_kind_histogram.items())),
        "canonical_multi_square_templates": len(signature_groups),
        "width_pattern_histogram": dict(sorted(width_patterns.items())),
        "individually_admissible_domain_pattern_histogram": dict(sorted(domain_patterns.items())),
        "product_footprints_checked": total_products,
        "product_outcome_histogram": dict(sorted(product_outcomes.items())),
        "all_source_formulas_rechecked_as_mus": all(row["source_formula_rechecked_as_mus"] for row in analysed),
        "all_source_search_trees_replay_verified": all(row["source_tree_replay_verified"] for row in analysed),
        "all_source_minimality_witnesses_verified": all(row["source_deletion_witnesses_verified"] for row in analysed),
        "all_multi_square_products_excluded": all(row["all_products_excluded"] for row in analysed),
    }

    if require_complete:
        source_counts = data.get("counts", {})
        if (
            len(rows) != 224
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
            raise ValueError("source certificate file does not report all independent checks passed")
        expected = {
            "two_terminals_nonadjacent_classes": 72,
            "all_branch_minimal_obstruction_cores": 160,
            "branch_core_size_histogram": {"1": 153, "2": 6, "3": 1},
            "target_multi_square_cores": 7,
            "target_source_obstruction_kind_histogram": {
                "degree_capacity_only": 2,
                "mixed_degree_and_triangle": 5,
            },
        }
        for key, value in expected.items():
            if counts[key] != value:
                raise ValueError(f"expected {key}={value}, got {counts[key]}")
        if not counts["all_multi_square_products_excluded"]:
            raise ValueError("at least one target multi-square product is locally valid")

    return {
        "record_type": "case_c_two_terminal_nonadjacent_multi_square_audit",
        "source_record_type": data.get("record_type"),
        "scope": (
            "Exhaustive product-footprint diagnostic for the seven two- and three-square minimal obstruction cores "
            "in the two-terminal nonadjacent-anchor branch of the complete five-clause local certificate census. "
            "Each core is checked against the fixed terminal base, matching, degree capacities, and triangle-freeness."
        ),
        "counts": counts,
        "templates": templates,
        "analysed_cores": analysed,
        "logical_caution": (
            "These are finite results in the relaxed local-footprint model. A common template is not itself a "
            "universal graph lemma. Any graph-theoretic conclusion still requires proving that every retained C4 "
            "clause has one of the enumerated raw-square footprints with the stated terminal neighbourhoods. "
            "The audit does not establish full graph realizability or address MUSes with six or more clauses."
        ),
    }


def render_report(result: dict[str, Any]) -> str:
    counts = result["counts"]
    lines = [
        "TWO-TERMINAL NONADJACENT MULTI-SQUARE OBSTRUCTION AUDIT",
        "=" * 88,
        result["scope"],
        "",
        "SUMMARY",
        "-" * 88,
        json.dumps(counts, indent=2, sort_keys=True),
        "",
        "CANONICAL TEMPLATES",
        "-" * 88,
    ]
    for index, template in enumerate(result["templates"], 1):
        lines.append(
            f"T{index:02d}: occurrences={template['occurrences']} signature={template['signature_text']} "
            f"outcomes={template['product_outcome_histogram']}"
        )
        for example in template["examples"]:
            lines.append(f"  example={example}")
    lines.extend(["", "INDIVIDUAL CORES", "-" * 88])
    for row in result["analysed_cores"]:
        lines.append(
            f"{row['class_key']} core={row['square_clause_indices']} widths={row['clause_widths']} "
            f"domains={row['individually_admissible_option_counts']} products={row['product_footprints_checked']} "
            f"outcomes={row['product_outcome_histogram']} source_kind={row['source_obstruction_kind']}"
        )
    lines.extend(["", "LOGICAL LIMITATION", "-" * 88, result["logical_caution"]])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-json", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    data = json.loads(args.input_json.expanduser().read_text(encoding="utf-8"))
    result = audit(data, require_complete=True)
    args.output_json.expanduser().parent.mkdir(parents=True, exist_ok=True)
    args.report.expanduser().parent.mkdir(parents=True, exist_ok=True)
    args.output_json.expanduser().write_text(
        json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8"
    )
    args.report.expanduser().write_text(render_report(result), encoding="utf-8")
    print(json.dumps({
        "counts": result["counts"],
        "template_count": len(result["templates"]),
        "output_json": str(args.output_json.expanduser()),
        "report": str(args.report.expanduser()),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Extract replayable minimal local-obstruction certificates for five-clause Case-C MUSes.

Input is the abstract full-composition JSON emitted by
case_c_five_clause_mus_full_composition_search.py.  For each of its 212
canonical classes (224 local branches after splitting no-terminal classes
by anchor-mate adjacency), this program finds every inclusion-minimal subset
of C4 clauses whose joint local square footprints are already impossible.

A certificate contains the complete deterministic option-search tree for an
infeasible core.  It also contains a concrete feasible footprint after deleting
each one of the core clauses, certifying inclusion-minimality.

This remains a certificate for the relaxed local model in
case_c_five_clause_all_compositions_local_geometry_audit.py, not a formal
proof assistant certificate or a full Case-C graph-realizability theorem.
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
except ImportError:  # pragma: no cover - supports direct execution from repo root
    EXPERIMENTS = Path(__file__).resolve().parent
    if str(EXPERIMENTS) not in sys.path:
        sys.path.insert(0, str(EXPERIMENTS))
    import case_c_five_clause_all_compositions_local_geometry_audit as geometry

Edge = tuple[str, str]


def _edge_list(edges: Iterable[Edge]) -> list[list[str]]:
    return [list(edge) for edge in sorted(edges)]


def _explain_rejection(
    nonmatching_edges: set[Edge],
    matching_edges: set[Edge],
    forbidden_edges: set[Edge],
    caps: dict[str, int],
) -> dict[str, Any] | None:
    """Return the first local validity failure with an explicit witness."""
    matching_conflicts = sorted(nonmatching_edges & matching_edges)
    if matching_conflicts:
        return {
            "reason": "matching_edge_reused_as_nonmatching_edge",
            "details": {"conflicting_edges": _edge_list(matching_conflicts)},
        }

    forbidden_conflicts = sorted(nonmatching_edges & forbidden_edges)
    if forbidden_conflicts:
        return {
            "reason": "forbidden_anchor_edge_used",
            "details": {"forbidden_edges_used": _edge_list(forbidden_conflicts)},
        }

    degree: Counter[str] = Counter()
    incident: dict[str, list[Edge]] = defaultdict(list)
    for u, v in nonmatching_edges:
        degree[u] += 1
        degree[v] += 1
        incident[u].append((u, v))
        incident[v].append((u, v))
    overloads = []
    for vertex in sorted(caps):
        if degree[vertex] > caps[vertex]:
            overloads.append({
                "vertex": vertex,
                "nonmatching_degree": degree[vertex],
                "capacity": caps[vertex],
                "incident_nonmatching_edges": _edge_list(incident[vertex]),
            })
    if overloads:
        return {
            "reason": "nonmatching_degree_capacity_exceeded",
            "details": {"overloaded_vertices": overloads},
        }

    adjacency: dict[str, set[str]] = defaultdict(set)
    for u, v in matching_edges | nonmatching_edges:
        if u == v:
            return {
                "reason": "forced_subgraph_contains_triangle",
                "details": {"degenerate_loop": [u, v]},
            }
        adjacency[u].add(v)
        adjacency[v].add(u)
    triangles = []
    for u in sorted(adjacency):
        for v in sorted(w for w in adjacency[u] if w > u):
            for w in sorted(x for x in adjacency[u] & adjacency[v] if x > v):
                triangles.append([u, v, w])
    if triangles:
        return {
            "reason": "forced_subgraph_contains_triangle",
            "details": {"triangles": triangles},
        }
    return None


def _selected_square_clauses(
    composition: str,
    formula: list[list[list[Any]]],
) -> tuple[list[list[list[Any]]], int]:
    """Return square clauses and their zero-based offset in the full formula."""
    if composition.startswith("two_terminals_"):
        return formula[2:], 2
    if composition.startswith("one_terminal_"):
        return formula[1:], 1
    return formula, 0


def _search_subset(
    formula: list[list[list[Any]]],
    variable_count: int,
    composition: str,
    selected_indices: tuple[int, ...],
    *,
    keep_tree: bool,
) -> dict[str, Any]:
    """Search one selected subset of square clauses under the fixed base edges.

    selected_indices refer to positions among the C4 clauses, not positions in
    the full formula.  If infeasible, the returned tree records every distinct
    per-clause edge footprint and why that branch is rejected or expanded.
    """
    matching_edges = geometry.base_matching(variable_count)
    caps = geometry.nonmatching_caps(variable_count)
    base_edges, forbidden_edges, base_error = geometry._terminal_base_edges(
        composition, formula
    )
    if base_error:
        return {
            "feasible": False,
            "status": "invalid_base",
            "reason": base_error,
            "search_nodes": 0,
            "tree": None,
        }

    base_failure = _explain_rejection(base_edges, matching_edges, forbidden_edges, caps)
    if base_failure:
        return {
            "feasible": False,
            "status": "infeasible",
            "reason": base_failure["reason"],
            "search_nodes": 0,
            "tree": {
                "kind": "base_conflict",
                "reason": base_failure["reason"],
                "details": base_failure["details"],
                "base_nonmatching_edges": _edge_list(base_edges),
            } if keep_tree else None,
        }

    square_clauses, formula_offset = _selected_square_clauses(composition, formula)
    option_rows: list[list[dict[str, Any]]] = []
    for square_index in selected_indices:
        options = geometry.square_options(
            square_clauses[square_index], matching_edges, forbidden_edges
        )
        option_rows.append(options)
        if not options:
            return {
                "feasible": False,
                "status": "infeasible",
                "reason": "square_clause_has_no_admissible_footprint",
                "search_nodes": 0,
                "option_counts": [len(row) for row in option_rows],
                "tree": {
                    "kind": "empty_option_set",
                    "square_clause_index": square_index,
                    "formula_clause_index": formula_offset + square_index,
                    "raw_clause": square_clauses[square_index],
                    "option_count": 0,
                } if keep_tree else None,
            }

    nodes = 0
    prune_reasons: Counter[str] = Counter()
    chosen: dict[int, dict[str, Any]] = {}
    witness: dict[str, Any] | None = None

    def visit(position: int, current_edges: set[Edge]) -> tuple[bool, dict[str, Any] | None]:
        nonlocal nodes, witness
        nodes += 1
        if position == len(selected_indices):
            witness = {
                "selected_square_clause_indices": list(selected_indices),
                "forced_nonmatching_edges": _edge_list(current_edges),
                "square_witnesses": [chosen[index] for index in selected_indices],
            }
            return True, {"kind": "feasible_leaf"} if keep_tree else None

        square_index = selected_indices[position]
        options = option_rows[position]
        branches: list[dict[str, Any]] = []
        for option_id, option in enumerate(options):
            option_edges = geometry._normalise_edges(option["nonmatching_edges"])
            merged = current_edges | option_edges
            failure = _explain_rejection(
                merged, matching_edges, forbidden_edges, caps
            )
            if failure:
                reason_key = failure["reason"]
                prune_reasons[reason_key] += 1
                if keep_tree:
                    branches.append({
                        "option_id": option_id,
                        "outcome": "pruned",
                        "reason": reason_key,
                        "details": failure["details"],
                    })
                continue

            chosen[square_index] = option
            feasible, child = visit(position + 1, merged)
            if feasible:
                if keep_tree:
                    branches.append({
                        "option_id": option_id,
                        "outcome": "feasible_continuation",
                        "child": child,
                    })
                    return True, {
                        "kind": "decision_node",
                        "square_clause_index": square_index,
                        "formula_clause_index": formula_offset + square_index,
                        "branches": branches,
                    }
                return True, None
            chosen.pop(square_index, None)
            if keep_tree:
                branches.append({
                    "option_id": option_id,
                    "outcome": "infeasible_continuation",
                    "child": child,
                })

        node = {
            "kind": "decision_node",
            "square_clause_index": square_index,
            "formula_clause_index": formula_offset + square_index,
            "branches": branches,
        } if keep_tree else None
        return False, node

    feasible, tree = visit(0, set(base_edges))
    return {
        "feasible": feasible,
        "status": "feasible" if feasible else "infeasible",
        "reason": None if feasible else "all_joint_footprints_rejected",
        "search_nodes": nodes,
        "pruned_candidates": dict(sorted(prune_reasons.items())),
        "option_counts": [len(row) for row in option_rows],
        "witness": witness if feasible else None,
        "tree": tree if keep_tree and not feasible else None,
        "base_nonmatching_edges": _edge_list(base_edges),
    }


def _minimal_infeasible_cores(
    formula: list[list[list[Any]]],
    variable_count: int,
    composition: str,
) -> list[dict[str, Any]]:
    square_clauses, formula_offset = _selected_square_clauses(composition, formula)
    count = len(square_clauses)
    minimal: list[tuple[int, ...]] = []

    # Monotonicity: if a subset is infeasible, every superset is infeasible.
    # Therefore cardinality-ordered enumeration can skip all supersets of a
    # previously found inclusion-minimal obstruction.
    for size in range(count + 1):
        for subset in itertools.combinations(range(count), size):
            subset_set = set(subset)
            if any(set(core).issubset(subset_set) for core in minimal):
                continue
            result = _search_subset(
                formula, variable_count, composition, subset, keep_tree=False
            )
            if not result["feasible"]:
                minimal.append(subset)

    certificates: list[dict[str, Any]] = []
    for core in minimal:
        core_result = _search_subset(
            formula, variable_count, composition, core, keep_tree=True
        )
        if core_result["feasible"] or core_result["tree"] is None:
            raise AssertionError("minimal obstruction core failed certificate construction")

        deletion_witnesses = []
        for removed in core:
            reduced = tuple(index for index in core if index != removed)
            reduced_result = _search_subset(
                formula, variable_count, composition, reduced, keep_tree=False
            )
            if not reduced_result["feasible"] or reduced_result["witness"] is None:
                raise AssertionError(
                    f"core {core} is not inclusion-minimal: deleting {removed} remains infeasible"
                )
            compact_witness = _compact_feasible_witness(
                formula, variable_count, composition, reduced_result
            )
            deletion_witnesses.append({
                "removed_square_clause_index": removed,
                "removed_formula_clause_index": formula_offset + removed,
                "remaining_square_clause_indices": list(reduced),
                "feasible_witness": compact_witness,
            })

        # Replay the tree before emitting it.  This catches missing branches,
        # altered option footprints, and incorrect prune labels.
        if not verify_search_tree(
            formula, variable_count, composition, core, core_result["tree"]
        ):
            raise AssertionError(f"certificate tree failed replay for core {core}")

        prune_keys = set(core_result.get("pruned_candidates", {}))
        tree_kind = core_result["tree"].get("kind")
        if tree_kind == "empty_option_set":
            obstruction_kind = "individual_square_has_no_admissible_footprint"
        elif tree_kind == "base_conflict":
            obstruction_kind = "terminal_base_constraints_conflict"
        elif prune_keys == {"nonmatching_degree_capacity_exceeded"}:
            obstruction_kind = "degree_capacity_only"
        elif prune_keys == {"forced_subgraph_contains_triangle"}:
            obstruction_kind = "triangle_freeness_only"
        elif prune_keys == {"nonmatching_degree_capacity_exceeded", "forced_subgraph_contains_triangle"}:
            obstruction_kind = "mixed_degree_and_triangle"
        else:
            obstruction_kind = "other_local_conflict"

        certificates.append({
            "square_clause_indices": list(core),
            "formula_clause_indices": [formula_offset + index for index in core],
            "square_clauses": [square_clauses[index] for index in core],
            "obstruction_kind": obstruction_kind,
            "search_nodes": core_result["search_nodes"],
            "option_counts": core_result.get("option_counts", []),
            "pruned_candidates": core_result.get("pruned_candidates", {}),
            "exhaustive_search_tree": core_result["tree"],
            "minimality_deletion_witnesses": deletion_witnesses,
            "tree_replay_verified": True,
            "minimality_verified": True,
        })
    return certificates


def verify_footprint_domains(
    formula: list[list[list[Any]]],
    variable_count: int,
    composition: str,
    stored_domains: list[dict[str, Any]],
) -> bool:
    """Check that the stored per-clause footprint domains are complete and exact."""
    try:
        expected = _build_square_domains(formula, variable_count, composition)
    except (KeyError, TypeError, ValueError):
        return False
    return stored_domains == expected


def verify_search_tree(
    formula: list[list[list[Any]]],
    variable_count: int,
    composition: str,
    selected_indices: tuple[int, ...],
    tree: dict[str, Any],
) -> bool:
    """Independently replay a stored exhaustive infeasibility tree."""
    matching_edges = geometry.base_matching(variable_count)
    caps = geometry.nonmatching_caps(variable_count)
    base_edges, forbidden_edges, base_error = geometry._terminal_base_edges(
        composition, formula
    )
    if base_error:
        return False
    base_failure = _explain_rejection(base_edges, matching_edges, forbidden_edges, caps)
    if base_failure:
        return (
            tree.get("kind") == "base_conflict"
            and tree.get("reason") == base_failure["reason"]
            and tree.get("details") == base_failure["details"]
            and tree.get("base_nonmatching_edges") == _edge_list(base_edges)
        )

    square_clauses, formula_offset = _selected_square_clauses(composition, formula)
    option_rows = [
        geometry.square_options(square_clauses[index], matching_edges, forbidden_edges)
        for index in selected_indices
    ]
    for index, options in zip(selected_indices, option_rows):
        if not options:
            return (
                len(selected_indices) > 0
                and tree.get("kind") == "empty_option_set"
                and index in selected_indices
                and tree.get("square_clause_index") == index
                and tree.get("formula_clause_index") == formula_offset + index
                and tree.get("raw_clause") == square_clauses[index]
                and tree.get("option_count") == 0
            )

    def replay(
        position: int,
        current_edges: set[Edge],
        node: dict[str, Any],
    ) -> bool:
        if position >= len(selected_indices):
            return False  # An infeasibility tree must not contain a feasible leaf.
        square_index = selected_indices[position]
        if node.get("kind") != "decision_node":
            return False
        if node.get("square_clause_index") != square_index:
            return False
        if node.get("formula_clause_index") != formula_offset + square_index:
            return False
        branches = node.get("branches")
        options = option_rows[position]
        if not isinstance(branches, list) or len(branches) != len(options):
            return False
        for option_id, (branch, option) in enumerate(zip(branches, options)):
            if branch.get("option_id") != option_id:
                return False
            merged = current_edges | geometry._normalise_edges(option["nonmatching_edges"])
            failure = _explain_rejection(
                merged, matching_edges, forbidden_edges, caps
            )
            if failure:
                if (branch.get("outcome") != "pruned"
                    or branch.get("reason") != failure["reason"]
                    or branch.get("details") != failure["details"]):
                    return False
            else:
                if branch.get("outcome") != "infeasible_continuation":
                    return False
                if not replay(position + 1, merged, branch.get("child", {})):
                    return False
        return True

    return replay(0, set(base_edges), tree)


def audit(data: dict[str, Any], *, require_complete: bool = False) -> dict[str, Any]:
    class_rows = []
    core_size_histogram: Counter[str] = Counter()
    composition_histogram: dict[str, Counter[str]] = defaultdict(Counter)
    reason_histogram: Counter[str] = Counter()
    total_certificate_nodes = 0

    for item in geometry._iter_classes(data):
        valid_mus, error = geometry.validate_abstract_mus(
            item["formula"], item["variable_count"], item["composition"]
        )
        if not valid_mus:
            raise ValueError(f"source formula {item['class_key']} failed MUS validation: {error}")
        cores = _minimal_infeasible_cores(
            item["formula"], item["variable_count"], item["composition"]
        )
        if not cores:
            # No core means the full set of C4 clauses has a locally feasible
            # footprint, contradicting the earlier full-composition audit.
            raise AssertionError(f"no local obstruction core found for {item['class_key']}")
        for core in cores:
            core_size_histogram[str(len(core["square_clause_indices"]))] += 1
            total_certificate_nodes += core["search_nodes"]
            reason_histogram.update(core["pruned_candidates"])
        composition_histogram[item["composition"]]["classes"] += 1
        composition_histogram[item["composition"]]["minimal_cores"] += len(cores)
        class_rows.append({
            "class_key": item["class_key"],
            "base_class_id": item["base_class_id"],
            "composition": item["composition"],
            "variable_count": item["variable_count"],
            "anchor_mates_adjacent": item["anchor_mates_adjacent"],
            "formula": item["formula"],
            "source_formula_rechecked_as_mus": True,
            "minimal_obstruction_cores": cores,
        })

    all_verified = all(
        core["tree_replay_verified"] and core["minimality_verified"]
        for row in class_rows for core in row["minimal_obstruction_cores"]
    )
    all_domains_verified = all(row["footprint_domains_replay_verified"] for row in class_rows)
    class_count = len(class_rows)
    core_count = sum(len(row["minimal_obstruction_cores"]) for row in class_rows)

def _build_square_domains(
    formula: list[list[list[Any]]],
    variable_count: int,
    composition: str,
) -> list[dict[str, Any]]:
    """Store each square's complete deduplicated footprint domain once per class."""
    square_clauses, formula_offset = _selected_square_clauses(composition, formula)
    matching_edges = geometry.base_matching(variable_count)
    _, forbidden_edges, base_error = geometry._terminal_base_edges(composition, formula)
    if base_error:
        raise ValueError(base_error)
    return [
        {
            "square_clause_index": index,
            "formula_clause_index": formula_offset + index,
            "raw_clause": clause,
            "options": [
                {"option_id": option_id, **option}
                for option_id, option in enumerate(
                    geometry.square_options(clause, matching_edges, forbidden_edges)
                )
            ],
        }
        for index, clause in enumerate(square_clauses)
    ]


def _compact_feasible_witness(
    formula: list[list[list[Any]]],
    variable_count: int,
    composition: str,
    result: dict[str, Any],
) -> dict[str, Any]:
    """Replace repeated full footprint dictionaries with per-clause option IDs."""
    if not result.get("feasible") or result.get("witness") is None:
        raise ValueError("cannot compact a missing or infeasible witness")
    square_clauses, _ = _selected_square_clauses(composition, formula)
    matching_edges = geometry.base_matching(variable_count)
    _, forbidden_edges, base_error = geometry._terminal_base_edges(composition, formula)
    if base_error:
        raise ValueError(base_error)
    witness = result["witness"]
    references = []
    for square_index, option in zip(
        witness["selected_square_clause_indices"], witness["square_witnesses"]
    ):
        options = geometry.square_options(
            square_clauses[square_index], matching_edges, forbidden_edges
        )
        try:
            option_id = options.index(option)
        except ValueError as exc:
            raise AssertionError("witness option is missing from its recomputed domain") from exc
        references.append({"square_clause_index": square_index, "option_id": option_id})
    return {
        "selected_square_clause_indices": witness["selected_square_clause_indices"],
        "forced_nonmatching_edges": witness["forced_nonmatching_edges"],
        "square_option_ids": references,
    }


def verify_feasible_witness(
    formula: list[list[list[Any]]],
    variable_count: int,
    composition: str,
    expected_indices: tuple[int, ...],
    witness: dict[str, Any],
) -> bool:
    """Check a concrete partial footprint witnessing feasibility after deletion."""
    matching_edges = geometry.base_matching(variable_count)
    caps = geometry.nonmatching_caps(variable_count)
    base_edges, forbidden_edges, base_error = geometry._terminal_base_edges(
        composition, formula
    )
    if base_error:
        return False
    valid, _ = geometry._partial_valid(base_edges, matching_edges, forbidden_edges, caps)
    if not valid:
        return False
    square_clauses, _ = _selected_square_clauses(composition, formula)
    if witness.get("selected_square_clause_indices") != list(expected_indices):
        return False
    option_refs = witness.get("square_option_ids")
    if not isinstance(option_refs, list) or len(option_refs) != len(expected_indices):
        return False
    merged = set(base_edges)
    for square_index, option_ref in zip(expected_indices, option_refs):
        if option_ref.get("square_clause_index") != square_index:
            return False
        options = geometry.square_options(square_clauses[square_index], matching_edges, forbidden_edges)
        option_id = option_ref.get("option_id")
        if not isinstance(option_id, int) or option_id < 0 or option_id >= len(options):
            return False
        option = options[option_id]
        merged.update(geometry._normalise_edges(option["nonmatching_edges"]))
        valid, _ = geometry._partial_valid(merged, matching_edges, forbidden_edges, caps)
        if not valid:
            return False
    return _edge_list(merged) == witness.get("forced_nonmatching_edges")


def audit(data: dict[str, Any], *, require_complete: bool = False) -> dict[str, Any]:
    class_rows = []
    core_size_histogram: Counter[str] = Counter()
    composition_histogram: dict[str, Counter[str]] = defaultdict(Counter)
    core_kind_histogram: Counter[str] = Counter()
    total_certificate_nodes = 0

    for item in geometry._iter_classes(data):
        valid_mus, error = geometry.validate_abstract_mus(
            item["formula"], item["variable_count"], item["composition"]
        )
        if not valid_mus:
            raise ValueError(f"source formula {item['class_key']} failed MUS validation: {error}")
        cores = _minimal_infeasible_cores(
            item["formula"], item["variable_count"], item["composition"]
        )
        if not cores:
            raise AssertionError(f"no local obstruction core found for {item['class_key']}")
        square_clauses, _ = _selected_square_clauses(item["composition"], item["formula"])
        for core in cores:
            size = len(core["square_clause_indices"])
            core_size_histogram[str(size)] += 1
            total_certificate_nodes += core["search_nodes"]
            core_kind_histogram[core["obstruction_kind"]] += 1
            for witness_row in core["minimality_deletion_witnesses"]:
                indices = tuple(witness_row["remaining_square_clause_indices"])
                if not verify_feasible_witness(
                    item["formula"], item["variable_count"], item["composition"],
                    indices, witness_row["feasible_witness"]
                ):
                    raise AssertionError(
                        f"minimality witness failed for {item['class_key']} core {core['square_clause_indices']}"
                    )
        composition_histogram[item["composition"]]["classes"] += 1
        composition_histogram[item["composition"]]["minimal_cores"] += len(cores)
        domains = _build_square_domains(
            item["formula"], item["variable_count"], item["composition"]
        )
        domains_verified = verify_footprint_domains(
            item["formula"], item["variable_count"], item["composition"], domains
        )
        if not domains_verified:
            raise AssertionError(f"footprint domains failed replay for {item['class_key']}")
        class_rows.append({
            "class_key": item["class_key"],
            "base_class_id": item["base_class_id"],
            "composition": item["composition"],
            "variable_count": item["variable_count"],
            "anchor_mates_adjacent": item["anchor_mates_adjacent"],
            "formula": item["formula"],
            "square_clause_count": len(square_clauses),
            "footprint_domains": domains,
            "footprint_domains_replay_verified": domains_verified,
            "source_formula_rechecked_as_mus": True,
            "minimal_obstruction_cores": cores,
        })

    all_verified = all(
        core["tree_replay_verified"] and core["minimality_verified"]
        for row in class_rows for core in row["minimal_obstruction_cores"]
    )
    all_domains_verified = all(row["footprint_domains_replay_verified"] for row in class_rows)
    class_count = len(class_rows)
    abstract_class_count = len({row["base_class_id"] for row in class_rows})
    core_count = sum(len(row["minimal_obstruction_cores"]) for row in class_rows)
    if require_complete and (class_count != 224 or abstract_class_count != 212):
        raise ValueError(
            "full five-clause census expected 212 abstract classes / 224 local instances; "
            f"received {abstract_class_count} / {class_count}"
        )
    return {
        "record_type": "case_c_five_clause_local_obstruction_certificates",
        "source_record_type": data.get("record_type"),
        "scope": (
            "For every abstract five-clause MUS class and each no-terminal anchor branch, this computes all "
            "inclusion-minimal subsets of C4 clauses whose joint local footprint is impossible under the "
            "relaxed local model. Each core carries an exhaustive branch tree and feasible witnesses after "
            "deleting each one of its clauses."
        ),
        "counts": {
            "local_instances": class_count,
            "abstract_classes": abstract_class_count,
            "minimal_obstruction_cores": core_count,
            "all_source_formulas_rechecked_as_mus": True,
            "all_local_classes_have_obstruction_cores": all(
                bool(row["minimal_obstruction_cores"]) for row in class_rows
            ),
            "all_footprint_domains_replay_verified": all_domains_verified,
            "all_certificate_trees_replay_verified": all_verified,
            "all_minimality_deletion_witnesses_verified": all_verified,
            "minimal_core_size_histogram": dict(sorted(core_size_histogram.items(), key=lambda row: int(row[0]))),
            "minimal_core_kind_histogram": dict(sorted(core_kind_histogram.items())),
            "certificate_search_nodes": total_certificate_nodes,
        },
        "by_composition": {
            key: dict(sorted(value.items())) for key, value in sorted(composition_histogram.items())
        },
        "classes": class_rows,
        "logical_scope_warning": (
            "These certificates replay exhaustive searches in the relaxed local-footprint model. They do not "
            "replace a handwritten proof of the raw-clause-to-square correspondence, a formal proof assistant "
            "certificate, or a full Case-C graph-realizability theorem."
        ),
    }


def render_report(result: dict[str, Any]) -> str:
    counts = result["counts"]
    lines = [
        "FIVE-CLAUSE CASE-C MUS: MINIMAL LOCAL OBSTRUCTION CERTIFICATES",
        "=" * 88,
        result["scope"],
        "",
        "SUMMARY",
        "-" * 88,
        f"Local instances: {counts['local_instances']}",
        f"Abstract classes (no-terminal adjacency split not counted twice): {counts['abstract_classes']}",
        f"Minimal obstruction cores: {counts['minimal_obstruction_cores']}",
        f"Core size histogram: {counts['minimal_core_size_histogram']}",
        f"Core kind histogram: {counts['minimal_core_kind_histogram']}",
        f"Certificate search nodes: {counts['certificate_search_nodes']}",
        f"All footprint domains replay-verified: {counts['all_footprint_domains_replay_verified']}",
        f"All trees replay-verified: {counts['all_certificate_trees_replay_verified']}",
        f"All deletion witnesses verified: {counts['all_minimality_deletion_witnesses_verified']}",
        "",
        "COMPOSITION SUMMARY",
        "-" * 88,
    ]
    for composition, values in result["by_composition"].items():
        lines.append(
            f"{composition}: classes={values['classes']}, minimal_cores={values['minimal_cores']}"
        )
    lines.extend(["", "PER-CLASS MINIMAL CORES", "-" * 88])
    for row in result["classes"]:
        core_text = []
        for core in row["minimal_obstruction_cores"]:
            indices = ",".join(str(i) for i in core["square_clause_indices"])
            kind = (
                "single-square-empty-domain"
                if core["exhaustive_search_tree"]["kind"] == "empty_option_set"
                else "joint-edge-conflict"
            )
            core_text.append(f"[{indices}]/{kind}")
        lines.append(
            f"{row['class_key']}: composition={row['composition']}; "
            f"square_clauses={row['square_clause_count']}; cores={'; '.join(core_text)}"
        )
        for core in row["minimal_obstruction_cores"]:
            lines.append(
                f"  core square indices={core['square_clause_indices']}; "
                f"formula clause indices={core['formula_clause_indices']}; "
                f"kind={core['obstruction_kind']}; tree nodes={core['search_nodes']}; "
                f"pruned={core.get('pruned_candidates', {})}"
            )
    lines.extend([
        "",
        "INTERPRETATION",
        "-" * 88,
        result["logical_scope_warning"],
    ])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-json", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    data = json.loads(args.input_json.read_text(encoding="utf-8"))
    if data.get("record_type") != "case_c_abstract_five_clause_full_composition_search":
        raise ValueError("input JSON is not a full-composition abstract five-clause search result")
    result = audit(data, require_complete=True)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    # The full tree certificate is naturally machine-readable; compact JSON
    # avoids an unnecessarily large pretty-printed artifact.
    args.output_json.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    args.report.write_text(render_report(result), encoding="utf-8")
    print(json.dumps(result["counts"], indent=2))
    print(f"JSON: {args.output_json}")
    print(f"Report: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

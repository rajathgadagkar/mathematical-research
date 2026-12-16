#!/usr/bin/env python3
"""Group five-clause local-obstruction certificates by structural conflict pattern.

Input: the certificate JSON emitted by case_c_five_clause_obstruction_certificates.py.

The analysis is deliberately descriptive. It groups already replay-verified
local-model certificates by core size, clause-width/domain profile, rejection
reason, and role-based degree/triangle witnesses. It does not strengthen the
underlying local model into a full Case-C graph-realizability theorem.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable


def vertex_role(vertex: str) -> str:
    """Coarse role that forgets free matching-pair indices and signs."""
    if vertex == "a":
        return "terminal_anchor"
    if vertex == "b":
        return "terminal_anchor"
    if vertex in {"A", "B"}:
        return "anchor_mate"
    if re.fullmatch(r"v\d+[+-]", vertex):
        return "free_endpoint"
    return "other"


def _free_pair(vertex: str) -> tuple[int, str] | None:
    match = re.fullmatch(r"v(\d+)([+-])", vertex)
    if not match:
        return None
    return int(match.group(1)), match.group(2)


def are_matching_mates(u: str, v: str) -> bool:
    if {u, v} == {"a", "A"} or {u, v} == {"b", "B"}:
        return True
    left, right = _free_pair(u), _free_pair(v)
    return bool(left and right and left[0] == right[0] and left[1] != right[1])


def edge_role(u: str, v: str) -> str:
    """Return a variable-name-invariant type for an edge."""
    ru, rv = vertex_role(u), vertex_role(v)
    if are_matching_mates(u, v):
        relation = "matching_pair"
    elif ru == rv == "free_endpoint":
        relation = "distinct_free_pairs"
    else:
        relation = "nonmatching"
    return "+".join(sorted((ru, rv))) + ":" + relation


def _counter_dict(counter: Counter[str]) -> dict[str, int]:
    return dict(sorted(counter.items()))


def _degree_witness_signature(overload: dict[str, Any]) -> dict[str, Any]:
    incident = [tuple(edge) for edge in overload.get("incident_nonmatching_edges", [])]
    edge_types = Counter(edge_role(str(u), str(v)) for u, v in incident)
    neighbour_roles = Counter(
        vertex_role(str(v if u == overload.get("vertex") else u))
        for u, v in incident
    )
    degree = int(overload.get("nonmatching_degree", 0))
    capacity = int(overload.get("capacity", 0))
    return {
        "overloaded_vertex_role": vertex_role(str(overload.get("vertex", "?"))),
        "degree": degree,
        "capacity": capacity,
        "excess": degree - capacity,
        "incident_edge_roles": _counter_dict(edge_types),
        "neighbour_roles": _counter_dict(neighbour_roles),
    }


def _triangle_signature(triangle: list[str]) -> dict[str, Any]:
    vertices = [str(v) for v in triangle]
    matching_edges = sum(
        1
        for i in range(len(vertices))
        for j in range(i + 1, len(vertices))
        if are_matching_mates(vertices[i], vertices[j])
    )
    roles = Counter(vertex_role(v) for v in vertices)
    edge_roles = Counter(
        edge_role(vertices[i], vertices[j])
        for i in range(len(vertices))
        for j in range(i + 1, len(vertices))
    )
    return {
        "vertex_roles": _counter_dict(roles),
        "matching_edges_in_triangle": matching_edges,
        "edge_roles": _counter_dict(edge_roles),
    }


def collect_tree_conflicts(tree: dict[str, Any]) -> dict[str, Any]:
    """Extract role-based rejection events from a certificate search tree."""
    events: list[dict[str, Any]] = []
    if not isinstance(tree, dict):
        return {"events": events, "reason_histogram": {}, "degree_patterns": {}, "triangle_patterns": {}}

    if tree.get("kind") in {"empty_option_set", "base_conflict"}:
        reason = tree.get("reason", tree.get("kind"))
        events.append({"depth": 0, "reason": str(reason), "kind": tree.get("kind")})
        if tree.get("kind") == "base_conflict":
            details = tree.get("details", {})
            events[-1]["detail_roles"] = _coarse_details(str(reason), details)
        return _summarise_events(events)

    def visit(node: dict[str, Any], depth: int, path: tuple[int, ...]) -> None:
        if node.get("kind") != "decision_node":
            return
        for branch in node.get("branches", []):
            option_id = int(branch.get("option_id", -1))
            next_path = (*path, option_id)
            outcome = branch.get("outcome")
            if outcome == "pruned":
                reason = str(branch.get("reason", "unknown"))
                details = branch.get("details", {})
                events.append({
                    "depth": depth,
                    "path_option_ids": list(next_path),
                    "reason": reason,
                    "detail_roles": _coarse_details(reason, details),
                })
            elif outcome == "infeasible_continuation":
                visit(branch.get("child", {}), depth + 1, next_path)
            else:
                # Feasible continuations should not occur in a certificate for
                # an infeasible core. Retain them explicitly as an anomaly.
                events.append({
                    "depth": depth,
                    "path_option_ids": list(next_path),
                    "reason": "unexpected_" + str(outcome),
                    "detail_roles": {},
                })

    visit(tree, 0, ())
    return _summarise_events(events)


def _coarse_details(reason: str, details: dict[str, Any]) -> dict[str, Any]:
    if reason == "nonmatching_degree_capacity_exceeded":
        signatures = [_degree_witness_signature(row) for row in details.get("overloaded_vertices", [])]
        signatures.sort(key=lambda row: json.dumps(row, sort_keys=True))
        return {"overloads": signatures}
    if reason == "forced_subgraph_contains_triangle":
        triangles = [_triangle_signature(row) for row in details.get("triangles", [])]
        triangles.sort(key=lambda row: json.dumps(row, sort_keys=True))
        return {"triangles": triangles, "degenerate_loop": details.get("degenerate_loop")}
    if reason == "matching_edge_reused_as_nonmatching_edge":
        return {"conflict_edge_roles": _counter_dict(Counter(
            edge_role(str(edge[0]), str(edge[1]))
            for edge in details.get("conflicting_edges", [])
        ))}
    if reason == "forbidden_anchor_edge_used":
        return {"forbidden_edge_roles": _counter_dict(Counter(
            edge_role(str(edge[0]), str(edge[1]))
            for edge in details.get("forbidden_edges_used", [])
        ))}
    return {}


def _summarise_events(events: list[dict[str, Any]]) -> dict[str, Any]:
    reasons = Counter(event["reason"] for event in events)
    degree_patterns: Counter[str] = Counter()
    triangle_patterns: Counter[str] = Counter()
    depth_reasons: Counter[str] = Counter()
    for event in events:
        depth_reasons[f"d{event['depth']}:{event['reason']}"] += 1
        detail_roles = event.get("detail_roles", {})
        for overload in detail_roles.get("overloads", []):
            degree_patterns[json.dumps(overload, sort_keys=True, separators=(",", ":"))] += 1
        for triangle in detail_roles.get("triangles", []):
            triangle_patterns[json.dumps(triangle, sort_keys=True, separators=(",", ":"))] += 1
    return {
        "events": events,
        "reason_histogram": _counter_dict(reasons),
        "depth_reason_histogram": _counter_dict(depth_reasons),
        "degree_patterns": _counter_dict(degree_patterns),
        "triangle_patterns": _counter_dict(triangle_patterns),
    }


def _core_profile(row: dict[str, Any], core: dict[str, Any]) -> dict[str, Any]:
    domains = {int(item["square_clause_index"]): item for item in row.get("footprint_domains", [])}
    indices = [int(i) for i in core.get("square_clause_indices", [])]
    widths = sorted(len(clause) for clause in core.get("square_clauses", []))
    option_counts = [len(domains.get(index, {}).get("options", [])) for index in indices]
    tree = core.get("exhaustive_search_tree", {})
    conflict_summary = collect_tree_conflicts(tree)
    if tree.get("kind") == "empty_option_set":
        root_kind = "single_square_empty_domain"
    elif tree.get("kind") == "base_conflict":
        root_kind = "terminal_base_conflict"
    else:
        root_kind = "joint_footprint_conflict"
    signature_object = {
        "core_size": len(indices),
        "clause_widths": widths,
        "option_counts": sorted(option_counts),
        "root_kind": root_kind,
        "obstruction_kind": core.get("obstruction_kind", "unknown"),
        "reason_histogram": conflict_summary["reason_histogram"],
        "degree_patterns": conflict_summary["degree_patterns"],
        "triangle_patterns": conflict_summary["triangle_patterns"],
        "depth_reason_histogram": conflict_summary["depth_reason_histogram"],
    }
    signature = json.dumps(signature_object, sort_keys=True, separators=(",", ":"))
    return {
        "signature": signature,
        "signature_object": signature_object,
        "core_size": len(indices),
        "clause_indices": indices,
        "clause_widths": widths,
        "option_counts_by_core_clause": option_counts,
        "root_kind": root_kind,
        "conflict_summary": conflict_summary,
    }


def analyze(data: dict[str, Any], *, require_complete: bool = False, top_patterns: int = 30) -> dict[str, Any]:
    if data.get("record_type") != "case_c_five_clause_local_obstruction_certificates":
        raise ValueError("input is not a five-clause local-obstruction certificate file")

    classes = data.get("classes")
    if not isinstance(classes, list):
        raise ValueError("certificate input has no classes array")

    pattern_groups: dict[str, dict[str, Any]] = {}
    core_rows: list[dict[str, Any]] = []
    composition_stats: dict[str, Counter[str]] = defaultdict(Counter)
    core_size_histogram: Counter[str] = Counter()
    root_kind_histogram: Counter[str] = Counter()
    obstruction_kind_histogram: Counter[str] = Counter()
    overload_role_histogram: Counter[str] = Counter()
    edge_role_histogram: Counter[str] = Counter()
    triangle_role_histogram: Counter[str] = Counter()
    depth_reason_histogram: Counter[str] = Counter()

    for row in classes:
        composition = str(row.get("composition", "unknown"))
        class_key = str(row.get("class_key", "unknown"))
        cores = row.get("minimal_obstruction_cores", [])
        composition_stats[composition]["classes"] += 1
        composition_stats[composition]["minimal_cores"] += len(cores)
        for core_index, core in enumerate(cores):
            profile = _core_profile(row, core)
            core_size_histogram[str(profile["core_size"])] += 1
            root_kind_histogram[profile["root_kind"]] += 1
            obstruction_kind_histogram[str(core.get("obstruction_kind", "unknown"))] += 1
            conflict = profile["conflict_summary"]
            depth_reason_histogram.update(conflict["depth_reason_histogram"])
            for pattern_json, count in conflict["degree_patterns"].items():
                pattern = json.loads(pattern_json)
                overload_role_histogram[pattern["overloaded_vertex_role"]] += count
                for edge_kind, edge_count in pattern["incident_edge_roles"].items():
                    edge_role_histogram[edge_kind] += count * edge_count
            for pattern_json, count in conflict["triangle_patterns"].items():
                pattern = json.loads(pattern_json)
                triangle_role_histogram[json.dumps(pattern, sort_keys=True)] += count

            signature = profile["signature"]
            group = pattern_groups.setdefault(signature, {
                "pattern_id": "",
                "signature": profile["signature_object"],
                "occurrences": 0,
                "examples": [],
            })
            group["occurrences"] += 1
            if len(group["examples"]) < 5:
                group["examples"].append({
                    "class_key": class_key,
                    "composition": composition,
                    "core_index": core_index,
                    "square_clause_indices": profile["clause_indices"],
                    "square_clauses": core.get("square_clauses", []),
                    "obstruction_kind": core.get("obstruction_kind"),
                })

            core_rows.append({
                "class_key": class_key,
                "composition": composition,
                "core_index": core_index,
                "obstruction_kind": core.get("obstruction_kind"),
                "profile": {key: value for key, value in profile.items() if key not in {"signature", "conflict_summary"}},
            })

    ordered_groups = sorted(
        pattern_groups.values(),
        key=lambda item: (-item["occurrences"], item["pattern_id"]),
    )
    for index, group in enumerate(ordered_groups, 1):
        group["pattern_id"] = f"P{index:03d}"
    # Sort by count after stable IDs have been assigned.
    ordered_groups.sort(key=lambda item: (-item["occurrences"], item["pattern_id"]))

    local_instances = int(data.get("counts", {}).get("local_instances", len(classes)))
    abstract_classes = int(data.get("counts", {}).get("abstract_classes", len({r.get("base_class_id") for r in classes})))
    total_cores = len(core_rows)
    all_trees_verified = bool(data.get("counts", {}).get("all_certificate_trees_replay_verified", False))
    all_domains_verified = bool(data.get("counts", {}).get("all_footprint_domains_replay_verified", False))
    all_deletions_verified = bool(data.get("counts", {}).get("all_minimality_deletion_witnesses_verified", False))

    if require_complete:
        if local_instances != 224 or abstract_classes != 212 or len(classes) != 224:
            raise ValueError(
                "expected complete certificate census with 212 abstract classes / 224 local instances"
            )
        if not (all_trees_verified and all_domains_verified and all_deletions_verified):
            raise ValueError("input certificate file does not report all replay/minimality checks as passed")
        if total_cores != int(data.get("counts", {}).get("minimal_obstruction_cores", -1)):
            raise ValueError("core count does not match source certificate summary")

    return {
        "record_type": "case_c_five_clause_obstruction_pattern_analysis",
        "source_record_type": data.get("record_type"),
        "scope": (
            "Role-invariant descriptive grouping of already generated minimal local-obstruction cores. "
            "Vertex names are coarsened to terminal_anchor, anchor_mate, and free_endpoint; free variable "
            "indices and signs are not used in pattern identity. This is an analysis of the relaxed local model, "
            "not a full Case-C graph-realizability theorem."
        ),
        "counts": {
            "local_instances": local_instances,
            "abstract_classes": abstract_classes,
            "minimal_obstruction_cores": total_cores,
            "distinct_structural_patterns": len(ordered_groups),
            "all_source_certificate_trees_reported_verified": all_trees_verified,
            "all_source_footprint_domains_reported_verified": all_domains_verified,
            "all_source_minimality_witnesses_reported_verified": all_deletions_verified,
        },
        "core_size_histogram": _counter_dict(core_size_histogram),
        "root_kind_histogram": _counter_dict(root_kind_histogram),
        "obstruction_kind_histogram": _counter_dict(obstruction_kind_histogram),
        "by_composition": {
            key: _counter_dict(value) for key, value in sorted(composition_stats.items())
        },
        "overloaded_vertex_role_histogram": _counter_dict(overload_role_histogram),
        "incident_edge_role_histogram": _counter_dict(edge_role_histogram),
        "triangle_pattern_histogram": _counter_dict(triangle_role_histogram),
        "depth_reason_histogram": _counter_dict(depth_reason_histogram),
        "most_common_patterns": ordered_groups[:top_patterns],
        "all_patterns": ordered_groups,
        "core_rows": core_rows,
        "logical_caution": (
            "Pattern grouping does not prove that an obstruction pattern gives a universal graph lemma. "
            "The underlying certificates concern the encoded relaxed local-footprint model. The raw-clause "
            "to square correspondence and terminal-neighbourhood constraints still require an independent proof."
        ),
    }


def render_report(result: dict[str, Any]) -> str:
    counts = result["counts"]
    lines = [
        "FIVE-CLAUSE CASE-C MUS: STRUCTURAL OBSTRUCTION-PATTERN ANALYSIS",
        "=" * 88,
        result["scope"],
        "",
        "SUMMARY",
        "-" * 88,
        f"Abstract classes: {counts['abstract_classes']}",
        f"Local instances: {counts['local_instances']}",
        f"Minimal local-obstruction cores: {counts['minimal_obstruction_cores']}",
        f"Distinct role-invariant patterns: {counts['distinct_structural_patterns']}",
        f"Core-size histogram: {result['core_size_histogram']}",
        f"Root-kind histogram: {result['root_kind_histogram']}",
        f"Obstruction-kind histogram: {result['obstruction_kind_histogram']}",
        "",
        "COMPOSITION SUMMARY",
        "-" * 88,
    ]
    for key, value in result["by_composition"].items():
        lines.append(f"{key}: {value}")
    lines.extend(["", "OVERLOADED VERTEX ROLES", "-" * 88])
    for key, value in result["overloaded_vertex_role_histogram"].items():
        lines.append(f"{key}: {value}")
    lines.extend(["", "INCIDENT EDGE ROLES", "-" * 88])
    for key, value in result["incident_edge_role_histogram"].items():
        lines.append(f"{key}: {value}")
    lines.extend(["", "MOST COMMON STRUCTURAL PATTERNS", "-" * 88])
    for group in result["most_common_patterns"]:
        lines.append(f"{group['pattern_id']}: occurrences={group['occurrences']}")
        lines.append("  signature=" + json.dumps(group["signature"], sort_keys=True))
        for example in group["examples"][:3]:
            lines.append(
                f"  example={example['class_key']} composition={example['composition']} "
                f"core={example['square_clause_indices']} clauses={example['square_clauses']}"
            )
    lines.extend(["", "TRIANGLE PATTERNS", "-" * 88])
    for key, value in result["triangle_pattern_histogram"].items():
        lines.append(f"{key}: {value}")
    lines.extend(["", "DEPTH / REJECTION REASONS", "-" * 88])
    for key, value in result["depth_reason_histogram"].items():
        lines.append(f"{key}: {value}")
    lines.extend(["", "LOGICAL SCOPE", "-" * 88, result["logical_caution"]])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-json", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--top-patterns", type=int, default=30)
    args = parser.parse_args()
    if args.top_patterns < 1:
        parser.error("--top-patterns must be at least 1")
    data = json.loads(args.input_json.read_text(encoding="utf-8"))
    result = analyze(data, require_complete=True, top_patterns=args.top_patterns)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    args.report.write_text(render_report(result), encoding="utf-8")
    print(json.dumps({
        "counts": result["counts"],
        "core_size_histogram": result["core_size_histogram"],
        "obstruction_kind_histogram": result["obstruction_kind_histogram"],
        "overloaded_vertex_role_histogram": result["overloaded_vertex_role_histogram"],
        "output_json": str(args.output_json),
        "report": str(args.report),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

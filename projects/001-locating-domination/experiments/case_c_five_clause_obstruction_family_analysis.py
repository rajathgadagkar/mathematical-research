#!/usr/bin/env python3
"""Coarsen local obstruction certificates into proof-oriented mechanism families.

Input: case_c_five_clause_obstruction_certificates.json.

Two levels are reported:
  * detailed families preserve exact role-based degree/triangle witness templates;
  * coarse schemas preserve only overloaded vertex roles and triangle role shapes.

Both deliberately discard search-tree depth, branch multiplicity, footprint-domain
sizes, and free variable labels. They are descriptive groupings of certificates
for the relaxed local-footprint model, not standalone graph-theoretic lemmas.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

try:
    import case_c_five_clause_obstruction_pattern_analysis as pattern_analysis
except ImportError:  # pragma: no cover - direct execution from repository root
    EXPERIMENTS = Path(__file__).resolve().parent
    if str(EXPERIMENTS) not in sys.path:
        sys.path.insert(0, str(EXPERIMENTS))
    import case_c_five_clause_obstruction_pattern_analysis as pattern_analysis


def _unique_json_objects(counter_like: dict[str, int]) -> list[dict[str, Any]]:
    objects = [json.loads(key) for key in counter_like]
    return sorted(objects, key=lambda item: json.dumps(item, sort_keys=True, separators=(",", ":")))


def _core_mechanisms(row: dict[str, Any], core: dict[str, Any]) -> dict[str, Any]:
    profile = pattern_analysis._core_profile(row, core)
    conflict = profile["conflict_summary"]
    degree_templates = _unique_json_objects(conflict["degree_patterns"])
    triangle_templates = _unique_json_objects(conflict["triangle_patterns"])

    triangle_shapes = []
    for triangle in triangle_templates:
        shape = {
            "vertex_roles": triangle.get("vertex_roles", {}),
            "matching_edges_in_triangle": triangle.get("matching_edges_in_triangle", 0),
        }
        if shape not in triangle_shapes:
            triangle_shapes.append(shape)
    triangle_shapes.sort(key=lambda item: json.dumps(item, sort_keys=True, separators=(",", ":")))

    overload_roles = sorted({item["overloaded_vertex_role"] for item in degree_templates})
    detailed = {
        "core_size": profile["core_size"],
        "root_kind": profile["root_kind"],
        "obstruction_kind": core.get("obstruction_kind", "unknown"),
        "degree_witness_templates": degree_templates,
        "triangle_witness_templates": triangle_templates,
    }
    coarse = {
        "core_size": profile["core_size"],
        "root_kind": profile["root_kind"],
        "obstruction_kind": core.get("obstruction_kind", "unknown"),
        "overloaded_vertex_roles": overload_roles,
        "triangle_role_shapes": triangle_shapes,
    }
    return {
        "detailed_signature": detailed,
        "coarse_signature": coarse,
        "core_size": profile["core_size"],
        "root_kind": profile["root_kind"],
        "clause_widths": profile["clause_widths"],
        "composition": row.get("composition", "unknown"),
        "class_key": row.get("class_key", "unknown"),
        "square_clause_indices": core.get("square_clause_indices", []),
        "obstruction_kind": core.get("obstruction_kind", "unknown"),
    }


def _signature_key(value: dict[str, Any]) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _aggregate_families(items: list[dict[str, Any]], signature_field: str, prefix: str) -> list[dict[str, Any]]:
    groups: dict[str, dict[str, Any]] = {}
    for item in items:
        signature = item[signature_field]
        key = _signature_key(signature)
        group = groups.setdefault(key, {
            "signature": signature,
            "occurrences": 0,
            "by_composition": Counter(),
            "examples": [],
        })
        group["occurrences"] += 1
        group["by_composition"][item["composition"]] += 1
        if len(group["examples"]) < 5:
            group["examples"].append({
                "class_key": item["class_key"],
                "composition": item["composition"],
                "square_clause_indices": item["square_clause_indices"],
                "clause_widths": item["clause_widths"],
            })
    ordered = sorted(groups.values(), key=lambda group: (-group["occurrences"], _signature_key(group["signature"])))
    result = []
    for index, group in enumerate(ordered, 1):
        result.append({
            "family_id": f"{prefix}{index:03d}",
            "signature": group["signature"],
            "occurrences": group["occurrences"],
            "by_composition": dict(sorted(group["by_composition"].items())),
            "examples": group["examples"],
        })
    return result


def analyze(data: dict[str, Any], *, require_complete: bool = False) -> dict[str, Any]:
    if data.get("record_type") != "case_c_five_clause_local_obstruction_certificates":
        raise ValueError("input is not a five-clause local-obstruction certificate file")
    class_rows = data.get("classes")
    if not isinstance(class_rows, list):
        raise ValueError("certificate input has no classes array")

    mechanisms: list[dict[str, Any]] = []
    composition_stats: dict[str, Counter[str]] = defaultdict(Counter)
    for row in class_rows:
        cores = row.get("minimal_obstruction_cores")
        if not isinstance(cores, list):
            raise ValueError(f"class {row.get('class_key', '?')} has no core list")
        composition = str(row.get("composition", "unknown"))
        composition_stats[composition]["classes"] += 1
        composition_stats[composition]["cores"] += len(cores)
        for core in cores:
            mechanisms.append(_core_mechanisms(row, core))

    counts = data.get("counts", {})
    local_instances = int(counts.get("local_instances", len(class_rows)))
    abstract_classes = int(counts.get("abstract_classes", len({row.get("base_class_id") for row in class_rows})))
    expected_core_count = int(counts.get("minimal_obstruction_cores", len(mechanisms)))
    if len(mechanisms) != expected_core_count:
        raise ValueError(f"certificate core count mismatch: read {len(mechanisms)}, summary says {expected_core_count}")
    if require_complete:
        if (local_instances, abstract_classes, len(class_rows), len(mechanisms)) != (224, 212, 224, 723):
            raise ValueError("expected 212 abstract classes, 224 local instances, and 723 obstruction cores")
        checks = (
            "all_source_formulas_rechecked_as_mus",
            "all_footprint_domains_replay_verified",
            "all_certificate_trees_replay_verified",
            "all_minimality_deletion_witnesses_verified",
        )
        failed = [key for key in checks if counts.get(key) is not True]
        if failed:
            raise ValueError("source certificate summary does not report all checks passed: " + ", ".join(failed))

    detailed = _aggregate_families(mechanisms, "detailed_signature", "D")
    coarse = _aggregate_families(mechanisms, "coarse_signature", "M")
    core_size_histogram = Counter(str(item["core_size"]) for item in mechanisms)
    return {
        "record_type": "case_c_five_clause_obstruction_family_analysis",
        "source_record_type": data.get("record_type"),
        "scope": (
            "Second-level descriptive coarsening of the 723 minimal local-obstruction cores. Detailed families "
            "preserve role-based degree and triangle witness templates; coarse mechanism schemas retain only "
            "overloaded roles and triangle role shapes. Search order, branch multiplicity, footprint-domain size, "
            "free variable identities and literal polarities are omitted from family identity."
        ),
        "counts": {
            "abstract_classes": abstract_classes,
            "local_instances": local_instances,
            "minimal_obstruction_cores": len(mechanisms),
            "detailed_mechanism_families": len(detailed),
            "coarse_mechanism_schemas": len(coarse),
            "source_certificate_checks_reported_passed": all(
                counts.get(key) is True for key in (
                    "all_source_formulas_rechecked_as_mus",
                    "all_footprint_domains_replay_verified",
                    "all_certificate_trees_replay_verified",
                    "all_minimality_deletion_witnesses_verified",
                )
            ),
        },
        "core_size_histogram": dict(sorted(core_size_histogram.items(), key=lambda item: int(item[0]))),
        "by_composition": {key: dict(sorted(value.items())) for key, value in sorted(composition_stats.items())},
        "detailed_mechanism_families": detailed,
        "coarse_mechanism_schemas": coarse,
        "logical_caution": (
            "The 12 coarse schemas and detailed families are descriptive classes of local certificate conflicts. "
            "They are not yet mathematical lemmas: proving them requires a graph-theoretic derivation of the "
            "raw-square footprint model and a proof that each abstract class is covered by the family argument."
        ),
    }


def render_report(result: dict[str, Any], top: int = 30) -> str:
    counts = result["counts"]
    lines = [
        "FIVE-CLAUSE CASE-C MUS: SECOND-LEVEL OBSTRUCTION FAMILIES",
        "=" * 88,
        result["scope"],
        "",
        "SUMMARY",
        "-" * 88,
        f"Abstract classes: {counts['abstract_classes']}",
        f"Local instances: {counts['local_instances']}",
        f"Minimal obstruction cores: {counts['minimal_obstruction_cores']}",
        f"Detailed mechanism families: {counts['detailed_mechanism_families']}",
        f"Coarse mechanism schemas: {counts['coarse_mechanism_schemas']}",
        f"Core-size histogram: {result['core_size_histogram']}",
        "",
        "COMPOSITION SUMMARY",
        "-" * 88,
    ]
    for composition, values in result["by_composition"].items():
        lines.append(f"{composition}: {values}")
    lines.extend(["", f"TOP {min(top, len(result['coarse_mechanism_schemas']))} COARSE SCHEMAS", "-" * 88])
    for group in result["coarse_mechanism_schemas"][:top]:
        lines.append(f"{group['family_id']}: occurrences={group['occurrences']}; contexts={group['by_composition']}")
        lines.append("  signature=" + json.dumps(group["signature"], sort_keys=True))
        for example in group["examples"][:3]:
            lines.append(f"  example={example}")
    lines.extend(["", f"TOP {min(top, len(result['detailed_mechanism_families']))} DETAILED FAMILIES", "-" * 88])
    for group in result["detailed_mechanism_families"][:top]:
        lines.append(f"{group['family_id']}: occurrences={group['occurrences']}; contexts={group['by_composition']}")
        lines.append("  signature=" + json.dumps(group["signature"], sort_keys=True))
        for example in group["examples"][:2]:
            lines.append(f"  example={example}")
    lines.extend(["", "LOGICAL LIMITATION", "-" * 88, result["logical_caution"]])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-json", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--top", type=int, default=30)
    args = parser.parse_args()
    if args.top < 1:
        parser.error("--top must be at least 1")
    data = json.loads(args.input_json.read_text(encoding="utf-8"))
    result = analyze(data, require_complete=True)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    args.report.write_text(render_report(result, top=args.top), encoding="utf-8")
    print(json.dumps({"counts": result["counts"], "core_size_histogram": result["core_size_histogram"],
                      "by_composition": result["by_composition"],
                      "output_json": str(args.output_json), "report": str(args.report)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

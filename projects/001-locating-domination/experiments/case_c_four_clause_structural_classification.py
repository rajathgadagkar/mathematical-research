#!/usr/bin/env python3
"""Audit the Boolean-class reduction used by the binary Case-C theorem.

The graph-theoretic proof is in
proofs/case-c-four-clause-case-c-structural-classification.md.
This script independently reproduces the abstract candidate reduction:
  24 classes -> 13 with two binary C4 clauses -> 5 with graph-compatible
  terminal widths -> the two theorem outcomes B02 and B06.

The final graph-geometric exclusion of B01, B10 and B16 is a mathematical
proof, not an inference from finite census non-occurrence.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from case_c_four_clause_mus_boolean_classifier import enumerate_boolean_classes


def _widths(item: dict[str, Any]) -> tuple[int, int, tuple[int, int]]:
    profile = item["clause_widths"]
    return (
        int(profile["terminal_a"]),
        int(profile["terminal_b"]),
        tuple(sorted(map(int, profile["c4_widths"]))),
    )


def build_reduction() -> dict[str, Any]:
    abstract = enumerate_boolean_classes()
    classes = abstract["classes"]
    c4_binary = [item for item in classes if _widths(item)[2] == (2, 2)]
    terminal_compatible = [
        item for item in c4_binary
        if _widths(item)[:2] in {(1, 1), (2, 2)}
    ]

    adjacent = sorted(
        item["class_id"] for item in terminal_compatible
        if _widths(item)[:2] == (1, 1)
    )
    nonadjacent = sorted(
        item["class_id"] for item in terminal_compatible
        if _widths(item)[:2] == (2, 2)
    )
    result = {
        "record_type": "case_c_binary_four_clause_structural_classification",
        "abstract_class_count": len(classes),
        "classes_with_two_binary_c4_clauses": sorted(
            item["class_id"] for item in c4_binary
        ),
        "classes_after_terminal_width_dichotomy": sorted(
            item["class_id"] for item in terminal_compatible
        ),
        "adjacent_anchor_branch_candidates": adjacent,
        "nonadjacent_anchor_branch_candidates": nonadjacent,
        "graph_theorem_outcomes": {
            "adjacent_anchor_mates": ["B06"],
            "nonadjacent_anchor_mates": ["B02"],
        },
        "graph_geometric_exclusions_in_nonadjacent_branch": [
            "B01", "B10", "B16"
        ],
        "counts": {
            "abstract": len(classes),
            "binary_c4_pair": len(c4_binary),
            "terminal_width_compatible": len(terminal_compatible),
            "theorem_outcomes": 2,
        },
        "scope": (
            "Universal theorem for a four-clause MUS with one terminal_a, "
            "one terminal_b and two C4 clauses, provided all four simplified "
            "clauses have width at most two. Does not classify wider MUSes."
        ),
    }
    if adjacent != ["B06"] or nonadjacent != ["B01", "B02", "B10", "B16"]:
        raise AssertionError(
            "The Boolean enumeration changed: inspect the proof-to-class mapping."
        )
    return result


def render_report(data: dict[str, Any]) -> str:
    lines = [
        "BINARY FOUR-CLAUSE CASE-C STRUCTURAL CLASSIFICATION",
        "=" * 68,
        f"Abstract Boolean classes: {data['counts']['abstract']}",
        f"Classes with two binary C4 clauses: {data['counts']['binary_c4_pair']}",
        "Classes after terminal-width dichotomy: "
        f"{data['counts']['terminal_width_compatible']}",
        "",
        f"Adjacent-anchor candidates: {data['adjacent_anchor_branch_candidates']}",
        f"Nonadjacent-anchor candidates: {data['nonadjacent_anchor_branch_candidates']}",
        "Graph theorem outcomes: B02 and B06",
        "Nonadjacent classes excluded by graph geometry: B01, B10, B16",
        "",
        "This report checks the abstract-class reduction. The universal graph "
        "argument is given in the accompanying proof note; it is not inferred "
        "from finite-census non-occurrence.",
        "",
        data["scope"],
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    result = build_reduction()
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    args.report.write_text(render_report(result), encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"\nJSON: {args.output_json}")
    print(f"Report: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

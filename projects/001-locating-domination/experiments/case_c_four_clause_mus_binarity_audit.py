#!/usr/bin/env python3
"""Exhaustively audit the binarity reduction for four-clause Case-C MUSes.

The graph proof is in
proofs/case-c-four-clause-case-c-structural-classification.md.

For the abstract Boolean side, enumerate every role-labelled four-clause MUS
with at most three variables (Tarsi's bound), separately for the two
Case-C-compatible terminal-width patterns:
  * adjacent anchor mates: terminal widths (1, 1);
  * nonadjacent anchor mates: terminal widths (2, 2).

Then apply the graph-derived restrictions on C4 clauses.  A retained C4
clause has width 2 or 3, never 1.  In the adjacent branch the local
neighbourhood argument excludes width 3.  In the nonadjacent branch, a
ternary clause plus three clauses of width at least two cannot be UNSAT by
an assignment-counting argument.  The remaining classes are the binary
candidates already classified by the structural square argument.

This script audits the finite Boolean reductions and class labels.  It does
not replace the graph-theoretic proof in the accompanying note.
"""
from __future__ import annotations

import argparse
import itertools
import json
from collections import Counter
from pathlib import Path
from typing import Any

Literal = tuple[int, bool]
Clause = tuple[Literal, ...]
Formula = tuple[Clause, Clause, Clause, Clause]


def clause_pool(variable_count: int) -> list[Clause]:
    """All nonempty, non-tautological clauses on these variables."""
    clauses: list[Clause] = []
    for width in range(1, variable_count + 1):
        for variables in itertools.combinations(range(variable_count), width):
            for signs in itertools.product((False, True), repeat=width):
                clauses.append(tuple(zip(variables, signs)))
    return clauses


def formula_satisfiable(formula: Formula, variable_count: int) -> bool:
    for assignment in itertools.product((False, True), repeat=variable_count):
        if all(
            any(assignment[var] == required for var, required in clause)
            for clause in formula
        ):
            return True
    return False


def is_mus(formula: Formula, variable_count: int) -> bool:
    if len(set(formula)) != 4:
        return False
    if formula_satisfiable(formula, variable_count):
        return False
    return all(
        formula_satisfiable(formula[:i] + formula[i + 1 :], variable_count)
        for i in range(4)
    )


def canonical_signature(formula: Formula) -> tuple[Formula, int]:
    """Quotient by variable permutations/flips and interchange of C4 roles."""
    used = sorted({var for clause in formula for var, _ in clause})
    remap = {old: new for new, old in enumerate(used)}
    compact: Formula = tuple(
        tuple(sorted((remap[var], sign) for var, sign in clause))
        for clause in formula
    )  # type: ignore[assignment]
    n = len(used)
    candidates: list[Formula] = []
    for permutation in itertools.permutations(range(n)):
        for flips in itertools.product((False, True), repeat=n):
            transformed = []
            for clause in compact:
                transformed.append(tuple(sorted(
                    (permutation[var], sign ^ flips[var])
                    for var, sign in clause
                )))
            candidates.append((
                transformed[0], transformed[1],
                *sorted(transformed[2:]),
            ))
    return min(candidates), n


def enumerate_branch(terminal_width: int) -> dict[str, Any]:
    """Enumerate abstract MUS classes for a fixed terminal-width pattern."""
    labelled_count = 0
    classes: dict[tuple[Formula, int], dict[str, Any]] = {}
    for n in range(1, 4):  # Tarsi: four-clause MUS -> at most three variables.
        pool = clause_pool(n)
        terminals = [clause for clause in pool if len(clause) == terminal_width]
        for terminal_a in terminals:
            for terminal_b in terminals:
                if terminal_a == terminal_b:
                    continue
                c4_pool = [c for c in pool if c not in (terminal_a, terminal_b)]
                for c4_a, c4_b in itertools.combinations(c4_pool, 2):
                    formula: Formula = (
                        terminal_a, terminal_b, c4_a, c4_b
                    )
                    used = {v for clause in formula for v, _ in clause}
                    if used != set(range(n)):
                        continue
                    if not is_mus(formula, n):
                        continue
                    labelled_count += 1
                    signature, actual_n = canonical_signature(formula)
                    classes[(signature, actual_n)] = {
                        "variable_count": actual_n,
                        "clause_widths": [
                            len(signature[0]), len(signature[1]),
                            *sorted((len(signature[2]), len(signature[3]))),
                        ],
                        "canonical_formula": [
                            [[v, sign] for v, sign in clause]
                            for clause in signature
                        ],
                    }

    ordered = sorted(classes.items(), key=lambda item: (item[0][1], item[0][0]))
    return {
        "terminal_width": terminal_width,
        "labelled_mus_formulas": labelled_count,
        "abstract_class_count": len(classes),
        "classes": [
            {"abstract_id": f"A{index:02d}", **metadata}
            for index, (_, metadata) in enumerate(ordered, 1)
        ],
    }


def _old_binary_class_map() -> dict[tuple[Formula, int], str]:
    """Reuse the established 24-class naming for the binary survivors."""
    # This module sits beside the earlier, independently tested enumerator.
    from case_c_four_clause_mus_boolean_classifier import enumerate_boolean_classes

    result = enumerate_boolean_classes()
    mapping: dict[tuple[Formula, int], str] = {}
    for item in result["classes"]:
        signature: Formula = tuple(
            tuple((int(v), bool(sign)) for v, sign in clause)
            for clause in item["canonical_formula"]
        )  # type: ignore[assignment]
        mapping[(signature, int(item["variable_count"]))] = item["class_id"]
    return mapping


def _class_id(item: dict[str, Any], mapping: dict[tuple[Formula, int], str]) -> str:
    signature: Formula = tuple(
        tuple((int(v), bool(sign)) for v, sign in clause)
        for clause in item["canonical_formula"]
    )  # type: ignore[assignment]
    key = (signature, int(item["variable_count"]))
    if key not in mapping:
        raise AssertionError("binary survivor did not map to the established class list")
    return mapping[key]


def build_audit() -> dict[str, Any]:
    adjacent = enumerate_branch(1)
    nonadjacent = enumerate_branch(2)
    binary_map = _old_binary_class_map()

    def c4_floor(branch: dict[str, Any]) -> list[dict[str, Any]]:
        # Every retained graph-origin C4 clause has width at least two.
        return [
            item for item in branch["classes"]
            if min(item["clause_widths"][2:]) >= 2
        ]

    adjacent_floor = c4_floor(adjacent)
    nonadjacent_floor = c4_floor(nonadjacent)

    # Adjacent-anchor graph geometry rules out one-anchor raw C4 clauses, so
    # all C4 clauses have width two.  The nonadjacent branch rules out a
    # ternary C4 clause by the 7-versus-at-most-6 assignment count.
    adjacent_binary = [
        item for item in adjacent_floor
        if item["clause_widths"][2:] == [2, 2]
    ]
    nonadjacent_binary = [
        item for item in nonadjacent_floor
        if item["clause_widths"][2:] == [2, 2]
    ]

    adjacent_ids = sorted(_class_id(item, binary_map) for item in adjacent_binary)
    nonadjacent_ids = sorted(_class_id(item, binary_map) for item in nonadjacent_binary)

    # In the nonadjacent branch, no class with a ternary C4 survives the
    # C4-width floor.  This is the exhaustive Boolean counterpart of the
    # assignment-counting lemma; the proof itself is the simple 7-vs-6 bound.
    nonadjacent_ternary_after_floor = [
        item for item in nonadjacent_floor
        if 3 in item["clause_widths"][2:]
    ]

    result = {
        "record_type": "case_c_four_clause_mus_binarity_audit",
        "tarsi_variable_bound": 3,
        "branches": {
            "adjacent_anchor_mates": {
                "abstract": {
                    "labelled_mus_formulas": adjacent["labelled_mus_formulas"],
                    "canonical_classes": adjacent["abstract_class_count"],
                },
                "after_c4_width_at_least_two": len(adjacent_floor),
                "after_graph_binarity_lemma": len(adjacent_binary),
                "surviving_binary_class_ids": adjacent_ids,
                "abstract_class_width_profiles": [
                    item["clause_widths"] for item in adjacent["classes"]
                ],
            },
            "nonadjacent_anchor_mates": {
                "abstract": {
                    "labelled_mus_formulas": nonadjacent["labelled_mus_formulas"],
                    "canonical_classes": nonadjacent["abstract_class_count"],
                },
                "after_c4_width_at_least_two": len(nonadjacent_floor),
                "ternary_c4_classes_after_width_floor": len(nonadjacent_ternary_after_floor),
                "after_union_bound_binarity_lemma": len(nonadjacent_binary),
                "surviving_binary_class_ids": nonadjacent_ids,
                "abstract_class_width_profiles": [
                    item["clause_widths"] for item in nonadjacent["classes"]
                ],
            },
        },
        "combined_surviving_binary_classes": sorted(set(adjacent_ids + nonadjacent_ids)),
        "final_graph_geometric_classification": {
            "adjacent_anchor_mates": ["B06"],
            "nonadjacent_anchor_mates": ["B02"],
        },
        "counts": {
            "adjacent_abstract_classes": adjacent["abstract_class_count"],
            "nonadjacent_abstract_classes": nonadjacent["abstract_class_count"],
            "adjacent_after_c4_width_floor": len(adjacent_floor),
            "nonadjacent_after_c4_width_floor": len(nonadjacent_floor),
            "adjacent_binary_survivors": len(adjacent_binary),
            "nonadjacent_binary_survivors": len(nonadjacent_binary),
        },
        "scope": (
            "Universal binarity reduction for a four-clause Case-C MUS with "
            "exactly one terminal_a, one terminal_b, and two C4 clauses. "
            "Combined with the structural square proof, the only classes are "
            "B02 and B06. This does not classify MUSes of other sizes or clause compositions."
        ),
    }

    expected = {
        "adjacent_labelled": 216,
        "adjacent_classes": 5,
        "nonadjacent_labelled": 564,
        "nonadjacent_classes": 14,
        "adjacent_floor": 4,
        "nonadjacent_floor": 4,
        "adjacent_binary": ["B06"],
        "nonadjacent_binary": ["B01", "B02", "B10", "B16"],
        "nonadjacent_ternary_after_floor": 0,
    }
    observed = {
        "adjacent_labelled": adjacent["labelled_mus_formulas"],
        "adjacent_classes": adjacent["abstract_class_count"],
        "nonadjacent_labelled": nonadjacent["labelled_mus_formulas"],
        "nonadjacent_classes": nonadjacent["abstract_class_count"],
        "adjacent_floor": len(adjacent_floor),
        "nonadjacent_floor": len(nonadjacent_floor),
        "adjacent_binary": adjacent_ids,
        "nonadjacent_binary": nonadjacent_ids,
        "nonadjacent_ternary_after_floor": len(nonadjacent_ternary_after_floor),
    }
    if observed != expected:
        raise AssertionError(
            "Extended Boolean enumeration changed; inspect assumptions: "
            f"expected={expected}, observed={observed}"
        )
    return result


def render_report(data: dict[str, Any]) -> str:
    lines = [
        "FOUR-CLAUSE CASE-C MUS BINARITY AUDIT",
        "=" * 76,
        f"Tarsi variable bound: {data['tarsi_variable_bound']}",
        "",
    ]
    for name, label in (
        ("adjacent_anchor_mates", "ADJACENT ANCHOR MATES (terminal units)"),
        ("nonadjacent_anchor_mates", "NONADJACENT ANCHOR MATES (binary terminals)"),
    ):
        branch = data["branches"][name]
        lines.extend([
            label,
            "-" * 76,
            f"Labelled abstract MUS formulas: {branch['abstract']['labelled_mus_formulas']}",
            f"Canonical abstract classes: {branch['abstract']['canonical_classes']}",
            f"Classes after C4 width >= 2: {branch['after_c4_width_at_least_two']}",
        ])
        if name == "adjacent_anchor_mates":
            lines.append(
                f"Classes after the adjacent-anchor C4 binarity lemma: "
                f"{branch['after_graph_binarity_lemma']}"
            )
        else:
            lines.append(
                "Ternary C4 classes after width floor: "
                f"{branch['ternary_c4_classes_after_width_floor']}"
            )
            lines.append(
                f"Classes after the nonadjacent 7-vs-6 union bound: "
                f"{branch['after_union_bound_binarity_lemma']}"
            )
        lines.append(f"Surviving established class IDs: {branch['surviving_binary_class_ids']}")
        lines.append("")
    lines.extend([
        f"Combined binary classes: {data['combined_surviving_binary_classes']}",
        f"Final graph-geometric classification: {data['final_graph_geometric_classification']}",
        "",
        data["scope"],
        "",
        "The extended abstract enumeration is a computational cross-check. "
        "The binarity statements follow from the raw-clause, neighbourhood, "
        "and assignment-counting arguments in the proof note.",
    ])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    result = build_audit()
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

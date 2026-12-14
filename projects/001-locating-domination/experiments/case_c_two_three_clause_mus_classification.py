#!/usr/bin/env python3
"""Small MUS structural checks for the Case-C matching-transversal formula.

This script audits the finite Boolean branch reductions used in the proof note
case-c-two-three-clause-mus-classification.md.  It is a consistency checker
for the local Boolean cases, not a formal proof checker for the graph lemmas.
"""
from __future__ import annotations

import argparse
import itertools
import json
from fractions import Fraction
from pathlib import Path
from typing import Iterable

Literal = tuple[str, bool]  # variable, truth value that satisfies the literal
Clause = tuple[Literal, ...]


def falsifying_fraction(width: int) -> Fraction:
    if width < 1:
        raise ValueError("clause width must be positive")
    return Fraction(1, 2**width)


def union_bound_guarantees_satisfiable(widths: Iterable[int]) -> bool:
    widths = tuple(widths)
    if any(w < 1 for w in widths):
        raise ValueError("all clauses must be nonempty")
    return sum((falsifying_fraction(w) for w in widths), Fraction()) < 1


def formula_satisfiable(formula: Iterable[Clause]) -> bool:
    formula = tuple(tuple(c) for c in formula)
    variables = sorted({v for clause in formula for v, _ in clause})
    for values in itertools.product((False, True), repeat=len(variables)):
        assignment = dict(zip(variables, values))
        if all(any(assignment[v] == sign for v, sign in c) for c in formula):
            return True
    return False


def is_mus(formula: Iterable[Clause]) -> bool:
    formula = tuple(tuple(c) for c in formula)
    if not formula or formula_satisfiable(formula):
        return False
    return all(formula_satisfiable(formula[:i] + formula[i + 1 :])
               for i in range(len(formula)))


def adjacent_one_terminal_pair_audit() -> dict:
    """Enumerate graph-permitted C4 type pairs under one terminal unit R.

    C = R or Q: both anchor mates are third neighbours.
    A+ = not R or Q; A- = not R or not Q: a-rooted square.
    B+ = not Q or R; B- = not Q or not R: b-rooted square.

    At most one A-rooted and one B-rooted clause can occur, and the C clause
    is unique.  The only unsatisfiable pair is A+ with B-, whose graph edges
    force a forbidden triangle.
    """
    R = ("R", True)
    clauses = {
        "C": (("R", True), ("Q", True)),
        "A_plus": (("R", False), ("Q", True)),
        "A_minus": (("R", False), ("Q", False)),
        "B_plus": (("Q", False), ("R", True)),
        "B_minus": (("Q", False), ("R", False)),
    }
    allowed_pairs = []
    for left, right in itertools.combinations(clauses, 2):
        # No two distinct clauses can have the same rooted-square owner.
        if left.startswith("A_") and right.startswith("A_"):
            continue
        if left.startswith("B_") and right.startswith("B_"):
            continue
        if left == "C" or right == "C":
            # The C clause is unique, and can be paired with either side.
            pass
        formula = ((R,), clauses[left], clauses[right])
        allowed_pairs.append({
            "pair": [left, right],
            "satisfiable": formula_satisfiable(formula),
            "is_mus": is_mus(formula),
        })
    forbidden = [x for x in allowed_pairs if not x["satisfiable"]]
    return {
        "graph_permitted_clause_pair_count": len(allowed_pairs),
        "unsatisfiable_pairs": forbidden,
        "unique_forbidden_sign_pattern": (
            forbidden[0]["pair"] if len(forbidden) == 1 else None
        ),
        "triangle_forbidden_edge_pattern": ["x-q", "q-y", "y-x"],
        "all_other_pairs_satisfiable": len(forbidden) == 1,
    }


def classify_small_mus_structures() -> dict:
    # The complementarity test for the two terminal unit clauses.
    size_two_examples = {
        "complementary_units": is_mus(((('R', True),), (('R', False),))),
        "same_unit_twice_is_not_mus": is_mus(((('R', True),), (('R', True),))),
    }

    # With two terminal units R,Q, the only binary clause falsified at R=Q=1.
    candidate_c4_clauses = [
        (("R", False), ("Q", False)),
        (("R", False), ("Q", True)),
        (("R", True), ("Q", False)),
        (("R", True), ("Q", True)),
    ]
    three_clause_candidates = []
    for clause in candidate_c4_clauses:
        formula = ((('R', True),), (('Q', True),), clause)
        if not formula_satisfiable(formula):
            three_clause_candidates.append({
                "c4_clause": clause,
                "is_mus": is_mus(formula),
            })

    one_terminal = adjacent_one_terminal_pair_audit()
    return {
        "record_type": "case_c_two_three_clause_mus_structural_audit",
        "union_bound": {
            "two_width_two_clauses_guarantee_sat": union_bound_guarantees_satisfiable([2, 2]),
            "three_width_two_clauses_guarantee_sat": union_bound_guarantees_satisfiable([2, 2, 2]),
            "unit_plus_two_width_two_clauses_guarantee_sat": union_bound_guarantees_satisfiable([1, 2, 2]),
            "unit_plus_binary_plus_ternary_guarantee_sat": union_bound_guarantees_satisfiable([1, 2, 3]),
        },
        "size_two": size_two_examples,
        "two_terminal_units_plus_one_c4": {
            "unsatisfiable_c4_candidates": three_clause_candidates,
            "only_complementary_clause_survives": (
                len(three_clause_candidates) == 1
                and three_clause_candidates[0]["c4_clause"] == (("R", False), ("Q", False))
            ),
        },
        "one_terminal_plus_two_c4_adjacent_branch": one_terminal,
        "conclusions": {
            "size_two_structure": "two complementary terminal units on one matching edge",
            "size_three_structure": "two terminal units plus their complementary binary C4 clause",
            "size_three_square_geometry": "one terminal-rooted alternating square on the a-side or b-side",
        },
        "scope": (
            "Boolean branch audit for the arbitrary-order graph proof note. "
            "The graph-geometric implications rely on the written degree, matching, "
            "triangle-free and twin-free arguments; this script does not formally verify them."
        ),
    }


def render_report(result: dict) -> str:
    lines = [
        "CASE-C TWO-/THREE-CLAUSE MUS STRUCTURAL AUDIT",
        "=" * 76,
        "Union-bound branch checks:",
    ]
    for key, value in result["union_bound"].items():
        lines.append(f"  {key}: {value}")
    lines.extend(["", "Size-two examples:"])
    for key, value in result["size_two"].items():
        lines.append(f"  {key}: {value}")
    lines.extend(["", "Two terminal units plus one C4:"])
    lines.append(str(result["two_terminal_units_plus_one_c4"]))
    lines.extend(["", "One terminal plus two C4 clauses:"])
    lines.append(str(result["one_terminal_plus_two_c4_adjacent_branch"]))
    lines.extend(["", "Conclusions:"])
    for key, value in result["conclusions"].items():
        lines.append(f"  {key}: {value}")
    lines.extend(["", "Scope:", result["scope"]])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    result = classify_small_mus_structures()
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

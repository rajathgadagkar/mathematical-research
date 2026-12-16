#!/usr/bin/env python3
"""Enumerate abstract five-clause MUS candidates for the Case-C formula.

Scope: formulas with exactly one terminal_a clause, one terminal_b clause,
and three unordered C4 clauses.  Tarsi's theorem bounds the number of
variables by four.  Terminal widths follow the Case-C anchor-mate dichotomy:
  * adjacent anchor mates: both terminal clauses are units;
  * nonadjacent anchor mates: both terminal clauses are binary.
Every C4 clause has width 2, 3, or 4.

This is deliberately an ABSTRACT over-approximation.  It imposes clause
widths and labelled roles, but not the full graph realizability constraints
on raw vertices, anchor-mate incidences, degrees, or alternating squares.
Any abstract class found is a candidate pattern, not a graph counterexample.
"""
from __future__ import annotations

import argparse
import itertools
import json
from collections import Counter
from pathlib import Path
from typing import Iterable

Literal = tuple[int, bool]
Clause = tuple[Literal, ...]
Formula = tuple[Clause, Clause, Clause, Clause, Clause]  # Ta,Tb,C4,C4,C4


def clause_pool(variable_count: int, widths: Iterable[int]) -> list[Clause]:
    clauses: list[Clause] = []
    for width in sorted(set(widths)):
        for variables in itertools.combinations(range(variable_count), width):
            for signs in itertools.product((False, True), repeat=width):
                clauses.append(tuple(zip(variables, signs)))
    return sorted(clauses)


def clause_false_mask(clause: Clause, variable_count: int) -> int:
    """Bit i is set iff assignment i falsifies this clause."""
    mask = 0
    for index, assignment in enumerate(itertools.product((False, True), repeat=variable_count)):
        if all(assignment[var] is not required for var, required in clause):
            mask |= 1 << index
    return mask


def is_mus_masks(masks: tuple[int, ...], full_mask: int) -> bool:
    all_false = 0
    for mask in masks:
        all_false |= mask
    if all_false != full_mask:
        return False
    # Inclusion-minimality: every clause has at least one assignment uniquely
    # falsified by it, i.e. removing it leaves a satisfying assignment.
    for index, mask in enumerate(masks):
        others = 0
        for j, other in enumerate(masks):
            if j != index:
                others |= other
        if mask & (full_mask ^ others) == 0:
            return False
    return True


def transform_clause(clause: Clause, permutation: tuple[int, ...], flips: tuple[bool, ...]) -> Clause:
    return tuple(sorted((permutation[var], sign ^ flips[var]) for var, sign in clause))


def canonical_signature(formula: Formula, variable_count: int) -> Formula:
    """Quotient by variable permutations/flips and C4-clause permutations.

    The terminal_a and terminal_b roles remain fixed and distinguished.
    """
    best: Formula | None = None
    for permutation in itertools.permutations(range(variable_count)):
        for flips in itertools.product((False, True), repeat=variable_count):
            ta = transform_clause(formula[0], permutation, flips)
            tb = transform_clause(formula[1], permutation, flips)
            c4 = tuple(sorted(transform_clause(c, permutation, flips) for c in formula[2:]))
            candidate: Formula = (ta, tb, *c4)
            if best is None or candidate < best:
                best = candidate
    assert best is not None
    return best


def canonical_terminal_pair(ta: Clause, tb: Clause, variable_count: int) -> tuple[Clause, Clause]:
    best: tuple[Clause, Clause] | None = None
    for permutation in itertools.permutations(range(variable_count)):
        for flips in itertools.product((False, True), repeat=variable_count):
            candidate = (
                transform_clause(ta, permutation, flips),
                transform_clause(tb, permutation, flips),
            )
            if best is None or candidate < best:
                best = candidate
    assert best is not None
    return best


def terminal_pair_orbit_representatives(variable_count: int, terminal_width: int) -> list[tuple[Clause, Clause]]:
    pool = clause_pool(variable_count, [terminal_width])
    representatives: dict[tuple[Clause, Clause], tuple[Clause, Clause]] = {}
    for ta in pool:
        for tb in pool:
            if ta == tb:
                continue
            signature = canonical_terminal_pair(ta, tb, variable_count)
            representatives[signature] = signature
    return sorted(representatives)


def enumerate_branch(variable_count: int, terminal_width: int) -> dict:
    terminal_pairs = terminal_pair_orbit_representatives(variable_count, terminal_width)
    c4_pool = clause_pool(variable_count, [2, 3, 4])
    clause_masks = {clause: clause_false_mask(clause, variable_count) for clause in c4_pool}
    terminal_masks = {
        clause: clause_false_mask(clause, variable_count)
        for pair in terminal_pairs for clause in pair
    }
    full_mask = (1 << (1 << variable_count)) - 1
    classes: dict[Formula, dict] = {}
    candidate_triples = 0
    mus_candidates = 0

    for ta, tb in terminal_pairs:
        available = [c for c in c4_pool if c != ta and c != tb]
        ta_mask, tb_mask = terminal_masks[ta], terminal_masks[tb]
        base_mask = ta_mask | tb_mask
        # Pre-filter pairs of C4 clauses whose addition can still possibly
        # cover assignments; full minimality is checked for each triple.
        for c1, c2, c3 in itertools.combinations(available, 3):
            candidate_triples += 1
            masks = (ta_mask, tb_mask, clause_masks[c1], clause_masks[c2], clause_masks[c3])
            if not is_mus_masks(masks, full_mask):
                continue
            used = {v for clause in (ta, tb, c1, c2, c3) for v, _ in clause}
            if used != set(range(variable_count)):
                continue
            mus_candidates += 1
            formula: Formula = (ta, tb, *sorted((c1, c2, c3)))
            signature = canonical_signature(formula, variable_count)
            widths = [len(ta), len(tb), *sorted((len(c1), len(c2), len(c3)))]
            if signature not in classes:
                classes[signature] = {
                    "variable_count": variable_count,
                    "terminal_widths": [len(ta), len(tb)],
                    "c4_widths": sorted((len(c1), len(c2), len(c3))),
                    "canonical_formula": [
                        [[var, sign] for var, sign in clause]
                        for clause in signature
                    ],
                }
            classes[signature]["representative_occurrences_in_orbit_reps"] = (
                classes[signature].get("representative_occurrences_in_orbit_reps", 0) + 1
            )

    ordered = sorted(classes)
    output_classes = []
    for index, signature in enumerate(ordered, 1):
        item = classes[signature]
        output_classes.append({"class_id": f"F{index:03d}", **item})
    return {
        "variable_count": variable_count,
        "terminal_width": terminal_width,
        "terminal_pair_orbit_count": len(terminal_pairs),
        "abstract_terminal_pair_representatives": [
            [[[v, s] for v, s in ta], [[v, s] for v, s in tb]]
            for ta, tb in terminal_pairs
        ],
        "candidate_c4_triples_examined": candidate_triples,
        "five_clause_mus_representatives_found": mus_candidates,
        "canonical_five_clause_classes": len(output_classes),
        "classes": output_classes,
    }


def enumerate_all() -> dict:
    branches = {"adjacent_anchor_mates": [], "nonadjacent_anchor_mates": []}
    all_classes = 0
    for n in range(1, 5):
        if n >= 1:
            adjacent = enumerate_branch(n, 1)
            branches["adjacent_anchor_mates"].append(adjacent)
            all_classes += adjacent["canonical_five_clause_classes"]
        if n >= 2:
            nonadjacent = enumerate_branch(n, 2)
            branches["nonadjacent_anchor_mates"].append(nonadjacent)
            all_classes += nonadjacent["canonical_five_clause_classes"]
    return {
        "record_type": "case_c_abstract_five_clause_mus_search",
        "theorem_bound": "Tarsi: a five-clause MUS has at most four variables.",
        "scope": (
            "Abstract over-approximation with exactly one terminal_a, one terminal_b, "
            "and three unordered C4 clauses. Adjacent terminal widths are (1,1); "
            "nonadjacent terminal widths are (2,2); C4 widths are 2..4. "
            "No full graph-realizability constraints are imposed."
        ),
        "equivalence": "Variable permutation, independent variable complementation, and C4-clause permutation; terminal roles fixed.",
        "branches": branches,
        "total_canonical_five_clause_classes_across_variable_counts_and_branches": all_classes,
    }


def render_report(result: dict) -> str:
    lines = [
        "ABSTRACT FIVE-CLAUSE CASE-C MUS CANDIDATE SEARCH",
        "=" * 82,
        result["scope"],
        result["equivalence"],
        "",
        "This report lists abstract Boolean candidates only. An abstract class is not a graph realization.",
    ]
    for branch, rows in result["branches"].items():
        lines.extend(["", branch.upper(), "-" * 82])
        for row in rows:
            lines.append(
                f"n={row['variable_count']}: terminal-pair orbits={row['terminal_pair_orbit_count']}; "
                f"C4 triples={row['candidate_c4_triples_examined']}; "
                f"MUS representatives={row['five_clause_mus_representatives_found']}; "
                f"canonical classes={row['canonical_five_clause_classes']}"
            )
            for item in row["classes"]:
                lines.append(
                    f"  {item['class_id']}: c4_widths={item['c4_widths']} "
                    f"formula={item['canonical_formula']}"
                )
    lines.extend([
        "",
        f"Total canonical classes (summed across branch/order): {result['total_canonical_five_clause_classes_across_variable_counts_and_branches']}",
        "",
        "Interpretation: classes require further graph realizability analysis. The search neither proves nor disproves a universal size-four MUS bound.",
    ])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    result = enumerate_all()
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    args.report.write_text(render_report(result), encoding="utf-8")
    print(json.dumps({
        "record_type": result["record_type"],
        "total_canonical_five_clause_classes_across_variable_counts_and_branches": result["total_canonical_five_clause_classes_across_variable_counts_and_branches"],
        "branches": {
            branch: [
                {k: row[k] for k in (
                    "variable_count", "terminal_width", "terminal_pair_orbit_count",
                    "candidate_c4_triples_examined", "five_clause_mus_representatives_found",
                    "canonical_five_clause_classes",
                )}
                for row in rows
            ] for branch, rows in result["branches"].items()
        },
        "output_json": str(args.output_json.expanduser()),
        "report": str(args.report.expanduser()),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

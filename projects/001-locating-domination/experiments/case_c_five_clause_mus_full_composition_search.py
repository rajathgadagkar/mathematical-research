#!/usr/bin/env python3
"""Exhaustive abstract search over every five-clause Case-C MUS composition.

The five clauses can contain zero, one, or two terminal clauses, with the
remaining clauses coming from alternating C4s.  The search uses the universal
width floor (every retained C4 clause has width 2..4), the Case-C terminal
width dichotomy, and Tarsi's bound (at most four variables).

This is an ABSTRACT Boolean over-approximation.  It does not encode raw graph
incidences, alternating-square compatibility, degrees, triangle-freeness,
twin-freeness, or connectivity.  A reported class is not a graph realization.
"""
from __future__ import annotations

import argparse
import itertools
import json
from collections import defaultdict
from pathlib import Path
from typing import Iterable

Literal = tuple[int, bool]
Clause = tuple[Literal, ...]


def clause_pool(variable_count: int, widths: Iterable[int]) -> list[Clause]:
    clauses: list[Clause] = []
    for width in sorted(set(widths)):
        if width > variable_count:
            continue
        for variables in itertools.combinations(range(variable_count), width):
            for signs in itertools.product((False, True), repeat=width):
                clauses.append(tuple(zip(variables, signs)))
    return sorted(clauses)


def clause_false_mask(clause: Clause, variable_count: int) -> int:
    """Bit i is set exactly when assignment i falsifies ``clause``."""
    mask = 0
    for index, assignment in enumerate(itertools.product((False, True), repeat=variable_count)):
        if all(assignment[var] is not required for var, required in clause):
            mask |= 1 << index
    return mask


def is_mus_masks(masks: tuple[int, ...], full_mask: int) -> bool:
    union = 0
    for mask in masks:
        union |= mask
    if union != full_mask:
        return False
    # Each clause must own at least one falsifying assignment that satisfies
    # every other clause.  This is equivalent to inclusion-minimality.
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


def canonical_signature(
    terminal_clauses: tuple[Clause, ...],
    c4_clauses: tuple[Clause, ...],
    variable_count: int,
) -> tuple[Clause, ...]:
    """Canonicalize while preserving terminal role order and sorting C4 roles."""
    best: tuple[Clause, ...] | None = None
    for permutation in itertools.permutations(range(variable_count)):
        for flips in itertools.product((False, True), repeat=variable_count):
            terminals = tuple(transform_clause(c, permutation, flips) for c in terminal_clauses)
            c4s = tuple(sorted(transform_clause(c, permutation, flips) for c in c4_clauses))
            candidate = terminals + c4s
            if best is None or candidate < best:
                best = candidate
    assert best is not None
    return best


def canonical_terminal_pair(ta: Clause, tb: Clause, variable_count: int) -> tuple[Clause, Clause]:
    signature = canonical_signature((ta, tb), (), variable_count)
    return signature[0], signature[1]


def terminal_pair_orbit_representatives(variable_count: int, terminal_width: int) -> list[tuple[Clause, Clause]]:
    pool = clause_pool(variable_count, [terminal_width])
    representatives: set[tuple[Clause, Clause]] = set()
    for ta in pool:
        for tb in pool:
            if ta == tb:
                continue
            representatives.add(canonical_terminal_pair(ta, tb, variable_count))
    return sorted(representatives)


def width_profiles(variable_count: int, c4_count: int, terminal_widths: tuple[int, ...]) -> list[tuple[int, ...]]:
    """Keep only width multisets not already ruled out by the union bound.

    A width-w clause is false on exactly 2**(n-w) of the 2**n assignments.
    If the sum of these counts is below 2**n, the clauses cannot cover every
    assignment and hence cannot be unsatisfiable.
    """
    widths = tuple(range(2, min(4, variable_count) + 1))
    threshold = 1 << variable_count
    profiles = []
    for profile in itertools.combinations_with_replacement(widths, c4_count):
        false_assignment_capacity = sum(1 << (variable_count - w) for w in (*terminal_widths, *profile))
        if false_assignment_capacity >= threshold:
            profiles.append(profile)
    return profiles


def c4_combinations_by_profile(pool_by_width: dict[int, list[Clause]], profile: tuple[int, ...]):
    counts: dict[int, int] = defaultdict(int)
    for width in profile:
        counts[width] += 1
    widths = sorted(counts)
    choices = [list(itertools.combinations(pool_by_width[w], counts[w])) for w in widths]
    for selected_groups in itertools.product(*choices):
        clauses = tuple(sorted(itertools.chain.from_iterable(selected_groups)))
        yield clauses


def serialize_formula(signature: tuple[Clause, ...]) -> list[list[list[int | bool]]]:
    return [[[var, sign] for var, sign in clause] for clause in signature]


def enumerate_composition(
    variable_count: int,
    composition: str,
    terminal_clauses: tuple[Clause, ...],
    terminal_widths: tuple[int, ...],
    c4_count: int,
) -> dict:
    c4_widths = range(2, min(4, variable_count) + 1)
    c4_pool = clause_pool(variable_count, c4_widths)
    pool_by_width: dict[int, list[Clause]] = defaultdict(list)
    for clause in c4_pool:
        pool_by_width[len(clause)].append(clause)

    terminal_set = set(terminal_clauses)
    terminal_masks = tuple(clause_false_mask(c, variable_count) for c in terminal_clauses)
    mask_cache = {clause: clause_false_mask(clause, variable_count) for clause in c4_pool}
    full_mask = (1 << (1 << variable_count)) - 1
    profiles = width_profiles(variable_count, c4_count, terminal_widths)
    combinations_after_bound = 0
    formulas_with_all_variables = 0
    mus_representatives = 0
    classes: dict[tuple[Clause, ...], int] = {}

    for profile in profiles:
        for c4s in c4_combinations_by_profile(pool_by_width, profile):
            if any(c in terminal_set for c in c4s):
                continue
            combinations_after_bound += 1
            used = {v for clause in (*terminal_clauses, *c4s) for v, _ in clause}
            if used != set(range(variable_count)):
                continue
            formulas_with_all_variables += 1
            masks = terminal_masks + tuple(mask_cache[c] for c in c4s)
            if not is_mus_masks(masks, full_mask):
                continue
            mus_representatives += 1
            signature = canonical_signature(terminal_clauses, c4s, variable_count)
            classes[signature] = classes.get(signature, 0) + 1

    ordered = sorted(classes)
    return {
        "composition": composition,
        "variable_count": variable_count,
        "terminal_widths": list(terminal_widths),
        "c4_clause_count": c4_count,
        "c4_width_profiles_after_union_bound": [list(p) for p in profiles],
        "c4_width_profiles_count": len(profiles),
        "candidate_c4_combinations_after_union_bound": combinations_after_bound,
        "formulas_using_all_variables": formulas_with_all_variables,
        "five_clause_mus_representatives_found": mus_representatives,
        "canonical_five_clause_classes": len(ordered),
        "classes": [
            {
                "class_id": f"F{i:03d}",
                "composition": composition,
                "variable_count": variable_count,
                "terminal_widths": list(terminal_widths),
                "c4_widths": sorted(len(c) for c in signature[len(terminal_clauses):]),
                "canonical_formula": serialize_formula(signature),
                "representative_occurrences": classes[signature],
            }
            for i, signature in enumerate(ordered, 1)
        ],
    }


def enumerate_single_terminal(variable_count: int, terminal_width: int, role: str) -> dict:
    # All single clauses of a fixed width form one orbit under variable
    # permutation and independent variable complementation.  Fixing this
    # representative avoids enumerating equivalent terminal choices.
    terminal = tuple((var, False) for var in range(terminal_width))
    return enumerate_composition(
        variable_count,
        role,
        (terminal,),
        (terminal_width,),
        c4_count=4,
    )


def enumerate_no_terminal(variable_count: int) -> dict:
    return enumerate_composition(
        variable_count,
        "no_terminal",
        (),
        (),
        c4_count=5,
    )


def enumerate_two_terminals(variable_count: int, terminal_width: int) -> dict:
    rows = []
    for ta, tb in terminal_pair_orbit_representatives(variable_count, terminal_width):
        rows.append(enumerate_composition(
            variable_count,
            "terminal_a+terminal_b",
            (ta, tb),
            (terminal_width, terminal_width),
            c4_count=3,
        ))
    # Merge the role-pair orbit searches into a single branch/order record.
    merged_classes: dict[tuple, dict] = {}
    combinations_after_bound = 0
    formulas_using_all_variables = 0
    mus_representatives = 0
    for row in rows:
        combinations_after_bound += row["candidate_c4_combinations_after_union_bound"]
        formulas_using_all_variables += row["formulas_using_all_variables"]
        mus_representatives += row["five_clause_mus_representatives_found"]
        for item in row["classes"]:
            sig = tuple(tuple(tuple(lit) for lit in clause) for clause in item["canonical_formula"])
            if sig not in merged_classes:
                merged_classes[sig] = item
            else:
                merged_classes[sig]["representative_occurrences"] += item["representative_occurrences"]
    ordered = sorted(merged_classes)
    classes = []
    for i, sig in enumerate(ordered, 1):
        item = dict(merged_classes[sig])
        item["class_id"] = f"F{i:03d}"
        classes.append(item)
    return {
        "composition": "terminal_a+terminal_b",
        "variable_count": variable_count,
        "terminal_width": terminal_width,
        "terminal_pair_orbit_count": len(rows),
        "candidate_c4_combinations_after_union_bound": combinations_after_bound,
        "formulas_using_all_variables": formulas_using_all_variables,
        "five_clause_mus_representatives_found": mus_representatives,
        "canonical_five_clause_classes": len(classes),
        "classes": classes,
    }


def enumerate_all() -> dict:
    result = {
        "record_type": "case_c_abstract_five_clause_full_composition_search",
        "theorem_bound": "Tarsi: a five-clause MUS has at most four variables.",
        "scope": (
            "All five-clause role compositions: five C4 clauses; one terminal plus four C4 clauses; "
            "or both terminals plus three C4 clauses. Every retained C4 clause has width 2..4. "
            "Adjacent anchor mates give unit terminal clauses; nonadjacent anchor mates give "
            "binary terminal clauses. Abstract Boolean over-approximation only; graph realizability "
            "is not imposed."
        ),
        "equivalence": (
            "Variable permutations, independent variable complementation, and C4-clause permutations; "
            "terminal roles are preserved. The one-terminal case is represented by terminal_a; "
            "terminal-role reflection gives the terminal_b counterpart."
        ),
        "no_terminal": [],
        "one_terminal_adjacent": [],
        "one_terminal_nonadjacent": [],
        "two_terminals_adjacent": [],
        "two_terminals_nonadjacent": [],
    }
    for n in range(1, 5):
        # With no terminal clauses, the C4 width floor is the only abstract
        # domain restriction.  The anchor-adjacency status is irrelevant at
        # this purely Boolean stage, so these classes are counted once.
        if n >= 2:
            result["no_terminal"].append(enumerate_no_terminal(n))
        else:
            result["no_terminal"].append({
                "composition": "no_terminal", "variable_count": n,
                "candidate_c4_combinations_after_union_bound": 0,
                "formulas_using_all_variables": 0,
                "five_clause_mus_representatives_found": 0,
                "canonical_five_clause_classes": 0, "classes": [],
            })

        if n >= 2:
            result["one_terminal_adjacent"].append(enumerate_single_terminal(n, 1, "terminal_a"))
            result["one_terminal_nonadjacent"].append(enumerate_single_terminal(n, 2, "terminal_a"))
        else:
            for key, width in (("one_terminal_adjacent", 1), ("one_terminal_nonadjacent", 2)):
                result[key].append({
                    "composition": "terminal_a", "variable_count": n,
                    "terminal_widths": [width], "c4_clause_count": 4,
                    "candidate_c4_combinations_after_union_bound": 0,
                    "formulas_using_all_variables": 0,
                    "five_clause_mus_representatives_found": 0,
                    "canonical_five_clause_classes": 0, "classes": [],
                })

        # Reproduce the already explored two-terminal composition in the same
        # implementation so the complete report is self-contained.
        result["two_terminals_adjacent"].append(enumerate_two_terminals(n, 1))
        if n >= 2:
            result["two_terminals_nonadjacent"].append(enumerate_two_terminals(n, 2))

    summary_keys = (
        "no_terminal",
        "one_terminal_adjacent",
        "one_terminal_nonadjacent",
        "two_terminals_adjacent",
        "two_terminals_nonadjacent",
    )
    result["class_totals"] = {
        key: sum(row["canonical_five_clause_classes"] for row in result[key])
        for key in summary_keys
    }
    result["total_role_labelled_classes"] = sum(result["class_totals"].values())
    return result


def render_report(result: dict) -> str:
    lines = [
        "ABSTRACT FIVE-CLAUSE CASE-C MUS SEARCH: ALL COMPOSITIONS",
        "=" * 88,
        result["scope"],
        result["equivalence"],
        "",
        "All counts are abstract Boolean counts, not graph-realizability counts.",
        "The union-bound prefilter discards only width profiles whose total falsifying-assignment capacity is < 2^n.",
    ]
    grand_total = 0
    for key in (
        "no_terminal",
        "one_terminal_adjacent",
        "one_terminal_nonadjacent",
        "two_terminals_adjacent",
        "two_terminals_nonadjacent",
    ):
        lines.extend(["", key.upper(), "-" * 88])
        for row in result[key]:
            count = row["canonical_five_clause_classes"]
            grand_total += count
            lines.append(
                f"n={row['variable_count']}: width_profiles={row.get('c4_width_profiles_count', 'n/a')}; "
                f"C4 combinations after union-bound={row['candidate_c4_combinations_after_union_bound']}; "
                f"all-variable formulas={row['formulas_using_all_variables']}; "
                f"MUS representatives={row['five_clause_mus_representatives_found']}; "
                f"canonical classes={count}"
            )
            for item in row.get("classes", []):
                lines.append(
                    f"  {item['class_id']}: c4_widths={item['c4_widths']} "
                    f"formula={item['canonical_formula']}"
                )
    lines.extend(["", f"Sum of role-labelled classes in report: {grand_total}"])
    lines.append("This sum counts no-terminal classes once and one-terminal classes with terminal_a as the representative role.")
    lines.append("JSON class_totals: " + json.dumps(result["class_totals"], sort_keys=True))
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    result = enumerate_all()
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    args.report.write_text(render_report(result), encoding="utf-8")
    summary = {
        key: [
            {
                "n": row["variable_count"],
                "candidates": row["candidate_c4_combinations_after_union_bound"],
                "mus_representatives": row["five_clause_mus_representatives_found"],
                "classes": row["canonical_five_clause_classes"],
            }
            for row in rows
        ]
        for key, rows in result.items()
        if isinstance(rows, list)
    }
    summary["output_json"] = str(args.output_json)
    summary["report"] = str(args.report)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

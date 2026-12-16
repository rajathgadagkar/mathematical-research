#!/usr/bin/env python3
"""Exhaustively classify four-clause Case-C-shaped minimally-unsatisfiable 2-CNFs.

We classify CNF formulas with four DISTINCT nonempty, non-tautological clauses:
  * one labelled terminal_a clause,
  * one labelled terminal_b clause,
  * two unlabelled C4 clauses.

Each clause has width one or two.  Tarsi's theorem gives |var(F)| < 4 for
any minimally-unsatisfiable four-clause CNF, so it is enough to enumerate at
most three variables.  Canonicalization quotients by variable permutations,
independent variable complementation, and swapping the two C4 clauses.  The
terminal_a / terminal_b roles remain labelled.

Optionally, graph-level JSONL files emitted by case_c_all_matchings_mus_audit.py
can be supplied to map the observed Case-C MUSes into the abstract classes.
This is an exhaustive Boolean classification under the stated syntactic
restrictions, not a graph-theoretic classification theorem.
"""
from __future__ import annotations

import argparse
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

Literal = tuple[int, bool]       # (variable, satisfying truth value)
Clause = tuple[Literal, ...]     # sorted, width 1 or 2
Formula = tuple[Clause, Clause, Clause, Clause]  # Ta, Tb, C4, C4


def clause_pool(variable_count: int) -> list[Clause]:
    """All nonempty, non-tautological clauses of width at most two."""
    clauses: list[Clause] = []
    for var in range(variable_count):
        clauses.append(((var, False),))
        clauses.append(((var, True),))
    for u, v in itertools.combinations(range(variable_count), 2):
        for su, sv in itertools.product((False, True), repeat=2):
            clauses.append(((u, su), (v, sv)))
    return sorted(clauses)


def formula_satisfiable(formula: Iterable[Clause], variable_count: int) -> bool:
    """Brute-force satisfiability; at most three variables are enumerated."""
    clauses = tuple(formula)
    for assignment in itertools.product((False, True), repeat=variable_count):
        if all(any(assignment[var] is required for var, required in clause)
               for clause in clauses):
            return True
    return False


def is_minimal_unsatisfiable(formula: Formula, variable_count: int) -> bool:
    """Check UNSAT and that deleting each individual clause makes it SAT."""
    if len(set(formula)) != 4:
        return False
    if any(not clause or len(clause) > 2 for clause in formula):
        return False
    if formula_satisfiable(formula, variable_count):
        return False
    return all(
        formula_satisfiable(formula[:i] + formula[i + 1 :], variable_count)
        for i in range(4)
    )


def _normalise_variables(formula: Formula) -> tuple[Formula, int]:
    used = sorted({var for clause in formula for var, _ in clause})
    remap = {old: new for new, old in enumerate(used)}
    normalised = tuple(
        tuple(sorted((remap[var], value) for var, value in clause))
        for clause in formula
    )
    return (normalised[0], normalised[1], *sorted(normalised[2:])), len(used)


def canonical_signature(formula: Formula) -> tuple[Formula, int]:
    """Canonicalize under S_n, variable flips, and C4-clause interchange.

    The two terminal roles are preserved. Variable numbers in the input may
    be sparse; they are compacted before the symmetry search.
    """
    formula, n = _normalise_variables(formula)
    candidates = []
    for perm in itertools.permutations(range(n)):
        for flips in itertools.product((False, True), repeat=n):
            transformed = []
            for clause in formula:
                transformed.append(tuple(sorted(
                    (perm[var], value ^ flips[var])
                    for var, value in clause
                )))
            signature: Formula = (
                transformed[0], transformed[1], *sorted(transformed[2:])
            )
            candidates.append(signature)
    return min(candidates), n


def _complementary(c1: Clause, c2: Clause) -> bool:
    if len(c1) != len(c2):
        return False
    m1, m2 = dict(c1), dict(c2)
    return set(m1) == set(m2) and all(m2[v] is (not m1[v]) for v in m1)


def classify_signature(signature: Formula, variable_count: int) -> dict[str, Any]:
    """Attach descriptive structural metadata to a canonical representative."""
    ta, tb, c1, c2 = signature
    widths = (len(ta), len(tb), tuple(sorted((len(c1), len(c2)))))
    variables = sorted({v for c in signature for v, _ in c})
    all_binary = all(len(c) == 2 for c in signature)
    all_four_signs = False
    if variable_count == 2 and all_binary:
        patterns = {tuple(dict(c)[v] for v in range(2)) for c in signature}
        all_four_signs = patterns == {
            (False, False), (False, True), (True, False), (True, True)
        }

    terminal_complementary = _complementary(ta, tb)
    c4_complementary = _complementary(c1, c2)

    type3a_role_pairing = (
        variable_count == 2 and all_binary and all_four_signs
        and terminal_complementary and c4_complementary
    )

    type3b_chain = False
    chain_description = None
    if len(ta) == 1 and len(tb) == 1 and len(c1) == 2 and len(c2) == 2:
        (u, u_value), = ta
        (v, v_value), = tb
        if u != v:
            maps = [dict(c1), dict(c2)]
            common = set(maps[0]) & set(maps[1])
            if len(common) == 1:
                middle = next(iter(common))
                ends = [set(m) - {middle} for m in maps]
                if all(len(x) == 1 for x in ends):
                    by_end = {next(iter(set(m) - {middle})): m for m in maps}
                    if set(by_end) == {u, v}:
                        def forced(endpoint: int, unit_value: bool) -> bool | None:
                            clause_map = by_end[endpoint]
                            if clause_map[endpoint] == unit_value:
                                return None
                            return clause_map[middle]
                        force_u = forced(u, u_value)
                        force_v = forced(v, v_value)
                        if force_u is not None and force_v is not None and force_u != force_v:
                            type3b_chain = True
                            chain_description = {
                                "terminal_a_variable": u,
                                "terminal_a_value": u_value,
                                "terminal_b_variable": v,
                                "terminal_b_value": v_value,
                                "middle_variable": middle,
                                "middle_value_forced_from_a": force_u,
                                "middle_value_forced_from_b": force_v,
                            }

    if type3a_role_pairing:
        family = "type_iii_a_boolean_pattern"
    elif type3b_chain:
        family = "type_iii_b_boolean_chain"
    elif all_four_signs:
        family = "two_variable_four_signs_other_role_pairing"
    else:
        family = "other_four_clause_mus"

    return {
        "variable_count": variable_count,
        "clause_widths": {
            "terminal_a": len(ta),
            "terminal_b": len(tb),
            "c4_widths": sorted((len(c1), len(c2))),
        },
        "terminal_clauses_complementary": terminal_complementary,
        "c4_clauses_complementary": c4_complementary,
        "all_four_sign_patterns_on_two_variables": all_four_signs,
        "type3b_chain": type3b_chain,
        "type3b_chain_details": chain_description,
        "observed_family_label": family,
        "canonical_formula": [
            [[v, value] for v, value in clause] for clause in signature
        ],
    }


def enumerate_boolean_classes() -> dict[str, Any]:
    """Enumerate every labelled-role four-clause MUS up to Tarsi's bound."""
    all_classes: dict[tuple[Formula, int], dict[str, Any]] = {}
    per_variable_count: dict[str, Any] = {}

    # Tarsi: four clauses -> at most three variables in any MUS.
    for n in range(1, 4):
        pool = clause_pool(n)
        labelled_count = 0
        class_counts: Counter[tuple[Formula, int]] = Counter()

        for ta in pool:
            for tb in pool:
                if ta == tb:
                    continue
                remaining = [c for c in pool if c != ta and c != tb]
                for c1, c2 in itertools.combinations(remaining, 2):
                    formula: Formula = (ta, tb, c1, c2)
                    used = {v for clause in formula for v, _ in clause}
                    if used != set(range(n)):
                        continue
                    if not is_minimal_unsatisfiable(formula, n):
                        continue
                    labelled_count += 1
                    signature, actual_n = canonical_signature(formula)
                    key = (signature, actual_n)
                    class_counts[key] += 1
                    if key not in all_classes:
                        all_classes[key] = classify_signature(signature, actual_n)

        per_variable_count[str(n)] = {
            "labelled_role_formulas": labelled_count,
            "canonical_classes": len(class_counts),
            "class_occurrence_counts": sorted(class_counts.values()),
        }

    ordered_keys = sorted(all_classes, key=lambda x: (x[1], x[0]))
    classes = []
    for index, key in enumerate(ordered_keys, 1):
        metadata = all_classes[key]
        classes.append({"class_id": f"B{index:02d}", **metadata})

    family_counts = Counter(x["observed_family_label"] for x in classes)
    width_profile_counts = Counter(
        json.dumps(x["clause_widths"], sort_keys=True) for x in classes
    )
    return {
        "record_type": "case_c_four_clause_boolean_mus_classification",
        "tarsi_bound": "A minimally-unsatisfiable formula with four clauses has at most three variables.",
        "equivalence": (
            "Variable renaming, independent variable complementation, "
            "and C4-clause swapping; terminal_a / terminal_b roles preserved."
        ),
        "per_variable_count": per_variable_count,
        "canonical_class_count": len(classes),
        "family_counts": dict(sorted(family_counts.items())),
        "width_profile_class_counts": dict(sorted(width_profile_counts.items())),
        "classes": classes,
    }


def _formula_from_mus(mus: dict[str, Any]) -> Formula | None:
    clauses = mus.get("clauses", [])
    by_type = {
        kind: [c for c in clauses if c.get("type") == kind]
        for kind in ("terminal_a", "terminal_b", "c4")
    }
    if (len(by_type["terminal_a"]) != 1 or len(by_type["terminal_b"]) != 1
            or len(by_type["c4"]) != 2 or len(clauses) != 4):
        return None
    out = []
    for clause in (by_type["terminal_a"][0], by_type["terminal_b"][0], *by_type["c4"]):
        lits = clause.get("literals", [])
        if not isinstance(lits, list) or not 1 <= len(lits) <= 2:
            return None
        try:
            parsed = tuple(sorted((int(v), bool(value)) for v, value in lits))
        except (TypeError, ValueError):
            return None
        if len({v for v, _ in parsed}) != len(parsed):
            return None
        out.append(parsed)
    return (out[0], out[1], *sorted(out[2:]))


def analyse_observed_files(
    paths: list[Path], abstract: dict[str, Any]
) -> dict[str, Any]:
    class_by_signature: dict[tuple[Formula, int], str] = {}
    for item in abstract["classes"]:
        sig = tuple(
            tuple((int(v), bool(value)) for v, value in clause)
            for clause in item["canonical_formula"]
        )
        class_by_signature[(sig, item["variable_count"])] = item["class_id"]

    per_file = []
    observed_counts: Counter[str] = Counter()
    observed_by_order: dict[str, Counter[str]] = defaultdict(Counter)
    adjacency_counts: dict[str, Counter[str]] = defaultdict(Counter)
    invalid_width = invalid_mus = tarsi_violations = unmatched = 0
    total_target_muses = 0

    for path in paths:
        graph_records = matching_records = 0
        summary = None
        file_target = 0
        file_unmatched = 0
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                record = json.loads(line)
                if record.get("record_type") == "case_c_all_matchings_mus_summary":
                    summary = record
                    continue
                if record.get("record_type") != "case_c_all_matchings_mus_graph":
                    continue
                graph_records += 1
                order = str(record.get("order"))
                for result in record.get("matching_results", []):
                    matching_records += 1
                    for mus in result.get("muses", []):
                        if mus.get("size") != 4 or mus.get("constraint_type_counts") != {
                            "c4": 2, "terminal_a": 1, "terminal_b": 1
                        }:
                            continue
                        total_target_muses += 1
                        file_target += 1
                        formula = _formula_from_mus(mus)
                        if formula is None:
                            invalid_width += 1
                            continue
                        used_vars = sorted({v for c in formula for v, _ in c})
                        n = len(used_vars)
                        if n > 3:
                            tarsi_violations += 1
                            continue
                        remap = {old: new for new, old in enumerate(used_vars)}
                        formula = tuple(
                            tuple(sorted((remap[v], val) for v, val in clause))
                            for clause in formula
                        )
                        if not is_minimal_unsatisfiable(formula, n):
                            invalid_mus += 1
                            continue
                        signature, n = canonical_signature(formula)
                        class_id = class_by_signature.get((signature, n))
                        if class_id is None:
                            unmatched += 1
                            file_unmatched += 1
                            continue
                        observed_counts[class_id] += 1
                        observed_by_order[order][class_id] += 1
                        adjacency = "adjacent" if result.get("anchor_mates_adjacent") else "nonadjacent"
                        adjacency_counts[class_id][adjacency] += 1

        summary_matchings = None
        if summary:
            summary_matchings = summary.get("overall", {}).get("perfect_matchings")
        matching_records_complete = (
            summary_matchings is None or summary_matchings == matching_records
        )
        complete = bool(summary and summary.get("complete_case_c_input_processed") is True
                        and summary.get("case_c_graphs_processed") == graph_records
                        and summary.get("candidate_graphs_seen") == graph_records
                        and matching_records_complete)
        per_file.append({
            "file": str(path),
            "graph_records": graph_records,
            "matching_records": matching_records,
            "summary_perfect_matchings": summary_matchings,
            "matching_records_complete": matching_records_complete,
            "target_muses": file_target,
            "unmatched_muses": file_unmatched,
            "complete": complete,
        })

    return {
        "all_input_files_complete": bool(per_file) and all(x["complete"] for x in per_file),
        "input_files": per_file,
        "target_muses": total_target_muses,
        "observed_class_counts": dict(sorted(observed_counts.items())),
        "observed_classes": sorted(observed_counts),
        "observed_classes_by_order": {
            order: dict(sorted(counts.items()))
            for order, counts in sorted(observed_by_order.items(), key=lambda p: int(p[0]))
        },
        "anchor_adjacency_by_class": {
            class_id: dict(sorted(counts.items()))
            for class_id, counts in sorted(adjacency_counts.items())
        },
        "invalid_width_or_clause_shape": invalid_width,
        "not_minimal_unsatisfiable_on_recheck": invalid_mus,
        "tarsi_bound_violations": tarsi_violations,
        "unmatched_abstract_classes": unmatched,
    }


def render_report(abstract: dict[str, Any], observed: dict[str, Any] | None) -> str:
    lines = [
        "FOUR-CLAUSE BOOLEAN MUS CLASSIFICATION",
        "=" * 78,
        "Scope: exactly one terminal_a, one terminal_b, and two unordered C4 clauses;",
        "each clause is nonempty, non-tautological, and has width at most two.",
        "Completeness bound: Tarsi's theorem gives at most three variables.",
        "Equivalence: variable renaming/complementation; C4-clause swap; terminal roles fixed.",
        "",
        f"Canonical Boolean classes: {abstract['canonical_class_count']}",
        f"Family labels: {abstract['family_counts']}",
        "Per-variable enumeration:",
    ]
    for n, stats in abstract["per_variable_count"].items():
        lines.append(
            f"  n={n}: labelled formulas={stats['labelled_role_formulas']}, "
            f"canonical classes={stats['canonical_classes']}"
        )
    lines.extend(["", "ABSTRACT CANONICAL CLASSES", "=" * 78])
    for item in abstract["classes"]:
        lines.extend([
            f"{item['class_id']}: {item['observed_family_label']}",
            f"  variables={item['variable_count']}; widths={item['clause_widths']}",
            f"  terminal complementary={item['terminal_clauses_complementary']}; "
            f"C4 complementary={item['c4_clauses_complementary']}; "
            f"all-four-signs={item['all_four_sign_patterns_on_two_variables']}",
            f"  formula={item['canonical_formula']}",
        ])
    if observed is not None:
        lines.extend(["", "OBSERVED CASE-C CENSUS MAPPING", "=" * 78])
        lines.append(f"Target MUSes: {observed['target_muses']}")
        lines.append(f"All input files complete: {observed['all_input_files_complete']}")
        lines.append(f"Observed abstract classes: {observed['observed_classes']}")
        lines.append(f"Observed class counts: {observed['observed_class_counts']}")
        lines.append(f"By order: {observed['observed_classes_by_order']}")
        lines.append(f"Adjacency by class: {observed['anchor_adjacency_by_class']}")
        lines.append(f"Invalid clause shapes: {observed['invalid_width_or_clause_shape']}")
        lines.append(f"MUS recheck failures: {observed['not_minimal_unsatisfiable_on_recheck']}")
        lines.append(f"Tarsi bound violations: {observed['tarsi_bound_violations']}")
        lines.append(f"Unmatched classes: {observed['unmatched_abstract_classes']}")
        for item in observed["input_files"]:
            lines.append(
                f"  {item['file']}: graphs={item['graph_records']}, "
                f"matchings={item['matching_records']}, target MUSes={item['target_muses']}, "
                f"complete={item['complete']}"
            )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", nargs="*", type=Path, default=[])
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    abstract = enumerate_boolean_classes()
    observed = None
    if args.files:
        paths = [p.expanduser().resolve() for p in args.files]
        missing = [str(p) for p in paths if not p.is_file()]
        if missing:
            raise FileNotFoundError(", ".join(missing))
        observed = analyse_observed_files(paths, abstract)

    result = {"abstract_classification": abstract, "observed_case_c_mapping": observed}
    args.output_json.expanduser().parent.mkdir(parents=True, exist_ok=True)
    args.report.expanduser().parent.mkdir(parents=True, exist_ok=True)
    args.output_json.expanduser().write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    args.report.expanduser().write_text(render_report(abstract, observed), encoding="utf-8")
    print(json.dumps({
        "canonical_boolean_classes": abstract["canonical_class_count"],
        "per_variable_count": abstract["per_variable_count"],
        "family_counts": abstract["family_counts"],
        "observed_case_c_mapping": observed,
        "output_json": str(args.output_json.expanduser()),
        "report": str(args.report.expanduser()),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

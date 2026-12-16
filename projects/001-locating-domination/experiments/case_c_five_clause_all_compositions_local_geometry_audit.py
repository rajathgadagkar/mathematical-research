#!/usr/bin/env python3
"""Necessary local graph-geometry audit for all five-clause Case-C MUS types.

This extension of case_c_five_clause_local_geometry_audit.py takes all
canonical abstract classes from case-c-five-clause-full-composition-search.json:
zero, one, or two terminal clauses, with the remaining clauses supplied by
alternating C4s. It asks whether all C4 clauses have one *joint* raw-vertex /
alternating-square interpretation over one fixed matching.

The deliberately relaxed local model enforces:
  * the two anchor matching edges a-A and b-B;
  * exactly four distinct raw vertices per retained C4 clause; the two
    third neighbours are distinct because otherwise the opposite outside
    vertices would have identical open neighbourhoods (forbidden twins);
  * only A=m(a) and B=m(b) may be fixed-false raw vertices;
  * each raw C4 clause is split into an outside pair x,y and two distinct
    third neighbours p_x,p_y;
  * the alternating cycle x-m(x)-y-m(y)-x;
  * consistent matching mates across every clause;
  * nonmatching degree upper bounds (1 at a,b; 2 elsewhere);
  * triangle-freeness of the forced-edge subgraph;
  * both exact terminal neighbourhoods when both terminal clauses occur;
  * the included T_a neighbourhood in one-terminal cases.

For zero-terminal classes, the A-B edge is tried both present and absent.
For one-terminal classes, the omitted T_b neighbourhood is not completed.
For two-terminal classes, adjacent anchor mates give two unit terminal clauses
and force A-B, A-r_a, B-r_b; nonadjacent anchor mates give two binary terminal
clauses, four terminal-incidence edges, and forbid A-B.

Connectivity, global twin-freeness beyond the local p_x != p_y consequence,
exact degree completion to a Case-C graph, and omitted terminal clauses in
zero- and one-terminal cases are not certified.

Therefore:
  * locally_excluded is a sound exclusion from Case-C realizability under
    the encoded raw-clause model;
  * locally_feasible is only a surviving partial footprint, NOT a graph
    realization or proof of realizability.
"""
from __future__ import annotations

import argparse
import itertools
import json
from itertools import product
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

Vertex = str
Edge = tuple[Vertex, Vertex]
Literal = tuple[int, bool]
Clause = tuple[Literal, ...]


def norm_edge(u: Vertex, v: Vertex) -> Edge:
    return (u, v) if u < v else (v, u)


def literal_vertex(literal: list[Any] | Literal) -> Vertex:
    """Map a matching-edge truth literal to its selected-endpoint vertex."""
    variable, truth = int(literal[0]), bool(literal[1])
    return f"v{variable}{'+' if truth else '-'}"


def mate_vertex(vertex: Vertex) -> Vertex:
    if vertex == "A":
        return "a"
    if vertex == "a":
        return "A"
    if vertex == "B":
        return "b"
    if vertex == "b":
        return "B"
    if vertex.endswith("+"):
        return vertex[:-1] + "-"
    if vertex.endswith("-"):
        return vertex[:-1] + "+"
    raise ValueError(f"unknown vertex token: {vertex}")


def base_matching(variable_count: int) -> set[Edge]:
    edges = {norm_edge("a", "A"), norm_edge("b", "B")}
    for variable in range(variable_count):
        edges.add(norm_edge(f"v{variable}+", f"v{variable}-"))
    return edges


def nonmatching_caps(variable_count: int) -> dict[Vertex, int]:
    vertices = ["a", "b", "A", "B"]
    for variable in range(variable_count):
        vertices.extend((f"v{variable}+", f"v{variable}-"))
    caps = {vertex: 2 for vertex in vertices}
    caps["a"] = 1
    caps["b"] = 1
    return caps



def validate_abstract_mus(
    formula: list[list[list[Any]]], variable_count: int, composition: str,
) -> tuple[bool, str | None]:
    """Independently recheck the source formula as a five-clause MUS."""
    if len(formula) != 5:
        return False, "formula_does_not_have_five_clauses"
    if any(not clause for clause in formula):
        return False, "empty_clause"
    for clause in formula:
        variables = [int(lit[0]) for lit in clause]
        if len(variables) != len(set(variables)):
            return False, "repeated_variable_inside_clause"
        if any(var < 0 or var >= variable_count for var in variables):
            return False, "variable_out_of_range"
    widths = [len(clause) for clause in formula]
    if composition.startswith("no_terminal_"):
        c4_widths = widths
    elif composition == "one_terminal_adjacent":
        if widths[0] != 1:
            return False, "adjacent_terminal_clause_is_not_unit"
        c4_widths = widths[1:]
    elif composition == "one_terminal_nonadjacent":
        if widths[0] != 2:
            return False, "nonadjacent_terminal_clause_is_not_binary"
        c4_widths = widths[1:]
    elif composition == "two_terminals_adjacent":
        if widths[:2] != [1, 1]:
            return False, "adjacent_terminal_clauses_are_not_both_units"
        c4_widths = widths[2:]
    elif composition == "two_terminals_nonadjacent":
        if widths[:2] != [2, 2]:
            return False, "nonadjacent_terminal_clauses_are_not_both_binary"
        c4_widths = widths[2:]
    else:
        return False, "unknown_composition"
    terminal_count = 2 if composition.startswith("two_terminals_") else (1 if composition.startswith("one_terminal_") else 0)
    if len(c4_widths) != 5 - terminal_count:
        return False, "wrong_number_of_c4_clauses"
    if any(width < 2 or width > 4 for width in c4_widths):
        return False, "c4_clause_width_outside_two_to_four"

    assignments = list(product((False, True), repeat=variable_count))

    def satisfies_clause(assignment: tuple[bool, ...], clause: list[list[Any]]) -> bool:
        return any(assignment[int(var)] is bool(sign) for var, sign in clause)

    def satisfiable(selected_clauses: list[list[list[Any]]]) -> bool:
        return any(
            all(satisfies_clause(assignment, clause) for clause in selected_clauses)
            for assignment in assignments
        )

    if satisfiable(formula):
        return False, "formula_is_satisfiable"
    for index in range(len(formula)):
        reduced = formula[:index] + formula[index + 1:]
        if not satisfiable(reduced):
            return False, f"clause_{index + 1}_is_not_necessary"
    return True, None

def clause_tokens(clause: list[list[Any]] | Clause) -> tuple[Vertex, ...]:
    return tuple(literal_vertex(lit) for lit in clause)


def c4_raw_vertex_sets(clause: list[list[Any]] | Clause) -> list[tuple[Vertex, ...]]:
    """Pad a simplified C4 clause with the required number of false anchors."""
    free = clause_tokens(clause)
    width = len(free)
    if width < 2 or width > 4:
        return []
    false_anchor_count = 4 - width
    raw_sets: list[tuple[Vertex, ...]] = []
    for chosen in itertools.combinations(("A", "B"), false_anchor_count):
        raw = tuple(sorted((*free, *chosen)))
        if len(set(raw)) == 4:
            raw_sets.append(raw)
    return raw_sets


def edge_set_is_triangle_free(edges: set[Edge]) -> bool:
    adjacency: dict[Vertex, set[Vertex]] = defaultdict(set)
    for u, v in edges:
        if u == v:
            return False
        adjacency[u].add(v)
        adjacency[v].add(u)
    for u, v in edges:
        if adjacency[u] & adjacency[v]:
            return False
    return True


def degree_caps_ok(nonmatching_edges: set[Edge], caps: dict[Vertex, int]) -> bool:
    degree: Counter[Vertex] = Counter()
    for u, v in nonmatching_edges:
        degree[u] += 1
        degree[v] += 1
        if degree[u] > caps.get(u, 2) or degree[v] > caps.get(v, 2):
            return False
    return True


def square_options(
    clause: list[list[Any]] | Clause,
    matching_edges: set[Edge],
    forbidden_edges: set[Edge],
) -> list[dict[str, Any]]:
    """Enumerate distinct forced nonmatching-edge footprints for one C4 clause."""
    options_by_edges: dict[tuple[Edge, ...], dict[str, Any]] = {}
    for raw in c4_raw_vertex_sets(clause):
        for outside_indices in itertools.combinations(range(4), 2):
            third_indices = [i for i in range(4) if i not in outside_indices]
            x, y = raw[outside_indices[0]], raw[outside_indices[1]]
            third_pair = [raw[third_indices[0]], raw[third_indices[1]]]
            for px, py in (third_pair, list(reversed(third_pair))):
                mx, my = mate_vertex(x), mate_vertex(y)
                cycle_vertices = (x, mx, y, my)
                if len(set(cycle_vertices)) != 4:
                    continue
                if px == py or px in cycle_vertices or py in cycle_vertices:
                    continue

                # The matching edges x-m(x), y-m(y) are already in M.
                # These are the two nonmatching cycle edges and the two
                # third-neighbour incidences forced by this raw square.
                forced = {
                    norm_edge(mx, y),
                    norm_edge(my, x),
                    norm_edge(x, px),
                    norm_edge(y, py),
                }
                if len(forced) != 4:
                    continue
                if forced & matching_edges or forced & forbidden_edges:
                    continue
                key = tuple(sorted(forced))
                options_by_edges.setdefault(key, {
                    "nonmatching_edges": [list(edge) for edge in key],
                    "raw_vertices": list(raw),
                    "outside_pair": [x, y],
                    "outside_mates": [mx, my],
                    "third_neighbours_in_outside_order": [px, py],
                    "cycle_vertices": list(cycle_vertices),
                })
    return [options_by_edges[key] for key in sorted(options_by_edges)]


def _normalise_edges(raw_edges: Iterable[Iterable[str]]) -> set[Edge]:
    return {norm_edge(str(edge[0]), str(edge[1])) for edge in raw_edges}


def _partial_valid(
    nonmatching_edges: set[Edge],
    matching_edges: set[Edge],
    forbidden_edges: set[Edge],
    caps: dict[Vertex, int],
) -> tuple[bool, str | None]:
    if nonmatching_edges & matching_edges:
        return False, "matching_edge_reused_as_nonmatching_edge"
    if nonmatching_edges & forbidden_edges:
        return False, "forbidden_anchor_edge_used"
    if not degree_caps_ok(nonmatching_edges, caps):
        return False, "nonmatching_degree_capacity_exceeded"
    if not edge_set_is_triangle_free(matching_edges | nonmatching_edges):
        return False, "forced_subgraph_contains_triangle"
    return True, None


def _terminal_base_edges(
    composition: str,
    formula: list[list[list[Any]]],
) -> tuple[set[Edge], set[Edge], str | None]:
    """Return required terminal incidences and forbidden anchor-mate edge."""
    base: set[Edge] = set()
    forbidden: set[Edge] = set()
    if composition == "one_terminal_adjacent":
        terminal = formula[0]
        if len(terminal) != 1:
            return base, forbidden, "adjacent_terminal_clause_is_not_unit"
        # T_a's raw neighbourhood is {B, r}; B is fixed false and r is
        # the surviving selected-endpoint literal.
        r = literal_vertex(terminal[0])
        base.update({norm_edge("A", "B"), norm_edge("A", r)})
    elif composition == "one_terminal_nonadjacent":
        terminal = formula[0]
        if len(terminal) != 2:
            return base, forbidden, "nonadjacent_terminal_clause_is_not_binary"
        # T_a's raw neighbourhood consists of its two free endpoints.
        r1, r2 = (literal_vertex(lit) for lit in terminal)
        base.update({norm_edge("A", r1), norm_edge("A", r2)})
        forbidden.add(norm_edge("A", "B"))
    elif composition == "no_terminal_adjacent":
        base.add(norm_edge("A", "B"))
    elif composition == "no_terminal_nonadjacent":
        forbidden.add(norm_edge("A", "B"))
    elif composition == "two_terminals_adjacent":
        if len(formula) != 5 or len(formula[0]) != 1 or len(formula[1]) != 1:
            return base, forbidden, "adjacent_terminal_clauses_are_not_both_units"
        # A and B are adjacent.  Each mate has one additional core
        # neighbour, represented by its terminal-clause literal.
        ra = literal_vertex(formula[0][0])
        rb = literal_vertex(formula[1][0])
        base.update({norm_edge("A", "B"), norm_edge("A", ra), norm_edge("B", rb)})
    elif composition == "two_terminals_nonadjacent":
        if len(formula) != 5 or len(formula[0]) != 2 or len(formula[1]) != 2:
            return base, forbidden, "nonadjacent_terminal_clauses_are_not_both_binary"
        # A and B are not adjacent.  Both other core neighbours of each
        # anchor-mate are the selected endpoints in its binary clause.
        ra = [literal_vertex(lit) for lit in formula[0]]
        rb = [literal_vertex(lit) for lit in formula[1]]
        base.update(norm_edge("A", vertex) for vertex in ra)
        base.update(norm_edge("B", vertex) for vertex in rb)
        forbidden.add(norm_edge("A", "B"))
    else:
        raise ValueError(f"unknown composition: {composition}")
    return base, forbidden, None


def _extract_square_clauses(composition: str, formula: list[list[list[Any]]]) -> list[list[list[Any]]]:
    if composition.startswith("one_terminal_"):
        return formula[1:]
    if composition.startswith("two_terminals_"):
        return formula[2:]
    return formula


def find_joint_local_footprint(
    formula: list[list[list[Any]]],
    variable_count: int,
    composition: str,
    max_nodes: int = 2_000_000,
) -> dict[str, Any]:
    matching_edges = base_matching(variable_count)
    caps = nonmatching_caps(variable_count)
    base_edges, forbidden_edges, base_error = _terminal_base_edges(composition, formula)
    if base_error:
        return {"status": "invalid_abstract_input", "reason": base_error}
    valid, reason = _partial_valid(base_edges, matching_edges, forbidden_edges, caps)
    if not valid:
        return {"status": "locally_excluded", "reason": reason, "search_nodes": 0}

    square_clauses = _extract_square_clauses(composition, formula)
    option_rows = []
    for index, clause in enumerate(square_clauses):
        options = square_options(clause, matching_edges, forbidden_edges)
        if not options:
            return {
                "status": "locally_excluded",
                "reason": f"square_clause_{index + 1}_has_no_valid_raw_square_footprint",
                "search_nodes": 0,
                "option_counts": [len(row) for row in option_rows] + [0],
            }
        option_rows.append(options)

    # Most constrained clauses first. Preserve source indices so witnesses are
    # emitted in the same order as the abstract formula.
    ordered = sorted(enumerate(option_rows), key=lambda pair: (len(pair[1]), pair[0]))
    nodes = 0
    prune_reasons: Counter[str] = Counter()
    chosen: dict[int, dict[str, Any]] = {}
    answer: dict[str, Any] | None = None

    def visit(position: int, current_edges: set[Edge]) -> bool:
        nonlocal nodes, answer
        nodes += 1
        if nodes > max_nodes:
            return False
        if position == len(ordered):
            answer = {
                "status": "locally_feasible",
                "forced_nonmatching_edges": [list(edge) for edge in sorted(current_edges)],
                "square_witnesses": [chosen[i] for i in range(len(option_rows))],
                "search_nodes": nodes,
            }
            return True
        source_index, options = ordered[position]
        for option in options:
            option_edges = _normalise_edges(option["nonmatching_edges"])
            merged = current_edges | option_edges
            ok, why = _partial_valid(merged, matching_edges, forbidden_edges, caps)
            if not ok:
                prune_reasons[why or "unknown"] += 1
                continue
            chosen[source_index] = option
            if visit(position + 1, merged):
                return True
            chosen.pop(source_index, None)
            if nodes > max_nodes:
                return False
        return False

    found = visit(0, set(base_edges))
    if found and answer is not None:
        answer.update({
            "composition": composition,
            "option_counts_by_square_clause": [len(row) for row in option_rows],
            "pruned_candidates": dict(sorted(prune_reasons.items())),
            "matching_edges": [list(edge) for edge in sorted(matching_edges)],
            "nonmatching_degree_caps": caps,
            "limitations": [
                "This is a partial forced-edge footprint, not a complete Case-C graph.",
                "Connectivity and global twin-freeness are not checked; locally, p_x != p_y is required because p_x = p_y would make x,y open twins.",
                "Exact degree completion is not checked; omitted terminal neighbourhoods remain unconstrained in the zero- and one-terminal branches.",
            ],
        })
        return answer

    status = "search_limit_reached" if nodes > max_nodes else "locally_excluded"
    return {
        "status": status,
        "composition": composition,
        "reason": "no_joint_square_footprint_satisfies_degree_caps_and_triangle_freeness" if status == "locally_excluded" else "search_node_limit",
        "option_counts_by_square_clause": [len(row) for row in option_rows],
        "search_nodes": nodes,
        "pruned_candidates": dict(sorted(prune_reasons.items())),
    }


def _iter_classes(data: dict[str, Any]):
    # The no-terminal abstract classes do not encode anchor-mate adjacency.
    # Search both possibilities as separate local branches.
    for row in data.get("no_terminal", []):
        for item in row.get("classes", []):
            for adjacent in (False, True):
                yield {
                    "class_key": f"NT-n{row['variable_count']}-{item['class_id']}-{'AB' if adjacent else 'A!B'}",
                    "base_class_id": f"NT-n{row['variable_count']}-{item['class_id']}",
                    "composition": "no_terminal_adjacent" if adjacent else "no_terminal_nonadjacent",
                    "variable_count": int(item["variable_count"]),
                    "formula": item["canonical_formula"],
                    "anchor_mates_adjacent": adjacent,
                }
    for key, composition, adjacent in (
        ("one_terminal_adjacent", "one_terminal_adjacent", True),
        ("one_terminal_nonadjacent", "one_terminal_nonadjacent", False),
    ):
        prefix = "1Ta-adj" if adjacent else "1Ta-nonadj"
        for row in data.get(key, []):
            for item in row.get("classes", []):
                yield {
                    "class_key": f"{prefix}-n{row['variable_count']}-{item['class_id']}",
                    "base_class_id": f"{prefix}-n{row['variable_count']}-{item['class_id']}",
                    "composition": composition,
                    "variable_count": int(item["variable_count"]),
                    "formula": item["canonical_formula"],
                    "anchor_mates_adjacent": adjacent,
                }
    for key, composition, adjacent, prefix in (
        ("two_terminals_adjacent", "two_terminals_adjacent", True, "2T-adj"),
        ("two_terminals_nonadjacent", "two_terminals_nonadjacent", False, "2T-nonadj"),
    ):
        for row in data.get(key, []):
            for item in row.get("classes", []):
                yield {
                    "class_key": f"{prefix}-n{row['variable_count']}-{item['class_id']}",
                    "base_class_id": f"{prefix}-n{row['variable_count']}-{item['class_id']}",
                    "composition": composition,
                    "variable_count": int(row["variable_count"]),
                    "formula": item["canonical_formula"],
                    "anchor_mates_adjacent": adjacent,
                }


def audit(data: dict[str, Any], max_nodes_per_class: int = 2_000_000) -> dict[str, Any]:
    rows = []
    mus_rechecks = 0
    for item in _iter_classes(data):
        valid_mus, validation_error = validate_abstract_mus(
            item["formula"], item["variable_count"], item["composition"]
        )
        if not valid_mus:
            raise ValueError(f"source class {item['class_key']} failed MUS recheck: {validation_error}")
        mus_rechecks += 1
        result = find_joint_local_footprint(
            item["formula"], item["variable_count"], item["composition"], max_nodes=max_nodes_per_class
        )
        rows.append({**item, "source_formula_rechecked_as_mus": True, **result})

    counts = Counter(row["status"] for row in rows)
    by_composition: dict[str, Counter[str]] = defaultdict(Counter)
    pruning_totals: Counter[str] = Counter()
    for row in rows:
        by_composition[row["composition"]][row["status"]] += 1
        pruning_totals.update(row.get("pruned_candidates", {}))
    total_search_nodes = sum(int(row.get("search_nodes", 0)) for row in rows)
    max_search_nodes = max((int(row.get("search_nodes", 0)) for row in rows), default=0)
    searches_exhausted = all(row["status"] != "search_limit_reached" for row in rows)
    return {
        "record_type": "case_c_five_clause_all_compositions_local_geometry_audit",
        "source_record_type": data.get("record_type"),
        "scope": (
            "Joint local square-footprint feasibility for all abstract five-clause classes: 12 no-terminal classes "
            "tested in both anchor-adjacency branches, 84 one-terminal classes, and 116 two-terminal classes. "
            "Enforces four raw vertices per C4, global matching consistency, terminal raw-neighbour incidences, "
            "degree upper bounds, and triangle-freeness. It is a necessary-condition filter, not a full graph-realizability test."
        ),
        "counts": {
            "classes_with_no_terminal_branch_split": sum(len(r.get("classes", [])) for r in data.get("no_terminal", [])),
            "no_terminal_branch_runs": sum(2 * len(r.get("classes", [])) for r in data.get("no_terminal", [])),
            "one_terminal_classes": sum(
                len(r.get("classes", [])) for key in ("one_terminal_adjacent", "one_terminal_nonadjacent") for r in data.get(key, [])
            ),
            "two_terminal_classes": sum(
                len(r.get("classes", [])) for key in ("two_terminals_adjacent", "two_terminals_nonadjacent") for r in data.get(key, [])
            ),
            "total_abstract_classes": (
                sum(len(r.get("classes", [])) for r in data.get("no_terminal", []))
                + sum(len(r.get("classes", [])) for key in ("one_terminal_adjacent", "one_terminal_nonadjacent", "two_terminals_adjacent", "two_terminals_nonadjacent") for r in data.get(key, []))
            ),
            "total_local_instances": len(rows),
            "source_formulas_rechecked_as_mus": mus_rechecks,
            "all_source_formulas_rechecked_as_mus": mus_rechecks == len(rows),
            "all_local_searches_exhausted": searches_exhausted,
            "two_terminal_adjacent_classes": sum(len(r.get("classes", [])) for r in data.get("two_terminals_adjacent", [])),
            "two_terminal_nonadjacent_classes": sum(len(r.get("classes", [])) for r in data.get("two_terminals_nonadjacent", [])),
            "total_search_nodes": total_search_nodes,
            "maximum_search_nodes_for_one_class": max_search_nodes,
            "pruned_square_choices": dict(sorted(pruning_totals.items())),
            "status_counts": dict(sorted(counts.items())),
            "by_composition": {key: dict(sorted(value.items())) for key, value in sorted(by_composition.items())},
        },
        "classes": rows,
        "logical_caution": (
            "A locally_excluded class has no joint C4 raw-vertex footprint in this relaxed model and is therefore "
            "excluded from Case-C realizability under the encoded clause semantics. A locally_feasible class is only "
            "a partial subgraph witness; it may still fail connectivity, twin-freeness, exact degree completion, or "
            "the omitted terminal-neighbourhood constraints. No locally_feasible result is a graph realization."
        ),
    }


def render_report(result: dict[str, Any]) -> str:
    lines = [
        "CASE-C FIVE-CLAUSE ALL-COMPOSITIONS JOINT LOCAL GEOMETRY AUDIT",
        "=" * 88,
        result["scope"],
        "",
        "Status semantics: locally_excluded = excluded by encoded necessary local constraints;",
        "locally_feasible = partial forced-edge footprint only, NOT a full graph realization.",
        "",
        "COUNTS",
        "-" * 88,
        json.dumps(result["counts"], indent=2, sort_keys=True),
        "",
        "CLASS RESULTS",
        "-" * 88,
    ]
    for row in result["classes"]:
        lines.append(
            f"{row['class_key']}: {row['status']} composition={row['composition']} "
            f"n={row['variable_count']} formula={json.dumps(row['formula'], separators=(',', ':'))}"
            f"  reason={row.get('reason', '')} nodes={row.get('search_nodes', 0)} "
            f"options={row.get('option_counts_by_square_clause', [])} "
            f"pruned={row.get('pruned_candidates', {})}"
        )
        if row["status"] == "locally_feasible":
            lines.append(f"  forced_nonmatching_edges={row['forced_nonmatching_edges']}")
            for index, square in enumerate(row["square_witnesses"], 1):
                lines.append(
                    f"  C4-{index}: raw={square['raw_vertices']} outside={square['outside_pair']} "
                    f"mates={square['outside_mates']} third={square['third_neighbours_in_outside_order']}"
                )
    lines.extend(["", "LOGICAL LIMITATIONS", "-" * 88, result["logical_caution"]])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-json", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--max-nodes-per-class", type=int, default=2_000_000)
    args = parser.parse_args()

    data = json.loads(args.input_json.expanduser().read_text(encoding="utf-8"))
    if data.get("record_type") != "case_c_abstract_five_clause_full_composition_search":
        raise ValueError("input JSON is not the full-composition five-clause abstract search")
    result = audit(data, max_nodes_per_class=args.max_nodes_per_class)
    args.output_json.expanduser().parent.mkdir(parents=True, exist_ok=True)
    args.report.expanduser().parent.mkdir(parents=True, exist_ok=True)
    args.output_json.expanduser().write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    args.report.expanduser().write_text(render_report(result), encoding="utf-8")
    print(json.dumps({
        "counts": result["counts"],
        "output_json": str(args.output_json.expanduser()),
        "report": str(args.report.expanduser()),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

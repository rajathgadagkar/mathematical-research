#!/usr/bin/env python3
"""Reconstruct exact Case-C terminal/C4 clauses and classify baseline failures.

Input: JSONL emitted by case_c_all_starting_matchings_audit.py.  The script
checks the exact matching-transversal criterion against direct LD testing for
every anchored orientation.  For each baseline failure it enumerates all
inclusion-minimal unsatisfiable subsets (MUSes), recognises the three observed
local obstruction forms, and checks every stored shortest one-cycle repair.
"""
from __future__ import annotations

import argparse
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

import networkx as nx

DEFAULT_INPUT = Path.home() / "graph-census-data" / "case-c-all-starting-matchings.jsonl"


def matching_key(matching: Iterable[Iterable[int]]) -> tuple[tuple[int, int], ...]:
    return tuple(sorted(tuple(sorted((int(u), int(v)))) for u, v in matching))


def mate_map(matching: Iterable[Iterable[int]]) -> dict[int, int]:
    mate: dict[int, int] = {}
    for u, v in matching_key(matching):
        if u in mate or v in mate:
            raise ValueError("matching repeats a vertex")
        mate[u], mate[v] = v, u
    return mate


def is_ld_set(graph: nx.Graph, selected: set[int]) -> bool:
    signatures: set[frozenset[int]] = set()
    for vertex in graph:
        if vertex in selected:
            continue
        signature = frozenset(set(graph.neighbors(vertex)) & selected)
        if not signature or signature in signatures:
            return False
        signatures.add(signature)
    return True


class OrientationModel:
    """Boolean variables for free matching edges; anchor edges are fixed."""

    def __init__(self, matching, anchors):
        self.edges = matching_key(matching)
        self.edge_index = {v: i for i, edge in enumerate(self.edges) for v in edge}
        self.forced = {}
        for anchor in anchors:
            if anchor not in self.edge_index:
                raise ValueError("anchor is not covered by matching")
            i = self.edge_index[anchor]
            if i in self.forced and self.forced[i] != anchor:
                raise ValueError("anchors share a matching edge")
            self.forced[i] = anchor
        self.free_indices = [i for i in range(len(self.edges)) if i not in self.forced]
        self.var_index = {edge_i: j for j, edge_i in enumerate(self.free_indices)}
        self.variable_edges = [self.edges[i] for i in self.free_indices]

    def literal(self, vertex):
        i = self.edge_index[vertex]
        if i in self.forced:
            return ("const", self.forced[i] == vertex)
        edge = self.edges[i]
        return (self.var_index[i], edge[0] == vertex)

    def selected_set(self, assignment):
        selected = set(self.forced.values())
        for (u, v), value in zip(self.variable_edges, assignment):
            selected.add(u if value else v)
        return selected

    def assignment_for_set(self, selected):
        if not set(self.forced.values()).issubset(selected):
            raise ValueError("transversal omits an anchor")
        result = []
        for u, v in self.variable_edges:
            if (u in selected) == (v in selected):
                raise ValueError("set is not a matching transversal")
            result.append(u in selected)
        return tuple(result)


def simplify_clause(vertices, model):
    """Simplify OR of vertex-selection predicates; None denotes a tautology."""
    literals = []
    for vertex in vertices:
        lit = model.literal(vertex)
        if lit[0] == "const":
            if lit[1]:
                return None
        else:
            literals.append((int(lit[0]), bool(lit[1])))
    unique = set(literals)
    for var, value in unique:
        if (var, not value) in unique:
            return None
    return tuple(sorted(unique))


def build_clauses(graph, terminals, anchors, matching):
    s, t = terminals
    a, b = anchors
    core = graph.copy()
    core.remove_nodes_from((s, t))
    M = matching_key(matching)
    covered = {v for edge in M for v in edge}
    if covered != set(core):
        raise ValueError("matching is not perfect in H - {s,t}")
    if any(not core.has_edge(u, v) for u, v in M):
        raise ValueError("matching contains a non-edge")
    if core.has_edge(a, b):
        raise ValueError("Case-C core contains ab")
    model = OrientationModel(M, anchors)
    mate = mate_map(M)
    clauses = []

    # The terminal clauses prevent the mates of a,b from copying signatures {a},{b}.
    for name, anchor in (("terminal_a", a), ("terminal_b", b)):
        anchor_mate = mate[anchor]
        other = sorted(set(graph.neighbors(anchor_mate)) - {anchor})
        if len(other) != 2:
            raise ValueError("terminal-mate vertex does not have two other neighbours")
        literals = simplify_clause(other, model)
        if literals is not None:
            clauses.append({
                "id": name, "type": name, "vertices": other,
                "literals": [list(x) for x in literals],
            })

    # For each possible outside pair x,y on an M-alternating square,
    # require x OR y OR their two third neighbours to be selected.
    matching_edges = set(M)
    seen = set()
    for x, y in itertools.combinations(sorted(core), 2):
        if x in anchors or y in anchors:
            continue
        common = sorted(set(core.neighbors(x)) & set(core.neighbors(y)))
        for u, v in itertools.combinations(common, 2):
            if (tuple(sorted((x, u))) in matching_edges
                    and tuple(sorted((y, v))) in matching_edges):
                pass
            elif (tuple(sorted((x, v))) in matching_edges
                    and tuple(sorted((y, u))) in matching_edges):
                u, v = v, u
            else:
                continue
            px = set(core.neighbors(x)) - {u, v}
            py = set(core.neighbors(y)) - {u, v}
            if len(px) != 1 or len(py) != 1:
                raise ValueError("alternating-square outside vertex has no unique third neighbour")
            px, py = next(iter(px)), next(iter(py))
            key = (tuple(sorted((x, y))), tuple(sorted((u, v))))
            if key in seen:
                continue
            seen.add(key)
            raw = [x, y, px, py]
            literals = simplify_clause(raw, model)
            if literals is not None:
                cycle = sorted((x, y, u, v))
                clauses.append({
                    "id": f"c4:{','.join(map(str, cycle))}:outside={x},{y}",
                    "type": "c4", "vertices": raw,
                    "outside_pair": [x, y], "cycle_vertices": cycle,
                    "third_neighbours": [px, py],
                    "literals": [list(z) for z in literals],
                })
    return core, model, clauses


def clause_holds(literals, assignment):
    return any(assignment[int(var)] == bool(value) for var, value in literals)


def satisfying_assignments(clauses, variable_count):
    return [
        bits for bits in itertools.product((False, True), repeat=variable_count)
        if all(clause_holds(c["literals"], bits) for c in clauses)
    ]


def all_muses(clauses, variable_count):
    """Enumerate all inclusion-minimal unsatisfiable subsets, not just one core."""
    if len(clauses) > 20:
        raise ValueError("all-MUS enumeration is capped at 20 clauses")
    assignments = list(itertools.product((False, True), repeat=variable_count))
    full = (1 << len(assignments)) - 1
    falsified = []
    for clause in clauses:
        mask = 0
        for i, bits in enumerate(assignments):
            if not clause_holds(clause["literals"], bits):
                mask |= 1 << i
        falsified.append(mask)
    muses = []
    for size in range(1, len(clauses) + 1):
        for indices in itertools.combinations(range(len(clauses)), size):
            covered = 0
            for i in indices:
                covered |= falsified[i]
            if covered != full:
                continue
            if all(
                __import__("functools").reduce(
                    int.__or__, (falsified[j] for j in indices if j != i), 0
                ) != full
                for i in indices
            ):
                muses.append(list(indices))
    return muses


def active_vertices(clause, model):
    literals = {tuple(x) for x in clause["literals"]}
    return [
        v for v in clause["vertices"]
        if model.literal(v)[0] != "const" and tuple(model.literal(v)) in literals
    ]


def analyse_matching(graph, terminals, anchors, matching, stored=None):
    M = matching_key(matching)
    core, model, clauses = build_clauses(graph, terminals, anchors, M)
    formula_sat = satisfying_assignments(clauses, len(model.variable_edges))
    direct_sat = []
    for bits in itertools.product((False, True), repeat=len(model.variable_edges)):
        if is_ld_set(graph, model.selected_set(bits)):
            direct_sat.append(bits)
    if set(formula_sat) != set(direct_sat):
        raise AssertionError("Lemma 2.1 clause formula disagrees with direct LD checking")
    if stored is not None:
        if len(direct_sat) != int(stored["baseline_ld_orientations"]):
            raise AssertionError("input baseline LD count disagrees with direct check")
        if bool(direct_sat) != (stored["status"] == "baseline_success"):
            raise AssertionError("input baseline status disagrees with direct check")

    base = {
        "matching_index": stored.get("matching_index") if stored else None,
        "matching": [list(e) for e in M],
        "free_variable_edges": [list(e) for e in model.variable_edges],
        "orientation_assignments_checked": 2 ** len(model.variable_edges),
        "baseline_ld_orientations": len(direct_sat),
        "criterion_clause_count": len(clauses),
        "criterion_clause_counts": dict(Counter(c["type"] for c in clauses)),
        "criterion_clauses": clauses,
    }
    if direct_sat:
        return {**base, "status": "baseline_success"}

    muses = all_muses(clauses, len(model.variable_edges))
    if not muses:
        raise AssertionError("unsatisfiable formula has no minimal unsatisfiable core")
    a, b = anchors
    mate = mate_map(M)
    ta = next((c for c in clauses if c["type"] == "terminal_a"), None)
    tb = next((c for c in clauses if c["type"] == "terminal_b"), None)
    if ta is None or tb is None:
        raise AssertionError("every observed baseline failure must retain both terminal clauses")
    terminal_sat = bool(satisfying_assignments([ta, tb], len(model.variable_edges)))
    c4_clauses = [c for c in clauses if c["type"] == "c4"]
    if not satisfying_assignments(c4_clauses, len(model.variable_edges)):
        raise AssertionError("C4 clauses alone unexpectedly form an obstruction")
    if not satisfying_assignments([c for c in clauses if c["type"] != "terminal_a"], len(model.variable_edges)):
        raise AssertionError("terminal_a is not necessary to the obstruction")
    if not satisfying_assignments([c for c in clauses if c["type"] != "terminal_b"], len(model.variable_edges)):
        raise AssertionError("terminal_b is not necessary to the obstruction")

    a_prime, b_prime = mate[a], mate[b]
    adjacent = graph.has_edge(a_prime, b_prime)
    third_a = third_b = blocker = None
    if adjacent:
        xa = set(graph.neighbors(a_prime)) - {a, b_prime}
        yb = set(graph.neighbors(b_prime)) - {b, a_prime}
        if len(xa) != 1 or len(yb) != 1:
            raise AssertionError("adjacent anchor mates must have unique third neighbours")
        third_a, third_b = next(iter(xa)), next(iter(yb))
        candidate = tuple(sorted((third_a, third_b)))
        if candidate in set(M):
            blocker = candidate

    muses_out = []
    for indices in muses:
        selected = [clauses[i] for i in indices]
        muses_out.append({
            "clause_indices": indices,
            "clause_ids": [c["id"] for c in selected],
            "size": len(selected),
            "type_counts": dict(Counter(c["type"] for c in selected)),
        })

    if not terminal_sat:
        aa, bb = active_vertices(ta, model), active_vertices(tb, model)
        if blocker is None or len(aa) != 1 or len(bb) != 1:
            raise AssertionError("terminal-only failure is not the expected blocker-edge obstruction")
        if tuple(sorted((aa[0], bb[0]))) != blocker:
            raise AssertionError("terminal clauses do not force both endpoints of blocker edge")
        if any(x["size"] != 2 or x["type_counts"] != {"terminal_a": 1, "terminal_b": 1}
               for x in muses_out):
            raise AssertionError("unexpected MUS form for blocker-edge obstruction")
        classification = "adjacent_anchor_mates_third_neighbours_matched"
        structural = {
            "a_prime": a_prime, "b_prime": b_prime,
            "third_neighbour_of_a_prime": third_a,
            "third_neighbour_of_b_prime": third_b,
            "terminal_conflict_matching_edge": list(blocker),
            "terminal_a_forced_selected_vertex": aa[0],
            "terminal_b_forced_selected_vertex": bb[0],
        }
        support_named = {
            "anchor_a": tuple(sorted((a, a_prime))),
            "anchor_b": tuple(sorted((b, b_prime))),
            "terminal_conflict": tuple(blocker),
        }
    elif adjacent:
        aa, bb = active_vertices(ta, model), active_vertices(tb, model)
        if len(aa) != 1 or len(bb) != 1 or tuple(sorted((aa[0], bb[0]))) in set(M):
            raise AssertionError("adjacent-mates C4 obstruction has unexpected terminal clauses")
        expected = {
            (ta["literals"][0][0], not ta["literals"][0][1]),
            (tb["literals"][0][0], not tb["literals"][0][1]),
        }
        sides = []
        for mus in muses_out:
            selected = [clauses[i] for i in mus["clause_indices"]]
            squares = [c for c in selected if c["type"] == "c4"]
            if mus["size"] != 3 or len(squares) != 1:
                raise AssertionError("terminal-rooted square MUS must contain T_a,T_b and one C4")
            c4 = squares[0]
            if {tuple(z) for z in c4["literals"]} != expected:
                raise AssertionError("C4 clause is not the complement of the terminal unit clauses")
            if {mate[v] for v in c4["vertices"]} != {a, b, aa[0], bb[0]}:
                raise AssertionError("C4 clause vertices are not mates of anchors and terminal-forced vertices")
            x_prime, y_prime = mate[aa[0]], mate[bb[0]]
            cv = set(c4["cycle_vertices"])
            if cv == {a, a_prime, aa[0], x_prime}:
                sides.append("a-side")
            elif cv == {b, b_prime, bb[0], y_prime}:
                sides.append("b-side")
            else:
                raise AssertionError("C4 is not a terminal-rooted alternating square")
        classification = "adjacent_anchor_mates_third_neighbours_not_matched_c4_obstruction"
        structural = {
            "a_prime": a_prime, "b_prime": b_prime,
            "third_neighbour_of_a_prime": third_a,
            "third_neighbour_of_b_prime": third_b,
            "terminal_a_forced_selected_vertex": aa[0],
            "terminal_b_forced_selected_vertex": bb[0],
            "terminal_rooted_square_sides": sides,
        }
        support_named = {
            "anchor_a": tuple(sorted((a, a_prime))),
            "anchor_b": tuple(sorted((b, b_prime))),
            "terminal_a_variable": tuple(sorted((aa[0], mate[aa[0]]))),
            "terminal_b_variable": tuple(sorted((bb[0], mate[bb[0]]))),
        }
    else:
        if len(ta["literals"]) != 2 or len(tb["literals"]) != 2 or len(muses_out) != 1:
            raise AssertionError("nonadjacent-mates obstruction has unexpected terminal clauses/MUS count")
        core_indices = muses_out[0]["clause_indices"]
        mus = [clauses[i] for i in core_indices]
        c4s = [c for c in mus if c["type"] == "c4"]
        variables = sorted({int(var) for c in mus for var, _ in c["literals"]})
        if len(mus) != 4 or len(c4s) != 2 or len(variables) != 2:
            raise AssertionError("two-square core must have two binary terminal and two binary C4 clauses")
        observed = {tuple(sorted((int(v), bool(b)) for v, b in c["literals"])) for c in mus}
        expected = {
            ((variables[0], False), (variables[1], False)),
            ((variables[0], False), (variables[1], True)),
            ((variables[0], True), (variables[1], False)),
            ((variables[0], True), (variables[1], True)),
        }
        if observed != expected:
            raise AssertionError("four clauses are not all sign patterns on the same two variables")
        classification = "nonadjacent_anchor_mates_two_c4_clause_obstruction"
        structural = {
            "a_prime": a_prime, "b_prime": b_prime,
            "two_free_variable_edges": [model.variable_edges[i] for i in variables],
            "four_binary_clause_sign_patterns_cover_all_assignments": True,
        }
        support_named = {
            "anchor_a": tuple(sorted((a, a_prime))),
            "anchor_b": tuple(sorted((b, b_prime))),
            "terminal_variable_1": tuple(sorted(model.variable_edges[variables[0]])),
            "terminal_variable_2": tuple(sorted(model.variable_edges[variables[1]])),
        }

    # The support includes anchor matching edges and every matching edge
    # containing a raw vertex of every clause in every MUS.
    support_vertices = {a, b}
    for mus in muses_out:
        for clause_index in mus["clause_indices"]:
            support_vertices.update(clauses[clause_index]["vertices"])
    support_edges = {
        tuple(sorted((v, mate[v]))) for v in support_vertices
    }
    if set(support_named.values()) != support_edges:
        raise AssertionError("classified support edges disagree with raw MUS support")

    if not all(
        x["type_counts"].get("terminal_a") == 1 and x["type_counts"].get("terminal_b") == 1
        for x in muses_out
    ):
        raise AssertionError("a minimal unsatisfiable core omits a terminal clause")

    # Every stored shortest-repair certificate is checked as a matching
    # transversal and directly as an LD-set of the original H.
    c4_mus_vertices = {
        v for mus in muses_out for i in mus["clause_indices"]
        if clauses[i]["type"] == "c4" for v in clauses[i]["vertices"]
    }
    repairs = []
    for sw in (stored or {}).get("shortest_successful_switches", []):
        switched = matching_key(sw["switched_matching"])
        _, new_model, new_clauses = build_clauses(graph, terminals, anchors, switched)
        D = set(int(v) for v in sw["locating_dominating_witness"])
        if len(D) != len(switched) or not set(anchors).issubset(D):
            raise AssertionError("repair witness has wrong size or omits an anchor")
        if any((u in D) + (v in D) != 1 for u, v in switched):
            raise AssertionError("repair witness is not a transversal")
        if not is_ld_set(graph, D):
            raise AssertionError("stored repair witness is not an LD-set of H")
        bits = new_model.assignment_for_set(D)
        if not all(clause_holds(c["literals"], bits) for c in new_clauses):
            raise AssertionError("repair witness fails reconstructed criterion")
        removed = {tuple(sorted(e)) for e in sw["matching_edges_removed"]}
        cycle_vertices = set(sw["cycle_vertices"])
        support_removed = sorted(removed & support_edges)
        if not support_removed:
            raise AssertionError("successful repair avoids every matching edge in the MUS support")
        support_pattern = [
            name for name, edge in support_named.items() if edge in removed
        ]
        hit_a = support_named["anchor_a"] in removed
        hit_b = support_named["anchor_b"] in removed
        hit_blocker = support_named.get("terminal_conflict") in removed
        hit_c4 = bool(cycle_vertices & c4_mus_vertices)
        repairs.append({
            "cycle_length": int(sw["cycle_length"]),
            "matching_edges_replaced": int(sw["matching_edges_replaced"]),
            "cycle_vertices": sorted(cycle_vertices),
            "matching_edges_removed": [list(e) for e in sorted(removed)],
            "matching_edges_added": sw["nonmatching_edges_added"],
            "locating_dominating_witness": sorted(D),
            "witness_directly_verified": True,
            "touches_obstruction_support": True,
            "mus_support_matching_edges": [list(e) for e in sorted(support_edges)],
            "matching_edges_removed_from_mus_support": [list(e) for e in support_removed],
            "support_edge_switch_pattern": support_pattern,
            "switches_anchor_a_matching_edge": hit_a,
            "switches_anchor_b_matching_edge": hit_b,
            "switches_terminal_conflict_edge": hit_blocker,
            "intersects_mus_c4_vertices": hit_c4,
        })

    return {
        **base, "status": "baseline_failure",
        "classification": classification,
        "terminal_clauses_jointly_satisfiable": terminal_sat,
        "c4_clauses_satisfiable_without_terminal_clauses": True,
        "muses": muses_out,
        "mus_support_matching_edges": [list(e) for e in sorted(support_edges)],
        "structural_certificate": structural,
        "shortest_repair_certificates": repairs,
    }


def analyse_graph_record(record):
    graph = nx.from_graph6_bytes(str(record["graph6"]).encode("ascii"))
    if graph.number_of_nodes() != int(record["order"]):
        raise ValueError("graph6 order does not match record")
    terminals = tuple(int(v) for v in record["terminals"])
    anchors = tuple(int(v) for v in record["terminal_neighbours"])
    analyses = [
        analyse_matching(graph, terminals, anchors, item["matching"], item)
        for item in record["matching_results"]
    ]
    failures = [x for x in analyses if x["status"] == "baseline_failure"]
    return {
        "record_type": "case_c_terminal_obstruction_graph",
        "order": int(record["order"]), "graph6": record["graph6"],
        "perfect_matchings_analysed": len(analyses),
        "baseline_successes": len(analyses) - len(failures),
        "baseline_failures": len(failures),
        "obstruction_class_counts": dict(Counter(x["classification"] for x in failures)),
        "failures": failures,
    }


def build_summary(graph_results):
    failures = [f for g in graph_results for f in g["failures"]]
    repairs = [r for f in failures for r in f["shortest_repair_certificates"]]
    classes = Counter(f["classification"] for f in failures)
    mus_size = Counter(m["size"] for f in failures for m in f["muses"])
    mus_pattern = Counter(
        tuple(sorted(m["type_counts"].items()))
        for f in failures for m in f["muses"]
    )
    mus_per_matching = Counter(len(f["muses"]) for f in failures)
    class2 = "adjacent_anchor_mates_third_neighbours_not_matched_c4_obstruction"
    side_mus = Counter(
        side for f in failures if f["classification"] == class2
        for side in f["structural_certificate"]["terminal_rooted_square_sides"]
    )
    side_per_matching = Counter(
        "+".join(sorted(set(f["structural_certificate"]["terminal_rooted_square_sides"])))
        for f in failures if f["classification"] == class2
    )
    repair_by_class = Counter()
    lengths = defaultdict(Counter)
    support_counts = Counter()
    support_patterns = defaultdict(Counter)
    support_cardinalities = defaultdict(Counter)
    for f in failures:
        kind = f["classification"]
        for r in f["shortest_repair_certificates"]:
            repair_by_class[kind] += 1
            lengths[kind][str(r["cycle_length"])] += 1
            pattern = "+".join(r["support_edge_switch_pattern"])
            support_patterns[kind][pattern] += 1
            support_cardinalities[kind][str(len(r["support_edge_switch_pattern"]))] += 1
            for key in ("switches_anchor_a_matching_edge", "switches_anchor_b_matching_edge",
                        "switches_terminal_conflict_edge", "intersects_mus_c4_vertices"):
                support_counts[(kind, key)] += int(r[key])
    by_order = defaultdict(list)
    for g in graph_results:
        by_order[str(g["order"])].append(g)
    per_order = {}
    for order, items in sorted(by_order.items(), key=lambda p: int(p[0])):
        fs = [f for item in items for f in item["failures"]]
        per_order[order] = {
            "graphs": len(items),
            "perfect_matchings_analysed": sum(x["perfect_matchings_analysed"] for x in items),
            "baseline_successes": sum(x["baseline_successes"] for x in items),
            "baseline_failures": len(fs),
            "obstruction_classes": dict(Counter(f["classification"] for f in fs)),
        }
    return {
        "record_type": "case_c_terminal_obstruction_summary",
        "graphs_analysed": len(graph_results),
        "perfect_matchings_analysed": sum(g["perfect_matchings_analysed"] for g in graph_results),
        "baseline_successes": sum(g["baseline_successes"] for g in graph_results),
        "baseline_failures": len(failures),
        "exact_criterion_validation": {
            "every_anchored_orientation_checked_directly": True,
            "formula_satisfying_assignments_equal_direct_H_LD_assignments": True,
            "matching_results_checked": sum(g["perfect_matchings_analysed"] for g in graph_results),
        },
        "obstruction_classes": {
            "adjacent_anchor_mates_third_neighbours_matched": classes.get("adjacent_anchor_mates_third_neighbours_matched", 0),
            "adjacent_anchor_mates_third_neighbours_not_matched_c4_obstruction": classes.get(class2, 0),
            "nonadjacent_anchor_mates_two_c4_clause_obstruction": classes.get("nonadjacent_anchor_mates_two_c4_clause_obstruction", 0),
        },
        "terminal_rooted_square_obstructions": {
            "square_mus_count_by_side": dict(side_mus),
            "failing_matching_count_by_square_side_pattern": dict(side_per_matching),
        },
        "minimal_unsatisfiable_cores": {
            "minimal_core_count_by_size": dict(sorted(mus_size.items())),
            "minimal_core_count_by_constraint_pattern": {
                "+".join(f"{kind}x{count}" for kind, count in pattern): total
                for pattern, total in mus_pattern.items()
            },
            "number_of_minimal_cores_per_failing_matching": dict(sorted(mus_per_matching.items())),
        },
        "shortest_repair_certificates": {
            "certificates_in_input": len(repairs),
            "by_obstruction_class": dict(repair_by_class),
            "cycle_length_histograms_by_class": {
                kind: dict(sorted(hist.items(), key=lambda p: int(p[0])))
                for kind, hist in lengths.items()
            },
            "all_certificates_touch_the_classified_obstruction_support": all(
                r["touches_obstruction_support"] for r in repairs
            ),
            "support_intersections_by_class": {
                f"{kind}:{key}": count for (kind, key), count in support_counts.items()
            },
            "support_edge_switch_pattern_histograms_by_class": {
                kind: dict(sorted(hist.items())) for kind, hist in support_patterns.items()
            },
            "support_edge_switch_cardinality_histograms_by_class": {
                kind: dict(sorted(hist.items(), key=lambda item: int(item[0])))
                for kind, hist in support_cardinalities.items()
            },
        },
        "per_order": per_order,
        "interpretation": {
            "class_1": "The two terminal clauses alone force opposite endpoints of a single matching edge: a'=m(a), b'=m(b) are adjacent, and their third neighbours are paired by M.",
            "class_2": "The terminal clauses force selected vertices x,y. A terminal-rooted alternating square on the a-side or b-side contributes the complementary clause, so the three-clause core is X, Y, not-X-or-not-Y.",
            "class_3": "The unique minimal core consists of two binary terminal clauses and two binary C4 clauses; these are all four sign patterns on two Boolean variables.",
            "scope": "The classification is exhaustive for the 756 baseline-failing matchings among the 2,410 matchings of the 160 recovery graphs. It is finite evidence, not an arbitrary-order theorem.",
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--limit-graphs", type=int, default=None)
    args = parser.parse_args()
    rows = [json.loads(line) for line in args.input.read_text(encoding="utf-8").splitlines() if line.strip()]
    records = [r for r in rows if r.get("record_type") == "case_c_all_starting_matchings_graph"]
    if not records:
        raise ValueError("input has no all-starting-matchings graph records")
    if args.limit_graphs is not None:
        if args.limit_graphs < 1:
            parser.error("--limit-graphs must be positive")
        records = records[:args.limit_graphs]
    results, seen = [], set()
    for record in records:
        graph6 = str(record["graph6"])
        if graph6 in seen:
            raise ValueError(f"duplicate graph6 record: {graph6}")
        seen.add(graph6)
        result = analyse_graph_record(record)
        results.append(result)
        print(json.dumps(result, sort_keys=True))
    print(json.dumps(build_summary(results), sort_keys=True))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Produce 2-SAT contradiction-cycle certificates for Case-C MUSes.

For every MUS emitted by case_c_all_matchings_mus_audit.py, this script checks
whether every clause has width one or two. If so, it builds the full 2-SAT
implication graph, including terminal clauses, and searches for a variable x
such that x reaches not-x and not-x reaches x.

For a minimal unsatisfiable 2-CNF, the union of the clauses on these two paths
must contain every clause of the MUS. The program checks this explicitly.
Nonbinary MUSes and incomplete certificates are reported, never assumed away.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict, deque
from pathlib import Path
from typing import Any, Iterable

Literal = tuple[int, bool]


def parse_literal(raw: Iterable[Any]) -> Literal:
    values = list(raw)
    if len(values) != 2:
        raise ValueError(f"literal must have two entries: {values!r}")
    variable, positive = values
    if isinstance(variable, bool) or not isinstance(variable, int) or variable < 0:
        raise ValueError(f"literal variable must be a nonnegative integer: {values!r}")
    if not isinstance(positive, bool):
        raise ValueError(f"literal polarity must be Boolean: {values!r}")
    return variable, positive


def negate(literal: Literal) -> Literal:
    variable, positive = literal
    return variable, not positive


def literal_text(literal: Literal) -> str:
    variable, positive = literal
    return f"x{variable}" if positive else f"¬x{variable}"


def shortest_path(
    adjacency: dict[Literal, list[tuple[Literal, str]]],
    start: Literal,
    goal: Literal,
) -> dict[str, Any] | None:
    """Return a deterministic shortest directed path, retaining clause IDs."""
    queue = deque([start])
    parent: dict[Literal, tuple[Literal, str] | None] = {start: None}

    while queue:
        current = queue.popleft()
        if current == goal:
            break
        for nxt, clause_id in sorted(
            adjacency.get(current, []),
            key=lambda item: (item[0][0], item[0][1], item[1]),
        ):
            if nxt in parent:
                continue
            parent[nxt] = (current, clause_id)
            queue.append(nxt)

    if goal not in parent:
        return None

    literals = [goal]
    clause_ids: list[str] = []
    current = goal
    while current != start:
        predecessor = parent[current]
        if predecessor is None:
            raise AssertionError("path reconstruction failed")
        previous, clause_id = predecessor
        literals.append(previous)
        clause_ids.append(clause_id)
        current = previous

    literals.reverse()
    clause_ids.reverse()
    return {"literals": literals, "clause_ids": clause_ids}


def analyse_mus(
    mus: dict[str, Any],
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Check a MUS and return a full 2-SAT contradictory-SCC certificate."""
    metadata = metadata or {}
    clauses = mus.get("clauses", [])
    anomalies: list[str] = []
    clause_ids = [str(c.get("id", f"clause_{i}")) for i, c in enumerate(clauses)]

    output: dict[str, Any] = {
        "record_type": "case_c_mus_2sat_certificate",
        **metadata,
        "mus_index": metadata.get("mus_index"),
        "mus_size": mus.get("size", len(clauses)),
        "clause_ids": clause_ids,
        "clause_type_counts": dict(sorted(Counter(
            str(c.get("type", "<missing>")) for c in clauses
        ).items())),
    }

    if len(set(clause_ids)) != len(clause_ids):
        anomalies.append("clause IDs are not unique")

    parsed: list[list[Literal]] = []
    invalid_clauses = []
    for clause_id, clause in zip(clause_ids, clauses):
        try:
            parsed.append([parse_literal(x) for x in clause.get("literals", [])])
        except (TypeError, ValueError) as exc:
            parsed.append([])
            invalid_clauses.append({"clause_id": clause_id, "error": str(exc)})

    if invalid_clauses:
        output.update({
            "status": "invalid_literal_encoding",
            "all_clauses_binary_or_unit": False,
            "contradiction_certificate_found": False,
            "certificate_complete": False,
            "invalid_clauses": invalid_clauses,
            "anomalies": anomalies + ["one or more clauses have invalid literal encodings"],
        })
        return output

    width_histogram = Counter(str(len(row)) for row in parsed)
    non_2sat = [
        {"clause_id": clause_ids[i], "width": len(row),
         "literals": [list(x) for x in row]}
        for i, row in enumerate(parsed) if len(row) not in (1, 2)
    ]
    all_binary_or_unit = not non_2sat
    output["clause_width_histogram"] = dict(sorted(
        width_histogram.items(), key=lambda item: int(item[0])
    ))
    output["all_clauses_binary_or_unit"] = all_binary_or_unit
    output["non_2sat_clauses"] = non_2sat

    adjacency: dict[Literal, list[tuple[Literal, str]]] = defaultdict(list)
    implication_edges = []
    variables = sorted({var for row in parsed for var, _ in row})

    for clause_id, literals in zip(clause_ids, parsed):
        if len(literals) == 1:
            # Unit clause l is the implication not-l -> l.
            source, target = negate(literals[0]), literals[0]
            adjacency[source].append((target, clause_id))
            implication_edges.append({
                "from": list(source), "to": list(target),
                "from_text": literal_text(source), "to_text": literal_text(target),
                "clause_id": clause_id, "source_clause_width": 1,
            })
        elif len(literals) == 2:
            first, second = literals
            for source, target in (
                (negate(first), second),
                (negate(second), first),
            ):
                adjacency[source].append((target, clause_id))
                implication_edges.append({
                    "from": list(source), "to": list(target),
                    "from_text": literal_text(source), "to_text": literal_text(target),
                    "clause_id": clause_id, "source_clause_width": 2,
                })

    output["implication_edges"] = implication_edges
    output["variables"] = variables

    candidates = []
    for variable in variables:
        positive = (variable, True)
        negative = (variable, False)
        forward = shortest_path(adjacency, positive, negative)
        backward = shortest_path(adjacency, negative, positive)
        if forward is not None and backward is not None:
            candidates.append({
                "variable": variable,
                "positive_to_negative": forward,
                "negative_to_positive": backward,
                "total_path_edges": (
                    len(forward["clause_ids"]) + len(backward["clause_ids"])
                ),
            })

    candidates.sort(key=lambda item: (
        item["total_path_edges"], item["variable"]
    ))
    selected = candidates[0] if candidates else None

    all_clause_id_set = set(clause_ids)
    if selected is not None:
        used_ids = (
            selected["positive_to_negative"]["clause_ids"]
            + selected["negative_to_positive"]["clause_ids"]
        )
        used_clause_set = set(used_ids)
        covered = used_clause_set == all_clause_id_set
        output.update({
            "contradiction_variable": selected["variable"],
            "positive_literal": f"x{selected['variable']}",
            "negative_literal": f"¬x{selected['variable']}",
            "positive_to_negative_path": {
                "literals": [list(x) for x in selected["positive_to_negative"]["literals"]],
                "literal_text": [
                    literal_text(x) for x in selected["positive_to_negative"]["literals"]
                ],
                "clause_ids": selected["positive_to_negative"]["clause_ids"],
            },
            "negative_to_positive_path": {
                "literals": [list(x) for x in selected["negative_to_positive"]["literals"]],
                "literal_text": [
                    literal_text(x) for x in selected["negative_to_positive"]["literals"]
                ],
                "clause_ids": selected["negative_to_positive"]["clause_ids"],
            },
            "clauses_used_by_both_paths": sorted(used_clause_set),
            "clauses_not_used_by_selected_paths": sorted(all_clause_id_set - used_clause_set),
            "all_mus_clauses_used_by_selected_paths": covered,
            "all_clause_paths_candidates": [
                {
                    "variable": candidate["variable"],
                    "positive_to_negative_clause_ids":
                        candidate["positive_to_negative"]["clause_ids"],
                    "negative_to_positive_clause_ids":
                        candidate["negative_to_positive"]["clause_ids"],
                    "total_path_edges": candidate["total_path_edges"],
                }
                for candidate in candidates
            ],
        })
    else:
        covered = False
        output.update({
            "contradiction_variable": None,
            "positive_literal": None,
            "negative_literal": None,
            "positive_to_negative_path": None,
            "negative_to_positive_path": None,
            "clauses_used_by_both_paths": [],
            "clauses_not_used_by_selected_paths": clause_ids,
            "all_mus_clauses_used_by_selected_paths": False,
            "all_clause_paths_candidates": [],
        })

    if not all_binary_or_unit:
        anomalies.append("MUS contains clauses wider than two literals")
    if selected is None:
        anomalies.append("no variable has mutually reachable complementary literals")
    elif not covered:
        anomalies.append("selected contradictory paths do not cover every MUS clause")

    # If every clause is 2-CNF, the SCC theorem guarantees a contradiction pair.
    # If the input is also a genuine MUS, minimality guarantees full clause coverage.
    valid = all_binary_or_unit and selected is not None and covered
    output["contradiction_certificate_found"] = selected is not None
    output["certificate_complete"] = valid
    output["status"] = (
        "valid_minimal_2sat_certificate"
        if valid else
        "non_2sat_mus" if not all_binary_or_unit else
        "no_contradictory_scc" if selected is None else
        "contradiction_found_but_clause_coverage_incomplete"
    )
    output["anomalies"] = anomalies
    return output


def iter_mus_records(path: Path):
    """Yield MUSes from generic all-matchings or terminal-obstruction JSONL."""
    with path.open("r", encoding="utf-8") as stream:
        for line_number, raw in enumerate(stream, 1):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc

            if not isinstance(record, dict):
                continue

            record_type = record.get("record_type")
            if record_type == "case_c_all_matchings_mus_graph":
                graph_metadata = {
                    "source_format": record_type,
                    "order": record.get("order"),
                    "graph6": record.get("graph6"),
                    "terminals": record.get("terminals"),
                    "anchors": record.get("terminal_neighbours"),
                }
                for matching_result in record.get("matching_results", []):
                    matching_metadata = {
                        **graph_metadata,
                        "matching_index": matching_result.get("matching_index"),
                        "matching": matching_result.get("matching"),
                        "anchor_mates": matching_result.get("anchor_mates"),
                    }
                    for mus_index, mus in enumerate(matching_result.get("muses", [])):
                        yield matching_metadata | {"mus_index": mus_index}, mus

            elif record_type == "case_c_terminal_obstruction_graph":
                # The earlier classifier stores the full criterion clause list
                # once per failed matching and gives each MUS as clause indices.
                graph_metadata = {
                    "source_format": record_type,
                    "order": record.get("order"),
                    "graph6": record.get("graph6"),
                }
                for failure_index, failure in enumerate(record.get("failures", [])):
                    all_clauses = failure.get("criterion_clauses", [])
                    matching_metadata = {
                        **graph_metadata,
                        "failure_index": failure_index,
                        "matching_index": failure.get("matching_index"),
                        "matching": failure.get("matching"),
                        "anchor_mates": failure.get("anchor_mates"),
                    }
                    for mus_index, mus_profile in enumerate(failure.get("muses", [])):
                        indices = mus_profile.get("clause_indices")
                        if not isinstance(indices, list):
                            raise ValueError(
                                f"{path}:{line_number}: legacy MUS has no clause_indices"
                            )
                        if any(
                            isinstance(index, bool)
                            or not isinstance(index, int)
                            or index < 0
                            or index >= len(all_clauses)
                            for index in indices
                        ):
                            raise ValueError(
                                f"{path}:{line_number}: legacy MUS clause index is out of range"
                            )
                        selected_clauses = [all_clauses[index] for index in indices]
                        reconstructed = {
                            "size": mus_profile.get("size", len(indices)),
                            "clause_ids": mus_profile.get(
                                "clause_ids",
                                [clause.get("id") for clause in selected_clauses],
                            ),
                            "clauses": selected_clauses,
                        }
                        yield matching_metadata | {"mus_index": mus_index}, reconstructed


def build_summary(records: list[dict[str, Any]], input_files: list[str]) -> dict[str, Any]:
    """Aggregate binary-MUS and contradiction-certificate results."""
    status_counts = Counter(str(r.get("status")) for r in records)
    width_counts = Counter()
    for record in records:
        width_counts.update(record.get("clause_width_histogram", {}))

    path_pair_lengths = Counter()
    for record in records:
        if record.get("certificate_complete"):
            forward = record["positive_to_negative_path"]["clause_ids"]
            backward = record["negative_to_positive_path"]["clause_ids"]
            length = len(forward) + len(backward)
            path_pair_lengths[str(length)] += 1

    anomalies = Counter(
        anomaly for record in records for anomaly in record.get("anomalies", [])
    )
    complete = sum(bool(r.get("certificate_complete")) for r in records)
    return {
        "record_type": "case_c_mus_2sat_certificate_summary",
        "input_files": input_files,
        "muses_analysed": len(records),
        "valid_minimal_2sat_certificates": complete,
        "muses_without_valid_minimal_2sat_certificate": len(records) - complete,
        "clause_width_histogram": dict(sorted(
            width_counts.items(), key=lambda item: int(item[0])
        )),
        "contradiction_path_pair_total_edge_histogram": dict(sorted(
            path_pair_lengths.items(), key=lambda item: int(item[0])
        )),
        "status_histogram": dict(sorted(status_counts.items())),
        "anomaly_histogram": dict(sorted(anomalies.items())),
        "scope": (
            "Each stored MUS is checked independently. Unit clauses are encoded "
            "as not-l -> l; binary clauses l1 OR l2 contribute not-l1 -> l2 and "
            "not-l2 -> l1. A valid certificate gives paths x -> not-x and "
            "not-x -> x whose combined clause IDs cover every clause of the MUS. "
            "Nonbinary clauses and incomplete coverage are reported, not assumed away."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", nargs="+", required=True, type=Path)
    parser.add_argument("--limit-muses", type=int, default=None)
    args = parser.parse_args()
    if args.limit_muses is not None and args.limit_muses < 1:
        parser.error("--limit-muses must be positive")

    records: list[dict[str, Any]] = []
    for input_path in args.files:
        if not input_path.is_file():
            raise FileNotFoundError(input_path)
        for metadata, mus in iter_mus_records(input_path):
            result = analyse_mus(
                mus, metadata | {"source_file": str(input_path)}
            )
            records.append(result)
            print(json.dumps(result, sort_keys=True), flush=True)
            if args.limit_muses is not None and len(records) >= args.limit_muses:
                summary = build_summary(records, [str(p) for p in args.files])
                summary["complete_input_processed"] = False
                print(json.dumps(summary, sort_keys=True), flush=True)
                return 0

    summary = build_summary(records, [str(p) for p in args.files])
    summary["complete_input_processed"] = True
    print(json.dumps(summary, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

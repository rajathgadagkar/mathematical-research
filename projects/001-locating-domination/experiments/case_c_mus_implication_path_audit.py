#!/usr/bin/env python3
"""Audit Case-C MUSes for terminal implication-path certificates.

For a binary clause (l1 OR l2), the 2-SAT implication graph contains
(not l1 -> l2) and (not l2 -> l1). If the terminal clauses are units A and B,
a path A -> not(B), or B -> not(A), certifies a contradiction.

No path shape is assumed: nonbinary C4 clauses, missing paths, and paths that
do not use every C4 clause in the MUS are reported as anomalies.

Input: JSONL from case_c_all_matchings_mus_audit.py. Output: one JSON record
per MUS, followed by an aggregate summary record.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict, deque
from pathlib import Path
from typing import Any, Iterable

Literal = tuple[int, bool]


def _literal(raw: Iterable[Any]) -> Literal:
    """Validate a JSON literal [variable_index, positive]."""
    values = list(raw)
    if len(values) != 2:
        raise ValueError(f"literal must have two entries, got {values!r}")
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


def _find_path(
    adjacency: dict[Literal, list[tuple[Literal, str]]],
    start: Literal,
    goal: Literal,
) -> dict[str, Any] | None:
    """Return a shortest deterministic implication path."""
    if start == goal:
        return {"literals": [start], "clause_ids": []}

    queue = deque([start])
    parent: dict[Literal, tuple[Literal, str] | None] = {start: None}
    while queue:
        current = queue.popleft()
        neighbours = sorted(
            adjacency.get(current, []),
            key=lambda item: (item[0][0], item[0][1], item[1]),
        )
        for nxt, clause_id in neighbours:
            if nxt in parent:
                continue
            parent[nxt] = (current, clause_id)
            if nxt == goal:
                queue.clear()
                break
            queue.append(nxt)

    if goal not in parent:
        return None

    literals = [goal]
    clause_ids: list[str] = []
    current = goal
    while current != start:
        predecessor = parent[current]
        if predecessor is None:
            raise AssertionError("broken implication-path predecessor chain")
        previous, clause_id = predecessor
        clause_ids.append(clause_id)
        literals.append(previous)
        current = previous
    literals.reverse()
    clause_ids.reverse()
    return {"literals": literals, "clause_ids": clause_ids}


def analyse_mus(
    mus: dict[str, Any],
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Analyse a MUS without assuming that an implication path exists."""
    metadata = metadata or {}
    clauses = mus.get("clauses", [])
    terminal_a = [c for c in clauses if c.get("type") == "terminal_a"]
    terminal_b = [c for c in clauses if c.get("type") == "terminal_b"]
    c4_clauses = [c for c in clauses if c.get("type") == "c4"]
    other_types = sorted({
        str(c.get("type", "<missing>"))
        for c in clauses
        if c.get("type") not in {"terminal_a", "terminal_b", "c4"}
    })

    output: dict[str, Any] = {
        "record_type": "case_c_mus_implication_path",
        "source_file": metadata.get("source_file"),
        "order": metadata.get("order"),
        "graph6": metadata.get("graph6"),
        "terminals": metadata.get("terminals"),
        "anchors": metadata.get("anchors"),
        "matching_index": metadata.get("matching_index"),
        "matching": metadata.get("matching"),
        "anchor_mates": metadata.get("anchor_mates"),
        "mus_index": metadata.get("mus_index"),
        "mus_size": mus.get("size", len(clauses)),
        "clause_ids": list(mus.get("clause_ids", [c.get("id") for c in clauses])),
        "terminal_a_clause_count": len(terminal_a),
        "terminal_b_clause_count": len(terminal_b),
        "c4_clause_count": len(c4_clauses),
        "other_clause_types": other_types,
    }

    if len(terminal_a) != 1 or len(terminal_b) != 1:
        output.update({
            "status": "invalid_terminal_clause_multiplicity",
            "path_found": False,
            "path_certificate_valid": False,
            "anomalies": ["expected exactly one terminal_a and one terminal_b clause"],
        })
        return output

    try:
        a_literals = [_literal(x) for x in terminal_a[0].get("literals", [])]
        b_literals = [_literal(x) for x in terminal_b[0].get("literals", [])]
        c4_literal_rows = [
            [_literal(x) for x in clause.get("literals", [])]
            for clause in c4_clauses
        ]
    except (TypeError, ValueError) as exc:
        output.update({
            "status": "invalid_literal_encoding",
            "path_found": False,
            "path_certificate_valid": False,
            "anomalies": [str(exc)],
        })
        return output

    if len(a_literals) != 1 or len(b_literals) != 1:
        output.update({
            "status": "non_unit_terminal_clause",
            "terminal_a_literals": [list(x) for x in a_literals],
            "terminal_b_literals": [list(x) for x in b_literals],
            "path_found": False,
            "path_certificate_valid": False,
            "anomalies": ["both terminal clauses must be unit clauses for this path test"],
        })
        return output

    literal_a, literal_b = a_literals[0], b_literals[0]
    output["terminal_a_literal"] = list(literal_a)
    output["terminal_b_literal"] = list(literal_b)
    output["terminal_a_literal_text"] = literal_text(literal_a)
    output["terminal_b_literal_text"] = literal_text(literal_b)

    adjacency: dict[Literal, list[tuple[Literal, str]]] = defaultdict(list)
    all_c4_binary = True
    nonbinary_c4: list[dict[str, Any]] = []
    implications: list[dict[str, Any]] = []

    for clause, literals in zip(c4_clauses, c4_literal_rows):
        clause_id = str(clause.get("id", "<missing-c4-id>"))
        if len(literals) != 2:
            all_c4_binary = False
            nonbinary_c4.append({
                "clause_id": clause_id,
                "literal_count": len(literals),
                "literals": [list(x) for x in literals],
            })
            continue

        first, second = literals
        for source, target in (
            (negate(first), second),
            (negate(second), first),
        ):
            adjacency[source].append((target, clause_id))
            implications.append({
                "from": list(source),
                "to": list(target),
                "from_text": literal_text(source),
                "to_text": literal_text(target),
                "clause_id": clause_id,
            })

    candidates = []
    for direction, start, goal in (
        ("terminal_a_to_not_terminal_b", literal_a, negate(literal_b)),
        ("terminal_b_to_not_terminal_a", literal_b, negate(literal_a)),
    ):
        path = _find_path(adjacency, start, goal)
        if path is not None:
            candidates.append({
                "direction": direction,
                "literals": path["literals"],
                "clause_ids": path["clause_ids"],
            })

    candidates.sort(key=lambda p: (
        len(p["clause_ids"]),
        0 if p["direction"] == "terminal_a_to_not_terminal_b" else 1,
        tuple(p["clause_ids"]),
    ))
    selected_path = candidates[0] if candidates else None

    c4_ids = [str(c.get("id", "<missing-c4-id>")) for c in c4_clauses]
    path_clause_ids = selected_path["clause_ids"] if selected_path else []
    uses_all_c4 = (
        selected_path is not None
        and Counter(path_clause_ids) == Counter(c4_ids)
    )
    expected_clause_types = not other_types
    exact_composition = (
        len(clauses) == 2 + len(c4_clauses)
        and len(terminal_a) == 1
        and len(terminal_b) == 1
        and expected_clause_types
    )

    anomalies = []
    if not all_c4_binary:
        anomalies.append("one or more C4 clauses are not binary")
    if selected_path is None:
        anomalies.append("no terminal-to-complement implication path found")
    elif not uses_all_c4:
        anomalies.append("selected path does not use every C4 clause in the MUS exactly once")
    if not expected_clause_types:
        anomalies.append(f"unexpected MUS clause types: {other_types}")
    if not exact_composition:
        anomalies.append("MUS does not consist of exactly two terminal units and its C4 clauses")

    path_found = selected_path is not None
    valid = path_found and all_c4_binary and uses_all_c4 and exact_composition

    output.update({
        "all_c4_clauses_binary": all_c4_binary,
        "nonbinary_c4_clauses": nonbinary_c4,
        "implications": implications,
        "path_found": path_found,
        "path_certificate_valid": valid,
        "path_direction": selected_path["direction"] if selected_path else None,
        "path_literals": [list(x) for x in selected_path["literals"]] if selected_path else [],
        "path_literal_text": [literal_text(x) for x in selected_path["literals"]] if selected_path else [],
        "path_clause_ids": path_clause_ids,
        "path_length": len(path_clause_ids) if selected_path else None,
        "path_uses_all_c4_clauses": uses_all_c4,
        "all_c4_clause_ids": c4_ids,
        "all_c4_clauses_used_once": uses_all_c4,
        "all_implication_path_candidates": [
            {
                "direction": p["direction"],
                "path_literals": [list(x) for x in p["literals"]],
                "path_literal_text": [literal_text(x) for x in p["literals"]],
                "path_clause_ids": p["clause_ids"],
                "path_length": len(p["clause_ids"]),
            }
            for p in candidates
        ],
        "status": (
            "valid_implication_path"
            if valid
            else "path_found_but_not_a_complete_certificate"
            if path_found
            else "no_implication_path"
        ),
        "anomalies": anomalies,
    })
    return output


def iter_mus_records(path: Path):
    """Yield (metadata, MUS) pairs from graph-level all-matchings JSONL."""
    with path.open("r", encoding="utf-8") as stream:
        for line_number, raw in enumerate(stream, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc

            if (
                not isinstance(record, dict)
                or record.get("record_type") != "case_c_all_matchings_mus_graph"
            ):
                continue

            graph_metadata = {
                "order": record.get("order"),
                "graph6": record.get("graph6"),
                "terminals": record.get("terminals"),
                "anchors": record.get("terminal_neighbours"),
            }
            for matching_result in record.get("matching_results", []):
                metadata = {
                    **graph_metadata,
                    "matching_index": matching_result.get("matching_index"),
                    "matching": matching_result.get("matching"),
                    "anchor_mates": matching_result.get("anchor_mates"),
                }
                for mus_index, mus in enumerate(matching_result.get("muses", [])):
                    yield metadata | {"mus_index": mus_index}, mus


def build_summary(records: list[dict[str, Any]], input_files: list[str]) -> dict[str, Any]:
    """Aggregate implication-path and anomaly counts."""
    path_histogram = Counter(
        str(r["path_length"]) for r in records
        if r.get("path_certificate_valid")
    )
    c4_histogram = Counter(str(r.get("c4_clause_count", 0)) for r in records)
    paired_histogram = Counter(
        f"c4={r.get('c4_clause_count', 0)};path={r.get('path_length')}"
        for r in records if r.get("path_certificate_valid")
    )
    status_histogram = Counter(str(r.get("status")) for r in records)
    anomaly_histogram = Counter(
        anomaly for r in records for anomaly in r.get("anomalies", [])
    )
    valid_count = sum(bool(r.get("path_certificate_valid")) for r in records)

    return {
        "record_type": "case_c_mus_implication_path_summary",
        "input_files": input_files,
        "muses_analysed": len(records),
        "valid_implication_path_certificates": valid_count,
        "muses_without_valid_path_certificate": len(records) - valid_count,
        "all_c4_clauses_binary_count": sum(bool(r.get("all_c4_clauses_binary")) for r in records),
        "path_uses_all_c4_clauses_count": sum(bool(r.get("path_uses_all_c4_clauses")) for r in records),
        "path_length_histogram": dict(sorted(path_histogram.items(), key=lambda x: int(x[0]))),
        "c4_clause_count_histogram": dict(sorted(c4_histogram.items(), key=lambda x: int(x[0]))),
        "c4_count_by_path_length_histogram": dict(sorted(paired_histogram.items())),
        "status_histogram": dict(sorted(status_histogram.items())),
        "anomaly_histogram": dict(sorted(anomaly_histogram.items())),
        "scope": (
            "The program analyses MUSes stored in the supplied all-matchings JSONL. "
            "It builds the 2-SAT implication graph from binary C4 clauses and "
            "searches for a path from one terminal unit literal to the complement "
            "of the other. Nonbinary clauses, missing paths, and paths not using "
            "all C4 clauses are reported. No implication-path conjecture is assumed."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--files", nargs="+", required=True, type=Path,
        help="graph-level JSONL files from case_c_all_matchings_mus_audit.py",
    )
    parser.add_argument(
        "--limit-muses", type=int, default=None,
        help="analyse at most this many MUSes (smoke tests)",
    )
    args = parser.parse_args()
    if args.limit_muses is not None and args.limit_muses < 1:
        parser.error("--limit-muses must be positive")

    analysed: list[dict[str, Any]] = []
    for input_path in args.files:
        if not input_path.is_file():
            raise FileNotFoundError(input_path)
        for metadata, mus in iter_mus_records(input_path):
            result = analyse_mus(mus, metadata | {"source_file": str(input_path)})
            result["source_file"] = str(input_path)
            analysed.append(result)
            print(json.dumps(result, sort_keys=True), flush=True)
            if args.limit_muses is not None and len(analysed) >= args.limit_muses:
                summary = build_summary(analysed, [str(p) for p in args.files])
                summary["complete_input_processed"] = False
                print(json.dumps(summary, sort_keys=True), flush=True)
                return 0

    summary = build_summary(analysed, [str(p) for p in args.files])
    summary["complete_input_processed"] = True
    print(json.dumps(summary, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

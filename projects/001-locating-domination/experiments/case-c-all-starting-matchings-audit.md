# Case-C all-starting-matchings / one-cycle audit

## Purpose

The preceding one-cycle audit examined one deterministic failed core perfect matching for each of the 160 Case-C graphs recovered by the all-perfect-matchings search. This follow-up removes that starting-matching restriction.

For each of the 160 recovery graphs, it enumerates every perfect matching of the core \`K = H - {s,t}\` exactly once. For each matching it exhaustively checks all endpoint orientations that contain both terminal-neighbours \`a,b\`, with direct locating-dominating verification in the original graph \`H\`.

- If a matching already has an anchored LD transversal, it is recorded as a baseline success.
- For every baseline-failing matching, every simple alternating cycle relative to that matching is enumerated exactly once.
- Each cycle is flipped individually, and every anchored orientation of the resulting matching is checked directly in \`H\`.
- The audit does not stop after finding a successful cycle. It finishes the entire one-cycle neighbourhood, so an unrepaired matching is a genuine negative result for this one-cycle property.

The output includes per-matching statuses, perfect-matching counts, cycle counts and length histograms, orientation counts, and concrete shortest-repair witnesses. \`--include-cycle-details\` adds every cycle switch to the JSONL output and can make it substantially larger.

## Run

The input is the aggregate JSON produced by \`case_c_terminal_clean_all_matchings.py\`:

\`\`\`bash
.venv/bin/python -m py_compile \\
  projects/001-locating-domination/experiments/case_c_all_starting_matchings_audit.py \\
  projects/001-locating-domination/experiments/tests/test_case_c_all_starting_matchings_audit.py

.venv/bin/python -m unittest discover \\
  -s projects/001-locating-domination/experiments/tests \\
  -p 'test_*.py' -v

.venv/bin/python \\
  projects/001-locating-domination/experiments/case_c_all_starting_matchings_audit.py \\
  --input ~/graph-census-data/case-c-terminal-clean-all-matchings.json \\
  > ~/graph-census-data/case-c-all-starting-matchings.jsonl

tail -n 1 ~/graph-census-data/case-c-all-starting-matchings.jsonl \\
  | .venv/bin/python -m json.tool
\`\`\`

Progress is written to stderr, so redirecting stdout preserves a JSONL file whose final line is the aggregate summary. A smoke run on an initial subset can use \`--limit-graphs 2\`; its summary will explicitly mark \`complete_input_processed\` as false. For a more verbose audit, add \`--include-cycle-details\`.

## Regression fixture

The graph6 instance \`Q????A?WA_T?k?DG?s?M?Ao?HO?\` has 13 core perfect matchings. The regression test checks the independently established breakdown: five baseline-success matchings, eight baseline failures, all eight repaired by one cycle, 66 alternating cycles examined, 30 successful single-cycle switches, and shortest-repair lengths 10 (six matchings) and 12 (two matchings).

## Scope and interpretation

A positive full run means that, for every core perfect matching of each of the 160 recovery graphs, either the matching works directly or at least one single alternating-cycle switch produces an anchored LD transversal of \`H\`.

It does **not** test every perfect matching of the other 13,965 Case-C graphs whose first deterministic matching already worked. It does not prove an arbitrary-order result. A baseline-failing matching with no one-cycle repair would refute the all-starting-matchings one-cycle property for that matching, but would not refute the existence of some suitable matching or the general locating-domination bound.

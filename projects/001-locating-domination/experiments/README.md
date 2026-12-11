# Finite cubic-graph experiment protocol

## Goal

For each even order n, enumerate every connected simple cubic graph up to isomorphism, retain twin-free graphs, and determine the exact locating-domination number of each retained graph.

## Trusted enumeration counts

The House of Graphs catalogue reports the following counts of connected non-isomorphic cubic graphs:

| n | Number |
|---:|---:|
| 4 | 1 |
| 6 | 2 |
| 8 | 5 |
| 10 | 19 |
| 12 | 85 |
| 14 | 509 |
| 16 | 4,060 |

Source: https://houseofgraphs.org/Cubic

The count 85 at order 12 is for **all connected cubic graphs**, before the twin-free filter.

## Generator

Recommended: nauty's `geng`.

For a cubic graph of order n, use:

```bash
geng -cq -d3 -D3 n
```

- `-c`: connected graphs only
- `-q`: suppress auxiliary output
- `-d3`: minimum degree 3
- `-D3`: maximum degree 3

Because a graph on n vertices with every degree exactly 3 is 3-regular, this generates the connected cubic graphs. Capture the nauty version and the raw graph6 stream.

Validate output counts against House of Graphs before relying on the enumeration. The project's exact LD checker must independently parse every graph6 record, verify simplicity, connectedness, order and degree sequence, then test twin-freeness.

## Exact locating-domination calculation

For each candidate D subseteq V, D is locating-dominating when:
1. Every v outside D has at least one neighbour in D.
2. Distinct u,v outside D have distinct open-neighbourhood intersections with D.

The minimum |D| is gamma_LD(G).

To calculate exactly, search subsets in increasing cardinality. For reproducibility, retain at least one minimum witness for every graph and a record of why every smaller cardinality was ruled out (exhaustive subset count or a separately checkable solver certificate).

## Required output columns

- n
- graph6 encoding
- connected (must be true)
- cubic (must be true)
- open-twin-free
- closed-twin-free
- gamma_LD
- n/2 - gamma_LD
- one minimum LD-set
- number of subsets tested up to the minimum
- checker version / source hash

## Important cautions

- The generator count is not a locating-domination result.
- Do not claim a search is exhaustive unless the count matches a trusted catalogue and every output is validated.
- Do not claim an infinite family from finitely many examples.
- The 2026 paper's order-10 manual result is a useful cross-check, not a substitute for recording our own reproducible run.

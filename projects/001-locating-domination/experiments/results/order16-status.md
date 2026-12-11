# Order-16 baseline

**Status:** Completed on 2026-12-11.

## Census validation

Generated the connected non-isomorphic cubic graphs of order 16 using nauty:

```bash
geng -cq -d3 -D3 16
```

| Measurement | Result |
|---|---:|
| Expected connected cubic graph count | 4,060 |
| Graph6 records generated | 4,060 |
| Records accepted as connected cubic | 4,060 |
| Twin-free connected cubic graphs | 2,720 |
| Graphs with at least one open or closed twin type | 1,340 |

The primary checker's count matched the expected census count.

## Exact locating-domination distribution

Across all 4,060 connected cubic graphs:

| Exact gamma_LD | Number of graphs |
|---:|---:|
| 6 | 3,936 |
| 7 | 124 |

Among the 2,720 twin-free graphs:

| Exact gamma_LD | Number of graphs |
|---:|---:|
| 6 | 2,713 |
| 7 | 7 |
| 8 | 0 |

Thus no connected twin-free cubic graph of order 16 in the census is tight, where tight means gamma_LD = 16/2 = 8. The maximum in the twin-free class is 7 = 16/2 - 1, attained by exactly seven graphs.

## Independent implementation check

The independent set-based implementation using NetworkX was run against the same raw graph6 census:

```bash
.venv/bin/python projects/001-locating-domination/experiments/crosscheck_networkx.py \
  projects/001-locating-domination/experiments/results/cubic-16.g6 \
  --expected-count 4060
```

Its summary agreed with the primary checker:

- 4,060 connected cubic records, matching the expected count;
- 2,720 twin-free graphs and 1,340 graphs with twins;
- across all graphs, 3,936 have gamma_LD = 6 and 124 have gamma_LD = 7;
- among twin-free graphs, 2,713 have gamma_LD = 6 and 7 have gamma_LD = 7.

The independent checker therefore confirms the aggregate census and locating-domination distribution.

## Reproducibility artifacts

- `cubic-16.g6`: raw graph6 census.
- `cubic-16-analysis.jsonl`: primary checker's per-graph results.
- `cubic-16-summary.json`: primary checker's aggregate summary.
- `../ld_audit.py`: primary bit-mask checker.
- `../crosscheck_networkx.py`: independent set-based checker (requires NetworkX).

## Mathematical scope

This is an exhaustive finite-order result for n = 16. It does not prove the absence of tight connected twin-free cubic graphs at larger orders and does not resolve Open Problem 22 or Open Problem 23.

Across the completed censuses at orders 10, 12, 14 and 16, the maximum locating-domination number among connected twin-free cubic graphs is n/2 - 1. At order 16, exactly 7 of the 2,720 twin-free graphs attain that value. The general statement

```
gamma_LD(G) <= |V(G)|/2 - 1
```

for all connected twin-free cubic graphs of order at least 10 remains an unproved working hypothesis.

## Next analysis

The seven order-16 extremal graphs with gamma_LD = 7 are the immediate structural-analysis targets. Compare them with the extremal graphs at orders 10, 12 and 14. Investigate girth, diameter, vertex- and edge-connectivity, bridges, articulation points, cycle structure and automorphisms. Any emerging relationship is a computational conjecture until given a proof.

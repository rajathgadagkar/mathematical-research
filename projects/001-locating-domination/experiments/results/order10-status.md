# Order-10 baseline

**Status:** Completed on 2026-12-11.

## Census

Generated all connected non-isomorphic cubic graphs of order 10 with nauty:

```bash
geng -cq -d3 -D3 10
```

| Measurement | Result |
|---|---:|
| Expected connected cubic graph count | 19 |
| Graph6 records generated | 19 |
| Connected cubic records accepted by checker | 19 |
| Twin-free connected cubic graphs | 12 |
| Graphs with at least one open or closed twin type | 7 |
| Tight twin-free graphs with gamma_LD = 5 | **0** |

The generated count matches the expected connected-cubic census count.

## Exact locating-domination distribution

Across all 19 connected cubic graphs:

| Exact gamma_LD | Number of graphs |
|---:|---:|
| 4 | 18 |
| 5 | 1 |

Among the 12 twin-free graphs:

| Exact gamma_LD | Number of graphs |
|---:|---:|
| 4 | 12 |
| 5 | 0 |

Therefore every connected twin-free cubic graph of order 10 in this census has gamma_LD = 4. No such graph attains the tight value 10/2 = 5.

## Independent implementation check

The primary bit-mask checker produced the per-graph JSONL analysis and summary JSON. The independent set-based checker in `crosscheck_networkx.py` was also run against the same graph6 file:

```bash
.venv/bin/python projects/001-locating-domination/experiments/crosscheck_networkx.py \
  projects/001-locating-domination/experiments/results/cubic-10.g6 \
  --expected-count 19
```

The NetworkX summary confirmed:
- 19 connected cubic graphs;
- 12 twin-free graphs and 7 graphs with twins;
- all 12 twin-free graphs have gamma_LD = 4;
- across all graphs, 18 have gamma_LD = 4 and 1 has gamma_LD = 5;
- the generated count matches the expected count.

This independently confirms the aggregate census and gamma_LD distribution using a second implementation.

## Reproducibility artifacts

- `cubic-10.g6`: raw graph6 census.
- `cubic-10-analysis.jsonl`: primary checker's per-graph results.
- `cubic-10-summary.json`: primary checker's aggregate summary.
- `../ld_audit.py`: primary bit-mask checker.
- `../crosscheck_networkx.py`: independent set-based checker (requires NetworkX).

## Mathematical scope

This exhaustive result confirms that there is no connected twin-free cubic graph of order 10 with gamma_LD = 5. It independently reproduces the source paper's reported order-10 observation.

The result is finite-order evidence. It does not prove that tight connected twin-free cubic graphs do not exist at larger orders, and it does not resolve Open Problem 22 or Open Problem 23.

At order 10, the largest gamma_LD among the twin-free graphs is 4 = 10/2 - 1. The same one-unit deficit is observed in the completed order-12 and order-14 censuses. A general bound of gamma_LD(G) <= n/2 - 1 for connected twin-free cubic graphs with n >= 10 remains an unproved working hypothesis.

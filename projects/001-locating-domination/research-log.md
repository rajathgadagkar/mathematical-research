# Research log — Project 001

## 2026-12-11 — Literature and statement audit

- Inspected the complete arXiv PDF for Chakraborty, Hakanen and Lehtilä, arXiv:2406.19278v2.
- Corrected the problem numbers: the relevant questions are Open Problems 22 and 23, not 17 and 18.
- Confirmed that the cubic n/2 upper bound is already proved; it is not our open target.
- Confirmed that the article reports only 6- and 8-vertex known connected twin-free cubic tight examples, and no tight 10-vertex example after a manual check.
- Clarified that the published infinite tight construction is subcubic, not cubic.
- Updated project scope to focus on tightness, classification, structural properties and asymptotic behaviour.
- No exhaustive 12-vertex computation has yet been run in this environment. The previous small random samples are not exhaustive and must not be cited as such.

### Immediate next step

Set up nauty/geng (or another validated cubic graph generator), reproduce counts by order, and build two independent exact gamma_LD checkers before making any discovery claim.

## 2026-12-11 — Order-12 exhaustive census

- User installed Homebrew nauty 2.9.3 and ran `geng -cq -d3 -D3 12`.
- The generator emitted 85 graph6 records, matching the House of Graphs count of 85 connected non-isomorphic cubic graphs of order 12.
- The primary bit-mask checker reported all 85 records connected and cubic; 52 twin-free and 33 with at least one type of twin.
- Among the 52 twin-free graphs, exact `gamma_LD` distribution: 33 graphs with value 4 and 19 with value 5; none with value 6. Thus there is no tight connected twin-free cubic graph at order 12.
- Across all 85 graphs (including those with twins), the distribution was 38 with `gamma_LD=4`, 46 with `gamma_LD=5`, and 1 with `gamma_LD=6`.
- Independent cross-check: all 85 graph6 records were separately parsed using NetworkX and exact locating-domination numbers recomputed with a set-based exhaustive checker. Graph properties, twin-free status and every per-graph `gamma_LD` value agreed with the primary checker.
- Scope: this is an exhaustive result for order 12 only. It does not resolve Open Problem 22 or establish an asymptotic bound.
- The raw graph6 file was created locally at `experiments/results/cubic-12.g6`; it still needs to be committed and pushed together with a saved machine-readable result file.

### Immediate next step

Commit the raw order-12 census and saved JSONL results, then repeat the same validated workflow at order 14 (509 connected non-isomorphic cubic graphs) before drawing a structural conjecture.

## 2026-12-11 — Order-14 exhaustive census

- User generated the order-14 connected cubic graph census with nauty `geng -cq -d3 -D3 14`.
- The generator emitted 509 graph6 records, matching the House of Graphs connected-cubic census.
- Primary exact checker: all 509 records connected and cubic; 321 twin-free, 188 with at least one twin type.
- Among twin-free graphs: 301 have gamma_LD = 5; 20 have gamma_LD = 6; zero have gamma_LD = 7.
- Across all 509 graphs: 416 have gamma_LD = 5 and 93 have gamma_LD = 6.
- A separate set-based graph6 decoder and exhaustive subset implementation independently recomputed all 509 graphs and agreed with the primary JSONL on every gamma_LD and twin-free value.
- The user's attempt to run `crosscheck_networkx.py` locally failed because NetworkX is not installed. This does not invalidate the separate check above, but local reproduction of the NetworkX script still requires installing NetworkX in a virtual environment.
- Order-14 conclusion: no connected twin-free cubic graph on 14 vertices has gamma_LD = 7. This is finite-order evidence only.

## Current empirical picture

- Order 6: known tight connected twin-free cubic example (triangular prism), gamma_LD = 3.
- Order 8: known tight connected twin-free cubic example (cube), gamma_LD = 4.
- Order 10: authors of the 2026 source report manually checking all such graphs and finding no tight example; we have not yet independently reproduced that census.
- Order 12: 85 connected cubic graphs; 52 twin-free; their gamma_LD values are 4 (33 graphs) and 5 (19 graphs); no tight graph.
- Order 14: 509 connected cubic graphs; 321 twin-free; their gamma_LD values are 5 (301 graphs) and 6 (20 graphs); no tight graph.

A tempting working hypothesis is gamma_LD(G) <= |V(G)|/2 - 1 for every connected twin-free cubic graph of order at least 10. It is **not established**. The immediate next step is to independently reproduce order 10, then investigate orders 16 and 18 and look for structural reasons for any persistent deficit.

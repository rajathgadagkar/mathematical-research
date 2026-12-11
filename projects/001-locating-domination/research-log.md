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

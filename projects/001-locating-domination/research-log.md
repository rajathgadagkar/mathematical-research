# Research log — Project 001

## 2026-12-11 — Literature and statement audit

- Inspected the complete arXiv PDF for Chakraborty, Hakanen and Lehtilä, arXiv:2406.19278v2.
- Corrected the problem numbers: the relevant questions are Open Problems 22 and 23, not 17 and 18.
- Confirmed that the cubic n/2 upper bound is already proved; it is not our open target.
- Confirmed that the article reports only 6- and 8-vertex known connected twin-free cubic tight examples, and no tight 10-vertex example after a manual check.
- Clarified that the published infinite tight construction is subcubic, not cubic.
- Updated project scope to focus on tightness, classification, structural properties and asymptotic behaviour.
- At this point, no exhaustive 12-vertex computation had yet been run; the previous small random samples were not exhaustive and were not used as census evidence.

### Initial next step

Set up nauty/geng (or another validated cubic graph generator), reproduce counts by order, and build two independent exact gamma_LD checkers before making any discovery claim.

## 2026-12-11 — Order-10 exhaustive census

- User generated the complete order-10 connected cubic graph census with nauty: 19 graph6 records, matching the expected connected-cubic census count.
- The primary exact checker processed all 19 records; all were connected and cubic, 12 were twin-free and 7 had at least one twin type.
- Across all 19 graphs, the exact gamma_LD distribution was 18 graphs with value 4 and 1 graph with value 5.
- All 12 twin-free graphs had gamma_LD = 4; none had gamma_LD = 5. Thus there is no tight connected twin-free cubic graph of order 10.
- The independent NetworkX implementation was run locally against the same 19 graph6 records. It confirmed 19 connected cubic records, 12 twin-free graphs, 7 with twins, 18 total graphs with gamma_LD = 4, 1 with gamma_LD = 5, and all 12 twin-free graphs with gamma_LD = 4.
- The raw graph6 file, per-graph JSONL analysis and summary JSON were committed and pushed in commit `4959777`.
- This independently reproduces the source paper's reported negative result at order 10. It does not resolve Open Problem 22.

## 2026-12-11 — Order-12 exhaustive census

- User installed Homebrew nauty 2.9.3 and ran `geng -cq -d3 -D3 12`.
- The generator emitted 85 graph6 records, matching the House of Graphs count of 85 connected non-isomorphic cubic graphs of order 12.
- The primary bit-mask checker reported all 85 records connected and cubic; 52 twin-free and 33 with at least one type of twin.
- Among the 52 twin-free graphs, exact `gamma_LD` distribution: 33 graphs with value 4 and 19 with value 5; none with value 6. Thus there is no tight connected twin-free cubic graph at order 12.
- Across all 85 graphs (including those with twins), the distribution was 38 with `gamma_LD=4`, 46 with `gamma_LD=5`, and 1 with `gamma_LD=6`.
- Independent cross-check: all 85 graph6 records were separately parsed using NetworkX and exact locating-domination numbers recomputed with a set-based exhaustive checker. Graph properties, twin-free status and every per-graph `gamma_LD` value agreed with the primary checker.
- Scope: this is an exhaustive result for order 12 only. It does not resolve Open Problem 22 or establish an asymptotic bound.
- The raw graph6 file, JSONL analysis and summary were subsequently committed to the repository.

## 2026-12-11 — Order-14 exhaustive census

- User generated the order-14 connected cubic graph census with nauty `geng -cq -d3 -D3 14`.
- The generator emitted 509 graph6 records, matching the House of Graphs connected-cubic census.
- Primary exact checker: all 509 records connected and cubic; 321 twin-free, 188 with at least one twin type.
- Among twin-free graphs: 301 have gamma_LD = 5; 20 have gamma_LD = 6; zero have gamma_LD = 7.
- Across all 509 graphs: 416 have gamma_LD = 5 and 93 have gamma_LD = 6.
- A separate set-based graph6 decoder and exhaustive subset implementation independently recomputed all 509 graphs and agreed with the primary checker on every graph's gamma_LD and twin-free classification.
- The NetworkX cross-check was initially unavailable because NetworkX was not installed in the user's environment; it was later run successfully from the project's virtual environment.
- Order-14 conclusion: no connected twin-free cubic graph on 14 vertices has gamma_LD = 7. This is a finite-order result only.

## 2026-12-11 — Order-16 exhaustive census

- User generated the order-16 connected cubic graph census with nauty `geng -cq -d3 -D3 16`.
- The generator emitted 4,060 graph6 records, matching the expected connected-cubic census count. The primary bit-mask checker processed all 4,060 as connected cubic graphs.
- The primary checker classified 2,720 graphs as twin-free and 1,340 as having at least one twin type.
- Across all 4,060 graphs, the exact gamma_LD distribution was 3,936 graphs with value 6 and 124 with value 7.
- Among the 2,720 twin-free graphs, 2,713 have gamma_LD = 6 and 7 have gamma_LD = 7. None has gamma_LD = 8, the tight value at order 16.
- The independent NetworkX/set-based checker was run on the same graph6 file with expected count 4,060. Its summary matched the primary checker: 4,060 connected cubic records, 2,720 twin-free, 1,340 with twins, all-graph distribution 3,936 at gamma_LD = 6 and 124 at gamma_LD = 7, and twin-free distribution 2,713 at 6 and 7 at 7.
- Thus the maximum gamma_LD among connected twin-free cubic graphs of order 16 is 7 = 16/2 - 1, attained by exactly 7 graphs. This is a finite-order computational result, not a proof for arbitrary order.

## Current empirical picture

| Order n | Connected cubic graphs | Twin-free graphs | Exact gamma_LD distribution among twin-free graphs | Maximum gamma_LD | n/2 - 1 | Number attaining n/2 - 1 |
|---:|---:|---:|---|---:|---:|---:|
| 10 | 19 | 12 | 4: 12 | 4 | 4 | 12 |
| 12 | 85 | 52 | 4: 33; 5: 19 | 5 | 5 | 19 |
| 14 | 509 | 321 | 5: 301; 6: 20 | 6 | 6 | 20 |
| 16 | 4,060 | 2,720 | 6: 2,713; 7: 7 | 7 | 7 | 7 |

The order-10, order-12, order-14 and order-16 censuses contain no tight connected twin-free cubic graph, where tight means gamma_LD(G) = n/2. At each of these orders, at least one twin-free graph attains gamma_LD(G) = n/2 - 1. The proposed one-unit-deficit bound is therefore sharp at all four tested orders.

A working hypothesis is:

**For every connected twin-free cubic graph G of order n >= 10, gamma_LD(G) <= n/2 - 1.**

This remains an unproved conjecture. Exhaustive checks at four finite orders do not imply the claim for all orders and do not resolve Open Problem 23's asymptotic question.

### Next research direction

Move from bulk enumeration to structural analysis of the extremal graphs. Start with the seven order-16 twin-free cubic graphs satisfying gamma_LD = 7, then compare them with the extremal graphs at orders 10, 12 and 14. Record girth, diameter, vertex- and edge-connectivity, bridges, articulation points, cycle structure, and automorphism-group information where available. Seek a common structural mechanism or a construction that explains the n/2 - 1 value. Treat patterns found computationally as conjectures until they are proved.


## 2026-12-11 — Structural profiling of extremal graphs (orders 10–16)

- User ran `structural_profile.py` against all four primary per-graph JSONL census files. It selected 58 graphs attaining gamma_LD = n/2 - 1: 12 at order 10, 19 at order 12, 20 at order 14 and 7 at order 16.
- All 12 order-10 and all 19 order-12 extremal graphs are 3-vertex-connected and 3-edge-connected; none has a bridge or articulation point.
- At order 14, the 20 extremal graphs have vertex-connectivity distribution 3:15, 2:2, 1:3, and the same aggregate edge-connectivity distribution. Three have one bridge, and each of those three has two articulation points.
- At order 16, the seven extremal graphs have vertex-connectivity distribution 3:2, 2:3, 1:2, and the same aggregate edge-connectivity distribution. Two have one bridge, and each of those two has two articulation points.
- Across all 58 extremal graphs, 48 are 3-vertex-connected, 5 have vertex connectivity 2 and 5 have vertex connectivity 1. Thus 3-connectivity is not necessary for attaining n/2 - 1.
- Girth distributions: order 10, 3:7, 4:4, 5:1; order 12, 3:10, 4:9; order 14, 3:6, 4:13, 6:1; order 16, 3:3, 4:4. No single girth condition is common to all 58.
- Diameter distributions: order 10, 2:1 and 3:11; order 12, 3:12 and 4:7; order 14, 3:2, 4:12, 5:4, 6:1, 7:1; order 16, 4:1, 5:2, 6:3, 7:1.
- The extremal fraction among twin-free graphs decreases across the tested orders: 100% (12/12), 36.54% (19/52), 6.23% (20/321), and about 0.26% (7/2720). This is only a finite-order observation.
- The bridge-bearing extremal examples motivate studying locating-domination under bridge decompositions. No additivity formula or structural theorem is claimed.
- The aggregate results and research questions are documented in `experiments/results/extremal-structural-summary.md`. The full per-graph profiles remain in the user's local `extremal-structural-profiles.jsonl` until committed.

### Immediate structural task

Extract the graph6 encodings of the five bridge-bearing and five 2-connected-but-not-3-connected extremal graphs. Analyze their bridge-separated components and the locating signatures at bridge endpoints. Then determine whether a rigorous decomposition inequality for gamma_LD can be proved.


## 2026-12-11 — Bridge-gluing lemma and bridge-deficit theorem

- Derived and proved a bridge-gluing lemma: if G is formed from disjoint A and B by adding a single bridge xy, then the union of any locating-dominating set of A and any locating-dominating set of B is locating-dominating in G. Therefore gamma_LD(G) <= gamma_LD(A) + gamma_LD(B).
- Checked Proposition 10 of Chakraborty, Hakanen and Lehtilä, arXiv:2406.19278v2. It states that every twin-free subcubic graph without isolated vertices satisfies gamma_LD(H) <= |V(H)|/2.
- Applied this proposition to the two components obtained by deleting a bridge from a connected twin-free cubic graph. Each component is subcubic, has no isolated vertices, remains twin-free, and has exactly one degree-2 vertex; the handshaking lemma implies each component has odd order.
- Since gamma_LD is integral, each component H satisfies gamma_LD(H) <= (|V(H)|-1)/2. The bridge-gluing lemma proves gamma_LD(G) <= |V(G)|/2 - 1.
- Consequently, the proposed one-unit-deficit bound is now proved for every connected twin-free cubic graph containing a bridge. Any tight connected twin-free cubic example for Open Problem 22 must be bridgeless.
- This is a derived corollary of a published proposition and an elementary gluing lemma. Its novelty relative to the literature has not yet been assessed.
- Independently decoded and exhaustively re-enumerated the five bridge-bearing extremal graph6 examples. Their ten rooted components fall into three rooted isomorphism types A (order 7, gamma_LD 3, 14 minimum sets), B (order 7, gamma_LD 3, 18 minimum sets), and C (order 9, gamma_LD 4, 36 minimum sets). The five pairings are A+A, A+B, B+B, C+A and C+B; whole-graph gamma_LD equals the sum of the component values in all five cases.
- The remaining five low-connectivity extremal graphs are bridgeless with vertex- and edge-connectivity 2. Each has exactly four 2-vertex cut pairs and one 2-edge cut under exhaustive pair checks.
- Detailed proof, graph6 data, component classifications and cut information are recorded in `proofs/bridge-deficit-bound.md`.

### Updated remaining mathematical target

The global conjecture gamma_LD(G) <= |V(G)|/2 - 1 for connected twin-free cubic graphs of order at least 10 remains unproved, but the bridge-containing case is established. Focus next on bridgeless graphs, beginning with the 2-edge-cut class, where removing the cut produces two boundary vertices on each side and may create twins in the pieces.


## 2026-12-11 — Two-edge-cut analysis of bridgeless extremal examples

- Examined the five bridgeless order-14/order-16 extremal graphs with vertex- and edge-connectivity 2.
- For each graph, exhaustive pairwise edge-removal checks found exactly one 2-edge cut; removing it produced two connected components with two degree-2 terminals apiece.
- All ten components are connected twin-free subcubic graphs with no articulation vertex and with vertex- and edge-connectivity 2.
- The ten components fall into five rooted isomorphism types P–T when the two degree-2 terminals are marked as an unordered pair: P (order 6, gamma_LD 3, 16 minimum sets), Q (order 8, gamma_LD 4, 40 minimum sets), R (order 6, gamma_LD 3, 14 minimum sets), S (order 8, gamma_LD 3, 4 minimum sets), and T (order 8, gamma_LD 3, 3 minimum sets).
- The five pairs are P+Q, R+Q, Q+Q, Q+S and T+Q. Their standalone component gamma_LD sums are respectively 7,7,8,7,7, while the whole-graph values are 6,6,7,7,7.
- For each decomposition, all pairs of standalone component minimum LD sets were checked in the original graph; every union was locating-dominating. The product counts are 640, 560, 1,600, 160 and 120. These checks are specific to the five examples and are not asserted as a general 2-edge-cut gluing theorem.
- Independent set-based and bit-mask exhaustive subset searches agreed on the minimum gamma_LD and the number of minimum sets for all five whole graphs and all ten components.
- The global minimum sets can have different component-size splits; in the first three graphs one component contributes one fewer selected vertex than its standalone gamma_LD number, with the other side compensating. This is the finite-data boundary effect behind the one-unit saving in those examples.
- The detailed two-terminal component profiles and exact counts are documented in `experiments/results/two-edge-cut-analysis.md`.

### Next step

Develop a two-terminal interface-state profile for each side of a 2-edge cut. The state must retain terminal selection and external-neighbour selection, plus terminal signatures, so that cross-component collisions can be checked. Seek a composition inequality for this bridgeless subfamily. The bridge-deficit theorem does not by itself extend to a 2-edge cut.


## 2026-12-11 — Exhaustive two-terminal interface profiles

- Added a reusable NetworkX-based enumerator `two_terminal_interface.py` and manifest `two-edge-cut-cases.json` for the five bridgeless examples with a unique 2-edge cut.
- For each component, the script enumerates every selected subset under each of the four external-terminal selection masks. It retains configurations for which all vertices outside the local selected set have nonempty, pairwise distinct signatures within that side after the external terminal contribution is included.
- The rooted component profile table is: P (order 6) minimum costs/counts under masks 00,01,10,11: 3(16),2(3),2(3),2(6); Q (order 8): 4(40),3(4),3(4),3(12); R (order 6): 3(14),2(3),2(3),2(8); S (order 8): 3(4),3(12),3(12),3(24); T (order 8): 3(3),3(13),3(9),3(19).
- In the pair-composition pass, the script separately checked whole-graph signatures. Locally feasible configuration pairs versus globally valid pairs were: P+Q 6,577/6,487; R+Q 6,601/6,501; Q+Q 22,301/21,901; Q+S 23,693/23,297; T+Q 23,318/22,919. Thus local feasibility profiles without terminal-signature data do not suffice; cross-component collisions are non-negligible.
- Whole-graph minima and counts were reproduced: P+Q 6 (176 sets), R+Q 6 (200), Q+Q 7 (288), Q+S 7 (684), T+Q 7 (582).
- This is an exhaustive computation on the five listed cut decompositions only. It is not a general 2-edge-cut gluing theorem.
- The state table and counts are recorded in `experiments/results/two-edge-cut-analysis.md`; the command and interpretation are in `experiments/README.md`.

### Next proof target

Enrich the two-terminal state to include the actual signatures of the vertices outside the selected set, not only terminal selection masks and minimum costs. Derive a composition rule that tracks internal separation and the possible cross-side collisions; then seek a sufficient condition or inequality guaranteeing a one-unit saving for a general 2-edge cut.


## 2026-12-11 — Exact two-edge-cut interface criterion

- Proved an exact criterion for when two side-admissible locating-dominating configurations compose across a 2-edge cut.
- Internal vertices on opposite sides cannot have equal signatures because their nonempty signatures are subsets of disjoint selected vertex sets.
- All cross-side collisions reduce to three cases: terminal/internal in either orientation, or terminal/terminal across distinct cut-edge indices. The terminal/internal case is governed by a local-empty terminal whose external mate is selected and an internal singleton witness on the other side. The terminal/terminal case is characterized by exact equality of the two local terminal-signature portions with the selected opposite boundary terminals.
- Derived a compressed finite interface state: (i) terminal-selection mask; (ii) for each unselected terminal, whether its local signature is empty, exactly the other selected terminal, or contains an internal selected vertex; (iii) for each selected terminal, a singleton-witness bit; together with cost/multiplicity and local side-admissibility.
- Added the proof to `proofs/two-edge-cut-interface-criterion.md`.
- The latest user output used the earlier first-conflict diagnostic. It classifies 1,385 invalid configuration pairs: 711 first-side-internal/second-side-terminal and 674 first-side-terminal/second-side-internal. These are counts of invalid configuration pairs classified by their first reported collision, not counts of every duplicate vertex pair.
- Updated `two_terminal_interface.py` to enumerate all duplicate-signature vertex pairs within each invalid configuration pair and to report both invalid configuration-pair count and collision-pair counts. A new run is required before citing full collision-pair totals.

### Immediate next step

Run the corrected profiler and inspect `invalid_configuration_pairs`, `cross_component_signature_conflicts`, and `cross_component_conflict_categories`. Use those full counts to see whether terminal–terminal collisions or multiple simultaneous obstructions occur in any configuration pair. Then implement the compressed interface state explicitly and compare its composition decisions against the direct full-graph check on all five examples.


## 2026-12-11 — Full collision-pair counts for the five matching 2-edge cuts

- User reran the updated all-conflicts implementation on all five manifest cases.
- Invalid configuration-pair counts were 90, 100, 400, 396 and 399 (total 1,385).
- Total duplicate-signature vertex-pair counts were 90, 100, 400, 396 and 401 (total 1,387).
- By role, first-side internal versus second-side terminal collision pairs were 50, 60, 200, 216 and 185 (total 711); first-side terminal versus second-side internal were 40, 40, 200, 180 and 216 (total 676).
- No terminal-terminal collision was reported in these five examples. Internal-internal collisions are excluded by the exact interface criterion, since their nonempty signatures lie in disjoint selected vertex sets.
- Every collision observed is terminal-internal and hence has singleton common signature equal to the selected opposite terminal. This is empirical for the five cases, not universal for arbitrary matching 2-edge sums.
- The T+Q case has 401 duplicate pairs across 399 invalid configuration pairs, so at least one failing configuration pair has multiple duplicate pairs. The new multiplicity histogram will determine the exact distribution.
- The proved interface criterion assumes a matching 2-edge cut with four distinct endpoints. Shared-endpoint 2-edge cuts are not yet covered.


## 2026-12-11 — Collision multiplicity resolved for the five matching 2-edge cuts

- User reran the latest `two_terminal_interface.py` after the per-configuration multiplicity histogram was added.
- For P+Q, R+Q, Q+Q and Q+S, every invalid locally compatible configuration pair has exactly one duplicate-signature vertex pair: histogram counts 90, 100, 400 and 396, respectively.
- For T+Q, the histogram is `{"1": 397, "2": 2}`: 397 invalid configuration pairs have one duplicate pair and two invalid configuration pairs have two duplicate pairs each. No configuration pair has more than two duplicate pairs.
- Hence T+Q has 399 invalid configuration pairs but 401 duplicate-signature pairs. The difference of two is exactly explained by the two configurations with two separate collisions; it is not caused by a triple collision.
- In both multiple-collision configurations, the selected terminal masks are (A,B)=(0,3), external masks (A,B)=(3,0), and selected sets are A={1,7,10}, B={3,4,12,13} in the first and B={3,5,12,14} in the second. Each has duplicate signatures {12} and {3}, on vertex pairs (2,5) and (9,14), or (2,4) and (9,13), respectively.
- The two collisions in each configuration are distinct terminal/internal obstructions in the same orientation. This finite example demonstrates that both selected-terminal singleton-witness conditions may be triggered simultaneously.
- Updated `experiments/results/two-edge-cut-analysis.md` with the full histogram and concrete configurations. These findings concern only the five enumerated matching 2-edge cuts and do not establish a general bound.


## 2026-12-11 — Independent validation of the compressed two-terminal state

- Added `two_terminal_interface_state_check.py`. It deliberately does not import the original exhaustive profiler; it independently enumerates side-admissible configurations and groups them by terminal-selection mask, unselected-terminal signature classes, selected-terminal singleton-witness mask, internal selection cost and multiplicity.
- Implemented the three exact cross-collision cases from `proofs/two-edge-cut-interface-criterion.md`. For every concrete locally compatible configuration pair, the checker materializes the predicted colliding vertex pairs and compares their signatures with a fresh direct computation in the original glued graph.
- All five manifest cases passed with **zero decision or vertex-pair/signature mismatches**.
- Locally compatible configuration pairs checked: P+Q 6,577; R+Q 6,601; Q+Q 22,301; Q+S 23,693; T+Q 23,318.
- Compressed state-pair combinations checked: 540, 476, 797, 912 and 978, respectively.
- Predicted/direct duplicate-pair totals agreed exactly: 90, 100, 400, 396 and 401. The multiplicity histograms were also reproduced exactly, including T+Q's `{"1":397,"2":2}`.
- The checker recovered the previous whole-graph optima and minimum-set counts: P+Q 6 (176), R+Q 6 (200), Q+Q 7 (288), Q+S 7 (684), and T+Q 7 (582).
- The run is preserved in `experiments/results/two-terminal-interface-state-check.jsonl`.
- This verifies the implementation of the compressed criterion on the five enumerated matching 2-edge cuts. It neither extends the proof to shared-endpoint cuts nor proves the proposed one-unit-deficit bound for all 2-edge-cut graphs.


## 2026-12-11 — Standalone-set reduction for matching 2-edge cuts

- Proved that for a matching 2-edge cut, the union of standalone locating-dominating sets of the two components is locating-dominating whenever at least one component's two cut terminals are nonadjacent.
- The proof specializes the exact interface criterion: Type I and Type II are impossible because an unselected terminal is already dominated inside its own component. Type III forces each terminal pair to be adjacent and each unselected terminal to have the other selected terminal as its entire local signature.
- Therefore, when at least one terminal pair is nonadjacent, gamma_LD(G) <= gamma_LD(A)+gamma_LD(B).
- Each component has even order, since it has exactly two degree-2 vertices and all other vertices have degree 3 (2|E(H)|=3|V(H)|-2). If both components are twin-free, the published subcubic n/2 upper bound applies. If at least one component is strict, integrality improves its contribution by one, proving gamma_LD(G) <= |V(G)|/2 - 1.
- Added the formal statements and proof to proofs/matching-two-edge-cut-reduction.md, and documented the conditions and limitations in the experiment README.
- Remaining cases: a component may acquire degree-2 open twins after cutting; both components may be tight at half-order; or both terminal pairs may be adjacent, allowing the Type III alternating-singleton obstruction. These are separate targets, not covered by the corollary.


## 2026-12-11 — Tight-component boundary-state reduction and census setup

- Formalized a robust cheap boundary state P for a tight two-terminal component H: a set S of size |V(H)|/2-1 avoids both terminals, is side-admissible when both external mates are selected, and has nonempty local signatures at both terminals.
- Formalized property Q: some minimum LD-set of H contains both terminals.
- Proved a composition lemma: if A has P and B has Q, then across any matching 2-edge cut joining their terminals, the union of the P-state on A and the Q minimum LD-set on B is a locating-dominating set. The exact interface criterion excludes Type I because both local A-terminal signatures are nonempty, and excludes Types II and III because both B terminals are selected.
- Thus P+Q gives gamma_LD(G) <= |V(G)|/2-1 for the two-piece sum. No twin-freeness assumption on the pieces is needed for the composition lemma once the states are present.
- Kept the earlier single-terminal removal property R as a separate empirical property: for each terminal, a minimum LD-set containing that terminal can be reduced by deleting it to a side-admissible size-|V|/2-1 configuration under its single external mate.
- Re-examined the complete graph atlas through order 7. Among connected graphs of orders 4 and 6 with degree sequence 2,2,3,...,3, order 4 has one graph (with twins); order 6 has four non-isomorphic graphs, two twin-free, and both twin-free graphs are tight with gamma_LD=3.
- Both twin-free order-6 examples satisfy P, Q and R. Their exact profiles are: P-type: 16 minimum LD-sets, R counts (2,2), four cheap mask-3 states of which two have both local terminal signatures nonempty, and four minimum sets containing both terminals. R-type: 14 minimum LD-sets, R counts (1,1), four cheap mask-3 states of which two are robust, and four minimum sets containing both terminals.
- Added the reproducible census script experiments/terminal_removal_audit.py, graph6 fixtures for the known P/Q/R/S/T rooted pieces, and the formal composition proof proofs/tight-two-terminal-component-gluing.md.
- Next finite test: run nauty geng -cq -d2 -D3 n for n=4,6,8,10,12 and audit all connected twin-free two-terminal graphs for exact tightness and properties P, Q and R. This is a counterexample search, not a proof of the proposed properties.

- Refined the terminal-state audit summary to report coverage counts separately for each input order, in addition to aggregate counts and failure examples.


## 2026-12-11 — Exhaustive tight two-terminal component census through order 12

- User ran nauty `geng -cq -d2 -D3 n` for n=4,6,8,10,12, then applied the exact two-terminal degree-sequence filter and terminal-state audit.
- Across the five input streams, 5,098 connected generator records were read; 972 had degree sequence (2,2,3,...,3).
- Of those 972, 350 had open or closed twins and 622 were twin-free.
- Among the twin-free graphs, 619 were non-tight and exactly 3 were tight at gamma_LD=n/2. Their orders are 6, 6 and 8.
- Per-order exact-degree-sequence counts were 1, 4, 19, 113 and 835 for orders 4, 6, 8, 10 and 12. The corresponding twin-free counts were 0, 2, 11, 69 and 540. Tight twin-free counts were 0, 2, 1, 0 and 0.
- All three tight twin-free components satisfy Property P (robust cheap boundary state), Property Q (a minimum LD-set contains both terminals), and Property R (each terminal can be removed from some minimum LD-set while retaining single-external-mask side-admissibility). No failures occurred.
- Thus the P+Q composition lemma covers all 3×3=9 ordered pairs of the three tight component types found in this census. This is finite evidence only and does not establish P, Q or R for arbitrary order.
- The aggregate counts and per-order breakdown are stored in `experiments/results/terminal-removal-census-summary.json`. The raw per-component audit JSONL remains in the user's local results folder and was not part of the shared census summary.
- Next exhaustive test: order 14, followed by order 16 if the run is computationally practical. Inspect any newly discovered tight components for P, Q and R before making broader conjectures.


## 2026-12-11 — Exhaustive order-14 two-terminal component census

- User ran nauty `geng -cq -d2 -D3 14`, then filtered the connected generated graphs to degree sequence (2,2,3,...,3).
- The generator emitted 56,973 connected records; 7,589 had the exact two-terminal degree sequence.
- Among those 7,589 graphs, 2,376 had open or closed twins and 5,213 were twin-free.
- All 5,213 twin-free graphs were non-tight: none had `gamma_LD=7`, which is the half-order value at order 14. Thus no tight twin-free two-terminal component occurs at order 14.
- Consequently, there are no order-14 cases on which to test P, Q or R; no counterexample to those properties was found.
- The counts are stored in `experiments/results/terminal-removal-14-summary.json`. The user's per-graph audit output contained only the summary record because no tight graph records were emitted.
- Combined with the exhaustive census through order 12, the only tight twin-free components found through order 14 have orders 6, 6 and 8. This is a finite observation, not a theorem about larger orders.
- Next test: consider order 16. The raw order-16 graph6 stream will be large enough that the audit may be run as a streaming process or split into manageable stages; preserve generator counts and exact audit output.


## 2026-12-11 — Optimized exact tightness detection

- Replaced the search through all subset sizes for each twin-free two-terminal graph with a single exact search for an LD-set of size n/2-1.
- Justification: locating-domination is monotone under adding selected vertices. If any LD-set of size at most n/2-1 exists, it can be extended to size exactly n/2-1. The published subcubic upper bound gives gamma_LD(H)<=n/2 for each connected twin-free subcubic graph with no isolated vertices. Therefore, if no LD-set of size n/2-1 exists, gamma_LD(H)=n/2.
- Only tight graphs then require enumerating every size-n/2 LD-set for the P/Q/R profiles. This is an exact optimization under the script's graph filter and published-bound assumption.
- Next run should reuse the order-4 through order-14 graph6 files to confirm unchanged census counts under the optimized code, then generate and audit order 16.


## 2026-12-11 — Exhaustive order-16 two-terminal component census

- User ran nauty `geng -cq -d2 -D3 16`, then the optimized terminal-removal audit.
- The generator emitted 848,895 connected records. Exactly 82,944 had degree sequence (2,2,3,...,3).
- Among these, 22,886 had open or closed twins and 60,058 were twin-free.
- All 60,058 twin-free graphs were non-tight: none had gamma_LD=8. Therefore every twin-free two-terminal component in this class at order 16 has gamma_LD <= 7 = 16/2 - 1.
- No tight component was emitted, so there were no order-16 instances on which to test P, Q or R and no property counterexamples.
- Saved the counts in `experiments/results/terminal-removal-16-summary.json`.
- Regression run of the optimized audit on orders 4–14 reproduced the earlier aggregate counts exactly: 62,071 generator records, 8,561 exact degree-sequence graphs, 2,726 graphs with twins, 5,835 twin-free graphs, and three tight components (orders 6,6,8). This verifies that the optimization did not change the earlier classification.
- Combined census through order 16: 910,966 generator records, 91,505 exact two-terminal-degree graphs, 25,612 with twins and 65,893 twin-free. Exactly three twin-free components are tight (orders 6,6,8); all 65,890 others are strict.
- Consequently, among all tested orders 10,12,14,16, every twin-free component in this class satisfies gamma_LD <= n/2-1. This remains a finite computational observation.
- Literature scope check: Proposition 16 of Chakraborty, Hakanen and Lehtilä gives an infinite tight family of twin-free subcubic graphs on 8k+2 vertices. Their construction contains leaves, so it lies outside our present minimum-degree-2 class. This is a key caveat: do not generalize our strict-bound conjecture to all twin-free subcubic graphs.
- Next direction: use the exact two-terminal class and the published proof's structural reductions to look for a general strictness argument. A further census at order 18 is possible, but likely expensive; first estimate the generator output and consider streaming/batching the audit.


## 2026-12-11 — Streaming support for larger terminal-component censuses

- Changed `terminal_removal_audit.py` to stream graph6 records line by line. It no longer reads a full large input file into memory or retains every graph encoding in a duplicate-detection set.
- Duplicate input paths are rejected explicitly. This preserves the canonical single-stream use case produced by nauty `geng` while reducing memory overhead for the planned order-18 search.
- The exact graph filter and LD-set tests are unchanged. The optimized tightness criterion remains: test size n/2-1, relying on monotonicity and the published twin-free subcubic n/2 upper bound; enumerate all size-n/2 sets only when no size n/2-1 LD-set exists.


## 2026-12-12 — Exhaustive order-18 two-terminal component census

- User ran nauty `geng -cq -d2 -D3 18`; the generator emitted 14,542,574 connected graph records.
- The streaming terminal-state audit identified 1,057,680 graphs with exact degree sequence `(2,2,3,...,3)`.
- Of these, 258,836 had open or closed twins and 798,844 were twin-free.
- Every one of the 798,844 twin-free graphs was non-tight: the audit found no locating-dominating set obstruction at size 8 and reports zero tight profiles. Equivalently, every such graph has `gamma_LD <= 8 = 18/2-1`.
- No tight component was found, so there were no order-18 examples on which to test P, Q or R; the property-failure example lists are empty because the tight-profile stage had no cases.
- Updated the cumulative census through order 18: 15,453,540 generator records; 1,149,185 exact two-terminal degree-sequence graphs; 284,448 with twins; 864,737 twin-free; 864,734 non-tight and exactly 3 tight (orders 6,6,8).
- The order-18 audit JSONL was written to the user's local `experiments/results/terminal-removal-18.jsonl`. The compact aggregate was added to `experiments/results/terminal-removal-census-summary.json`; the README and this research log now document the result.
- The user also reran the streaming audit at order 16 and it exited successfully, writing `/tmp/terminal-removal-16-streaming.jsonl`. The terminal output did not include its final JSON summary, so an explicit final-record comparison is still advisable.
- This is an exhaustive finite result for order 18 in the exact two-terminal degree class. It does not establish P, Q or R for arbitrary order or prove the strict bound in general.


## 2026-12-12 — Order-16 streaming regression confirmed

- User inspected the final JSON summary from the streaming rerun of `terminal_removal_audit.py` on the order-16 graph6 file.
- The rerun exactly reproduces the previously recorded order-16 counts: 848,895 generator records, 82,944 exact two-terminal degree-sequence graphs, 22,886 with twins, 60,058 twin-free graphs and zero tight twin-free graphs.
- The summary also reports zero failures for the P, Q and R checks, and zero tight profiles. Since no tight graph exists at this order, the P/Q/R checks have no instances.
- This confirms that the streaming input implementation preserves the order-16 classification. Together with the completed order-18 streaming run, the larger-order results now use the same streaming implementation.


## 2026-12-12 — Strict bound for bridgeless girth-at-least-five two-terminal graphs

- Proved that every finite simple connected bridgeless graph H of even order n>=10, with exactly two degree-2 vertices s,t and all other vertices degree 3, and with no triangles or 4-cycles, satisfies gamma_LD(H)<=n/2-1. The theorem is recorded in `proofs/girth-five-two-terminal-strict-bound.md`.
- Add a new edge e=st (a parallel copy if st already exists) to form a bridgeless cubic multigraph. By Petersen's theorem it has a perfect matching.
- If the perfect matching avoids e, or e can be replaced by an original st edge, H has a perfect matching. Otherwise deleting e leaves a matching covering all vertices except s,t. If a matching edge joins N(s) to N(t), switching it with the two incident terminal edges yields a perfect matching of H. Thus either H has a perfect matching or there is a near-perfect matching leaving s,t uncovered and containing no edge between their neighbourhoods.
- In the perfect-matching case, remove an internal matching edge uv. Triangle-freeness and 4-cycle-freeness ensure the four neighbours of u,v lie on distinct remaining matching edges. Select those four neighbours and one endpoint of every other matching edge. This gives n/2-1 selected vertices.
- In the near-perfect case, select all of N(s) union N(t), then one endpoint from every other matching edge. The absence of triangles and of a matching edge between the terminal neighbourhoods ensures these selected vertices occupy distinct matching edges. Again the set has size n/2-1.
- In both cases, every outside vertex has its matching partner selected, except the two specially treated vertices. Any collision between two matched outside vertices would create a 4-cycle; a collision with a special vertex would also create a 4-cycle. In the near-perfect case the two terminal signatures are distinct by twin-freeness.
- This proves the strict bound for the bridgeless girth-at-least-five subfamily. It does not cover graphs containing triangles, 4-cycles, or bridges, and does not establish the full two-terminal conjecture.
- Added the formal proof and a reproduction/scope note to the experiment README. The result is structural and independent of the finite nauty census.


## 2026-12-12 — Short-cycle proof-gap map

- Re-read the case split in Proposition 10 of Chakraborty, Hakanen and Lehtilä (2026). In the triangle-free branch, the proof reduces to 4-cycles and separates cases according to whether zero, one or two degree-2 vertices lie on the cycle. When two do, they must be adjacent. In the triangle branch, it separates triangles containing one degree-2 vertex from all-cubic triangles.
- For our exact two-terminal class, any subcase requiring a leaf in the original graph is excluded by the minimum-degree-2 hypothesis. However, deleting cycle edges or vertices can create leaves and support vertices, so the published reductions do not automatically yield the stronger one-unit saving.
- The two-degree-2-on-one-4-cycle branch is a promising induction target: deleting the adjacent terminals leaves a smaller graph with two degree-2 vertices. The twin-free reduced-graph branch should be tested first; the twin-producing branch needs its own analysis. No general induction claim is made yet.
- Added `short_cycle_profile.py`, a streaming census helper that partitions twin-free exact two-terminal graphs into bridgeless girth-at-least-five, girth-at-least-five with bridges, triangle-free with 4-cycles, and triangle-containing classes. It records terminal participation in short cycles and representative graph6 examples. The script has been added to the experiment README; it has not yet been run on the order-16/18 graph6 streams.


## 2026-12-12 — Structural classification of the order-16 and order-18 two-terminal censuses

- User ran the streaming `short_cycle_profile.py` on the complete order-16 and order-18 `geng -cq -d2 -D3` streams.
- Combined generator records: 15,391,469; exact two-terminal degree-sequence graphs: 1,140,624; graphs with twins: 281,722; twin-free graphs: 858,902.
- The structural classes partition the 858,902 twin-free graphs:
  - bridgeless girth at least five: 18,703 (1,240 at order 16; 17,463 at order 18);
  - girth at least five with bridges: 0 at both orders;
  - triangle-free with at least one 4-cycle: 198,640 (13,983; 184,657);
  - contains a triangle: 641,559 (44,835; 596,724).
- There are 9,324 bridge-containing twin-free graphs (828 at order 16 and 8,496 at order 18). Since the girth-at-least-five-with-bridges class is empty in these censuses, every bridge-containing graph in these two orders also contains a triangle or a 4-cycle. This is not asserted as an all-orders fact.
- The maximum number of degree-2 terminals on any triangle is 0 or 1; no triangle contains both terminals in the twin-free census. The combined histogram is 734,261 graphs with no terminal on a triangle and 124,641 with exactly one terminal on some triangle.
- For 4-cycles, the combined maximum-terminal histogram is 625,549 graphs with no terminal on any 4-cycle, 226,824 with one terminal on some 4-cycle, and 6,529 with two terminals on some 4-cycle. This histogram spans all structural classes, including graphs with triangles.
- Added the exact aggregate to `experiments/results/short-cycle-census-summary.json`, documented the partition in the experiment README, and modified the profiler to print explicit zero-valued class counters for each order.
- The 18,703 bridgeless girth-at-least-five graphs are covered by the newly recorded matching-based strict-bound theorem. The two principal remaining structural classes are triangle-free graphs with 4-cycles and graphs containing triangles; the bridge-containing examples lie within these cyclic classes.
- These are finite exhaustive results at orders 16 and 18. They do not imply that the empty high-girth-with-bridge class remains empty at larger orders.


## 2026-12-12 — Refined cycle-terminal profiling

- Extended `short_cycle_profile.py` to report terminal-on-triangle and terminal-on-4-cycle histograms separately within each structural class, as well as bridge-count distributions by structural class and order.
- This refinement is intended to isolate the triangle-free-with-4-cycle subcases according to whether neither, one, or both degree-2 terminals lie on a 4-cycle. It also locates bridge-containing examples within the triangle-containing and triangle-free 4-cycle classes.
- The previous aggregate counts remain unchanged; rerun orders 16 and 18 to obtain the new conditional histograms. No new mathematical claim is made until those conditional counts have been checked.


## 2026-12-12 — Conditional terminal-on-cycle and bridge distributions

- User reran the refined streaming profiler on the complete order-16 and order-18 streams after adding class-conditional histograms and bridge distributions.
- Within the triangle-free-with-4-cycle class, the maximum number of terminals on any one 4-cycle is 0 for 135,848 graphs, 1 for 61,267 graphs, and 2 for 1,525 graphs. The middle category means at least one terminal lies on some 4-cycle but no single 4-cycle contains both; it does not rule out the two terminals lying on different 4-cycles. The order-16/order-18 splits are (9,184, 126,664), (4,647, 56,620), and (152, 1,373), respectively.
- In the last subcase, the two terminals must be adjacent on the 4-cycle: if opposite, each degree-2 terminal would have the same two neighbours, contradicting twin-freeness.
- Among the triangle-containing class, 516,918 graphs have no degree-2 terminal on any triangle and 124,641 have at least one triangle containing a terminal. No triangle contains both degree-2 terminals; the two terminals may occur on separate triangles in one graph.
- Bridge distributions by class: triangle-free-with-4-cycle has 198,406 bridgeless graphs, 225 with one bridge and 9 with two; triangle-containing has 632,469 bridgeless, 8,431 with one bridge, 630 with two and 29 with three. The bridgeless girth-at-least-five class consists of 18,703 graphs, all with zero bridges.
- Combined bridge-count distribution: 849,578 with no bridges, 8,656 with one, 639 with two and 29 with three (total 858,902).
- Updated the machine-readable short-cycle summary, experiment README and research log with these conditional distributions. These results are exhaustive for the order-16 and order-18 nauty streams only, not all orders.
- The most focused 4-cycle target is now the 1,525 triangle-free graphs in which both terminals lie on a common 4-cycle; twin-freeness forces those terminals to be adjacent. The larger subcases with neither or exactly one terminal on a 4-cycle should remain separate in subsequent proofs.


## 2026-12-12 — Reduction for a 4-cycle containing both degree-2 terminals

- For a triangle-free graph H with degree-2 terminals s,t on a common 4-cycle s-t-a-b-s, deleting s,t leaves H'=H-{s,t} with adjacent degree-2 terminals a,b and all other vertices degree 3.
- Proved H' remains connected: every component of H' must contain a or b because these are the only remaining vertices adjacent to s,t, and a,b are adjacent.
- Proved H' remains twin-free: all pairs other than a,b retain their neighbourhoods; degree separates a,b from all other remaining vertices; a,b are adjacent so are not open twins; a closed-twin relation between them would create a triangle in H.
- Proved a one-vertex extension lemma: for every LD-set D' of H', at least one of D' union {s} and D' union {t} is an LD-set of H. Adding s can fail only when a is selected, b is not selected and b's old signature is exactly {a}; in that case adding t is valid. Thus gamma_LD(H)<=gamma_LD(H')+1.
- Consequently, if the strict bound holds for H' at order n-2, it holds for H. This closes the both-terminals-on-a-common-4-cycle case within a strong induction for the triangle-free two-terminal class, subject to verifying the order-8 adjacent-terminal base needed when n=10.
- Added the formal reduction proof and an exact exhaustive order-8 audit script. The script has not yet been run by the user on the order-8 graph6 stream; no base-case count is claimed yet.


## 2026-12-12 — Order-8 adjacent-terminal base case verified

- User ran the exact audit on the complete `geng -cq -d2 -D3 8` stream.
- The generator emitted 60 connected records; 19 had degree sequence `(2,2,3,3,3,3,3,3)); 8 had twins and 11 were twin-free.
- Of the 11 twin-free graphs, 9 had nonadjacent degree-2 terminals and 2 had adjacent degree-2 terminals.
- The audit exhaustively computed `gamma_LD=3` for both adjacent-terminal graphs. Thus both satisfy the strict base bound `3=8/2-1`; no tight adjacent-terminal order-8 examples exist.
- This is a superset check for the induction base: the audit did not impose triangle-freeness, so the result applies in particular to all triangle-free twin-free order-8 graphs with adjacent degree-2 terminals. The nine nonadjacent-terminal graphs were not subjected to exact gamma computation by this script.
- Updated the formal four-cycle reduction proof with the verified base case and its inductive corollary. The common-4-cycle case is now proved for every even order n>=10 in the connected triangle-free twin-free two-terminal class.
- Added `experiments/results/adjacent-terminal-order8-summary.json`, and documented the verified base in the experiment README.


## 2026-12-12 — Scope correction for the common-terminal 4-cycle reduction

- Corrected an overstatement in the previous entry: deleting the two terminals from a 4-cycle produces adjacent degree-2 terminals in the reduced graph, but does not guarantee that those new terminals lie on another 4-cycle.
- Therefore the verified order-8 base settles the common-terminal 4-cycle case at order 10. For n>=12, the reduction gives gamma_LD(H)<=gamma_LD(H')+1, where H' is an arbitrary connected triangle-free twin-free two-terminal graph of order n-2.
- The reduction is consequently one branch of a strong-induction proof for the full triangle-free two-terminal class. It cannot be iterated as an induction restricted only to graphs whose two terminals share a 4-cycle unless the reduced graph independently has that property.
- Revised the proof and experiment README to state this scope precisely. The order-10 conclusion and the one-step reduction at larger orders remain valid.


## 2026-12-12 — Adjacent-terminal class: strengthened C4-free theorem and case split

- Strengthened the previous girth-at-least-five theorem: bridgelessness is not needed. For a connected twin-free two-terminal graph H of even order n>=10 with no triangles or 4-cycles, if H has no perfect matching, Proposition 6.6 of Garijo, González and Márquez gives gamma_LD(H)<=alpha'(H), and alpha'(H)<=n/2-1. If H has a perfect matching, the explicit matching construction gives an LD-set of size n/2-1.
- The matching-number theorem is in D. Garijo, A. González and A. Márquez, Resolving sets for breaking symmetries of graphs, arXiv:1401.3686 (2014), Section 6, Proposition 6.6. Its statement applies to every twin-free graph without a 4-cycle and of order at least 4.
- Proved the terminal-cycle dichotomy: when the two degree-2 terminals s,t are adjacent, a 4-cycle containing s must also contain t, since the two cycle-neighbours of s are its entire neighbourhood and include t. Thus a 4-cycle cannot contain exactly one terminal.
- The triangle-free adjacent-terminal class splits into three cases: (A) no 4-cycle, now settled; (B) a 4-cycle containing both terminals, which reduces to a graph of order n-2 by the one-terminal-extension lemma and has its order-10 instance settled by the verified order-8 base; and (C) 4-cycles exist but all avoid both terminals, the remaining hard case.
- Created experiments/adjacent_terminal_census.py to classify every supplied connected twin-free triangle-free adjacent-terminal graph into Cases A, B and C and search exactly for an LD-set of size n/2-1. It includes the order-8 base and emits any tight counterexamples.
- Created proofs/adjacent-terminal-triangle-free-case-split.md to record the partition, the proven branches and the remaining obstruction.
- The adjacent-terminal census has not yet been run by the user. No new computational counts are claimed for this subfamily.


## 2026-12-12 — Exact adjacent-terminal triangle-free census through order 18

- User ran adjacent_terminal_census.py on complete nauty streams for orders 8,10,12,14,16,18. The streams contain 15,453,526 connected graph records; 1,149,180 graphs have exact degree sequence (2,2,3,...,3), 284,445 have twins, and 864,735 are twin-free.
- Among the twin-free two-terminal graphs, 67,188 have adjacent degree-2 terminals and 797,547 have nonadjacent terminals. Of the adjacent-terminal graphs, 50,264 contain triangles and are not included in the triangle-free theorem search.
- Exactly 16,924 graphs are connected, twin-free, triangle-free and have adjacent degree-2 terminals. The three structural cases partition them:
  - no 4-cycle: 1,250 graphs (orders 12,14,16,18 counts 1,9,95,1,145);
  - a 4-cycle containing both terminals: 1,549 graphs (order 12,14,16,18 counts 3,21,152,1,373);
  - 4-cycles avoiding both terminals: 14,125 graphs (orders 10,12,14,16,18 counts 3,17,122,1,126,12,857).
- Exact search found an LD-set of size n/2-1 in every one of the 16,924 triangle-free adjacent-terminal graphs. No tight example was emitted. The order-8 base has no triangle-free adjacent-terminal graphs; its two twin-free adjacent-terminal graphs both contain triangles and were separately audited with gamma_LD=3.
- In particular, all 14,125 finite examples in Case C (4-cycles exist, and every 4-cycle avoids both terminals) satisfy the strict bound at orders 10 through 18. This is strong finite evidence, not a proof for arbitrary order.
- The no-4-cycle case is covered by the theorem based on Proposition 6.6 of Garijo, González and Márquez (2014), plus the perfect-matching construction. The common-terminal 4-cycle case has the one-step reduction gamma_LD(H)<=gamma_LD(H'), but the reduced graph need not itself have a common-terminal 4-cycle. Thus the only unproved triangle-free adjacent-terminal structural case remains Case C.
- The aggregate and per-order counts are stored in experiments/results/adjacent-terminal-census-summary.json; the README and case-split proof now report the finite result.
- The 50,264 adjacent-terminal graphs containing triangles are not covered by this triangle-free theorem/census. The 797,547 nonadjacent-terminal graphs are also outside this particular adjacent-terminal subproblem.


## 2026-12-12 — Matching-orientation construction prepared for Case C

- Added case_c_matching_orientation_audit.py for the remaining triangle-free adjacent-terminal Case C (all 4-cycles avoid both degree-2 terminals).
- If the core H-{s,t} has a perfect matching M, the candidate set selects the two non-terminal neighbours a,b of s,t and exactly one endpoint of each edge of M, giving the target cardinality n/2-1.
- For a fixed matching, duplicate signatures among ordinary matched-outside vertices can only arise from a 4-cycle whose two opposite cycle edges are matching edges. The script encodes the forbidden endpoint orientations as 2-SAT clauses.
- Since the terminal signatures are {a} and {b}, it adds clauses requiring the matching mate of each selected terminal-neighbour to have another selected neighbour, preventing a terminal/internal singleton-signature collision.
- Every satisfying assignment is checked directly against the original graph's locating-dominating predicate before being counted. It also records whether the core with a,b removed has a perfect matching, for a possible second construction branch.
- This is a diagnostic experiment. The user has not run it yet; a failed orientation among sampled maximum matchings is not a mathematical counterexample.


## 2026-12-12 — Correction to the Case-C matching-orientation diagnostic

- The user's first run of case_c_matching_orientation_audit.py reported 14,125 Case-C graphs with core perfect matchings and 13,922 graphs with a successful orientation among up to four sampled matchings. This output was produced by an over-restrictive 2-SAT encoding and must not be used as a count of graphs lacking the proposed construction.
- The error was in the 4-cycle constraints. If x-p-y-q-x is a 4-cycle whose opposite edges xp and yq belong to the matching and p,q are selected, equality of the signatures of x and y is not automatic. Their third neighbours may provide different selected neighbours. The correct collision condition depends on those third neighbours; simply forbidding p,q from being selected excludes valid LD-sets.
- Independently decoded the first reported failure, graph6 I?b@f@WF? (order 10). Its core has five perfect matchings. For one matching that the old script classified as unsatisfiable, the set {1,3,4,7} is a directly verified LD-set of size 4=n/2-1. Thus the prior negative result was a false negative of the encoding.
- Replaced the 2-SAT solver with exhaustive enumeration of all endpoint orientations for each sampled perfect matching, forcing both terminal-neighbours a,b to be selected and checking each candidate with is_ld_set. At most 2^(n/2-3) orientations remain per matching.
- Positive witnesses from the old run remain valid because every reported positive assignment was directly checked. The count 13,922 is not an accurate estimate of the construction's success rate, and the 203 sampled failures must be retested.
- The new run should be reported as an exact orientation search per sampled matching, not an exhaustive search over all perfect matchings. A failure after the configured matching trials still does not rule out another perfect matching or another construction.

- Added test_case_c_matching_orientation.py. It checks graph6 I?b@f@WF? and verifies that the formerly rejected matching has the directly validated witness {1,3,4,7}.


## 2026-12-12 — Corrected Case-C matching-orientation census through order 18

- User reran the orientation diagnostic after replacing the overly restrictive 2-SAT clauses with exhaustive orientation enumeration for each sampled perfect matching. The regression test passed.
- All 14,125 Case-C graphs (orders 10,12,14,16,18) have a perfect matching in the core H-{s,t}. The core with the two terminal-neighbours a,b deleted has a perfect matching in 14,122 of them.
- The matching construction directly found an LD-set of size n/2-1 in 14,119 of the 14,125 graphs (99.9575%). Per-order results: order 10: 3/3; order 12: 17/17; order 14: 122/122; order 16: 1,126/1,126; order 18: 12,851/12,857.
- The six unresolved cases are all order 18. In each of the reported residual examples, all 64 possible orientations were checked for each of two or three distinct sampled core perfect matchings, with no success. The script's examples-per-class limit means the uploaded terminal summary displays five representative graph6 examples, while the count records six residual graphs.
- A negative result for sampled matchings does not show that the graph has no LD-set of size n/2-1, nor that another core perfect matching will fail. The earlier exact LD-set census found such a set in every Case-C graph through order 18; this new test is narrower, restricted to the matching-orientation construction.
- Added an optional --exhaustive-matchings fallback. When a Case-C graph has no successful orientation among the sampled matchings, this mode enumerates every remaining perfect matching of its core and checks all endpoint orientations. A negative outcome in that mode rules out only the specific construction that selects a,b and exactly one endpoint of each perfect-matching edge.
- Added a unit test for the perfect-matching enumerator on C4, alongside the regression test protecting the prior order-10 false-negative example.
- The exhaustive all-perfect-matchings fallback has been added but the user has not run it yet; no outcome is claimed for the six residual graphs.


## 2026-12-12 — Case-C matching-orientation construction succeeds on the full finite census

- User ran the corrected case_c_matching_orientation_audit.py with --exhaustive-matchings on the complete nauty graph streams at orders 10,12,14,16,18. The two regression tests passed.
- All 14,125 Case-C graphs have a perfect matching in the core K=H-{s,t}; all 14,125 admit a choice of exactly one endpoint per matching edge, with both terminal-neighbours a,b selected, yielding a directly verified LD-set of size n/2-1.
- Per-order construction results: order 10: 3/3; order 12: 17/17; order 14: 122/122; order 16: 1,126/1,126; order 18: 12,857/12,857.
- The initial four matching candidates found witnesses for 14,119 graphs. The other six (all order 18) were resolved when the exhaustive-matching fallback enumerated additional perfect matchings and found an orientation. The algorithm stops at the first witness; it does not enumerate every perfect matching for graphs already solved by the initial sample.
- The core with a,b deleted has a perfect matching in 14,122 graphs; this is not required for the successful construction, which only uses a perfect matching of K and an orientation selecting a,b.
- This finite result supports the Case-C matching-orientation conjecture: every graph in this class has a core perfect matching whose endpoint transversal, constrained to contain a,b, is an LD-set. It is not yet a proof for arbitrary order.
- Added experiments/results/case-c-matching-orientation-summary.json and updated the experiment README. The next mathematical task is to prove the existence of such a matching-orientation structurally, or find a broader characterization of the oriented perfect matchings that work.


## 2026-12-12 — Exact fixed-matching collision criterion

- Added proofs/case-c-matching-transversal-criterion.md. For a fixed perfect matching M of K=H-{s,t} and a transversal D selecting one endpoint per M-edge with a,b selected, it proves a necessary-and-sufficient condition for D to be an LD-set.
- The lemma identifies all possible collisions. Terminal collisions occur only if the matching mate of a or b has both other neighbours outside D. Collisions between ordinary outside vertices force an alternating 4-cycle whose two opposite matching edges are in M; the collision occurs precisely when both third neighbours are outside D.
- This produces an exact Boolean constraint formulation: two terminal clauses and 4-cycle clauses of size at most four. The earlier 2-SAT attempt was invalid because it omitted the third-neighbour distinction; the exact fixed-matching formula is generally not 2-SAT.
- The structural challenge is now sharply stated: prove that every Case-C graph has a perfect matching M whose endpoint-orientation constraints are satisfiable. The finite census through order 18 supports this statement but is not a proof.


## 2026-12-13 — Case-C bridge reduction and cubic completion

- Added proofs/case-c-double-subdivision-and-core-matching.md. The cubic completion is G=K+ab, where K=H-{s,t}; H is obtained by replacing edge ab of G with the path a-s-t-b. This yields an edge-anchored formulation of the locating-dominating problem.
- Proved by Tutte's theorem that if H is bridgeless, then K has a perfect matching. The proof uses the parity identity 2|E(C)|+|delta(C)|=3|C|-q(C) for odd components C of K-S, where q(C) counts a,b in C. A boundary of size one would be a bridge of H when q(C) is 0 or 2; otherwise parity forces boundary at least two. Summing gives Tutte's condition.
- Proved that if H has any bridge e other than st, then gamma_LD(H)<=n/2-1. The two components of H-e have odd order, are twin-free by the Case-C no-terminal-4-cycle condition, and satisfy Proposition 10's n/2 bound. Their locating-dominating sets glue across the bridge, with the new cross-signature token unique to the bridge endpoint.
- Consequently, the only bridge-containing branch not settled by this reduction is when st is the unique bridge. Deleting st gives two even-order connected twin-free fragments, each with exactly one leaf and all other vertices cubic. A strict half-order bound for such one-leaf fragments would settle this branch, but it is not yet proved.
- Added experiments/case_c_bridge_profile.py to classify all Case-C census graphs by bridge structure and verify the degree-sequence form of the two components after deleting st. The user has not run this new diagnostic yet.
- The structural proof cites Proposition 10 of Chakraborty, Hakanen and Lehtilä, "The n/2-bound for locating-dominating sets in subcubic graphs" (2026), DOI 10.1007/s00373-026-03067-z.


## 2026-12-13 — Case-C bridge census through order 18

- User regenerated complete nauty streams for orders 10,12,14,16,18. The line counts were 458, 4,566, 56,973, 848,895 and 14,542,574, totaling 15,453,466, matching the previously recorded complete generator streams.
- The bridge profiler identified 14,116 bridgeless Case-C graphs and 9 graphs with a bridge other than st. All 9 bridge-containing examples occur at order 18; each has exactly one bridge, and that bridge is not st.
- No graph in the finite census has st as a bridge, either as its unique bridge or alongside another bridge. This does not exclude such graphs at larger orders.
- The strict bridge reduction therefore settles all 9 bridge-containing graphs in the census. For all 14,116 bridgeless graphs, the Tutte proof guarantees a perfect matching of K=H-{s,t}.
- Added experiments/results/case-c-bridge-profile-summary.json. It records the exact per-order bridge-class counts and consequences.
- Enhanced case_c_bridge_profile.py to profile the cubic completion G=K+ab: connectedness, cubicity, twin-freeness, triangles and the pairs of twins if present. This is important because the 2016 Foucaud-Henning matching proof assumes that its cubic input graph is twin-free; the completion may acquire twins when ab is added.
- The user has not yet run the enhanced completion-profile version. No twin-freeness count for the completed graphs is claimed yet.


## 2026-12-13 — Case-C completion-profile regression test and next theorem target

- Added experiments/tests/test_case_c_bridge_profile.py. It checks the cubic completion on a documented bridgeless order-10 Case-C graph: the completion is connected, cubic, twin-free and triangle-free.
- Updated the experiment instructions to use the persistent ~/graph-census-data streams rather than temporary /tmp paths.
- The next profile run will count how many of the 14,116 bridgeless Case-C graphs have a twin-free cubic completion G=K+ab. If G is twin-free, the hypotheses of Foucaud-Henning's 2016 cubic matching theorem are available, but that theorem by itself does not impose the required anchored condition a,b in D. The proof adaptation must preserve both anchored endpoints.

 
## 2026-12-13 — Enhanced cubic-completion profile and anchored matching lemma

- User ran the enhanced Case-C bridge profiler on the complete order-10-through-18 streams. All 14,125 completions are connected cubic graphs. Across all Case-C graphs, 13,653 completions are twin-free, 472 have twins, 11,375 are triangle-free, 2,750 contain triangles, and 11,079 are both twin-free and triangle-free. The cores have twins in 176 cases.
- All nine bridge-containing examples are included in the profiler output: all nine cores are twin-free; six cubic completions are twin-free and three have twins; six completions contain triangles and three are triangle-free. Subtracting these gives, among the 14,116 bridgeless Case-C graphs, 13,647 twin-free completions and 469 twinful completions. Among the bridgeless completions, 11,372 are triangle-free, 2,744 contain triangles, and 11,079 are both twin-free and triangle-free.
- The Foucaud-Henning 2016 cubic matching theorem requires twin-freeness but not triangle-freeness. Its hypotheses therefore apply to 13,647 of the 14,116 bridgeless cubic completions, not merely to the 11,079 triangle-free twin-free subset.
- Expanded proofs/anchored-perfect-matching-transversal.md to make explicit why the anchored matching minimization and the auxiliary 4-cycle matching switch preserve both anchors. The argument fixes a perfect matching M avoiding ab, minimizes bad pairs among its anchored transversals, and uses a non-anchor selected endpoint for every bad-cycle dependency. The auxiliary switch M' is also perfect and avoids ab.
- Added experiments/tests/test_anchored_matching_transversal.py. It exhaustively tests all perfect matchings and all allowed anchor edges in the cube, triangular prism and Petersen graph. These are regression checks, not a proof for arbitrary cubic graphs.
- The remaining Case-C challenge is terminal-cleanliness: the matching mates of a,b must have an additional selected neighbour so that the new terminals s,t do not duplicate singleton signatures {a},{b}. The 469 bridgeless completions with twins are outside the hypotheses of the anchored cubic proposition and require a separate method.


## 2026-12-13 — Anchored completion transversal and terminal-clean diagnostic

- Audited the anchored perfect-matching proposition against the local exchange and dependency-tree proof in Foucaud–Henning (2016). The minimization is over all anchored transversals of one fixed perfect matching M; flipping a non-anchor selected endpoint stays in that family. The auxiliary 4-cycle switch changes M to another perfect matching M' and D to D', but it preserves both anchors because the removed selected vertex is non-anchor and the inserted vertex is outside the anchored set. The switch also cannot introduce ab into M'.
- Added exhaustive small-graph regression tests: for every perfect matching M and every edge ab not in M, the cube, triangular prism and Petersen graph have an anchored LD matching transversal.
- Added experiments/case_c_terminal_clean_audit.py. For one deterministic core perfect matching per Case-C graph, it enumerates every anchored orientation and compares direct LD verification in the cubic completion G with direct LD verification in H. It records whether failures are caused by duplicating terminal signatures {a} or {b}.
- Added test_case_c_terminal_clean_audit.py using the order-10 graph6 instance I?b@f@WF?. For the specified matching, all four anchored transversals are enumerated; three locate-dominate G, two also locate-dominate H, and one fails only because the matching mate of a has singleton signature {a}.
- This diagnostic profiles only one matching per graph. A failure for that matching is not a graph-level obstruction: another core perfect matching may admit a terminal-clean orientation. The full Case-C matching census already found a terminal-clean witness for every graph through order 18.
- Updated README and Project 001 with the completion eligibility count: 13,647 of 14,116 bridgeless Case-C completions are twin-free and hence satisfy the cubic theorem's graph hypotheses. Triangles are allowed by Foucaud–Henning's theorem.

## 2026-12-13 — Exhaustive alternate-matching terminal-clean search

- The one-matching terminal-clean audit found a terminal-clean transversal for 13,965 of the 14,125 Case-C graphs through order 18. Its deterministic maximum matching failed for the remaining 160 graphs (1, 1, 2, 14 and 142 by orders 10, 12, 14, 16 and 18 respectively). These are failures of the selected matching only, not graph-level counterexamples.
- In the two displayed order-18 failures, exhaustive enumeration of the core perfect matchings found alternative terminal-clean transversals. The first example has 33 core perfect matchings, 15 of which admit at least one terminal-clean orientation; the second has 26 perfect matchings, 11 of which do. Both examples therefore demonstrate why a single-matching negative result is inconclusive.
- Added experiments/case_c_terminal_clean_all_matchings.py. It tests the deterministic matching first, then enumerates every other core perfect matching only for graphs where the first matching fails. For each matching it checks every anchored endpoint orientation directly in both H and its cubic completion.
- Added test_case_c_terminal_clean_all_matchings.py for the two order-18 examples and documented the full-census command in experiments/README.md. The test suite's GitHub Actions run 198 completed successfully on commit 7444ef82c26f74a8b578e8dae37bb75145791e1c.
- The user ran the all-perfect-matching audit on the complete persistent order-10-through-18 graph6 streams. All 13 regression tests passed. Of 14,125 Case-C graphs, the first deterministic matching succeeded for 13,965; the remaining 160 were all recovered by an alternative perfect matching. There were zero cases exhausted without a terminal-clean transversal.
- Per order, the initial failures/recoveries were 1/1 (n=10), 1/1 (n=12), 2/2 (n=14), 14/14 (n=16), and 142/142 (n=18). The audit tested 14,335 perfect matchings in total and checked 12,604 additional anchored orientations after initial failures. The search stopped at the first witness, so it did not enumerate all perfect matchings of graphs already solved.
- Every witness was directly checked as an LD-set in the original H, and has size n/2-1. This includes all 14,116 bridgeless Case-C examples, including the 469 whose cubic completions are twinful, and all nine bridge-containing examples (which are independently covered by the bridge reduction).
- Added the machine-readable aggregate experiments/results/case-c-terminal-clean-all-matchings-summary.json; updated the experiment README and Project 001 status with the finite results. The research-checks CI workflow passed on the code/test commit before these documentation-only census-result updates.
- The current finite evidence supports the terminal-clean Case-C matching-transversal conjecture: every Case-C graph in the tested orders has a core perfect matching and an orientation selecting a,b that is an LD-set of H. The arbitrary-order statement remains unproved.

## 2026-12-13 — Alternating-cycle analysis of successful matching repairs

- The next experiment is to understand the 160 alternate-matching recoveries structurally, rather than merely record that a suitable matching exists.
- Extended experiments/case_c_terminal_clean_all_matchings.py to decompose the symmetric difference between the first deterministic matching and the first successful alternate matching. Since both are perfect matchings, the difference is a vertex-disjoint union of even alternating cycles.
- For each recovered graph, the audit now records the initial and alternate edges on every cycle, the cycle lengths, matching distance, and rank of the first successful alternate matching.
- It additionally enumerates every subset of the alternating cycles in that symmetric difference. Each subset defines a hybrid perfect matching. Every anchored orientation of those hybrid matchings is checked directly in H, and the smallest successful partial switch is recorded, minimizing the number of replaced matching edges. This is a local minimum within the symmetric difference of the first successful alternate matching, not a global minimum over all perfect matchings.
- Added regression tests for alternating-cycle decomposition, matching reconstruction, and direct LD verification of a partial cycle-switch witness. GitHub Actions run 207 completed successfully.
- Next run the updated all-matching audit on the complete persistent graph6 streams and inspect recovery_analysis.histograms and recovery_analysis.recovery_records. The main theorem opportunity is to determine whether a single short alternating-cycle switch always suffices, or whether multi-cycle repairs reveal a more general bounded exchange principle.


## 2026-12-13 — One-cycle exchange-neighbourhood audit added

- Added `experiments/case_c_one_cycle_exchange_audit.py` to test the one-cycle repair conjecture on the 160 graphs whose first deterministic core perfect matching failed in the previous all-matchings census.
- For each stored initial matching, the new audit enumerates every simple alternating cycle of the core, with undirected cycles deduplicated modulo rotation and reversal. It flips each cycle individually and exhaustively checks every anchored endpoint orientation by direct locating-dominating verification in the original graph H.
- The output records the number of alternating cycles examined, successful single-cycle switches, shortest successful cycle length, matching-edge changes, and per-order histograms. It also preserves witnesses for successful switches.
- Added regression tests for a single alternating 4-cycle, disjoint alternating cycles, and the two documented order-18 recovery graphs.
- **Run status:** the new exhaustive census has not yet been run on the user's persistent graph6/audit data. No one-cycle census conclusion is claimed here. A negative result for a graph would rule out only the one-cycle exchange neighbourhood of its stored initial matching.


## 2026-12-13 — Completed exhaustive one-cycle exchange census through order 18

- The user ran `case_c_one_cycle_exchange_audit.py` on the 160 recovery records from the preceding all-matchings audit. Python compilation succeeded and all 19 regression tests passed.
- The audit enumerated every simple alternating cycle relative to each of the 160 stored failed initial matchings, flipped each cycle individually, and checked every anchored orientation by direct locating-dominating verification in the original graph H.
- All 160 graphs have at least one successful one-cycle repair; zero have no repair in this one-cycle neighbourhood. The audit examined 1,716 alternating cycles, found 1,246 successful single-cycle switches, and checked 104,532 anchored orientations.
- The shortest successful cycle lengths are distributed as: 4 (9 graphs), 6 (66), 8 (70), 10 (14), and 12 (1). Hence every tested failure has a one-cycle repair replacing at most six matching edges. 145/160 have a repair of length at most 8, and 159/160 have one of length at most 10.
- The successful-cycle length histogram across all cycles (not just the shortest per graph) is 4:10, 6:79, 8:164, 10:298, 12:352, 14:245, 16:98. There are 470 examined one-cycle switches with no terminal-clean orientation (1,716 examined minus 1,246 successful).
- The per-order breakdown and complete aggregate counts are stored in `experiments/results/case-c-one-cycle-exchange-summary.json`.
- This is exhaustive for the specified 160 graphs and their one stored initial matching each. It does not prove that arbitrary failed perfect matchings have one-cycle repairs, nor does it establish an arbitrary-order bound. The observed maximum shortest repair length 12 is a finite-order pattern and motivates a bounded-exchange conjecture, not a theorem.


## 2026-12-13 — All-starting-matchings one-cycle audit implemented

- Added `experiments/case_c_all_starting_matchings_audit.py`. Unlike the preceding one-cycle audit, it enumerates every core perfect matching for each of the 160 previously recovered Case-C graphs.
- Every matching is checked against all anchored orientations by direct LD verification in the original graph H. For each baseline-failing matching, every simple alternating cycle is enumerated and individually switched; every anchored orientation of every switched matching is checked. The audit does not stop after the first successful switch.
- The exceptional order-18 regression graph is exhaustively checked across all 13 core perfect matchings: five baseline successes and eight baseline failures, all eight repaired by a one-cycle switch. The fixture checks 66 alternating cycles, 30 successful switches, and shortest repair lengths 10 (six matchings) and 12 (two matchings).
- Added three tests, a reproducible run guide, and a README entry. GitHub Actions Research checks run 214 passed, including the full Project 001 Python regression suite.
- **Full-census status at implementation:** the 160-graph run had not yet been performed when this entry was first written. It was subsequently completed; see the next dated entry.


## 2026-12-13 — Completed all-starting-matchings one-cycle audit

- User ran `case_c_all_starting_matchings_audit.py` on the complete recovery-record input from `case_c_terminal_clean_all_matchings.py`. All 22 Project 001 Python regression tests passed before the run.
- The input was complete: 160/160 recovery graphs were processed. The program enumerated every core perfect matching in each graph, for 2,410 perfect matchings in total.
- Of the 2,410 matchings, 1,654 had an anchored endpoint orientation directly verified as an LD-set of H at baseline. The other 756 had no successful baseline orientation.
- For each of the 756 failing matchings, every simple alternating cycle was enumerated, flipped individually, and every anchored orientation of each switched matching was checked directly in H. All 756 had at least one successful single-cycle repair; zero were unrepaired.
- The audit examined 7,519 alternating cycles, of which 4,903 switches were successful. It checked 147,520 baseline orientations and 464,392 orientations after cycle switches.
- The shortest successful repair-cycle length histogram over the 756 baseline failures is 4:116, 6:338, 8:240, 10:60, 12:2. Thus no shortest repair in the tested sample required replacing more than six matching edges.
- Per-order PM counts and results: n=10: 4 PMs (2 baseline successes, 2 repaired failures); n=12: 8 (4, 4); n=14: 21 (13, 8); n=16: 157 (109, 48); n=18: 2,220 (1,526, 694). Every baseline failure in every order was repaired.
- Added `experiments/results/case-c-all-starting-matchings-summary.json` with aggregate and per-order counts and cycle-length histograms. The full per-graph/per-matching JSONL remains in the user's local `~/graph-census-data/case-c-all-starting-matchings.jsonl`.
- **Scope:** this is exhaustive for every core perfect matching of the 160 graphs that were recovered by switching away from their first deterministic matching. It does not enumerate all perfect matchings of the other 13,965 Case-C graphs whose first deterministic matching worked. It is finite evidence, not an arbitrary-order theorem.


## 2026-12-13 — Exact Case-C terminal-obstruction and MUS classification

- Added `experiments/case_c_terminal_obstruction_audit.py` to reconstruct the terminal and alternating-4-cycle clauses from Lemma 2.1 of `proofs/case-c-matching-transversal-criterion.md`.
- The script checked the formula against direct LD verification for every anchored orientation of all 2,410 perfect matchings in the 160 uploaded recovery graphs. The satisfying assignments agreed exactly in all 2,410 matching profiles.
- It enumerated all inclusion-minimal unsatisfiable subsets (MUSes) for the 756 baseline-failing matchings. The failures split into 700 terminal-blocker cases, 45 adjacent-anchor-mate terminal-rooted-square cases, and 11 nonadjacent-anchor-mate two-square cases.
- MUS sizes: 700 size-two cores ({T_a,T_b}); 53 size-three cores ({T_a,T_b,C_4}); and 11 size-four cores ({T_a,T_b,C_4,C_4}). There are 748 failing matchings with one MUS and eight with two. Every MUS contains both terminal clauses; the C4 clauses alone are satisfiable in all 756 cases.
- In the 45 terminal-rooted-square cases, 24 have an a-side square only, 13 a b-side square only, and eight have both. In every MUS, the square clause is the complement of the two forced terminal unit clauses.
- In the 11 two-square cases, the four clauses in the unique MUS are all four sign patterns on the same two Boolean variables.
- The uploaded JSONL contains 1,039 tied shortest-repair certificates. Every one touches the local support of its classified obstruction. In the 700 terminal-blocker cases the support is the three edges (aa',bb',xy); in both C4 classes every certificate meets a C4 clause vertex. All 31 length-four shortest repairs in the 45-case terminal-rooted-square class are exactly the square giving the MUS clause.
- Added the machine-readable aggregate `experiments/results/case-c-terminal-obstruction-summary.json`, a detailed experiment note, and three graph6 regression fixtures. This finite classification suggests but does not prove the general obstruction-classification lemma. The 160 recovery graphs are a strict subset of the full 14,125-graph Case-C census, and other perfect matchings of the remaining 13,965 graphs were not enumerated.


- GitHub Actions Research checks run 222 passed all 25 Project 001 Python tests, including the three new obstruction-classification fixtures.


## 2026-12-13 — MUS-support invariance and necessary exchange condition

- Proved `proofs/case-c-mus-support-exchange-lemma.md`: if a new perfect matching preserves every matching edge incident with the anchors and with all raw vertices in an unsatisfiable clause subfamily (mathcal U), then every clause in (mathcal U) persists with the same Boolean meaning. Thus the new anchored-transversal formula remains unsatisfiable.
- Corollary: a successful one-cycle repair must flip at least one matching edge in the MUS support. This gives a necessary condition and a pruning rule; it does not guarantee that any support-intersecting cycle repairs the formula.
- The Type-I/II/III support sets in the observed census are ({aa',bb',xy}), ({aa',bb',xx',yy'}), and ({aa',bb',e,f}), respectively.
- Enhanced the obstruction classifier to reconstruct these support edges directly from raw MUS clauses, check every stored shortest-repair certificate against them, and output semantic support-edge switch patterns. Added regression assertions for all three obstruction fixtures.
- Next proof target: for each obstruction configuration, construct a support-intersecting alternating cycle whose flip makes the full formula satisfiable. The obstruction trichotomy and this exchange-existence claim remain conjectural beyond the finite sample.

- GitHub Actions Research checks run 229 passed all 25 Project 001 Python tests after adding exact MUS-support reconstruction and support-set regression assertions. An earlier CI failure was caused by an incorrect expected support edge in the Type-I fixture; the fixture was corrected to the actual set {(0,5),(2,9),(4,8)}.

## 2026-12-13 — MUS-support switch-pattern audit finalized

- Regenerated the tracked obstruction summary from the enhanced classifier output. The complete regression suite passed all 25 tests.
- All 1,039 stored shortest-repair certificates intersect the matching-edge support of their corresponding MUS.
- Type I (957 certificates): 452 switch only xy, 153 switch aa' and bb', 130 switch aa' and xy, 216 switch bb' and xy, and six switch all three support edges.
- Type II (65 certificates): 12 switch one support edge, 31 switch two, and 22 switch three. The semantic patterns are recorded in the machine-readable summary.
- Type III (17 certificates): 12 switch one support edge and five switch all four support edges.
- Support-edge cardinality histograms: Type I (452, 499, 6) for one, two, three edges; Type II (12, 31, 22); Type III (12, 0, 0, 5) for one through four edges.
- These counts concern stored shortest certificates only. They are not a classification of every possible successful exchange.
- The Type III variable labels are canonical Boolean-variable indices, not invariant graph-theoretic labels.


## 2026-12-13 — Dual terminal-rooted-square obstruction discovered

- Found an explicit 14-vertex Case-C graph (graph6 \`M?@Ki@gc@aCI_?A?_\`) and a core perfect matching with adjacent anchor mates, compatible terminal clauses, and no terminal-clean anchored LD orientation.
- The terminal clauses force vertices 3 and 1. The a-side square \`0-6-3-9-0\` then forces 11, while the b-side square \`4-5-1-8-4\` forces 2. Since 2-11 is a matching edge, the formula is unsatisfiable.
- Neither C4 clause alone is complementary to the terminal unit clauses. Together they form an inclusion-minimal four-clause MUS consisting of both terminal clauses and both terminal-rooted-square clauses.
- All 16 anchored orientations were checked directly; none is an LD-set for this matching. The core has ten perfect matchings, nine of which admit a terminal-clean anchored LD transversal. Thus this is a fixed-matching obstruction, not a graph-level counterexample to the Case-C matching-transversal conjecture.
- The displayed failed matching is repaired by flipping the single alternating 4-cycle `2-10-7-11-2`: remove `2-11,7-10`, add `2-10,7-11`. The repaired matching has exactly one satisfying anchored orientation, `D={0,1,2,3,4,11}`, directly verified as an LD-set. The switch changes the MUS-support edge `2-11`.
- This refutes the proposed single-square adjacent-anchor-mate lemma and shows that the three observed MUS types are not an exhaustive classification for arbitrary Case-C fixed matchings. The previous classification remains valid on its stated 756-matching sample.
- Added \`proofs/case-c-adjacent-anchor-mate-obstruction-counterexample.md\` and regression fixture \`experiments/tests/test_case_c_adjacent_anchor_mate_counterexample.py\`. The new regression's three tests passed in GitHub Actions run 234 (28 Project 001 tests total).
- Revised proof target: classify the residual C4 formula after substituting the two adjacent-case terminal units, including possible multi-square chains that force both endpoints of a matching edge. No new universal classification theorem is claimed.


## 2026-12-14 — Case-C MUS implication-path audit completed

- Added `experiments/case_c_mus_implication_path_audit.py` as an independent post-processing audit of the generic all-matchings MUS JSONL. It constructs the 2-SAT implication graph from binary C4 clauses and searches both terminal-to-complement directions.
- The implementation does not assume a path-length bound. It reports nonbinary C4 clauses, missing paths, unexpected clause types, and paths that do not use every C4 clause in the MUS exactly once.
- Added eight regression tests covering zero-, one-, two-, and three-edge paths; an actual signed order-16 pattern; a no-path formula; a nonbinary C4 clause; an incomplete path certificate; and JSONL parsing.
- On the user's complete order-14 and order-16 all-matchings MUS files, the audit processed both input files completely and analysed all 295 MUSes: 40 at order 14 and 255 at order 16.
- Every one of the 295 MUSes had a valid terminal implication-path certificate. The combined path-length histogram is 0:251, 1:36, 2:8. The counts of C4 clauses in the MUSes are exactly the same: zero:251, one:36, two:8.
- Every C4 clause appearing in these MUSes was binary, and every path used every C4 clause exactly once. The audit reported zero nonbinary cases, zero missing paths, zero incomplete certificates, and an empty anomaly histogram.
- The full Project 001 test suite passed all 40 tests in 0.171 seconds on the user's machine. The script had also passed a synthetic 255-MUS end-to-end exercise before the actual census files were run.
- Added the tracked aggregate `experiments/results/case-c-mus-implication-path-summary-orders14-16.json`, the experiment note `experiments/case-c-mus-implication-path-audit.md`, and the README run guide.
- This verifies the implication-path property for the MUSes in the complete finite order-14 and order-16 samples. It does not prove the property for arbitrary-order Case-C graphs. In particular, no maximum path length is built into the implementation.


## 2026-12-14 — General 2-SAT certificate and correction to the Case-C MUS conjecture

- Re-examined the proposed statement that every Case-C MUS has two terminal unit clauses. The existing nonadjacent-anchor-mate Type-III regression fixture is a counterexample: its unique four-clause MUS contains two binary terminal clauses and two binary C4 clauses, realizing all four sign patterns on two Boolean variables.
- This shows the terminal-unit implication-path formulation is only a special case. It must not be used as the general Case-C conjecture.
- Proved the general minimal-unsatisfiable-2-SAT path-pair lemma: in any finite inclusion-minimal unsatisfiable 2-CNF, there is a variable x with paths x to not-x and not-x to x in the implication graph, and the union of the clauses used by the two paths contains every clause of the MUS. The proof is an immediate consequence of the standard 2-SAT SCC criterion and MUS minimality; it is not a new graph-theoretic theorem.
- Added the generic script experiments/case_c_mus_2sat_certificate_audit.py. It handles unit and binary terminal clauses, builds implications from every clause in the MUS, searches contradictory path pairs, and explicitly checks full clause coverage.
- Added regression tests including the exact pre-existing Type-III graph6/matching fixture, complementary terminal units, the one- and two-square unit-terminal cases, the all-four-sign-pattern formula, longer paths, nonbinary clauses, and incomplete clause coverage.
- Added the proof note proofs/case-c-2sat-mus-implication-certificate.md and documentation links.
- Revised candidate graph conjecture: every MUS of an unsatisfiable Case-C fixed-matching formula consists entirely of unit and binary clauses. A stronger observed version says every MUS contains both terminal clauses. Both remain conjectural.
- The existing complete order-14/order-16 sample supports the revised conjecture for 295 MUSes; the earlier 756-failure obstruction sample contributes 764 MUSes, including the Type-III binary-terminal exception. The samples overlap in graph orders and must not be added as independent observations.
- Next verification: run the generic full 2-SAT audit on the actual order-14 and order-16 files, and retain any future nonbinary MUS as a counterexample rather than suppressing it.


- Extended the 2-SAT audit reader to accept the legacy case_c_terminal_obstruction_graph JSONL format as well as the generic all-matchings MUS format. It reconstructs each legacy MUS by selecting its clause_indices from the exact stored criterion_clauses, so the previous 764-MUS sample can be independently checked without rerunning graph construction inside the 2-SAT auditor.
- Added a regression that parses a legacy Type-III four-clause record and verifies full contradictory-path-pair coverage.
- GitHub Actions Research checks runs 243, 245 and 246 passed on this PR branch, including the exact Type-III graph/matching regression and legacy JSONL reconstruction test.
- The next machine-data checks are to run the auditor on the order-14/order-16 generic MUS files (295 MUSes) and on a regenerated legacy obstruction JSONL (764 MUSes).


## 2026-12-14 — Full 2-SAT MUS certificate audits completed

- Ran `case_c_mus_2sat_certificate_audit.py` on the complete order-14 and order-16 generic all-matchings MUS JSONL files. Both inputs report complete processing.
- The audit analysed 295 MUSes (40 at order 14 and 255 at order 16). All 295 were 2-CNF and all 295 had contradictory implication paths x to not-x and not-x to x whose combined clause IDs cover every MUS clause. No nonbinary clauses or anomalies occurred.
- The clause-width incidence histogram for this data is 590 unit and 52 binary clause occurrences. The total number of directed implication edges in the selected path pair is 2 for 251 MUSes, 4 for 36, and 6 for eight.
- Regenerated the earlier terminal-obstruction JSONL from the all-starting-matchings input for the 160 recovery graphs and ran the same generic auditor. It processed all 764 MUSes from 756 failing matchings among 2,410 perfect matchings.
- All 764 legacy-sample MUSes were also 2-CNF and had complete contradictory path-pair certificates. No nonbinary clauses or anomalies occurred. Clause-width incidences: 1,506 unit and 97 binary. Total path-pair implication-edge counts: 2 for 700 MUSes and 4 for 64.
- The two audited collections overlap in graph orders and may overlap in graph/matching records. Their counts are reported separately, not summed as independent samples.
- Added `experiments/results/case-c-mus-2sat-certificate-summary.json` with both datasets, histograms, validation and scope limitations.
- User's full local Project 001 suite passed 49 tests. GitHub Actions Research checks run 247 passed after adding legacy input support.
- These results strongly support the Case-C binary-MUS conjecture for the audited finite samples, including non-unit-terminal Type-III cores. They do not prove it for arbitrary order or every possible Case-C graph/matching. The complete all-perfect-matchings MUS census at order 18 remains unperformed.

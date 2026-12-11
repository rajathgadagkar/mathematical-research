# Two-edge-cut decomposition of the bridgeless extremal examples

**Run date:** 2026-12-11  
**Source graphs:** the five bridgeless, vertex-connectivity-2, edge-connectivity-2 extremal graphs identified in the order-14 and order-16 structural census.

Each graph has exactly one 2-edge cut under exhaustive pairwise edge-removal checks. Removing that cut yields two connected components. Each component has exactly two degree-2 terminals, all other vertices degree 3.

A second, bit-mask exhaustive subset implementation independently confirmed the set-based NetworkX locating-domination values and minimum-set counts below.

## 1. The five cut decompositions

| Order | graph6 | 2-edge cut | Component orders | Whole-graph gamma_LD |
|---:|---|---|---|---:|
| 14 | M??CEB_WPoAoB_F?? | (0,6), (2,10) | 6 + 8 | 6 |
| 14 | M??CEBAWOsE_J?F?? | (2,9), (6,10) | 6 + 8 | 6 |
| 16 | O????B_sDOM?D_BO@W?M? | (3,12), (4,10) | 8 + 8 | 7 |
| 16 | O???C@_eCgB_R?W_CW?F? | (0,7), (1,12) | 8 + 8 | 7 |
| 16 | O???C@_cMAKGJ?E_Ao?[? | (2,12), (3,9) | 8 + 8 | 7 |

All ten components are connected, twin-free, subcubic, have no articulation vertex, and have vertex- and edge-connectivity 2. Each has exactly two degree-2 terminals.

## 2. Five rooted two-terminal component types

The ten components fall into five isomorphism types when the pair of degree-2 terminals is marked as an unordered root set. The labels P–T are local labels for this analysis.

| Type | Order | gamma_LD | Number of minimum LD sets | Both terminals selected | Exactly one selected | Neither selected | Triangles | Girth | Diameter |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| P | 6 | 3 | 16 | 4 | 8 | 4 | 1 | 3 | 2 |
| Q | 8 | 4 | 40 | 12 | 16 | 12 | 0 | 4 | 3 |
| R | 6 | 3 | 14 | 4 | 6 | 4 | 2 | 3 | 3 |
| S | 8 | 3 | 4 | 0 | 0 | 4 | 0 | 4 | 3 |
| T | 8 | 3 | 3 | 0 | 0 | 3 | 1 | 3 | 3 |

The component pairings in the five whole graphs are:

| Order | Rooted type pair | Sum of standalone component gamma_LD | Whole-graph gamma_LD |
|---:|---|---:|---:|
| 14 | P + Q | 3 + 4 = 7 | 6 |
| 14 | R + Q | 3 + 4 = 7 | 6 |
| 16 | Q + Q | 4 + 4 = 8 | 7 |
| 16 | Q + S | 4 + 3 = 7 | 7 |
| 16 | T + Q | 3 + 4 = 7 | 7 |

This is the first important contrast with the bridge case. For the first three examples, the whole graph saves one selected vertex relative to the sum of the standalone component optima. The final two already have a component gamma_LD sum equal to the whole-graph optimum.

## 3. Exact minimum-set comparison

For each component pair, all pairs of standalone minimum LD sets were combined and checked in the original whole graph. Every such union was a locating-dominating set in these five examples.

| Rooted type pair | Product of local minimum-set counts | All unions valid? | Number of whole-graph minimum LD sets | Component-size split among whole-graph minima |
|---|---:|---|---:|---|
| P + Q | 16 × 40 = 640 | Yes, 640/640 | 176 | (2,4): 112; (3,3): 64 |
| R + Q | 14 × 40 = 560 | Yes, 560/560 | 200 | (2,4): 144; (3,3): 56 |
| Q + Q | 40 × 40 = 1,600 | Yes, 1,600/1,600 | 288 | (4,3): 144; (3,4): 144 |
| Q + S | 40 × 4 = 160 | Yes, 160/160 | 684 | (4,3): 524; (3,4): 160 |
| T + Q | 3 × 40 = 120 | Yes, 120/120 | 582 | (3,4): 414; (4,3): 168 |

The component-size splits are in the ordering used for the two components in the corresponding graph6 decomposition. They show that a global minimum set can use one fewer vertex than the standalone gamma_LD number in one component, while the other side compensates. This boundary effect is what lowers the whole-graph value in the first three examples.

The fact that all products of local minimum sets are valid is specific to these five decompositions. It is not claimed as a general two-edge-cut gluing lemma.

## 4. Why the bridge proof does not immediately generalize

For a bridge, there is exactly one attachment vertex on each side. The bridge-gluing lemma guarantees that the union of component LD sets is an LD set of the whole graph.

For a 2-edge cut, each side has two attachment vertices. Their signatures can acquire selected vertices from the opposite component, and signatures at different terminals can potentially collide. Moreover, global minimum sets can exploit these external vertices to reduce the number selected inside one component below that component's standalone gamma_LD number.

All ten components here are twin-free, so Proposition 10 of Chakraborty, Hakanen and Lehtilä gives the ordinary bound gamma_LD(H) <= |V(H)|/2. Since their orders are even, this alone only yields a sum of n/2, not n/2 - 1. The savings in the first three whole graphs must come from the two-terminal interface.

## 5. Next mathematical object: a two-terminal interface profile

For a component H with terminals p and q, introduce a finite boundary-state profile that records:
- which terminals are selected;
- whether their external neighbours in the other component are selected;
- the signatures of p and q, including the external selected vertices;
- the minimum number of selected internal vertices needed to keep all internal outside vertices dominated and pairwise distinguished.

The two component profiles could then be combined while explicitly checking cross-component signature collisions. The target is a valid composition theorem or inequality for a 2-edge cut that explains when a one-unit saving below n/2 is forced.

This is a research programme suggested by five finite examples, not a proved general bound.


## 6. Exhaustive two-terminal interface profiles

The reproducible enumerator is `experiments/two_terminal_interface.py`, with the five graph6/cut records in `experiments/two-edge-cut-cases.json`. For a side H with terminals t1,t2, external mask e∈{0,1,2,3} indicates which opposite-side terminal endpoints are selected. For each subset D⊆V(H), the program computes the signatures of vertices outside D, adding the corresponding opposite endpoint to a terminal's signature when its external-mask bit is set. It retains exactly those configurations whose local signatures are nonempty and pairwise distinct.

The minimum internal costs and counts from the exhaustive run are:

| Rooted type | Order | External mask 00 | Mask 01 | Mask 10 | Mask 11 |
|---|---:|---:|---:|---:|---:|
| P | 6 | 3 (16) | 2 (3) | 2 (3) | 2 (6) |
| Q | 8 | 4 (40) | 3 (4) | 3 (4) | 3 (12) |
| R | 6 | 3 (14) | 2 (3) | 2 (3) | 2 (8) |
| S | 8 | 3 (4) | 3 (12) | 3 (12) | 3 (24) |
| T | 8 | 3 (3) | 3 (13) | 3 (9) | 3 (19) |

Each cell is minimum number of selected vertices in the component (number of configurations attaining that minimum). Mask bits are in the order of the two cut edges in the manifest; mask 01 means the external mate of the first terminal is selected, and mask 10 means the external mate of the second terminal is selected. The asymmetry of T between masks 01 and 10 is real: its two marked terminals are not interchangeable by an automorphism preserving the component.

The component profiles are necessary but not sufficient on their own for composition. The exhaustive combination step found:

| Whole graph order/type pair | Locally compatible configuration pairs | Pairs that are globally LD in the glued graph | Cross-component signature conflicts |
|---|---:|---:|---:|
| 14: P+Q | 6,577 | 6,487 | 90 |
| 14: R+Q | 6,601 | 6,501 | 100 |
| 16: Q+Q | 22,301 | 21,901 | 400 |
| 16: Q+S | 23,693 | 23,297 | 396 |
| 16: T+Q | 23,318 | 22,919 | 399 |

So a composition theorem must track the terminal signatures well enough to rule out cross-component collisions. Merely recording the minimum cost for each external mask is insufficient.

The whole-graph minimum values and counts agree with the earlier exact whole-graph checks: 6 with 176 minimum sets (P+Q), 6 with 200 (R+Q), 7 with 288 (Q+Q), 7 with 684 (Q+S), and 7 with 582 (T+Q).

### Interpretation

The external terminal state can reduce the minimum internal cost of some components: P and R drop from 3 to 2 when at least one external endpoint is selected; Q drops from 4 to 3; S and T retain their standalone minimum cost. This identifies the mechanism behind several one-vertex savings, but the cross-conflict counts show that the two sides cannot be composed using costs alone. A useful interface state must also encode the signatures of outside vertices adjacent to terminals, especially the signatures of the two terminals themselves.


## 7. Exact interface criterion

A general exact criterion for composing two side-admissible configurations over a 2-edge cut is now proved in `proofs/two-edge-cut-interface-criterion.md`. It shows that cross-side signature collisions can only occur in three forms:

1. an A-terminal and a B-internal vertex, when the terminal has no local selected neighbour, its opposite endpoint is selected, and an internal vertex on the other side has singleton signature equal to that endpoint;
2. an A-internal vertex and a B-terminal, symmetrically;
3. two terminals on opposite sides, whose two local signature portions exactly equal the selected opposite boundary-terminal singletons (or the empty set).

Two internal vertices on opposite sides cannot collide, because their nonempty signatures lie in disjoint selected vertex sets.

For each component, the exact finite compressed state therefore records the two-terminal selection mask, the local signature class of each unselected terminal (empty, exactly the other selected terminal, or containing an internal selected vertex), and for each selected terminal a singleton-witness flag indicating whether an internal vertex has signature consisting solely of that terminal. Together with side-admissibility, these states are sufficient to decide whether a pair of configurations composes to a whole-graph LD set.

## 8. Interpretation of the latest collision diagnostics

The previous diagnostic version recorded only the first duplicate found for each invalid configuration pair. Across the five cut decompositions, those first-found categories were:
- first-side internal versus second-side terminal: 50, 60, 200, 216 and 185 (711 in total);
- first-side terminal versus second-side internal: 40, 40, 200, 180 and 214 (674 in total).

Thus all 1,385 invalid configuration pairs had a terminal–internal first obstruction. These are counts of invalid configuration pairs classified by their first collision, **not** counts of all duplicate-signature vertex pairs. A configuration pair may have more than one duplicate. The updated profiler now enumerates every duplicate-signature pair and reports both the number of invalid configuration pairs and the full collision-pair counts by category. The corrected all-pairs counts and the per-configuration multiplicity histogram are recorded below.


## 9. Latest all-collision diagnostic run

The updated `two_terminal_interface.py` now counts every duplicate-signature vertex pair, rather than only the first duplicate in each failing configuration pair. The user's corrected run gives:

| Example | Invalid configuration pairs | Total duplicate-signature pairs | First-side internal vs second-side terminal | First-side terminal vs second-side internal |
|---|---:|---:|---:|---:|
| Order 14, P+Q | 90 | 90 | 50 | 40 |
| Order 14, R+Q | 100 | 100 | 60 | 40 |
| Order 16, Q+Q | 400 | 400 | 200 | 200 |
| Order 16, Q+S | 396 | 396 | 216 | 180 |
| Order 16, T+Q | 399 | 401 | 185 | 216 |
| **Total** | **1,385** | **1,387** | **711** | **676** |

No terminal-terminal collision occurred in these five examples. Internal-internal collisions are impossible under side-admissibility by the exact interface criterion. In the T+Q example, the two extra duplicate pairs show that at least one invalid configuration pair contains more than one colliding vertex pair. The completed multiplicity histogram and exact examples are given in Section 10.

All collision pairs observed in the five examples are terminal–internal collisions, and the exact criterion shows these are singleton-signature collisions (the common signature is exactly the selected opposite terminal). This is a property of these five computations, not a universal fact for every two-edge sum.

**Scope:** the exact criterion and current code assume a matching 2-edge cut with four distinct terminals. A 2-edge cut with a shared endpoint requires a different boundary model.


## 10. Per-configuration collision multiplicity

The user reran the updated profiler after the multiplicity-histogram change. The histogram counts invalid configuration pairs by the number of duplicate-signature vertex pairs in that configuration pair.

| Example | Invalid configuration pairs | Histogram: duplicate pairs per invalid configuration |
|---|---:|---|
| Order 14, P+Q | 90 | 1: 90 |
| Order 14, R+Q | 100 | 1: 100 |
| Order 16, Q+Q | 400 | 1: 400 |
| Order 16, Q+S | 396 | 1: 396 |
| Order 16, T+Q | 399 | 1: 397; 2: 2 |

Thus, in the T+Q case, exactly 397 invalid configuration pairs have one duplicate-signature pair and exactly two invalid configuration pairs have two duplicate-signature pairs. No invalid configuration pair has three or more duplicate pairs. The total is therefore
\[
397 + 2\cdot 2 = 401
\]
duplicate-signature pairs across 399 invalid configuration pairs. The two-pair excess is fully explained by two configurations, each containing two distinct collisions; there is no triple collision.

The profiler reports the following two multiple-collision configurations:

| Field | Configuration 1 | Configuration 2 |
|---|---|---|
| Selected terminal masks (A,B) | (0,3) | (0,3) |
| External masks (A,B) | (3,0) | (3,0) |
| Selected vertices in A | {1,7,10} | {1,7,10} |
| Selected vertices in B | {3,4,12,13} | {3,5,12,14} |
| First duplicate | vertices (2,5), signature {12} | vertices (2,4), signature {12} |
| Second duplicate | vertices (9,14), signature {3} | vertices (9,13), signature {3} |

Both configurations have the same terminal-selection pattern: neither A terminal is selected, while both B terminals are selected. The two collisions are therefore two distinct terminal-to-internal obstructions in the same orientation, with different singleton signatures. Each configuration independently fails the whole-graph locating condition twice.

This completes the explanation of the 1,387-versus-1,385 discrepancy. It also shows why an interface implementation must retain the singleton-witness information separately for both selected terminals: one configuration can simultaneously trigger both terminal/internal collision conditions. The result is exhaustive for the five listed matching 2-edge-cut examples only; it is not a universal frequency or structural theorem.

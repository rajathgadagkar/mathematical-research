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

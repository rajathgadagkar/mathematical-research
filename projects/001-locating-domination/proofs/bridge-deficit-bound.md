# A one-unit deficit for connected twin-free cubic graphs with a bridge

**Status:** Proven corollary of a gluing lemma and a published subcubic bound.  
**Scope:** Connected, simple, twin-free cubic graphs containing at least one bridge.

## 1. Definitions and source theorem

For a graph (H), a locating-dominating set (Dsubseteq V(H)) dominates every vertex and gives distinct closed-neighbourhood (D)-signatures to vertices outside (D). For vertices outside (D), these signatures equal the open-neighbourhood intersections (N_H(v)cap D). The minimum size is (gamma_{LD}(H)).

Chakraborty, Hakanen and Lehtilä prove the following in Proposition 10 of *The (n/2)-bound for locating-dominating sets in subcubic graphs* (arXiv:2406.19278v2; *Graphs and Combinatorics* 42, article 72 (2026)):

> If (H) is a twin-free subcubic graph on (m) vertices without isolated vertices, then (gamma_{LD}(H)le m/2).

Source: https://arxiv.org/abs/2406.19278

The proposition is for twin-free subcubic graphs, not only for cubic graphs.

## 2. Bridge-gluing lemma

**Lemma.** Let (A) and (B) be vertex-disjoint graphs, choose (xin V(A)) and (yin V(B)), and let (G) be obtained from their disjoint union by adding the single edge (xy). If (D_A) and (D_B) are locating-dominating sets of (A) and (B), respectively, then (D_Acup D_B) is a locating-dominating set of (G). Consequently,
[
gamma_{LD}(G)leq gamma_{LD}(A)+gamma_{LD}(B).
]

**Proof.** Set (D=D_Acup D_B). Every vertex outside (D) already has a nonempty signature using selected vertices in its own side, so it remains dominated in (G).

Within (A), the only signature that can change is that of (x): it may acquire (y) if (yin D_B). Since (y
otin D_A), this new marker cannot occur in the signature of any other vertex of (A). Thus signatures remain pairwise distinct within (A). The same argument applies within (B).

It remains to rule out equality between a signature from (A) and one from (B). Every such signature contains a nonempty subset of selected vertices from its own side. The only possible selected vertex from the opposite side is the other bridge endpoint, and it can occur only in the signature of the endpoint incident with the bridge. If two cross-side signatures were equal, each would have to contain the opposite bridge endpoint as well as a nonempty local signature. This would require both bridge endpoints to be selected, but then neither endpoint is outside (D) and neither has a signature. Hence cross-side signatures cannot coincide. Therefore (D) is locating-dominating in (G). (square)

## 3. Bridge-deficit theorem

**Theorem.** If (G) is a connected twin-free cubic graph with a bridge and (n=|V(G)|), then
[
oxed{gamma_{LD}(G)leq n/2-1.}
]

**Proof.** Let (xy) be a bridge, and let (A) and (B) be the two components of (G-xy), with (xin A), (yin B).

Each component is connected and subcubic. In (A), the vertex (x) has degree 2 and every other vertex has degree 3. Likewise, (y) is the unique degree-2 vertex of (B). In particular, neither component has an isolated vertex.

Both (A) and (B) are twin-free. For pairs not involving the endpoint, their open and closed neighbourhoods are unchanged from (G). The endpoint has degree 2 in its component, while every other vertex has degree 3, so it cannot be an open or closed twin of another vertex.

By the handshaking lemma,
[
2|E(A)|=3|V(A)|-1.
]
Thus (|V(A)|) is odd; similarly (|V(B)|) is odd.

Apply Proposition 10 to each component. Since their orders are odd and locating-domination numbers are integers,
[
gamma_{LD}(A)leq rac{|V(A)|-1}{2},
qquad
gamma_{LD}(B)leq rac{|V(B)|-1}{2}.
]
The bridge-gluing lemma now gives
[
egin{aligned}
gamma_{LD}(G)
&leq gamma_{LD}(A)+gamma_{LD}(B)\
&leq rac{|V(A)|-1}{2}+rac{|V(B)|-1}{2}\
&=rac{n}{2}-1.
end{aligned}
]
(square)

## 4. Consequences

1. No connected twin-free cubic graph containing a bridge can attain (gamma_{LD}(G)=n/2).
2. Any example sought in Open Problem 22 must be bridgeless.
3. The working (n/2-1) bound is already proved on the entire bridge-containing subfamily. The unresolved part is the bridgeless subfamily.

This is a derived corollary of the published Proposition 10 and the bridge-gluing lemma. Its novelty relative to the existing literature has not yet been assessed; do not present it as a newly published result.

## 5. The five enumerated bridge-bearing extremal graphs

The five bridge-bearing examples among the 58 extremal graphs at orders 10–16 split into three rooted component isomorphism types. A rooted component is obtained by deleting the bridge and marking its unique degree-2 endpoint.

| Rooted type | Vertices | Degrees | Edges | (gamma_{LD}) | Number of minimum LD sets | Triangles | Girth | Diameter |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| A | 7 | one degree-2, six degree-3 | 10 | 3 | 14 | 1 | 3 | 3 |
| B | 7 | one degree-2, six degree-3 | 10 | 3 | 18 | 2 | 3 | 2 |
| C | 9 | one degree-2, eight degree-3 | 13 | 4 | 36 | 0 | 4 | 3 |

All three rooted types are twin-free, have no articulation vertex, and have vertex- and edge-connectivity 2. Labels A, B and C are local labels for this investigation, not canonical names.

| Order | Whole-graph graph6 | Bridge | Rooted component pair | Component (gamma_{LD}) sum | Whole-graph (gamma_{LD}) |
|---:|---|---|---|---:|---:|
| 14 | `M??CB@P[@oP_B_`_?` | (4,10) | A + A | 3 + 3 | 6 |
| 14 | `M?AA@ASe?wL?OoGo?` | (4,11) | A + B | 3 + 3 | 6 |
| 14 | `M?AA@_gIOpY?`_P_?` | (3,11) | B + B | 3 + 3 | 6 |
| 16 | `O???C@_SJ_U?b?Ao?w?[?` | (0,11) | C + A | 4 + 3 | 7 |
| 16 | `O??CA?_oeACWM?DG@c?w?` | (2,11) | C + B | 4 + 3 | 7 |

An exact re-enumeration of the five whole graphs found that every minimum locating-dominating set selects exactly 3 vertices in each 7-vertex component, or exactly 4 and 3 vertices in the 9- and 7-vertex components, respectively. Thus the whole-graph optimum equals the sum of the standalone component optima in all five cases.

Every pair of standalone minimum LD sets, one from each component, combines to a whole-graph LD set. The number of such pairs and the total number of whole-graph minimum LD sets are:

| Rooted pair | Product of component minimum-set counts | Whole-graph minimum LD sets |
|---|---:|---:|
| A + A | 14 × 14 = 196 | 276 |
| A + B | 14 × 18 = 252 | 324 |
| B + B | 18 × 18 = 324 | 372 |
| C + A | 36 × 14 = 504 | 640 |
| C + B | 36 × 18 = 648 | 768 |

The additional whole-graph minimum sets need not restrict to LD sets on both components separately: the selected opposite bridge endpoint can supply the missing domination or distinguish the degree-2 terminal. This is a concrete boundary effect, not a failure of the gluing upper bound.

## 6. Five bridgeless, 2-connected extremal examples

The other five low-connectivity extremal graphs have no bridges, vertex-connectivity 2 and edge-connectivity 2. An exhaustive check of vertex pairs found exactly four separating 2-vertex cuts in each graph. An exhaustive check of edge pairs found exactly one 2-edge cut in each graph.

| Order | graph6 | Unique 2-edge cut | Component sizes after deleting the cut |
|---:|---|---|---|
| 14 | `M??CEB_WPoAoB_F??` | (0,6), (2,10) | 8, 6 |
| 14 | `M??CEBAWOsE_J?F??` | (2,9), (6,10) | 8, 6 |
| 16 | `O????B_sDOM?D_BO@W?M?` | (3,12), (4,10) | 8, 8 |
| 16 | `O???C@_eCgB_R?W_CW?F?` | (0,7), (1,12) | 8, 8 |
| 16 | `O???C@_cMAKGJ?E_Ao?[?` | (2,12), (3,9) | 8, 8 |

These are natural next targets. Unlike a bridge, a 2-edge cut leaves two attachment points on each side, and the simple bridge-gluing lemma does not directly give a one-unit saving. Moreover, deleting a 2-edge cut can create twin pairs among its degree-2 terminals. Any argument for this class must account for those boundary states explicitly.

## 7. Remaining problem

The general working hypothesis
[
gamma_{LD}(G)leq |V(G)|/2-1
]
for every connected twin-free cubic graph of order at least 10 is still open in this project. The bridge-containing case is covered by the theorem above. The remaining target is bridgeless connected twin-free cubic graphs, including the 2-edge-connected but not 3-edge-connected examples and the 3-connected examples.

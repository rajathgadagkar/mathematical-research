# Structural profile of extremal graphs (orders 10–16)

**Run date:** 2026-12-11  
**Input:** the primary `ld_audit.py` JSONL outputs for orders 10, 12, 14 and 16.  
**Profiler:** `structural_profile.py` (NetworkX-based).

An extremal graph in this report is a connected twin-free cubic graph of order (n) with
[
\gamma_{LD}(G)=n/2-1.
]
The profiler selected these graphs from the exact per-graph audit files and computed graph invariants. These are exploratory measurements, not a structural theorem.

## Census of profiled graphs

| Order | Twin-free graphs in census | Graphs with gamma_LD = n/2 - 1 | Proportion |
|---:|---:|---:|---:|
| 10 | 12 | 12 | 100% |
| 12 | 52 | 19 | 36.54% |
| 14 | 321 | 20 | 6.23% |
| 16 | 2,720 | 7 | 0.26% |
| **Total profiled** | — | **58** | — |

The extremal class is much sparser among the twin-free graphs as the order increases in these four censuses. The counts themselves are not monotone: 12, 19, 20, then 7.

## Connectivity and cut structure

### Vertex connectivity

| Order | Connectivity 1 | Connectivity 2 | Connectivity 3 |
|---:|---:|---:|---:|
| 10 | 0 | 0 | 12 |
| 12 | 0 | 0 | 19 |
| 14 | 3 | 2 | 15 |
| 16 | 2 | 3 | 2 |
| **Total** | **5** | **5** | **48** |

### Edge connectivity

The profiler returned the same aggregate distribution at each order:

| Order | Edge connectivity 1 | Edge connectivity 2 | Edge connectivity 3 |
|---:|---:|---:|---:|
| 10 | 0 | 0 | 12 |
| 12 | 0 | 0 | 19 |
| 14 | 3 | 2 | 15 |
| 16 | 2 | 3 | 2 |
| **Total** | **5** | **5** | **48** |

### Bridges and articulation points

- All 12 order-10 and all 19 order-12 extremal graphs have no bridges and no articulation points.
- At order 14, three graphs have one bridge; each of these three has two articulation points.
- At order 16, two graphs have one bridge; each of these two has two articulation points.
- The remaining 53 graphs have no bridges or articulation points.

**Interpretation:** 3-vertex-connectivity is not necessary for attaining (n/2-1). Ten of the 58 extremal graphs have vertex connectivity below 3; five have a bridge and five have vertex connectivity 2. Any proof strategy based on assuming every extremal graph is 3-connected would therefore be invalid.

The bridge-bearing examples suggest a separate line of investigation: understand how locating-domination behaves when a cubic graph is assembled across a bridge, taking account of the two degree-2 endpoints in the components obtained by deleting that bridge. This is a research question, not yet a claimed additive formula.

## Girth and diameter

### Girth

| Order | Girth 3 | Girth 4 | Girth 5 | Girth 6 |
|---:|---:|---:|---:|---:|
| 10 | 7 | 4 | 1 | 0 |
| 12 | 10 | 9 | 0 | 0 |
| 14 | 6 | 13 | 0 | 1 |
| 16 | 3 | 4 | 0 | 0 |

All 58 profiled extremal graphs have girth 3, 4, 5 or 6. The profile does not reveal a single fixed girth condition.

### Diameter

| Order | Diameter distribution |
|---:|---|
| 10 | 2: 1; 3: 11 |
| 12 | 3: 12; 4: 7 |
| 14 | 3: 2; 4: 12; 5: 4; 6: 1; 7: 1 |
| 16 | 4: 1; 5: 2; 6: 3; 7: 1 |

The observed diameter range grows with order, but these four finite data sets do not establish an asymptotic relationship.

## Other measured invariants

The profiler also recorded:
- triangle counts and simple 4-cycle counts;
- number of perfect matchings;
- automorphism-group sizes.

Their order-specific histograms are retained in the machine-readable profiler output `extremal-structural-profiles.jsonl`. No common value or narrow range is shared by all 58 graphs for these invariants, so none is currently a justified universal characterization.

## Research conclusions and next questions

1. **3-connectivity is not necessary.** Ten extremal examples have vertex connectivity 1 or 2.
2. **Bridge decomposition deserves attention.** Five extremal graphs contain a bridge, each with two articulation points. Determine whether a locating-dominating set in such a graph can be bounded in terms of the two bridge-separated pieces and their endpoint states.
3. **The extremal class becomes sparse.** Its proportion among twin-free cubic graphs falls from 100% at order 10 to about 0.26% at order 16. This is an observed finite-order trend, not a limit statement.
4. **No single girth or diameter condition is apparent.** More refined local structure or a decomposition theorem may be needed.
5. **Inspect the actual graph6 encodings.** Classify the five bridge-bearing examples and the five 2-connected-but-not-3-connected examples. Compare their bridge blocks, degree-2 terminals after bridge deletion, and minimum locating-dominating sets.

The full-class working conjecture is:

    gamma_LD(G) <= |V(G)|/2 - 1

for connected twin-free cubic graphs of order at least 10. It remains unproved for the full class, although the bridge-containing subcase is established by the theorem documented below. The structural profiles alone do not establish the bridgeless case.


## Bridge decomposition: a proved subfamily bound

A general bridge-gluing lemma and the published Proposition 10 of Chakraborty, Hakanen and Lehtilä yield a theorem: **every connected twin-free cubic graph containing a bridge satisfies `gamma_LD(G) <= |V(G)|/2 - 1`.** The proof and its hypotheses are recorded in `proofs/bridge-deficit-bound.md`. In particular, any tight connected twin-free cubic graph sought in Open Problem 22 must be bridgeless.

### The five bridge-bearing extremal examples

Deleting the bridges from the five bridge-bearing extremal graphs produces ten rooted components, but only three rooted isomorphism types:
- Type A: 7 vertices, one degree-2 root, `gamma_LD=3`, 14 minimum LD sets.
- Type B: 7 vertices, one degree-2 root, `gamma_LD=3`, 18 minimum LD sets.
- Type C: 9 vertices, one degree-2 root, `gamma_LD=4`, 36 minimum LD sets.

The five whole graphs decompose as A+A, A+B, B+B, C+A and C+B. Their exact whole-graph locating-domination numbers equal the sums of the standalone component numbers: 6 for the order-14 examples and 7 for the order-16 examples. The graph6 encodings, bridge endpoints and exact minimum-set counts are recorded in `proofs/bridge-deficit-bound.md`.

### Five other low-connectivity examples

The other five low-connectivity extremal graphs are bridgeless, with vertex- and edge-connectivity 2. Each has exactly four separating vertex pairs of size two and exactly one 2-edge cut (checked by exhaustive pair enumeration). Their graph6 encodings and 2-edge cuts are recorded in `proofs/bridge-deficit-bound.md`. These are a next target for a two-edge-cut decomposition argument.

# Joint local-geometry audit of all five-clause Case-C MUS compositions

## Purpose

The abstract Boolean census enumerated 212 canonical five-clause MUS classes:

- 12 classes with five C4 clauses and no terminal clause;
- 84 classes with exactly one terminal clause and four C4 clauses;
- 116 classes with two terminal clauses and three C4 clauses.

The earlier local-geometry audit tested the first 96 classes (with the 12
no-terminal classes split into both possibilities for the anchor-mate edge).
This extension adds the 116 both-terminal classes and reruns the full landscape.

## Local model

Let the anchor matching edges be `a-A` and `b-B`, where `A=m(a)` and
`B=m(b)`. For each free Boolean variable `i`, use matching pair `v_i+` and
`v_i-`; a literal `(i, true)` is represented by `v_i+`, and `(i, false)` by
`v_i-`.

Each retained alternating-square clause has width 2, 3, or 4. Its raw
four-vertex set is obtained by adjoining exactly `4-width` vertices chosen
from the two fixed-false anchor mates `A,B`. The two third neighbours must be
distinct: if `p_x=p_y`, the opposite outside vertices `x,y` would have the
same open neighbourhood `{m(x),m(y),p_x}`, contradicting twin-freeness. Every choice of outside pair
`x,y` among those four vertices is tested, with the remaining two vertices
assigned in both orders as the third neighbours `p_x,p_y`. The required
nonmatching edges are

- `m(x)--y` and `m(y)--x`, completing the alternating cycle
  `x-m(x)-y-m(y)-x`;
- `x--p_x` and `y--p_y`, recording the two third-neighbour incidences.

All clauses share one fixed matching. The audit merges all forced edges and
checks nonmatching degree capacities (one at `a,b`, two elsewhere), matching
edge consistency, forbidden anchor-mate adjacency, and triangle-freeness.

### Terminal neighbourhoods

For adjacent anchor mates `A,B`, the two terminal clauses must be units,
`(r_a)` and `(r_b)`. Their raw neighbourhoods force `A-B`, `A-r_a`, and
`B-r_b`.

For nonadjacent anchor mates, each terminal clause is binary. The two clauses
force the two nonmatching neighbours of `A` and the two nonmatching neighbours
of `B`, and `A-B` is forbidden.

For zero-terminal classes the two anchor-mate adjacency branches are searched
separately. For one-terminal classes, the included `T_a` neighbourhood is
forced, but the omitted `T_b` neighbourhood is intentionally left incomplete.

## Results

The extended audit was run over the generated full-composition JSON.

| Composition | Abstract classes | Local instances | Locally excluded |
|---|---:|---:|---:|
| No terminals, `A-B` absent | 12 | 12 | 12 |
| No terminals, `A-B` present | 12 | 12 | 12 |
| One terminal, adjacent anchors | 54 | 54 | 54 |
| One terminal, nonadjacent anchors | 30 | 30 | 30 |
| Two terminals, adjacent anchors | 44 | 44 | 44 |
| Two terminals, nonadjacent anchors | 72 | 72 | 72 |
| **Total** | **212** | **224** | **224** |

Every one of the 224 source formulas was independently rechecked as a
five-clause minimally unsatisfiable formula. Every local search was exhausted.
The search visited 974 nodes in total, with at most 19 nodes for any one
instance. Pruning totals were 11,161 degree-capacity rejections and 69
triangle rejections. These are branch-pruning events, not counts of distinct
graphs.

The tests include positive controls for the already known two-square Type
III-A shared-square geometry (nonadjacent anchor mates) and Type III-B
disjoint-square geometry (adjacent anchor mates). Both are accepted when only
their two established C4 clauses are checked together with their two terminal
neighbourhoods. This validates that the extended terminal-edge encoding does
not itself exclude those known four-clause patterns.

## Interpretation and limitations

The audit found no joint local footprint for any of the 212 abstract
five-clause classes, with the 12 no-terminal classes checked in both anchor
adjacency branches. In particular, the 116 classes containing both terminal
clauses are also locally excluded.

This is a necessary-condition exclusion under the encoded raw-clause model,
not a full graph construction or a formal proof assistant certificate. The
model does not complete all vertex degrees, establish global connectivity, or
check global twin-freeness beyond the local distinct-third-neighbour
consequence above. Those omissions do not undermine an exclusion obtained
before completion: if a required local footprint already violates a necessary
degree or triangle-free condition, no completion can repair it. However, the
correctness of the raw-clause-to-square correspondence and the terminal
neighbourhood encoding remain mathematical proof obligations to be written
independently of the code.

The result therefore supports the following conditional statement:

> Under the stated Case-C clause-origin rules, no five-clause MUS in the
> enumerated abstract compositions has a joint local square footprint
> satisfying global matching consistency, the nonmatching degree upper
> bounds, the terminal incidences encoded for its composition, and
> triangle-freeness.

It does **not** prove that every arbitrary MUS has at most four clauses.
MUSes of size six or greater have not been classified, and a universal
four-clause MUS theorem remains open.

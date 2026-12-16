# Repeated terminal-complement endpoint obstruction for two-square cores

## 1. Purpose and scope

This note isolates a degree-capacity argument for the 22 inclusion-minimal
two-square local-obstruction cores in the two-terminal, adjacent-anchor
branch of the five-clause Case-C census.

The result complements the adjacent-anchor single-square dichotomy:

- 73 cores in this branch have one square clause and are handled by the
  single-square argument;
- the remaining 22 cores have two square clauses and are handled here.

The argument is conditional on the exact raw-clause-to-alternating-square
correspondence supplied by the matching-transversal criterion. The census
audit is exhaustive for the current abstract five-clause classification, but
this note does not exclude all five-clause MUS compositions or all Case-C
graphs.

## 2. Setup

Let `K` be the core graph and `M` its fixed perfect matching. Write

\[
A=m(a),\qquad B=m(b).
\]

In the two-terminal adjacent-anchor branch, `AB` is an edge and the two
terminal neighbourhood clauses specify

\[
N_K(A)=\{a,B,r_A\},\qquad
N_K(B)=\{b,A,r_B\}.
\]

Thus both `A` and `B` are saturated: each has exactly two nonmatching
neighbours, and each has nonmatching degree capacity two.

Let

\[
z=m(r_A),\qquad z_B=m(r_B).
\]

The two *terminal variable matching edges* are
\(r_Az\) and \(r_Bz_B\), and they are distinct (the two terminal clauses
use different matching variables). Let `w` belong to a matching edge
different from both of these terminal-variable matching edges. The symmetric
case starts with \(z=m(r_B)\).

A retained alternating-square clause has a raw four-set

\[
R=\{x,y,p_x,p_y\},
\]

where `x,y` are the outside vertices, `m(x),m(y)` are their matching mates,
and `p_x,p_y` are their third neighbours. Its four forced nonmatching
incidences are

\[
m(x)y,\quad m(y)x,\quad xp_x,\quad yp_y.
\]

In particular, every raw vertex is incident with exactly one of the two
third-neighbour edges \(xp_x,yp_y\). An outside vertex is also incident with
one of the two cross-cycle edges.

## 3. Lemma: unique footprint forced by a terminal complement

**Lemma.** Suppose `A,B` are adjacent and have the neighbourhoods above.
Assume that one alternating-square clause has raw set

\[
R_1=\{A,B,z,w\},\qquad z=m(r_A),
\]

where `w` belongs to neither terminal-variable matching edge. Then every realization of
this square that respects the degree bounds has outside pair \(\{A,z\}\) and
third neighbours \(\{B,w\}\). Consequently, its nonmatching edges include

\[
az,\quad Ar_A,\quad AB,\quad zw.
\]

The last two are already forced by the terminal base; in particular, `z`
has the two nonmatching neighbours `a` and `w`.

### Proof

In an alternating-square footprint, each outside vertex receives two
nonmatching incidences, while each third-neighbour vertex receives one.

Since `A` is saturated, if it is outside, both of its incidences must use its
existing nonmatching neighbours \(B,r_A\). The only possible raw vertex
whose matching mate is \(r_A\) is `z`. The only possible third neighbour
among the remaining raw vertices that is already adjacent to `A` is `B`.
Thus, if `A` is outside, the outside pair and third-neighbour pair are forced
to be \(\{A,z\}\) and \(\{B,w\}\), respectively.

If `A` is a third-neighbour vertex, its outside partner must be an existing
nonmatching neighbour of `A`. Among the raw vertices, the only possibility
is `B`; hence `B` would be outside. But then the other outside vertex would
have to have matching mate \(r_B\) in order for `B` to avoid a new
nonmatching neighbour. Neither `z` nor `w` has that matching mate:
\(m(z)=r_A\ne r_B\), and `w` belongs to neither terminal-variable
matching edge. Here \(r_A\ne r_B\), since otherwise the edges
\(AB,Ar_A,Br_B\) would form a triangle.
This is impossible.

The cases in which `A,B` are both outside or both third-neighbour vertices
also give a new nonmatching neighbour at a saturated anchor: in the first
case the cross-cycle edges to `a` and `b` are not existing nonmatching
neighbours; in the second case the outside vertices are `z,w`, neither of
which is an existing nonmatching neighbour of either anchor.

Therefore the only degree-compatible role assignment is the one stated.
Its forced incidences give `z` the nonmatching neighbours `a,w`.
\(\square\)

The proof is symmetric if \(z=m(r_B)\), with `A,a,r_A` and `B,b,r_B`
interchanged.

## 4. Lemma: a second square cannot reuse the saturated endpoint

**Lemma (repeated terminal-complement endpoint obstruction).** In the setup
of the preceding lemma, suppose a second retained alternating-square clause
has raw set \(R_2\) with

\[
z\in R_2,\qquad a\notin R_2,\qquad w\notin R_2.
\]

Then the two square clauses cannot be realized simultaneously under the
degree bounds of `K`.

### Proof

The first square forces the two nonmatching neighbours `a` and `w` at `z`.
The matching edge at `z` is \(zr_A\).

In any alternating-square realization of the second clause, `z` is one of
its four raw vertices. Hence `z` is incident with one of its
third-neighbour edges. The other endpoint of that edge is another vertex
of \(R_2\), so it is neither `a` nor `w`. The edge is nonmatching by the
definition of a third-neighbour incidence, so it is not the matching edge
\(zr_A\) either.

It therefore gives `z` a third nonmatching neighbour, contradicting its
nonmatching degree capacity two. \(\square\)

Again, the argument is symmetric for \(z=m(r_B)\).

## 5. Application to the 22 two-square cores

The complete certificate census has 44 local instances in the
two-terminal adjacent-anchor branch and 95 inclusion-minimal local
obstruction cores in that branch:

| Core size | Number |
|---|---:|
| One square clause | 73 |
| Two square clauses | 22 |

Every one of the 22 two-square cores has a width-two clause with exactly one
terminal-variable occurrence, and that literal is the complement endpoint
\(z=m(r_A)\) or \(z=m(r_B)\). Its raw set is exactly

\[
\{A,B,z,w\}.
\]

The other square clause has a raw set containing `z` but omitting the
terminal vertex `a` (or `b`, in the symmetric case) and `w`. This is the
hypothesis of the repeated-endpoint lemma.

The two observed clause-width patterns are:

| Widths of the two square clauses | Cores |
|---|---:|
| 2 and 4 | 18 |
| 2 and 2 | 4 |

In the 4 width-two/width-two cases, both clauses share the same
terminal-complement endpoint `z`; their raw sets additionally share the
padding vertices `A,B`.

The audit also checks:

- all 22 source formulas are rechecked as five-clause Boolean MUSes;
- the complete square-footprint domains are independently reconstructed;
- every stored exhaustive two-square search tree replays;
- both deletion witnesses for each minimal core replay;
- each width-two seed clause has exactly one footprint compatible with the
  terminal base, and it forces the stated outside/third-neighbour roles;
- all 264 options for the second square add a new nonmatching neighbour at
  `z` when combined with the forced seed footprint;
- all 3,168 product-domain option pairs are rejected by degree capacity.

The terminal side is symmetric: 11 cores use `A` and 11 use `B`. The 22
cores occur in 15 distinct source classes.

These counts are census-specific corroboration. The mathematical exclusion
is the two lemmas above, not the number of options enumerated.

## 6. Consequence for this branch

Together with the 73 singleton-core arguments in
`case-c-adjacent-anchor-single-square-dichotomy.md`, this explains all 95
minimal local-obstruction cores in the 44 two-terminal adjacent-anchor
instances. Each source class has at least one minimal obstruction core.
Consequently, none of these 44 abstract five-clause classes has a complete
joint square footprint in the encoded relaxed local model.

A graph-level theorem still requires the surrounding proof that every
relevant C4 clause in the exact matching-transversal criterion gives one of
these raw-square footprints. The current result is not a theorem about other
terminal compositions, other core sizes, or MUSes with six or more clauses.

## 7. Reproduction

From the repository root:

```bash
.venv/bin/python \
  projects/001-locating-domination/experiments/case_c_adjacent_anchor_pair_core_capacity_lemma.py \
  --input-json ~/graph-census-data/case-c-five-clause-obstruction-certificates.json \
  --output-json ~/graph-census-data/case-c-adjacent-anchor-pair-core-capacity-lemma-audit.json \
  --report ~/graph-census-data/case-c-adjacent-anchor-pair-core-capacity-lemma-audit.txt
```

The script requires the complete certificate census and checks the expected
44 classes, 95 cores, and 22 two-square cores. It reconstructs and replays
the relevant domains, search trees, and minimality witnesses.

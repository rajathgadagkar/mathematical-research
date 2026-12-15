# Saturated-anchor raw-square isolation lemma

## Motivation

The five-clause local-obstruction certificate census contains 291 inclusion-
minimal singleton-square obstruction cores. A large subset has a common,
very short explanation: one of the anchor mates is already cubic and
saturated, but the raw four-vertex set of the proposed alternating square
contains no other neighbour of that anchor.

The certificate data identifies 218 such cores in the nonadjacent-anchor
branches. This note isolates the graph-theoretic argument from the
census-specific verification.

## Definitions

Let `K` be the Case-C core and let `M` be its fixed perfect matching. Let
`z z'` be a matching edge with `deg_K(z)=3`; write

\[
N_K(z)=\{z'\}\cup S_z, \qquad |S_z|=2.
\]

For an alternating square with outside vertices `x,y` and third neighbours
`p_x,p_y`, its raw four-set is

\[
R=\{x,y,p_x,p_y\},
\]

and the two third-neighbour edges are `x p_x` and `y p_y`. Every vertex of
`R` is incident with one of these two edges.

## Lemma (saturated-anchor raw-square isolation)

Suppose `z` is a cubic vertex of `K`, with matching mate `z'` and
`N_K(z)={z'} union S_z`, where `|S_z|=2`. Let `R` be the raw four-set of a
retained alternating-square clause. If

\[
z\in R
\quad\text{and}\quad
(R\setminus\{z\})\cap N_K(z)=\varnothing,
\]

then `R` cannot be the raw set of an alternating square in `K`.

### Proof

In any alternating-square realization, `z` is one of the four raw vertices.
The two third-neighbour edges pair the four raw vertices as `x p_x` and
`y p_y`. Consequently, one of these edges is incident with `z`, and its
other endpoint is another vertex of `R`. By hypothesis, that other endpoint
is not in `N_K(z)`. Thus the square would add a new neighbour to `z` beyond
its three existing neighbours `z'` and the two vertices of `S_z`, forcing
`deg_K(z)\ge 4`, a contradiction. `\square`

The lemma is independent of satisfiability and does not use triangle-freeness
or connectivity. It is a direct degree argument.

## Application to nonadjacent Case-C anchors

Write `A=m(a)` and `B=m(b)`, with `AB` absent.

- With one nonadjacent terminal clause, `A` already has its matching neighbour
  `a` and its two other core neighbours specified by that binary terminal
  clause. In each of the 65 singleton obstruction cores found in this branch,
  the width-two C4 clause has raw set `{A,B,u,v}`, and neither `u` nor `v`
  belongs to the two other neighbours of `A`. Since `AB` is absent, `A` is
  isolated in the raw set in the sense of the lemma.
- With two nonadjacent terminal clauses, both `A` and `B` are saturated. The
  census contains 153 singleton obstruction cores in this branch: 149 with a
  width-two C4 clause and four with a width-three C4 clause. For the width-two
  clauses, the overlaps with `(S_A,S_B)` are `(0,0)` in 69 cases, `(0,1)` in
  40 cases, and `(1,0)` in 40 cases. Thus at least one anchor is isolated in
  the raw set. In each of the four width-three cases, both overlaps are zero;
  each of the two possible raw sets contains an isolated saturated anchor.
  The lemma excludes every raw-set option.

Thus this single lemma explains 65 + 153 = **218 of the 291 singleton
obstruction cores**. It does not explain the remaining 73 singleton cores in
the adjacent-anchor branch, nor the 432 cores whose minimal obstruction
requires two or three square clauses.

## Computational audit

`case_c_saturated_anchor_raw_square_lemma.py` reads the existing certificate
JSON, independently rechecks each relevant source formula as a five-clause
Boolean MUS, enumerates the possible raw four-sets, and verifies that every
raw-set option has an isolated saturated anchor. It also checks that each
locally generated square footprint overloads that anchor under the recorded
terminal base edges.

Expected complete-census output:

- one-terminal nonadjacent: 65 cores;
- two-terminal nonadjacent: 153 cores;
- total: 218 cores (214 width-two clauses and four width-three clauses);
- 222 raw four-sets checked (the four width-three clauses each have two raw-set choices);
- 1,808 admissible square-footprint options checked;
- all generated options overload an isolated saturated anchor.

The program verifies the census application of the lemma. The mathematical
proof above is the reason the exclusion is valid; the finite counts are not a
substitute for that proof.

## Scope and limitations

This proves an obstruction only when the raw-set isolation hypothesis holds.
It does not establish that all five-clause MUSes have such a raw set. It does
not address the 73 adjacent-anchor singleton cores or larger local
obstruction cores, and it says nothing about MUSes with six or more clauses.
The raw-clause-to-square correspondence and terminal-neighbourhood
interpretation remain the surrounding Case-C proof obligations.

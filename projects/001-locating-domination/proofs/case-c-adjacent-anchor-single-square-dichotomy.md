# Single-square dichotomy for adjacent terminal anchors

## 1. Setting

Let `K` be the Case-C core and `M` a fixed perfect matching. Write

- `A = m(a)` and `B = m(b)` for the matching mates of the two degree-two core vertices;
- `Aa, Bb` for the matching edges;
- `AB` for the edge joining the two anchor mates in the adjacent-anchor branch;
- `r_a, r_b` for the two selected-endpoint neighbours forced by the terminal unit clauses.

The exact terminal-neighbourhood interpretation gives

\[
N_K(A)=\{a,B,r_a\}, \qquad N_K(B)=\{b,A,r_b\}.
\]

Thus `A` and `B` each already have two nonmatching neighbours and have no remaining nonmatching degree capacity in the cubic core. In the local-footprint model, their nonmatching degree cap is two.

For a Boolean variable, its two endpoint vertices are matching mates. If `r_a` is the endpoint selected by the first terminal unit, write `\bar r_a=m(r_a)` for its other endpoint; define `\bar r_b` similarly.

## 2. Width-three clauses: isolated-anchor obstruction

A width-three C4 clause has two possible raw four-sets:

\[
R_A=\{A\}\cup L, \qquad R_B=\{B\}\cup L,
\]

where `L` is the set of its three literal vertices.

Because the source formula is a Boolean MUS and contains the unit clause `r_a`, no other clause can contain the same literal `r_a`: that would make the C4 clause automatically true whenever the terminal unit is true, so it would be redundant. The same applies to `r_b`. The raw set `R_A` therefore contains none of `a`, `B`, or `r_a`, which are exactly the neighbours of `A`; likewise `R_B` contains none of `b`, `A`, or `r_b`.

Apply the saturated-anchor raw-square isolation lemma: every raw vertex is incident with one third-neighbour edge of the square, so a raw set containing a saturated cubic anchor but none of its existing neighbours would force a new neighbour and exceed degree three. Hence neither width-three raw-set choice is realizable.

This argument allows the clause to contain the *complementary* literal `\bar r_a` or `\bar r_b`; those are not existing neighbours `r_a,r_b` of the corresponding anchors.

## 3. Width-two clauses disjoint from the terminal variables

Suppose a width-two C4 clause has literal vertices `u,v`, and neither of its variables is one of the two terminal-unit variables. Its unique raw four-set is

\[
R=\{A,B,u,v\}.
\]

The matching mates of `u,v` are also outside the two terminal matching pairs. Consider any alternating-square footprint on `R`. Its outside pair consists of two vertices, and the remaining two raw vertices are their third neighbours. There are three cases.

1. **Both `A,B` are outside vertices.** The alternating cycle forces the nonmatching edges `A b` and `B a`. Neither is an existing nonmatching edge at its anchor, so both anchors exceed their capacity.
2. **Both `A,B` are third neighbours.** The two third-neighbour edges join `A,B` to `u,v`, one each. Both are new neighbours at saturated anchors, so both exceed capacity.
3. **Exactly one anchor is an outside vertex.** Suppose it is `A`; the other outside vertex is some `z` in `{u,v}`. The alternating cycle forces the edge `A m(z)`. By the disjointness assumption, `m(z)` is not one of `A`'s existing neighbours `a,B,r_a`. This is a new neighbour at a saturated anchor, so `A` exceeds capacity. The case with `B` is symmetric.

Therefore every raw-square footprint on `{A,B,u,v}` violates a nonmatching degree cap at `A` or `B`.

## 4. Why terminal-variable overlap gives an escape instead

For completeness, consider a width-two clause that contains the complement `\bar r_a` of the first terminal literal and a second literal `q` on a different matching pair. The explicit footprint

- outside pair: `(A, \bar r_a)`;
- third neighbours in that order: `(B,q)`;

uses the raw set `{A,B,\bar r_a,q}`. Its alternating square is

\[
A-a-\bar r_a-r_a-A.
\]

The cycle edges `a\bar r_a` and `r_aA`, together with the third-neighbour edges `AB` and `\bar r_a q`, are compatible with the terminal base edges. The edge `r_aA` and the edge `AB` are already present; the only additional nonmatching edges are `a\bar r_a` and `\bar r_a q`. They respect the degree caps and create no triangle in the forced subgraph. The `r_b` case is symmetric.

In a minimal Boolean formula, a width-two clause cannot contain a terminal unit literal with the same polarity, because it would be redundant. It cannot contain the complements of both terminal units, because the two unit clauses and that C4 clause would already be unsatisfiable. Thus a width-two clause sharing one terminal variable can only share it with complementary polarity, in which case the escape above exists. Consequently a width-two singleton obstruction must be disjoint from both terminal variables and is covered by Section 3.

## 5. Census audit

The complete local obstruction-certificate census records 44 two-terminal adjacent-anchor classes and 95 minimal obstruction cores in that branch. Of these, 73 are singleton-square cores and 22 have two-square cores.

The new audit independently rechecks the source five-clause formulas and replays the exhaustive certificate trees for all 73 singleton cores. Its expected breakdown is:

| Measure | Expected result |
|---|---:|
| Width-three singleton cores | 60 |
| Width-two singleton cores | 13 |
| Raw four-sets checked | 133 |
| Admissible square-footprint options checked | 1,596 |
| Width-three raw sets blocked at an isolated anchor | All |
| Width-two raw sets blocked at `A` or `B` | All |
| All singleton options rejected by degree capacity | All |

The audit also checks that all 13 width-two singleton clauses are disjoint from the two terminal variables. These are census counts, not assumptions in the mathematical arguments above.

## 6. Scope

The two structural arguments prove the stated local-footprint exclusions for arbitrary order, conditional on the exact raw-clause-to-alternating-square correspondence and terminal-neighbourhood translation from the matching-transversal criterion. The explicit width-two escape explains why a clause sharing one terminal variable should not appear among the singleton obstruction cores.

This resolves the 73 adjacent-anchor singleton cores in the recorded five-clause census. It does **not** resolve the 22 two-square cores in this branch, the 432 multi-square cores across all branches, or MUSes with six or more clauses. The local-footprint model still does not complete every core degree, prove connectivity, or establish global twin-freeness.

## 7. Reproduction

From the repository root:

```bash
.venv/bin/python \
  projects/001-locating-domination/experiments/case_c_adjacent_anchor_single_square_lemma.py \
  --input-json ~/graph-census-data/case-c-five-clause-obstruction-certificates.json \
  --output-json ~/graph-census-data/case-c-adjacent-anchor-single-square-lemma-audit.json \
  --report ~/graph-census-data/case-c-adjacent-anchor-single-square-lemma-audit.txt
```

The program requires the complete 212-class / 224-instance / 723-core certificate file and checks its recorded verification flags before reporting the 73-core result.

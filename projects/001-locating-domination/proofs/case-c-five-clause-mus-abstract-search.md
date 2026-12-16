# Abstract search for five-clause Case-C MUS candidates

## Purpose

The complete order-14/16/18 Case-C census contained no MUS larger than four clauses. The next question is whether a five-clause obstruction can arise in a Case-C matching-transversal formula.

This experiment takes the first finite theoretical step: enumerate abstract five-clause MUSes with the observed role composition

- exactly one `terminal_a` clause;
- exactly one `terminal_b` clause;
- exactly three `c4` clauses.

It does **not** assume that every arbitrary-order MUS has this composition. It therefore does not settle the universal small-core question.

## Tarsi bound and abstract clause domains

Tarsi's theorem gives `number of variables < number of clauses` for a minimally unsatisfiable CNF. A five-clause MUS consequently uses at most four variables.

The Case-C terminal-width dichotomy supplies the following domains:

- adjacent anchor mates: both terminal clauses have width one;
- nonadjacent anchor mates: both terminal clauses have width two.

Every retained C4 clause has width at least two, and a C4 clause comes from four raw vertices, so its simplified width is at most four. The abstract search therefore uses C4 clause widths 2, 3, or 4.

Clauses are non-tautological, use distinct variables internally, and the five clauses are distinct. Equivalence preserves the terminal-a and terminal-b roles, and quotients by variable permutations, independent variable complementation, and permutation of the three C4 clauses.

## Enumeration method

The search enumerates terminal-clause pairs up to their role-preserving symmetry orbits. For each representative pair, it enumerates unordered triples of distinct C4 clauses. It uses falsifying-assignment bitmasks to test unsatisfiability and inclusion-minimality exactly. A clause is necessary precisely when it has at least one assignment that falsifies it and no other clause.

The search enumerates all abstract formulas in the stated domains using one through four variables. It keeps only formulas using every variable in the chosen variable count.

## Results

| Anchor branch | Variables | Terminal-pair orbits | C4 triples examined | MUS representatives | Canonical classes |
|---|---:|---:|---:|---:|---:|
| Adjacent | 1 | 1 | 0 | 0 | 0 |
| Adjacent | 2 | 2 | 8 | 0 | 0 |
| Adjacent | 3 | 2 | 2,280 | 0 | 0 |
| Adjacent | 4 | 2 | 119,280 | 288 | 44 |
| Nonadjacent | 2 | 2 | 0 | 0 | 0 |
| Nonadjacent | 3 | 4 | 3,264 | 66 | 46 |
| Nonadjacent | 4 | 5 | 273,700 | 62 | 26 |

The abstract search finds **116 canonical five-clause classes** in total: 44 adjacent-anchor classes and 72 nonadjacent-anchor classes. These are candidates in the abstract Boolean over-approximation, not graph realizations.

## A five-clause abstract MUS

For the adjacent branch, the following formula is a genuine five-clause MUS on four variables:

\[
R\;\land\;Q\;\land\;(\neg R\lor X)\;\land\;(\neg X\lor Y)\;\land\;(\neg Y\lor\neg Q).
\]

The units force `R=Q=true`; the three binary clauses then force `X=true`, `Y=true`, and `Y=false`. Removing any clause makes the formula satisfiable.

This shows that the terminal-width and C4-width restrictions alone do **not** prove a universal four-clause MUS bound. The graph-realizability conditions must do additional work.

In the adjacent-anchor graph case, a width-two C4 clause has both fixed-false anchor mates `A,B` among its four raw vertices. If both are third neighbours, the clause is `R or Q` and is redundant once both terminal units are present. Otherwise it is an `a`-rooted or `b`-rooted square. Each rooted square is unique because `a` and `b` have degree two in the core. Thus there can be at most two distinct nonredundant width-two C4 clauses. The displayed abstract chain has three such clauses, so that particular class is not graph-realizable.

This is only one necessary graph filter. The other 115 classes still require their own graph-origin analysis; some may be eliminated by degree, triangle, twin, matching, or alternating-square constraints.

## Interpretation and limitations

1. The enumeration is exhaustive only for the abstract role composition `(terminal_a, terminal_b, c4, c4, c4)`, widths specified above, and at most four variables.
2. It does not enumerate graph-realizable Case-C configurations, nor does it prove that all five-clause MUSes must contain both terminal clauses.
3. It does not classify five-clause MUSes with a different composition, or any MUS of size six or more.
4. The five-clause chain is an abstract witness only. It is not a counterexample to the Case-C graph conjecture.

The next task is to impose graph-realizability constraints on these 116 classes and determine which, if any, have a Case-C graph realization. A realizable class would provide a concrete route to a larger-MUS counterexample; eliminating all classes would be progress toward a small-core theorem, but would still leave larger MUS sizes to address.

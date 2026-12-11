# Literature audit: locating-domination in cubic graphs

**Audit date:** 2026-12-11

## Primary source

Dipayan Chakraborty, Anni Hakanen, Tuomo Lehtilä, *The n/2-bound for locating-dominating sets in subcubic graphs*, arXiv:2406.19278v2 (2 October 2026), published in *Graphs and Combinatorics* 42, article 72 (2026). DOI: https://doi.org/10.1007/s00373-026-03067-z

- arXiv abstract: https://arxiv.org/abs/2406.19278
- PDF: https://arxiv.org/pdf/2406.19278

## Crucial correction to the initial project brief

The relevant questions in the conclusion of the published paper are **Open Problem 22** and **Open Problem 23**, not Open Problems 17 and 18.

- **Open Problem 22:** Does there exist an infinite family of connected (twin-free) cubic graphs whose locating-domination number equals half their order?
- The authors add that it would already be interesting to find a single connected twin-free cubic graph on at least ten vertices with equality.
- **Open Problem 23:** If such tight cubic graphs do not exist (or for the relevant range), what is the asymptotically tight upper bound for the locating-domination number of connected twin-free cubic graphs on at least ten vertices?

The paper reports that its authors knew only the 6-vertex and 8-vertex connected twin-free cubic examples attaining equality, and that their manual examination of every connected twin-free cubic graph on 10 vertices found no tight example.

## Results already established (do not present as open)

1. The general locating-domination conjecture for twin-free graphs without isolated vertices is proved for subcubic graphs.
2. The n/2 upper bound holds for all connected cubic graphs other than K4 and K3,3, including graphs with twins.
3. The paper gives an infinite family of connected twin-free **subcubic** graphs attaining n/2. These examples are not cubic because the construction contains degree-1 vertices.
4. The 2016 paper by Foucaud and Henning already proves the n/2 bound for twin-free cubic graphs.

Therefore, **we must not describe the n/2 upper bound for cubic graphs as open**. Our focus is tightness, classification, further extremal values, and asymptotics.

## Definitions used by the 2026 paper

For S subseteq V(G), define the identifying set I_G(S;v) = N_G[v] intersect S. A set S is dominating if I_G(S;v) is nonempty for every vertex. It is locating-dominating if it is dominating and I_G(S;u) != I_G(S;v) for every two distinct vertices u,v outside S.

The paper calls G twin-free if it has neither open twins nor closed twins:
- Open twins: distinct u,v with N(u)=N(v).
- Closed twins: distinct u,v with N[u]=N[v].

For cubic graphs, the closed-twin condition is automatic: if N[u]=N[v] and u != v then u and v are adjacent and have identical remaining two neighbours, making them open twins. This equivalence should be checked and stated explicitly in our formal definitions.

## Additional structural information in the source

- The paper's Proposition 21 constructs an infinite family of connected twin-free subcubic graphs with gamma_LD(G)=|V(G)|/2. It uses a path with extra vertices and leaves; it is not a cubic construction.
- The article concludes that there is no known connected twin-free cubic tight example beyond orders 6 and 8 and records the unsuccessful order-10 manual check.
- The article's Corollary 18 says gamma_LD(G) <= n/2 for connected cubic G other than K4 and K3,3.

## Related foundational literature

1. Florent Foucaud and Michael A. Henning, *Location-domination and matching in cubic graphs*, Discrete Mathematics 339(4) (2016), 1221-1231. DOI: https://doi.org/10.1016/j.disc.2015.11.016
2. Florent Foucaud, Michael A. Henning, Christian Löwenstein and Thomas Sasse, *Locating-dominating sets in twin-free graphs*, Discrete Applied Mathematics 200 (2016), 52-58. DOI: https://doi.org/10.1016/j.dam.2015.06.038
3. Nicolas Bousquet, Quentin Chuet, Victor Falgas-Ravry, Amaury Jacques and Laure Morelle, *A note on locating-dominating sets in twin-free graphs*, Discrete Mathematics 348(2) (2025), article 114297. DOI: https://doi.org/10.1016/j.disc.2024.114297

## Research implications

The original computational suggestion remains sensible, but we must be exact about its scope:
- Reproduce the 6- and 8-vertex tight examples.
- Independently verify the no-tight-example result at order 10.
- Exhaustively enumerate connected cubic graphs at order 12 and beyond, filter twin-free graphs, and compute exact gamma_LD.
- Any finite search result is evidence only for the enumerated order; it is not a proof of an infinite-family statement.
- If no new tight examples appear, investigate quantitative deficits n/2 - gamma_LD and the asymptotic question in Open Problem 23.
- Search for structural families and proofs, not just isolated examples.

## Status

This document is a source-based audit. The open-problem status must be rechecked against later literature immediately before any novelty claim or submission.

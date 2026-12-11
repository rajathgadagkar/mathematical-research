# A first reduction for matching 2-edge cuts

## 1. Setup

Let \(G\) be a connected cubic graph with a matching 2-edge cut
\[
F=\{x_1y_1,x_2y_2\},
\]
where \(x_1,x_2\) lie in a component \(A\) of \(G-F\), and \(y_1,y_2\) lie in the other component \(B\). The four terminals are distinct. Write \(m_A=|V(A)|\) and \(m_B=|V(B)|\).

Each terminal has degree 2 in its component, and all other vertices have degree 3. Therefore
\[
2|E(A)|=3m_A-2,\qquad 2|E(B)|=3m_B-2.
\]
It follows that both \(m_A\) and \(m_B\) are even.

The exact cross-side collision criterion for arbitrary side-admissible configurations is proved in **two-edge-cut-interface-criterion.md**. We now specialize it to configurations that are locating-dominating sets of the two pieces themselves.

## 2. Standalone-set composition lemma

**Lemma 1.** Let \(D_A\) be a locating-dominating set of \(A\) and \(D_B\) a locating-dominating set of \(B\). If at least one of the pairs \(x_1,x_2\) in \(A\) or \(y_1,y_2\) in \(B\) is nonadjacent, then
\[
D_A\cup D_B
\]
is a locating-dominating set of \(G\).

**Proof.** The restrictions of the signatures to each side are already nonempty and pairwise distinct, since \(D_A\) and \(D_B\) are locating-dominating sets of their respective pieces. Thus the pair of configurations is side-admissible with external mask \(00\) on both sides.

Apply the exact interface criterion. A Type I collision would require an unselected A-terminal \(x_i\) to have empty local signature \(L_i^A\), contrary to domination by \(D_A\). A Type II collision is excluded symmetrically.

It remains to consider Type III. Such a collision between \(x_i\) and \(y_j\), with \(i\ne j\), requires
\[
L_i^A=D_A\cap\{x_j\},\qquad
L_j^B=D_B\cap\{y_i\}.
\]
The unselected terminal \(x_i\) must be dominated inside \(A\), so \(L_i^A\ne\varnothing\). Hence the first equality forces \(x_j\in D_A\) and \(x_ix_j\in E(A)\). Similarly, the second equality forces \(y_i\in D_B\) and \(y_iy_j\in E(B)\). Therefore a Type III collision requires both terminal pairs to be adjacent. This is impossible under the lemma's hypothesis. The exact criterion now implies that no cross-side collision occurs, so the union is locating-dominating in \(G\). \(\square\)

**Corollary 2.** Under the hypotheses of Lemma 1,
\[
\gamma_{LD}(G)\leq \gamma_{LD}(A)+\gamma_{LD}(B).
\]

This corollary is specific to a matching 2-edge cut with at least one nonadjacent terminal pair. Without that condition, the standalone union can fail because of Type III.

## 3. A one-unit-deficit corollary

Assume additionally that both \(A\) and \(B\) are twin-free. They are connected subcubic graphs without isolated vertices, so the published subcubic \(n/2\)-bound gives
\[
\gamma_{LD}(A)\leq m_A/2,\qquad
\gamma_{LD}(B)\leq m_B/2.
\]
Since \(m_A,m_B\) are even and the parameters are integers, if either inequality is strict then that side has a bound at most one below half its order.

**Corollary 3.** If:
1. the cut is matching;
2. both components \(A,B\) are twin-free; 
3. at least one pair of terminals is nonadjacent within its component; and
4. at least one of \(A,B\) satisfies \(\gamma_{LD}(H)<|V(H)|/2\),

then
\[
\gamma_{LD}(G)\leq \frac{|V(G)|}{2}-1.
\]

**Proof.** Lemma 1 and Corollary 2 give
\[
\gamma_{LD}(G)\leq\gamma_{LD}(A)+\gamma_{LD}(B).
\]
The subcubic \(n/2\)-bound applies to both components. Since their orders are even, strictness on at least one side improves its integer upper bound by at least one:
\[
\gamma_{LD}(A)+\gamma_{LD}(B)
\leq \frac{m_A+m_B}{2}-1
=\frac{|V(G)|}{2}-1.
\]
\(\square\)

The cited subcubic bound is from D. Chakraborty, A. Hakanen and T. Lehtilä, *The \(n/2\)-bound for locating-dominating sets in subcubic graphs*, Graphs and Combinatorics 42, 72 (2026), [arXiv:2406.19278](https://arxiv.org/abs/2406.19278), [DOI: 10.1007/s00373-026-03067-z](https://doi.org/10.1007/s00373-026-03067-z).

## 4. Exact residual obstruction for standalone minima

The preceding lemma identifies exactly why the naive standalone-set union need not work. If both components' terminal pairs are adjacent, a Type III collision is possible only when, for one of the two orientations \(i\ne j\):
- \(x_j\in D_A\), \(x_i\notin D_A\), and \(N_A(x_i)\cap D_A=\{x_j\}\);
- \(y_i\in D_B\), \(y_j\notin D_B\), and \(N_B(y_j)\cap D_B=\{y_i\}\).

The common signature in the glued graph is then \(\{x_j,y_i\}\). This is an alternating singleton pattern across the two sides. No other cross-side obstruction is possible for standalone LD sets.

Thus the matching-2-edge-cut problem separates into:
- pieces with an existing strict subcubic bound, where the one-unit saving follows if Type III is avoided;
- pieces that are tight at half-order, where a cheaper boundary state (not necessarily a standalone LD set) is needed;
- the adjacent-terminal case, where standalone minima may have the Type III obstruction;
- pieces that are not twin-free after cutting, which require a separate component-bound argument.

The five enumerated examples already exhibit the tight-piece phenomenon: P+Q, R+Q and Q+Q have standalone component sums 7, 7 and 8, while their glued optima are 6, 6 and 7. Q+S and T+Q already have a strict component side, with standalone sums equal to their glued optima 7 and 7.

## 5. Scope

This is a proved reduction for matching 2-edge cuts under the stated extra hypotheses. It is not a theorem for every matching 2-edge cut, because:
- deleting the cut can create degree-2 open twins in a component even when \(G\) is twin-free;
- both pieces can be tight at half their even order;
- if both terminal pairs are adjacent, Type III may obstruct the union of standalone LD sets.

The exact compressed-state checker is designed to investigate the remaining boundary-state cases, not to replace these proof obligations.

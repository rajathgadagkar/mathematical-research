# Type III-A: shared-square matching obstruction lemma

## Status and scope

This note records a conditional graph-theoretic obstruction for a fixed core perfect matching. It is a sufficient condition: the stated configuration prevents every anchored matching transversal from being locating-dominating. It is not a classification of all fixed-matching failures, nor a proof of the Case-C matching-orientation conjecture.

The name **Type III-A** is project terminology for the observed four-clause MUS whose two alternating squares share a matching edge and whose four simplified clauses realize all four sign patterns on two Boolean variables.

## 1. Case-C setting

Let `H` be a Case-C graph, let `s,t` be its adjacent degree-2 vertices, and let `a,b` be their respective other neighbours. Put `K = H - {s,t}`. Let `M` be a perfect matching of `K`, and write `m(v)` for the mate of `v`.

An anchored matching transversal `D` contains `a,b` and exactly one endpoint of each edge of `M`. In particular, if

\[
a'=m(a),\qquad b'=m(b),
\]

then `a',b'` are outside `D`.

We use the exact matching-transversal criterion: the terminal conditions require at least one of the two neighbours of `a'` other than `a`, and at least one of the two neighbours of `b'` other than `b`, to be selected. For each alternating square and its possible outside pair `x,y`, the collision-avoidance condition requires one of `x,y` and their two third neighbours to be selected.

## 2. Shared-square configuration

Assume `M` contains four pairwise disjoint edges

\[
aa',\qquad bb',\qquad rs,\qquad pq.
\]

Assume `H` contains the following two alternating 4-cycles:

\[
Q_a: a'-a-r-s-a',
\qquad
Q_b: b'-b-s-r-b'.
\]

Thus `Q_a` and `Q_b` share exactly the matching edge `rs`, and their other matching edges are `aa'` and `bb'` respectively.

Impose the following third-neighbour conditions:

- for the possible outside pair `a',r` on `Q_a`, the third neighbours of `a'` and `r` are `p` and `b'`, respectively;
- for the possible outside pair `s,b'` on `Q_b`, the third neighbours of `s` and `b'` are `a'` and `q`, respectively.

Equivalently, the relevant neighbourhoods are

\[
N(a')=\{a,s,p\},\quad N(r)=\{a,s,b'\},
\]

\[
N(s)=\{a',b,r\},\quad N(b')=\{b,r,q\}.
\]

The matching also contains `rs` and `pq`. The condition `a'b' \notin E(H)` holds in the observed Type III-A cases, but it is not needed in the obstruction proof below.

## 3. Lemma

**Lemma (Type III-A shared-square obstruction).** Under the configuration in Section 2, no anchored matching transversal for `M` is a locating-dominating set of `H`.

### Proof

Let `D` be any anchored matching transversal. Since `aa',bb'` are matching edges and `a,b` are selected, `a',b'` are outside `D`.

The terminal condition at `a'` requires at least one of `s,p` to be selected:

\[
s\in D\quad\lor\quad p\in D. \tag{T_a}
\]

Similarly, the terminal condition at `b'` gives

\[
r\in D\quad\lor\quad q\in D. \tag{T_b}
\]

For the outside pair `a',r` on `Q_a`, the exact C4 collision-avoidance clause is

\[
a'\in D\quad\lor\quad r\in D\quad\lor\quad p\in D\quad\lor\quad b'\in D.
\]

Because `a',b'` are outside `D`, this reduces to

\[
r\in D\quad\lor\quad p\in D. \tag{C_a}
\]

For the outside pair `s,b'` on `Q_b`, the corresponding clause is

\[
s\in D\quad\lor\quad q\in D. \tag{C_b}
\]

Consequently, a locating-dominating matching transversal would have to satisfy all four clauses

\[
(s\lor p),\quad (r\lor q),\quad (r\lor p),\quad (s\lor q).
\]

But `rs` and `pq` are matching edges, so exactly one of `r,s` and exactly one of `p,q` must be selected.

If `p` is selected, then `q` is not. Clause `(r\lor q)` forces `r`, hence `s` is not selected; clause `(s\lor q)` then fails.

If `p` is not selected, then `q` is selected. Clause `(s\lor p)` forces `s`, hence `r` is not selected; clause `(r\lor p)` then fails.

Both cases are impossible. Therefore no anchored matching transversal for `M` is locating-dominating. \(\square\)

## 4. Boolean form and minimality

Let `X` mean that `p` is selected and `Y` mean that `r` is selected. Since `pq,rs \in M`, selection of `q` is `not X` and selection of `s` is `not Y`. The four clauses become

\[
(X\lor\neg Y),\quad (\neg X\lor Y),\quad
(X\lor Y),\quad (\neg X\lor\neg Y).
\]

These are exactly the four sign patterns on two variables. Each clause excludes one of the four assignments, so the conjunction is unsatisfiable and inclusion-minimal: deleting any one clause leaves the assignment that falsifies only that deleted clause.

## 5. Finite evidence and remaining question

The complete order-14, order-16, and order-18 all-matchings MUS audits found 15 overlapping-square Type-III MUSes. The independent raw-vertex check of the 15 extracted order-18 nonadjacent-anchor failures found the shared-edge configuration, cross third-neighbour matching edge, exact terminal neighbourhoods, exact C4 raw clauses, and all four Boolean signs in every case.

This is finite evidence. The lemma proves that the configuration is sufficient for obstruction at every order. It does **not** prove the converse that every Type III-A MUS must have this configuration, and it does not establish that Type III-A and Type III-B exhaust all possible four-clause MUSes at arbitrary order.

The next proof target is the converse/necessity problem: derive the shared-square configuration from the Case-C assumptions and the four-clause MUS hypotheses, or find a counterexample.

# Case C as a double subdivision of an edge

## 1. The cubic completion

Let H be a Case-C graph with terminals s,t and other terminal-neighbours a,b. Thus H is connected, twin-free, triangle-free, has degree sequence (2,2,3,...,3), st is an edge, and no 4-cycle contains s or t.

Let K=H-{s,t}. Since a,b have degree 2 in K and all other vertices have degree 3, adding the edge ab produces a cubic graph

\[
G=K+ab.
\]

The edge ab is not already present: otherwise s-t-b-a-s would be a 4-cycle containing the terminals. The graph H is obtained from G by replacing edge ab with the 3-edge path

\[
a-s-t-b.
\]

Thus H is exactly the graph obtained by subdividing the distinguished edge ab twice.

The graph G is connected. Indeed, every component of K must contain a or b, because these are the only vertices of K adjacent to s or t in H. If K is disconnected, it has exactly two components, one containing a and one containing b, and the added edge ab joins them.

The cubic completion G need not be twin-free, even though H is twin-free. In particular, adding ab can create new open or closed twins involving vertices whose neighborhoods in H were distinguished by s or t. Therefore the cubic locating-domination theorem cannot be applied to G without an additional twin-freeness check.

## 2. Exact translation of the LD condition

Let D be any subset of V(K) with a,b in D. For every vertex x in K-D, its neighborhood in D is the same whether computed in H or in G: all changed adjacencies are incident with a or b, and those two vertices belong to D.

The two new vertices s,t in H are outside D and have signatures

\[
N_H(s)\\cap D=\\{a\\},\\qquad
N_H(t)\\cap D=\\{b\\}.
\]

Consequently, D is a locating-dominating set of H if and only if:

1. D is a locating-dominating set of G; and
2. no vertex of K-D has signature {a} or {b}.

The second condition is necessary because the signatures of s and t must also be distinct from every core signature. This is the **edge-anchored LD problem** for the cubic completion: find an LD-set containing both endpoints a,b of the distinguished edge, with the two singleton signatures {a},{b} absent among the other outside vertices.

For the matching-transversal construction, the singleton exclusions simplify. If M is a perfect matching of K and D contains exactly one endpoint of each M-edge, then each core vertex x outside D has m(x) in its signature. Thus its signature can equal {a} only when x=m(a), and can equal {b} only when x=m(b). The two terminal clauses in the matching-transversal criterion are exactly what exclude these two possibilities.

## 3. A perfect-matching lemma for bridgeless H

The following result establishes the core matching needed by the Case-C construction whenever H is bridgeless. It does not require the triangle-free hypothesis, except that a,b must be distinct.

**Lemma 3.1.** If H is bridgeless, then K=H-{s,t} has a perfect matching.

**Proof.** First, K is connected. Every component of K contains a or b, since only a and b have neighbours among s,t. If K were disconnected, it would have exactly two components, separating a from b. Then sa and tb would each be bridges of H, contrary to the hypothesis.

We verify Tutte's condition. Let S be any subset of V(K), and let C be an odd component of K-S. Put

\[
q(C)=|\\{a,b\\}\\cap V(C)|\\in\\{0,1,2\\}.
\]

The degree sum in K over C gives

\[
2|E_K(C)|+|\\delta_K(C)|=3|V(C)|-q(C).
\]

As |V(C)| is odd, this implies

\[
|\\delta_K(C)|\\equiv 1-q(C)\\pmod 2.
\]

Since K is connected and C is a proper component of K-S, its edge boundary is nonempty. We claim that |delta_K(C)| cannot equal 1. If it did, the parity relation would force q(C) to be 0 or 2. Hence a and b would lie on the same side of the unique boundary edge in K. Adding the path a-s-t-b cannot reconnect C to the other side, so that boundary edge would also be a bridge of H, a contradiction.

It follows that

- |delta_K(C)| is at least 2 if q(C)=1;
- |delta_K(C)| is at least 3 if q(C) is 0 or 2.

Let o be the number of odd components of K-S, and let r be the number of these components with q(C)=1. Since there are only two distinguished vertices, r<=2. Summing the boundary sizes over the odd components gives

\[
3o-r\\leq
\\sum_{C\\text{ odd}}|\\delta_K(C)|
\\leq 3|S|.
\]

Therefore 3o-2<=3|S|, and hence o<=|S| because o and |S| are integers. This holds for every S, so Tutte's theorem gives a perfect matching of K. ∎

## 4. What this reduction does and does not settle

For bridgeless Case-C graphs, Lemma 3.1 supplies a perfect matching M of K. The remaining task is to orient M so that its matching transversal contains a,b and satisfies the exact collision clauses in
proofs/case-c-matching-transversal-criterion.md.

The cubic completion gives a second way to phrase that task: construct an LD-set of G of size |V(G)|/2 containing both endpoints of ab and with neither singleton signature {a} nor {b} appearing among the other outside vertices.

The finite census through order 18 verifies that such a matching transversal exists in every tested Case-C graph. Neither the edge-anchored cubic formulation nor Lemma 3.1 alone proves the required orientation exists for arbitrary order. In addition, the bridgeless assumption in Lemma 3.1 must not be silently dropped.

# Strict locating-domination bound for bridgeless girth-at-least-five two-terminal graphs

## Theorem

Let \(H\) be a finite simple connected bridgeless twin-free graph of even order \(n\geq 10\), with exactly two vertices \(s,t\) of degree 2 and every other vertex of degree 3. If \(H\) has no triangle and no 4-cycle, then
\[
\gamma_{LD}(H)\leq \frac n2-1.
\]

Here a locating-dominating set \(D\) is a set for which every vertex \(x\notin D\) has a nonempty signature \(N_H(x)\cap D\), and these signatures are pairwise distinct.

The proof uses Petersen's theorem: every bridgeless cubic multigraph has a perfect matching. The theorem is applied to a cubic multigraph obtained by adding an edge between the two degree-2 vertices; if \(st\) is already an edge, the added edge is parallel to it.

## 1. Complete the two-terminal graph to a cubic multigraph

Add a new edge \(e\) joining \(s\) and \(t\), obtaining \(H^+\). If \(st\in E(H)\), retain the original edge and let \(e\) be a parallel copy.

Every vertex of \(H^+\) has degree 3. Also \(H^+\) is bridgeless: every original edge belongs to a cycle of \(H\), since \(H\) is bridgeless, and \(e\) belongs to a cycle formed by \(e\) together with any \(s\)-to-\(t\) path in \(H\).

By Petersen's theorem, \(H^+\) has a perfect matching \(M^+\).

There are two possibilities.

### Case 1: a perfect matching of \(H\) exists

If \(e\notin M^+\), then \(M=M^+\) is a perfect matching of \(H\).

If \(e\in M^+\) and the original edge \(st\) is present in \(H\), replace \(e\) by that original edge. This again gives a perfect matching \(M\) of \(H\).

Assume now that \(e\in M^+\) and \(st\notin E(H)\). Then
\[
M=M^+\setminus\{e\}
\]
is a matching of \(H\) that covers every vertex except \(s,t\).

If some edge \(ab\in M\) has \(a\in N_H(s)\) and \(b\in N_H(t)\), replace \(e\) and \(ab\) in \(M^+\) by \(sa\) and \(tb\). The four vertices \(s,t,a,b\) are distinct, so this produces a perfect matching of \(H\).

Consequently, either \(H\) has a perfect matching, or there is a matching \(M\) that covers all vertices except \(s,t\) and has **no edge joining \(N_H(s)\) to \(N_H(t)\)**.

We construct an LD-set in each of these two matching situations.

## 2. The perfect-matching case

Let \(M\) be a perfect matching of \(H\). At most two edges of \(M\) meet the degree-2 vertices \(s,t\). Hence at least
\[
\frac n2-2\geq 3
\]
matching edges have both endpoints of degree 3. Choose one such edge \(uv\in M\), and put
\[
M'=M\setminus\{uv\},\qquad
A=N_H(u)\setminus\{v\},\qquad
B=N_H(v)\setminus\{u\}.
\]
Thus \(|A|=|B|=2\), and \(M'\) covers every vertex other than \(u,v\).

The four vertices in \(A\cup B\) lie on four distinct edges of \(M'\). Indeed:

- \(A\cap B=\varnothing\), since a common neighbour of adjacent vertices \(u,v\) would form a triangle;
- no edge of \(M'\) joins two vertices of \(A\), since those two vertices together with \(u\) would form a triangle;
- no edge of \(M'\) joins two vertices of \(B\), for the analogous reason;
- no edge of \(M'\) joins \(a\in A\) to \(b\in B\), since \(u-a-b-v-u\) would be a 4-cycle.

Define \(D\) as follows. Select all four vertices of \(A\cup B\). For every edge of \(M'\) meeting \(A\cup B\), select its endpoint in \(A\cup B\). From each remaining edge of \(M'\), select either endpoint. The distinct-edge observation makes this prescription consistent, and it selects exactly one endpoint from every edge of \(M'\). Therefore
\[
|D|=|M'|=\frac n2-1.
\]

The vertices \(u,v\) are dominated by \(A,B\), respectively. Every other vertex outside \(D\) is dominated by its matching partner in \(D\).

We verify that the outside signatures are distinct.

First,
\[
N_H(u)\cap D=A,\qquad N_H(v)\cap D=B.
\]
These signatures are distinct because \(A\cap B=\varnothing\).

Every other vertex \(x\notin D\cup\{u,v\}\) has its matching partner \(x'\) in \(D\), so its signature contains \(x'\).

Suppose two such vertices \(x,y\) have equal signatures. Their matching partners \(x',y'\) are distinct, and equality implies that \(x'\) is adjacent to \(y\) and \(y'\) is adjacent to \(x\). The four distinct vertices form the 4-cycle
\[
x-x'-y-y'-x,
\]
a contradiction.

Finally, suppose \(x\notin D\cup\{u,v\}\) has the same signature as \(u\). Since the signature of \(u\) is \(A=\{a,b\}\), the matching partner \(x'\) belongs to \(A\), and \(x\) is adjacent to both \(a\) and \(b\). This gives the 4-cycle
\[
u-a-x-b-u,
\]
again a contradiction. The same argument applies to \(v\) and \(B\).

Thus \(D\) is a locating-dominating set of size \(n/2-1\).

## 3. The matching that leaves \(s,t\) uncovered

It remains to consider a matching \(M\) that covers every vertex except \(s,t\), with no edge of \(M\) joining \(N_H(s)\) to \(N_H(t)\). Put
\[
A=N_H(s),\qquad B=N_H(t),\qquad U=A\cup B.
\]
Both \(A\) and \(B\) have size 2.

Distinct vertices of \(U\) lie on distinct edges of \(M\). To see this, an edge of \(M\) joining two vertices of \(A\) would create a triangle through \(s\); an edge joining two vertices of \(B\) would create a triangle through \(t\); and an edge joining a vertex of \(A\) to a vertex of \(B\) is excluded by the defining property of \(M\).

Define \(D\) by selecting every vertex of \(U\), then selecting one arbitrary endpoint from each matching edge not meeting \(U\). Since each edge of \(M\) meets \(U\) in at most one vertex, this selects exactly one endpoint from every edge of \(M\). Therefore
\[
|D|=|M|=\frac n2-1.
\]

The terminals \(s,t\) are dominated by \(A,B\), and every other vertex outside \(D\) is dominated by its matching partner.

The signatures of the two terminals are
\[
N_H(s)\cap D=A,\qquad N_H(t)\cap D=B.
\]
They are distinct because \(H\) is twin-free, so \(s,t\) are not open twins.

Every other outside vertex \(x\) has its matching partner \(x'\) in \(D\). As in Case 1, two such vertices with equal signatures would produce a 4-cycle \(x-x'-y-y'-x\).

If such a vertex \(x\) had the same signature as \(s\), then \(x'\in A\), and \(x\) would also be adjacent to the other member of \(A\). Together with \(s\), these vertices form a 4-cycle. The same argument applies to \(t\).

Thus all outside signatures are nonempty and pairwise distinct, and \(D\) is a locating-dominating set of size \(n/2-1\).

This completes the proof. \(\square\)

## Scope and remaining cases

The theorem proves the strict bound for the bridgeless, triangle-free, 4-cycle-free subfamily of the two-terminal degree class. It does not settle:

- components containing triangles;
- components containing 4-cycles;
- components that have bridges.

The proof uses twin-freeness only to ensure \(N_H(s)\ne N_H(t)\) in the second matching case. In particular, the proof's signature argument does not require the absence of every possible twin pair elsewhere in \(H\), although the theorem is stated in the project's twin-free setting.

The result is a structural theorem, not a consequence of the finite nauty census. The use of Petersen's theorem and the matching construction should be recorded separately from the exhaustive computational evidence.

## References

- J. Petersen, *Die Theorie der regulären Graphs*, Acta Mathematica 15 (1891), 193–220. Petersen's theorem states that every bridgeless cubic graph has a perfect matching; the multigraph form used here allows parallel edges but no loops.
- For a modern algorithmic source explicitly stating the bridgeless cubic multigraph form, see the 2024 ESA paper: https://doi.org/10.4230/LIPIcs.ESA.2024.59.

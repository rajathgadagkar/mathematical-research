# Strict bound for triangle-free two-terminal graphs without 4-cycles

## Theorem

Let \(H\) be a finite simple connected twin-free graph of even order \(n\geq10\), with exactly two vertices of degree 2 and every other vertex of degree 3. If \(H\) is triangle-free and has no 4-cycle, then
\[
\gamma_{LD}(H)\leq \frac n2-1.
\]

No bridgelessness assumption is needed.

## A known matching bound

We use the following result of Garijo, González and Márquez:

> If \(G\) is a twin-free graph with no 4-cycle and order at least 4, then
> \[
> \gamma_{LD}(G)\leq \alpha'(G),
> \]
> where \(\alpha'(G)\) is the maximum matching size.

This is Proposition 6.6 of D. Garijo, A. González and A. Márquez, *Resolving sets for breaking symmetries of graphs*, arXiv:1401.3686 (2014). Their proof constructs a locating-dominating set of cardinality exactly \(\alpha'(G)\).

## Case 1: \(H\) has no perfect matching

Since \(n\) is even, a matching of size \(n/2\) would be perfect. Hence
\[
\alpha'(H)\leq \frac n2-1.
\]
The known matching bound gives
\[
\gamma_{LD}(H)\leq\alpha'(H)\leq\frac n2-1.
\]

This case does not require triangle-freeness; twin-freeness and the absence of 4-cycles suffice.

## Case 2: \(H\) has a perfect matching

Let \(M\) be a perfect matching of \(H\). At most two edges of \(M\) meet the two degree-2 vertices. Since \(n\geq10\), there is an edge \(uv\in M\) whose endpoints both have degree 3.

Put
\[
M'=M\setminus\{uv\},\qquad
A=N_H(u)\setminus\{v\},\qquad
B=N_H(v)\setminus\{u\}.
\]
Then \(|A|=|B|=2\), and \(M'\) covers every vertex other than \(u,v\).

The four vertices of \(A\cup B\) lie on four distinct edges of \(M'\):

- \(A\cap B=\varnothing\), since a common neighbour of adjacent \(u,v\) would create a triangle;
- no matching edge joins the two vertices of \(A\), since together with \(u\) it would create a triangle;
- no matching edge joins the two vertices of \(B\), for the analogous reason;
- no matching edge joins a vertex of \(A\) to a vertex of \(B\), since together with \(uv\) it would create a 4-cycle.

Construct \(D\) by selecting all four vertices of \(A\cup B\), and then selecting one endpoint from every edge of \(M'\) not meeting \(A\cup B\). Since the four vertices lie on four distinct matching edges, this selects exactly one endpoint of every edge of \(M'\). Hence
\[
|D|=|M'|=\frac n2-1.
\]

The vertices \(u,v\) are dominated by \(A,B\), respectively. Every other vertex outside \(D\) is dominated by its matching partner in \(D\).

We check that all outside signatures are distinct. The signatures of \(u,v\) are \(A,B\), which are disjoint and nonempty.

Every other outside vertex \(x\) has its matching partner \(x'\) in \(D\), so its signature contains \(x'\). If two such vertices \(x,y\) had equal signatures, then equality would imply the cross-edges \(x'y\) and \(y'x\). Together with the matching edges \(xx'\) and \(yy'\), these form a 4-cycle, a contradiction.

If such a vertex \(x\) had the same signature as \(u\), then its matching partner \(x'\) would be one of the two vertices in \(A\), and \(x\) would be adjacent to both vertices of \(A\). This creates a 4-cycle through \(u\). The same argument applies to \(v\).

Thus \(D\) is locating-dominating and has size \(n/2-1\). This proves the theorem. \(\square\)

## Consequence for the adjacent-terminal class

The theorem applies whether or not the two degree-2 vertices are adjacent. In particular, it settles the triangle-free adjacent-terminal case whenever no 4-cycle occurs. It also applies to graphs with bridges.

The remaining triangle-free adjacent-terminal case is when at least one 4-cycle occurs and every 4-cycle avoids both degree-2 terminals, together with the common-terminal 4-cycle branch that reduces to a smaller adjacent-terminal graph.

## References

- D. Garijo, A. González and A. Márquez, *Resolving sets for breaking symmetries of graphs*, arXiv:1401.3686 (2014), Section 6, Proposition 6.6. https://arxiv.org/abs/1401.3686

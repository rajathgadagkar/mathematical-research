# Reduction for a 4-cycle containing both degree-2 terminals

## Setup

Let \(H\) be a connected triangle-free twin-free graph with exactly two degree-2 vertices \(s,t\), all other vertices of degree 3. Suppose \(s,t\) lie on a 4-cycle. They cannot be opposite on that cycle: because both have degree 2, opposite terminals would have identical open neighbourhoods, contradicting twin-freeness. Thus they are adjacent, and we may label the cycle
\[
s-t-a-b-s.
\]
In particular, \(a,b\) are distinct degree-3 vertices.

Let
\[
H'=H-\{s,t\}.
\]
Then \(a,b\) are adjacent degree-2 vertices of \(H'\), and all other vertices of \(H'\) have degree 3.

## Lemma 1: one-vertex extension

**Lemma.** Let \(H'\) be any graph containing the edge \(ab\), and form \(H\) by adding new vertices \(s,t\) and exactly the three edges \(st,ta,sb\). For every locating-dominating set \(D'\) of \(H'\), at least one of
\[
D'\cup\{s\},\qquad D'\cup\{t\}
\]
is a locating-dominating set of \(H\). Consequently,
\[
\gamma_{LD}(H)\leq\gamma_{LD}(H')+1.
\]

**Proof.** First test \(D=D'\cup\{s\}\). The new outside vertex is \(t\), whose signature is
\[
N_H(t)\cap D=\{s\}\cup(\{a\}\cap D').
\]
Among the old outside vertices of \(H'\), only \(b\) has its signature changed: it gains \(s\). Every other old outside signature is unchanged. Since the old signatures were nonempty and pairwise distinct, the only possible new collision is between \(t\) and \(b\). Such a collision occurs precisely when
\[
a\in D',\qquad b\notin D',\qquad
N_{H'}(b)\cap D'=\{a\}.
\tag{1}
\]
There is no new domination failure, because \(t\) is dominated by \(s\), and \(b\)'s signature only gains a vertex.

If (1) does not hold, \(D'\cup\{s\}\) is locating-dominating in \(H\).

If (1) does hold, instead take \(D=D'\cup\{t\}\). The new outside vertex \(s\) has signature \(\{t\}\), because \(b\notin D'\). The only old vertex whose signature could gain \(t\) is \(a\), but \(a\in D'\) by (1), so it has no outside signature. Every other old outside signature is unchanged and contains no \(t\). Thus \(\{t\}\) is new and unique, while all old outside signatures remain nonempty and pairwise distinct. Hence \(D'\cup\{t\}\) is locating-dominating. In either case the size is \(|D'|+1\). \(\square\)

## Lemma 2: the reduced graph remains in the two-terminal class

**Lemma.** If \(H\) is connected, triangle-free, and twin-free with degree sequence \((2,2,3,\ldots,3)\), and \(s-t-a-b-s\) is a 4-cycle containing both degree-2 vertices \(s,t\), then \(H'=H-\{s,t\}\) is connected, triangle-free, twin-free, and has degree sequence \((2,2,3,\ldots,3)\). Its two degree-2 vertices are the adjacent vertices \(a,b\).

**Proof.**

- The only neighbours of \(s,t\) outside \(\{s,t\}\) are \(b,a\), respectively. The edge \(ab\) remains. Thus \(a,b\) lie in one component of \(H'\). Any other component would have no edge to \(s\) or \(t\), contradicting connectedness of \(H\). So \(H'\) is connected.
- Deleting \(s,t\) lowers the degrees of \(a,b\) from 3 to 2 and changes no other remaining degree. The edge \(ab\) remains, so the two degree-2 vertices are adjacent.
- Deleting vertices cannot create a triangle, so \(H'\) is triangle-free.
- Any pair of remaining vertices other than \(a,b\) has the same neighbourhoods as before deletion. The vertices \(a,b\) have degree 2 in \(H'\), while all other vertices have degree 3, so neither can be twins with another vertex of a different degree. The adjacent vertices \(a,b\) cannot be open twins. They could be closed twins only if their respective other neighbours in \(H'\) coincide, which would create a triangle through the edge \(ab\) in \(H\). Thus \(H'\) is twin-free. \(\square\)

## Corollary: an inductive reduction

Under the hypotheses of Lemma 2, if
\[
\gamma_{LD}(H')\leq \frac{|V(H')|}{2}-1,
\]
then Lemma 1 gives
\[
\gamma_{LD}(H)
\leq \gamma_{LD}(H')+1
\leq \left(\frac{|V(H)|-2}{2}-1\right)+1
=\frac{|V(H)|}{2}-1.
\]

Therefore, in a strong-induction proof of the strict bound for connected triangle-free twin-free two-terminal graphs, the case in which both degree-2 terminals lie on a common 4-cycle reduces to the same statement at order \(n-2\). The base case \(n=10\) reduces to the order-8 class with adjacent degree-2 vertices; that finite base is audited separately by the script at
projects/001-locating-domination/experiments/adjacent_terminal_order8_audit.py.

This reduction does not settle the triangle-free cases in which zero or one terminal lies on a 4-cycle, nor does it address graphs containing triangles.

## Scope

The extension lemma itself does not need triangle-freeness or twin-freeness. Those assumptions are used to prove that \(H'\) remains in the intended graph class. The reduction is structural and applies independently of the finite order-16/18 census.


## 4. Order-8 base case verified

The complete nauty census `geng -cq -d2 -D3 8` contains 60 connected
generator records, of which 19 have degree sequence
`(2,2,3,3,3,3,3,3)). Eight of those have twins, leaving 11 twin-free
two-terminal graphs. Exactly two of the 11 have adjacent degree-2 terminals.

The exact audit `experiments/adjacent_terminal_order8_audit.py` computed
`gamma_LD=3` for both adjacent-terminal graphs. Thus both satisfy
[
gamma_{LD}(H')=3=8/2-1.
]
The audit class is broader than the needed base class because it does not
require triangle-freeness; therefore it verifies, in particular, every
connected triangle-free twin-free order-8 graph with adjacent degree-2
terminals.

Combining this base case with Lemmas 1 and 2 gives the following precise
conclusions.

**Order-10 case.** If H has order 10 and its two degree-2 terminals lie on a
common 4-cycle, then H' has order 8 and adjacent degree-2 terminals. The base
audit gives gamma_LD(H')=3, so
[
gamma_LD(H) <= 3+1 = 4 = 10/2-1.
]
Thus this structural case is settled at order 10.

**Inductive reduction at larger orders.** For any even n>=12, if H has its
two terminals on a common 4-cycle, then
[
gamma_LD(H) <= gamma_LD(H')+1,
]
where H' is a connected triangle-free twin-free two-terminal graph of
order n-2.

This is a valid reduction within a strong-induction proof of the strict bound
for the entire triangle-free two-terminal class. It is not by itself an
induction proof restricted to the common-4-cycle subclass: the new adjacent
terminals a,b in H' need not lie on a further 4-cycle. Therefore, for n>=12,
applying the induction hypothesis requires the general order-(n-2) statement,
including its other structural cases.

The remaining triangle-free cases to handle at each induction stage include
graphs in which no 4-cycle contains both terminals.

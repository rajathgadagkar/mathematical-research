# Case split for triangle-free two-terminal graphs with adjacent terminals

## Setup

Let \(H\) be a connected, twin-free, triangle-free graph with exactly two degree-2 vertices \(s,t\), all other vertices of degree 3, and \(st\in E(H)\).

Its order is even, since
\[
2|E(H)|=3|V(H)|-2.
\]

## Lemma 1: no 4-cycle contains exactly one terminal

If a 4-cycle contains \(s\), its two cycle-neighbours must be the two vertices of \(N_H(s)\), since \(s\) has degree 2. One of those neighbours is \(t\), because \(st\in E(H)\). Thus the 4-cycle also contains \(t\). The same argument applies with \(s,t\) interchanged.

Therefore every 4-cycle in \(H\) either contains both degree-2 terminals or avoids both.

## The three structural cases

### Case A: no 4-cycles

This case is proved for every even order \(n\geq10\) in
**girth-five-two-terminal-strict-bound.md**.

If \(H\) has no perfect matching, the theorem of Garijo, González and Márquez gives
\[
\gamma_{LD}(H)\leq\alpha'(H)\leq n/2-1.
\]
If \(H\) has a perfect matching, the explicit construction in the proof gives an LD-set of size \(n/2-1\).

No bridgelessness assumption is needed.

### Case B: some 4-cycle contains both terminals

Write the cycle as \(s-t-a-b-s\). The reduction in
**adjacent-terminal-four-cycle-reduction.md** deletes \(s,t\), leaving a connected, triangle-free, twin-free two-terminal graph \(H'\) of order \(n-2\), with adjacent degree-2 vertices \(a,b\), and proves
\[
\gamma_{LD}(H)\leq\gamma_{LD}(H')+1.
\]

The order-8 adjacent-terminal base case has been exhaustively checked: both such twin-free graphs have \(\gamma_{LD}=3\). Hence Case B is settled at order 10.

For larger orders, this is a reduction to the general adjacent-terminal statement at order \(n-2\). The reduced graph need not contain another 4-cycle through its terminals, so this reduction is one branch of strong induction on the whole adjacent-terminal class, not a self-contained induction on Case B alone.

### Case C: every 4-cycle avoids both terminals

This is the remaining hard case. The graph is triangle-free and twin-free, its degree-2 terminals are adjacent, and every 4-cycle lies entirely in the cubic part.

The no-4-cycle matching theorem does not apply, and the common-terminal reduction in Case B is unavailable. A new construction or reduction is needed.

## Computational audit

The script **experiments/adjacent_terminal_census.py** filters each supplied nauty graph6 stream to connected twin-free graphs with degree sequence \((2,2,3,\ldots,3)\) whose degree-2 vertices are adjacent. It then retains the triangle-free graphs and partitions them into Cases A, B and C.

For each triangle-free adjacent-terminal graph it performs an exact search for an LD-set of size \(n/2-1\). For orders \(n\geq10\), if no such set exists, the published subcubic \(n/2\) bound forces \(\gamma_{LD}(H)=n/2\). Order 8 is included as an explicit base audit.

This census is finite computational evidence. Case C remains the structural proof target.


## Finite census through order 18

The exact adjacent-terminal audit was run on the complete connected nauty
streams for orders 8,10,12,14,16,18. It found 16,924 triangle-free
twin-free adjacent-terminal graphs, partitioned into:
- 1,250 with no 4-cycle;
- 1,549 with a 4-cycle containing both terminals;
- 14,125 with 4-cycles avoiding both terminals.

The exact search found an LD-set of size n/2-1 in every one of these
16,924 graphs, including every graph in Case C. No tight example was
emitted. This is strong finite evidence for Case C through order 18, not
a general proof.

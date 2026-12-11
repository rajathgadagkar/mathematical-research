# Gluing a robust cheap boundary state to a tight component

## 1. Setup

Let \(G\) be obtained from disjoint connected subcubic graphs \(A\) and \(B\) by adding exactly the two matching edges \(x_1y_1,x_2y_2\), where \(x_1,x_2\in V(A)\) and \(y_1,y_2\in V(B)\) are distinct terminals. Let \(m_A=|V(A)|\) and \(m_B=|V(B)|\).

For a set \(S_A\subseteq V(A)\setminus\{x_1,x_2\}\), write
\[
L_i^A=N_A(x_i)\cap S_A.
\]
Say that \(S_A\) is a **robust cheap boundary state** if:
1. \(|S_A|=m_A/2-1\);
2. after adding the opposite selected terminal \(y_i\) to the signature of \(x_i\), for both \(i=1,2\), every vertex in \(V(A)\setminus S_A\) has a nonempty signature and these signatures are pairwise distinct;
3. \(L_1^A\ne\varnothing\) and \(L_2^A\ne\varnothing\).

The added \(y_i\) are formal external selected vertices in the side-admissibility check. The last condition says neither terminal relies solely on its external mate for domination.

## 2. Composition lemma

**Lemma.** Suppose \(S_A\) is a robust cheap boundary state of \(A\), and \(D_B\) is a locating-dominating set of \(B\) containing both terminals \(y_1,y_2\). Then
\[
S_A\cup D_B
\]
is a locating-dominating set of \(G\).

**Proof.** On side \(A\), the side-effective signatures are nonempty and pairwise distinct by condition 2, because both opposite terminals are selected in \(D_B\). On side \(B\), all outside signatures are nonempty and pairwise distinct because \(D_B\) is a locating-dominating set of \(B\); neither external endpoint \(x_i\) is selected, since \(S_A\) excludes both A-terminals.

It remains to rule out cross-side collisions. Apply the exact matching-2-edge-cut interface criterion.

- Type I would require \(L_i^A=\varnothing\), contrary to condition 3.
- Type II would require \(y_i\notin D_B\), contrary to the fact that both B-terminals are selected.
- Type III would require an unselected B-terminal \(y_j\), again impossible because both B-terminals are selected.
- An internal vertex on A cannot collide with an internal vertex on B, since their nonempty signatures lie in disjoint selected vertex sets.

Thus no cross-side collision occurs. The union is a locating-dominating set of \(G\). \(\square\)

## 3. One-unit saving

If additionally
\[
|S_A|=m_A/2-1,\qquad |D_B|=m_B/2,
\]
then
\[
|S_A\cup D_B|=\frac{m_A+m_B}{2}-1
=\frac{|V(G)|}{2}-1.
\]

In particular, if \(B\) has a minimum locating-dominating set containing both terminals and \(A\) has a robust cheap boundary state, then the desired one-unit-deficit bound follows for this matching 2-edge sum. No twin-freeness assumption on the pieces is needed for this composition lemma itself; twin-freeness may be relevant to proving the existence of the two states.

## 4. Two component properties to test

For a connected graph \(H\) with exactly two degree-2 terminals and all other vertices degree 3, with \(m=|V(H)|\) even, consider the tight case \(\gamma_{LD}(H)=m/2\).

- **Property P (robust cheap state):** there exists \(S\subseteq V(H)\setminus\{t_1,t_2\}\) of size \(m/2-1\) satisfying side-admissibility when both external mates are selected, with both local terminal signatures \(N_H(t_i)\cap S\) nonempty.
- **Property Q (both-terminal minimum):** some minimum locating-dominating set of \(H\) contains both terminals.
- **Property R (single-terminal removal):** for each terminal \(t_i\), there exists \(S\subseteq V(H)\setminus\{t_1,t_2\}\) of size \(m/2-1\) such that \(S\cup\{t_i\}\) is a minimum LD-set of \(H\), and \(S\) is side-admissible when only the external mate of \(t_i\) is selected.

Properties P and Q together imply the one-unit saving when two such tight components are joined by a matching 2-edge cut: choose the P-state on one side and the Q minimum set on the other. Property R is a separate local exchange condition being tested; it is not required by the composition lemma.

## 5. Initial exhaustive baseline

The small-graph baseline can be reproduced from the graph6 fixtures and the full census audit script.

Among all connected graphs of orders 4 and 6 with degree sequence \(2,2,3,\ldots,3\):
- order 4: one graph, which has twins;
- order 6: four non-isomorphic graphs, of which two are twin-free;
- both twin-free order-6 graphs are tight, with \(\gamma_{LD}=3\);
- both satisfy P, Q and R.

For the two order-6 types:
- type P: 16 minimum LD-sets; R-candidate counts are 2 for each terminal; 4 cheap mask-3 states, of which 2 have both local terminal signatures nonempty; 4 minimum sets contain both terminals;
- type R: 14 minimum LD-sets; R-candidate counts are 1 for each terminal; 4 cheap mask-3 states, of which 2 are robust; 4 minimum sets contain both terminals.

These finite results do not establish P, Q or R for larger orders. Orders 8, 10 and 12 are the next exhaustive tests using nauty's connected graph generator.

## 6. Census generation and audit

Generate all connected graphs with minimum degree at least 2 and maximum degree at most 3, then let the script filter the exact two-terminal degree sequence:
\[
\texttt{geng -cq -d2 -D3 n}.
\]

The audit script is experiments/terminal_removal_audit.py. It reports:
- exact \(\gamma_{LD}\) and all minimum-set terminal-selection patterns;
- the R-candidate count for each terminal;
- the number of cheap configurations under external mask 11;
- the histogram of which terminal local signatures are empty;
- the number of robust cheap states (neither local terminal signature empty);
- the number and singleton-witness patterns of minimum LD-sets containing both terminals.

A graph with no P-state or no Q-state is a counterexample to the corresponding proposed component property. The audit is exhaustive only for the graph6 streams supplied to it.

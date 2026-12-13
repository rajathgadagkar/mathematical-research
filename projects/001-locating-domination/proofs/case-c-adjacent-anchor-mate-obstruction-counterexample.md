# Counterexample to the single-square adjacent-anchor obstruction lemma

## Status

The proposed adjacent-anchor-mate lemma is **false in its original form**.

The rejected statement was:

> If the anchor mates \(a'=m(a)\) and \(b'=m(b)\) are adjacent, the terminal clauses are compatible, and the fixed-matching formula is unsatisfiable, then one terminal-rooted alternating square supplies a C4 clause that is already complementary to the two terminal requirements.

The example below has adjacent anchor mates and compatible terminal clauses. It is unsatisfiable only through the **joint effect of two terminal-rooted square clauses**. Neither square clause alone is complementary to the terminal requirements.

This is a counterexample for a fixed perfect matching. It is **not** a counterexample to the graph-level Case-C matching-transversal conjecture.

## 1. The Case-C graph

The graph has graph6 encoding

\[
\texttt{M?@Ki@gc@aCI\_?A?\_}.
\]

Use terminals \(s=12,t=13\), with anchors \(a=0,b=4\).

Its edge set is

\[
\begin{aligned}
E(H)=\{&
06,09,0s,\\
&15,17,18,\\
&28,2\,10,2\,11,\\
&36,39,3\,10,\\
&45,48,4t,\\
&56,\\
&7\,10,7\,11,\\
&9\,11,\\
&st
\}.
\end{aligned}
\]

Here \(0s\) means \(\{0,12\}\), \(4t\) means \(\{4,13\}\), and \(st=\{12,13\}\).

Direct verification gives:

- \(H\) is connected;
- \(s,t\) are its only degree-2 vertices, and \(st\in E(H)\);
- every other vertex has degree 3;
- \(H\) is triangle-free;
- \(H\) has no open or closed twins;
- its 4-cycles are \(0-6-3-9-0\), \(4-5-1-8-4\), and \(2-10-7-11-2\), none containing a terminal;
- \(ab=04\notin E(H)\).

Thus this is a valid Case-C graph.

## 2. A failing core perfect matching

Take

\[
M=\{06,18,2\,11,39,45,7\,10\}.
\]

This is a perfect matching of \(K=H-\{12,13\}\). The anchor mates are

\[
a'=m(a)=6,\qquad b'=m(b)=5,
\]

and \(a'b'=56\in E(H)\).

Their third neighbours are

\[
x=3,\qquad y=1.
\]

The edge \(xy=31\) is not in \(M\), so the two terminal requirements are compatible.

## 3. The four-clause minimal unsatisfiable core

The terminal clauses are

\[
T_a=(5\in D)\lor(3\in D),
\qquad
T_b=(6\in D)\lor(1\in D).
\]

Since \(5=m(b)\) and \(6=m(a)\), both are forced outside every anchored transversal. Therefore

\[
3\in D,\qquad 1\in D. \tag{1}
\]

Now consider the b-side alternating square

\[
4-5-1-8-4.
\]

Its possible outside pair is \(5,8\), whose third neighbours are \(6,2\). Its exact collision-avoidance clause is

\[
(5\in D)\lor(8\in D)\lor(6\in D)\lor(2\in D).
\]

The first three vertices are forced outside: \(5=m(4)\), \(8=m(1)\), and \(6=m(0)\). Hence

\[
2\in D. \tag{2}
\]

Similarly, consider the a-side alternating square

\[
0-6-3-9-0.
\]

Its possible outside pair is \(6,9\), whose third neighbours are \(5,11\). Its exact clause is

\[
(6\in D)\lor(9\in D)\lor(5\in D)\lor(11\in D).
\]

Again, the first three vertices are forced outside: \(6=m(0)\), \(9=m(3)\), and \(5=m(4)\). Hence

\[
11\in D. \tag{3}
\]

But \(2\,11\in M\). Equations (2) and (3) require both endpoints of one matching edge, which is impossible.

The two squares therefore create a four-clause MUS

\[
\{T_a,T_b,C_{4,a},C_{4,b}\}.
\]

It is inclusion-minimal: deleting either terminal clause removes one of the forced selections in (1), while deleting either square clause removes one of the contradictory requirements (2) or (3).

The remaining 4-cycle \(2-10-7-11-2\) produces only tautological clauses, because each corresponding raw clause contains both endpoints of one matching edge.

## 4. Direct locating-domination verification

There are 16 anchored transversals for this matching. Four satisfy both terminal clauses, since they must select 1 and 3. They differ only in their choices on \(2\,11\) and \(7\,10\).

If 2 is selected, 11 is outside and vertices 6 and 9 have the same selected-neighbour signature \(\{0,3\}\).

If 11 is selected, 2 is outside and vertices 5 and 8 have the same selected-neighbour signature \(\{1,4\}\).

Thus none of the four terminal-compatible transversals is locating-dominating. The other twelve already fail a terminal clause.

The exact Boolean formula and direct LD predicate agree on all 16 anchored orientations, and both have zero satisfying assignments.

## 5. This is not a graph-level counterexample

The core \(K\) has ten perfect matchings. Exhaustive enumeration and direct LD verification show that nine of the ten admit a terminal-clean anchored matching transversal.

In fact, the failed matching is repaired by flipping a **single other alternating 4-cycle**:

\[
C=2-10-7-11-2.
\]

The flip removes \(2\,11,7\,10\) and adds \(2\,10,7\,11\), giving

\[
M'=\{06,18,2\,10,39,45,7\,11\}.
\]

The resulting matching has the directly verified locating-dominating transversal

\[
D'=\{0,1,2,3,4,11\}.
\]

Both anchors are selected, exactly one endpoint of every edge of \(M'\) is selected, and \(|D'|=6=|V(H)|/2-1\). This is a length-four one-cycle repair of the displayed failing matching. It switches the support edge \(2\,11\) of the four-clause MUS, as required by the MUS-support invariance lemma.

The failed matching \(M\) is the only one of the ten that has no terminal-clean anchored orientation.

## 6. Consequences for the proof programme

The observed three obstruction forms remain valid for the 756 failing matchings in the earlier finite audit, but they are **not an exhaustive classification of all Case-C fixed-matching failures**.

For adjacent anchor mates with compatible terminal clauses, at least the following two patterns must now be distinguished:

1. A single terminal-rooted square whose clause directly contradicts the two terminal unit requirements.
2. Two terminal-rooted squares whose residual clauses force opposite endpoints of another matching edge.

The second pattern is the new example above. It is structurally different from the previously observed nonadjacent-anchor two-square obstruction, even though both have four-clause MUSes.

The next target is no longer to prove the rejected single-square lemma. Instead:

- classify the possible residual C4 formula after substituting the two terminal unit requirements;
- determine whether longer chains of C4 clauses can force a matching-edge conflict;
- extend the obstruction classifier so it does not assume every adjacent-anchor failure has a size-three MUS;
- search all perfect matchings of additional Case-C graphs whose first deterministic matching already succeeds.

No universal obstruction trichotomy or bounded exchange theorem is claimed.

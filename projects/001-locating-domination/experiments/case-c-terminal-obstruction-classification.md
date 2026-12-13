# Case-C baseline-failure obstruction classification

## Scope and exact verification

This experiment analyses the JSONL produced by
\`case_c_all_starting_matchings_audit.py\`. It reconstructs the exact Boolean
constraints from Lemma 2.1 of
\`proofs/case-c-matching-transversal-criterion.md\):

- two terminal clauses, one for each of the matching mates of \(a,b\);
- one collision-avoidance clause for each possible outside pair on each
  \(M\)-alternating 4-cycle.

Every anchored orientation of every one of the 2,410 stored perfect
matchings was checked twice: once against the Boolean formula and once by
direct locating-dominating verification in the original graph \(H\). The
satisfying assignments agreed exactly in all 2,410 cases.

The 756 baseline-failing matchings were then subjected to exhaustive
inclusion-minimal unsatisfiable-core (MUS) enumeration. The script finds
**all** MUSes for each failing matching, not merely one deletion-minimal core.

## Three observed obstruction forms

All 756 failures fall into exactly three classes in this finite sample.

### I. Adjacent anchor mates and a matching edge between their third neighbours (700)

Write \(a'=m(a)\) and \(b'=m(b)\). Here \(a'b'\in E(H)\). Let \(x\) be the
third neighbour of \(a'\), other than \(a,b'\), and \(y\) the third neighbour
of \(b'\), other than \(b,a'\). The matching contains \(xy\).

The terminal clauses are therefore
\[
T_a=(x),\qquad T_b=(y),
\]
while \(xy\in M\). They force both endpoints of one matching edge to be
selected. In Boolean normal form the two clauses are \(X\) and \(\neg X\).

This is exactly the sufficient terminal-clause obstruction already noted in
Section 4 of \`proofs/anchored-perfect-matching-transversal.md\`. It accounts
for 700 of the 756 failures (92.6%). Every such matching has one MUS, namely
\(\{T_a,T_b\}\), of size two.

### II. Adjacent anchor mates, compatible terminal clauses, and a terminal-rooted square (45)

Again \(a'b'\in E(H)\), with third neighbours \(x,y\), but now \(xy\notin M\).
The terminal clauses are compatible unit requirements \(T_a=(X)\) and
\(T_b=(Y)\).

A failure occurs when there is a terminal-rooted alternating square on at
least one side. On the \(a\)-side, put \(x'=m(x)\). The square has vertex set
\[
\{a,a',x,x'\}
\]
and edges \(aa',a'x,xx',x'a\). Its outside-pair clause is
\[
a'\ \lor\ x'\ \lor\ b'\ \lor\ y',
\qquad y'=m(y).
\]
Because \(a,b,x,y\) are selected under the two terminal requirements, all
four clause vertices are outside. In Boolean form this clause is
\(\neg X\lor\neg Y\), so the three clauses \(X,Y,\neg X\lor\neg Y\) are
unsatisfiable. The \(b\)-side square is symmetric.

There are 45 such matchings. The square-side patterns are:
- 24 have an \(a\)-side square only;
- 13 have a \(b\)-side square only;
- 8 have both, and consequently have two distinct MUSes.

Thus there are 53 size-three MUSes across these 45 matchings. In every one,
the four vertices of the C4 clause are exactly the matching mates of
\(\{a,b,x,y\}\), and the C4 clause is the complement of the two terminal
unit clauses.

### III. Nonadjacent anchor mates and a two-variable four-clause core (11)

Here \(a'b'\notin E(H)\), and both terminal clauses are binary. Each of these
11 matchings has exactly one MUS, consisting of the two terminal clauses
and two C4 clauses.

After relabelling the two free matching-edge variables \(X,Y\), the four
clauses are precisely
\[
(X\lor Y),\quad
(X\lor\neg Y),\quad
(\neg X\lor Y),\quad
(\neg X\lor\neg Y).
\]
They exclude all four assignments to \(X,Y\), so the four-clause core is
unsatisfiable and inclusion-minimal.

## MUS census

| MUS size | Constraint pattern | Number of MUSes |
|---:|---|---:|
| 2 | \(T_a,T_b\) | 700 |
| 3 | \(T_a,T_b,C_4\) | 53 |
| 4 | \(T_a,T_b,C_4,C_4\) | 11 |
| **Total** | | **764** |

There are 748 failing matchings with one MUS and 8 with two. Every MUS in
every one of the 756 failures contains both terminal clauses. The C4 clauses
alone are satisfiable in every case, and deleting either terminal clause
makes the full formula satisfiable.

## What the shortest repair cycles change

The uploaded JSONL stores all tied shortest successful switches for each
baseline failure. There are 1,039 such certificates (some matchings have
more than one shortest repair). Each stored witness was rechecked as a
matching transversal and directly as an LD-set of \(H\).

- **Class I:** 957 shortest-repair certificates. Every one switches at least
  one of the three matching edges \(aa'\), \(bb'\), \(xy\) supporting the
  two-clause obstruction. The edge \(xy\) is switched in 804 certificates,
  \(aa'\) in 289, and \(bb'\) in 375 (these counts overlap). All 93
  length-four shortest repairs switch \(xy\).
- **Class II:** 65 certificates. Every repair cycle meets a vertex of a C4
  clause in a MUS. All 31 length-four shortest repairs are exactly the
  terminal-rooted square that supplies the MUS clause; the other 34 shortest
  repairs have length six.
- **Class III:** 17 certificates. Every repair cycle meets a vertex of a C4
  clause in the four-clause core; six have length six and eleven have length
  eight.

These are correlations among the stored **shortest** repairs. The input does
not retain witnesses for every longer successful one-cycle switch, so the
edge-intersection claims above are deliberately limited to the stored
shortest-repair certificates.

## Candidate structural statement, not yet a theorem

The computation suggests the following precise research conjecture:

> For any fixed core perfect matching \(M\) of a Case-C graph, if no anchored
> matching transversal is locating-dominating in \(H\), then the exact
> terminal/C4 formula has a MUS of one of the three normal forms I–III above.

This is exhaustive for the 756 failures in the 160 recovery graphs. It is
not yet proved for arbitrary Case-C graphs, and the experiment did not
enumerate all perfect matchings of the other 13,965 Case-C graphs whose first
deterministic matching already worked.

The next proof target is to derive these obstruction forms from the Case-C
degree and cycle restrictions, then prove that each obstruction admits a
one-cycle exchange that restores satisfiability. The observed repair-length
maximum of 12 is finite evidence only, not part of a theorem.


## MUS-support invariance: a proved necessary exchange condition

A separate general lemma is now recorded in
`proofs/case-c-mus-support-exchange-lemma.md`. For any unsatisfiable
subfamily (mathcal U) of the exact matching-transversal clauses, preserve
all matching edges incident with the anchors and with every raw vertex in
(mathcal U). Then the same terminal clauses and alternating-C4 clauses
remain present with identical Boolean meaning. Thus (mathcal U) remains
unsatisfiable.

Consequently, every successful matching change must alter at least one
matching edge in the MUS support; in particular, every successful
one-alternating-cycle repair must flip a support edge. This is a proved
necessary condition, not an existence theorem.

The classifier now reconstructs the exact matching-edge support from the
raw MUS clauses, checks every stored shortest-repair certificate against
that support, and outputs semantic support-edge switch patterns and
cardinality histograms. The support sets are:
- Type I: ({aa',bb',xy}).
- Type II: ({aa',bb',xx',yy'}).
- Type III: ({aa',bb',e,f}), where (e,f) are the two terminal-clause
  variable edges.

The proof does not depend on the finite census. The observed three MUS forms
and the existence of a support-intersecting successful exchange remain
unproved in general.

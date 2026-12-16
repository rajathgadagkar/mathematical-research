# Structural classification of four-clause Case-C MUSes

## Status and scope

This note proves an arbitrary-order structural theorem for a fixed perfect matching of a Case-C core and an inclusion-minimal unsatisfiable subformula with exactly four clauses:

- one `terminal_a` clause;
- one `terminal_b` clause;
- two `c4` clauses.

**No binary-width hypothesis is assumed.** The proof first shows that every such graph-origin MUS is automatically binary. It then classifies the resulting two possible geometries. This is a universal graph-theoretic argument, not an extrapolation from the finite census.

The theorem applies to every Case-C graph, every core perfect matching, and every four-clause MUS with the stated clause composition. It does not classify MUSes with a different size or clause composition.

## Theorem

Let `H` be a Case-C graph, let `K = H - {s,t}`, and let `M` be a perfect matching of `K`. Let `a,b` be the other neighbours of `s,t`, and write

\[
 a'=m(a),\qquad b'=m(b).
\]

Form the exact Boolean formula from the matching-transversal criterion. Suppose `F` is an inclusion-minimal unsatisfiable subformula consisting of exactly one terminal-a clause, one terminal-b clause and two C4 clauses.

Then every clause of `F` has width at most two, and exactly one of the following holds.

1. **Nonadjacent-anchor case (Type III-A / B02).** If `a'b'` is not an edge, the two C4s share exactly one matching edge. Their two other raw clause vertices are the endpoints of a second matching edge. The four clauses use precisely two Boolean variables and realize all four sign patterns on those variables.
2. **Adjacent-anchor case (Type III-B / B06).** If `a'b'` is an edge, the two C4s are vertex-disjoint. The two terminal clauses are units on distinct matching-edge variables. Each C4 clause joins one terminal variable to a third variable, and the two remaining third-neighbour vertices are the endpoints of one matching edge. Up to variable renaming and complementation, the formula is

\[
 \neg u\;\land\;v\;\land\;(u\lor\neg w)\;\land\;(w\lor\neg v).
\]

Consequently, among the 24 abstract Boolean classes in `case-c-four-clause-boolean-mus-classification.md`, only B02 and B06 are realizable under these graph-origin hypotheses.

## Preliminary facts

Write `A = a'` and `B = b'` for the two anchor mates.

### 1. Raw C4 clauses have width two or three

A C4 clause comes from an alternating square with outside pair `x,y` and third neighbours `p_x,p_y`. Its four raw vertices are

\[
 x,\ y,\ p_x,\ p_y.
\]

They are distinct. The third neighbours are outside the square; and `p_x != p_y`, since otherwise `x,y` would have the same open neighbourhood, contradicting twin-freeness.

Neither selected anchor `a` nor `b` can occur among these four raw vertices: its literal would make the clause automatically true, so it would not be a constraint in the formula. Also, two distinct raw vertices from the same free matching edge give complementary literals and make the clause a tautology. Therefore a retained C4 clause contains at most one endpoint from each free matching edge.

The only fixed-false vertices are `A` and `B`. A four-clause MUS has at most three Boolean variables by Tarsi's theorem. If neither `A` nor `B` occurred in the four raw vertices, all four vertices would be free and, because the clause is not tautological, would lie on four distinct matching edges. That would give at least four variables, a contradiction. Thus at least one of `A,B` occurs. Since there are only two fixed-false vertices and the four raw vertices are distinct, the simplified clause has width three when exactly one of `A,B` occurs and width two when both occur. In particular, a retained C4 clause can never be a unit clause.

### 2. Terminal-clause width dichotomy

The raw terminal clauses are

\[
 T_a=N(A)\setminus\{a\},\qquad T_b=N(B)\setminus\{b\}.
\]

If `AB` is an edge, triangle-freeness forbids `A-b` and `B-a`. Since `A,B` have degree three, there are free vertices `r,q` such that

\[
 N(A)=\{a,B,r\},\qquad N(B)=\{b,A,q\}.
\]

The fixed-false literals `B,A` disappear, so the two terminal clauses are units `r` and `q`.

If `AB` is not an edge, the edge `A-b` would make `T_a` automatically true, and `B-a` would make `T_b` automatically true. Neither can occur in a MUS containing both terminal clauses. Hence both raw terminal clauses consist of free vertices. Each is binary: if its two vertices were mates, the clause would be a tautology and would not be retained. Thus the terminal widths are exactly `(1,1)` when `AB` is an edge and exactly `(2,2)` when it is not.

### 3. Every C4 clause is in fact binary

We prove this separately in the two anchor-adjacency cases.

**Nonadjacent anchor mates.** Suppose `AB` is not an edge. The two terminal clauses are binary by Preliminary Fact 2. By Preliminary Fact 1, each C4 clause has width either two or three. Suppose one C4 clause had width three. It would involve all three variables allowed by Tarsi's bound. Its satisfying assignments are seven of the eight assignments on those variables. Each of the other three clauses has width at least two, so each is falsified by at most two assignments. Their three falsifying sets therefore cover at most six assignments in total. They cannot cover all seven assignments satisfying the ternary clause. At least one assignment satisfies all four clauses, contradicting unsatisfiability. Thus no C4 clause is ternary, and both C4 clauses are binary.

**Adjacent anchor mates.** Suppose `AB` is an edge, so

\[
 N(A)=\{a,B,r\},\qquad N(B)=\{b,A,q\},
\]

and the terminal clauses force `r,q` to be selected. We show that a retained C4 clause cannot contain `A` without also containing `B`.

If `A` is one of the outside-pair vertices, write the outside pair as `{A,x}`. The two cycle neighbours of `A` are `a` and `m(x)`. Since the outside pair is disjoint from `{a,b}`, we have `x\ne b`. The matching mate of `B` is `b`, so `m(x)\ne B`; the neighbourhood description therefore forces `m(x)=r`. Hence `B` is the third neighbour of `A`, so `B` occurs among the raw clause vertices, a contradiction.

If `A` is one of the two third neighbours, the corresponding outside-pair vertex `u` belongs to `N(A)\setminus\{a\}=\{B,r\}`. Since `B` is assumed absent from the raw clause, `u=r`. But `r` is selected by the terminal-a unit clause and is itself a raw C4 vertex. That C4 clause is therefore already satisfied whenever the terminal-a clause holds, so it cannot belong to an inclusion-minimal unsatisfiable subformula.

Thus any retained C4 clause containing `A` also contains `B`. The argument with `A,B` interchanged is identical. By Preliminary Fact 1 at least one of `A,B` occurs in every retained C4 clause, so both occur. Preliminary Fact 1 now gives width two.

Therefore, in both anchor-adjacency cases, all four clauses of `F` have width at most two. The binary hypothesis used in the remaining structural case analysis has been derived rather than assumed.

### 4. The two anchor mates cannot both be the outside pair

If the outside pair were `{A,B}`, its matching mates would be `a,b`. The alternating square would require the cross edges `A-b` and `B-a`. In the adjacent-anchor case those edges create triangles with `AB`; in the nonadjacent-anchor case either edge makes one of the terminal clauses automatically true. This is impossible in `F`.

It follows from Preliminary Facts 1 and 3 that every C4 clause has one of three forms:

- **A-type:** `A` is in the outside pair and `B` is a third neighbour;
- **B-type:** `B` is in the outside pair and `A` is a third neighbour;
- **C-type:** both `A,B` are third neighbours.

## Proof in the nonadjacent-anchor case

Assume `AB` is not an edge. By Preliminary Fact 2, the terminal clauses are binary.

Let `c_a` denote the unique neighbour of `a` in `K` other than `A`; define `c_b` symmetrically.

### A-type and B-type clauses

For an A-type clause, the outside pair is `{A,x}`. The alternating square has vertices

\[
 A,\ a,\ x,\ m(x),
\]

and contains the edge `a-x`. Because `a` has degree two in `K`, necessarily `x=c_a`. If `p` is the third neighbour of `A` and `B` is the third neighbour of `x`, then the raw C4 clause is `{A,x,p,B}`, and

\[
 N(A)\setminus\{a\}=\{m(x),p\},
 \qquad x\in N(B)\setminus\{b\}.
\]

The B-type description is symmetric: for outside pair `{B,y}`, with `q` the third neighbour of `B` and `A` the third neighbour of `y`,

\[
 N(B)\setminus\{b\}=\{m(y),q\},
 \qquad y\in N(A)\setminus\{a\}.
\]

There cannot be two A-type clauses: `x=c_a` is fixed, its mate is fixed, and all third neighbours are fixed by the graph. Two A-type clauses would therefore be the same Boolean clause, contradicting minimality. The same argument excludes two B-type clauses.

### A-type plus C-type is impossible

Take an A-type clause as above. The two neighbours of `A` other than `a` are `{m(x),p}`, and the two neighbours of `B` other than `b` are `{x,q}` for some `q`.

In a C-type clause, orient the outside pair `{u,v}` so that `A` is the third neighbour of `u` and `B` is the third neighbour of `v`. Then

\[
 u\in\{m(x),p\},\qquad v\in\{x,q\}.
\]

There are four possibilities.

1. `u=m(x), v=x`: the outside pair consists of matching mates, so the C4 clause is a tautology.
2. `u=m(x), v=q`: the C-type square requires the edge `x-q`. But `x` already has the three neighbours `a,m(x),B` from the A-type square and its third-neighbour relation. The vertex `q` is distinct from these, so this would give degree at least four.
3. `u=p, v=x`: the C-type square requires the edge `m(x)-p`. Both `m(x)` and `p` are neighbours of `A`, so this creates the triangle `A-m(x)-p-A`.
4. `u=p, v=q`: selecting `p` and `x` satisfies all four clauses: `p` satisfies the terminal-a and A-type clauses and the C-type clause; `x` satisfies terminal-b. These are compatible choices because the A-type terminal clause is binary and therefore `p` is not the mate of `x`.

Every possibility contradicts, respectively, non-tautology, degree three, triangle-freeness, or unsatisfiability. Thus A-type plus C-type cannot occur. The B-type plus C-type case is symmetric.

### Two C-type clauses are impossible

Suppose the two C-type clauses have outside pairs `{x_1,y_1}` and `{x_2,y_2}`, with `A` the third neighbour of each `x_i` and `B` the third neighbour of each `y_i`.

The vertices `x_1,x_2` are distinct: if they were equal, that vertex would have the same matching mate and the same third neighbour `A` in both squares, but two distinct other cycle neighbours, contradicting degree three. Similarly `y_1,y_2` are distinct.

The two terminal clauses are binary, so `x_1,x_2` are on different matching edges, and `y_1,y_2` are on different matching edges. Each C-type clause is binary, so `x_i,y_i` are not mates. By Tarsi's theorem, a four-clause MUS has at most three variables. Therefore some cross pair, either `x_1,y_2` or `x_2,y_1`, must lie on the same matching edge.

Consider `x_1,y_2`.

- If `x_1=y_2` as vertices, that vertex has third neighbour `A` in the first square and third neighbour `B` in the second. Its matching mate is also fixed, and each square requires another cycle neighbour. Since `A` and `B` are distinct and neither is a mate of a free vertex, this gives degree at least four.
- If `x_1=m(y_2)`, then in the first square the neighbours of `x_1` include `y_2`, `m(y_1)` and `A`. In the second square `x_1` is the matching mate of the outside vertex `y_2`, so it must also be adjacent to `x_2`. Unless `x_2=m(y_1)`, this gives degree at least four. If `x_2=m(y_1)`, the two squares have the same four cycle vertices, and their cycle contains the edge `x_1x_2`. Since `A` is adjacent to both `x_1,x_2`, this creates a triangle.

Both cases are impossible. The case `x_2,y_1` is symmetric. Hence the four vertices `x_1,x_2,y_1,y_2` belong to four distinct matching edges, contradicting Tarsi's bound.

Thus two C-type clauses cannot occur.

### The only possible pair is A-type plus B-type

The previous arguments show that the two C4 clauses must consist of one A-type clause and one B-type clause.

Write them as follows:

- A-type: outside pair `{A,x}`, third neighbours `p` (of `A`) and `B` (of `x)`;
- B-type: outside pair `{B,y}`, third neighbours `A` (of `y`) and `q` (of `B)`.

Then

\[
 N(A)\setminus\{a\}=\{m(x),p\},\qquad
 N(B)\setminus\{b\}=\{m(y),q\}.
\]

Since `A` is a third neighbour of `y` and `B` is a third neighbour of `x`,

\[
 y\in\{m(x),p\},\qquad x\in\{m(y),q\}.
\]

The alternative `y=p, x=q` makes the two C4 clauses identical. The alternative `y=m(x), x=q` repeats `x=m(y)` as both neighbours of `B`; the alternative `y=p, x=m(y)` repeats `y=m(x)` as both neighbours of `A`. These are impossible in a simple graph with distinct neighbours. Therefore

\[
 y=m(x),\qquad x=m(y),
\]

so `xy` is a matching edge.

The four clauses now have raw free-vertex pairs

\[
 T_a: y,p;\qquad T_b:x,q;\qquad C_a:x,p;\qquad C_b:y,q.
\]

If `p,q` are not mates, they can both be selected in a matching transversal, satisfying all four clauses. Thus unsatisfiability forces `p,q` to be the two endpoints of a second matching edge. With Boolean variables for the edges `xy` and `pq`, the four clauses are

\[
 (\neg X\lor P),\quad (X\lor\neg P),\quad
 (X\lor P),\quad (\neg X\lor\neg P),
\]

up to the choice of variable signs and the order of the C4 clauses. These are precisely all four sign patterns on two variables. The two alternating squares share exactly the matching edge `xy`. This is Type III-A / B02.

## Proof in the adjacent-anchor case

Assume `AB` is an edge. As established above, the terminal clauses are units selecting free vertices `r` and `q`, where

\[
 N(A)=\{a,B,r\},\qquad N(B)=\{b,A,q\}.
\]

A C-type clause has outside pair `{r,q}` (the only free neighbours of `A,B`) and raw vertices `{r,q,A,B}`. Its simplified clause is `r or q`, already satisfied by the two terminal units. It cannot be a clause of a MUS.

For an A-type clause with outside pair `{A,x}`, the raw clause must also contain `B`. Since `B` is not in the outside pair, it is one of the two third neighbours. But `A-B` is an edge, and `A` has neighbours exactly `{a,B,r}`. The square neighbour `m(x)` cannot be `B`, because `B` occurs as a raw third-neighbour vertex, not as a cycle vertex. Thus `m(x)=r`, and `B` is the third neighbour of `A`. It cannot also be the third neighbour of `x`, since the two third neighbours of an outside pair are distinct in a twin-free graph. If `p` is the third neighbour of `x`, the simplified C4 clause is `x or p`. The terminal unit selects `r`, so `x` is unselected and this C4 clause forces `p`.

The B-type case is symmetric: a necessary B-type C4 clause has outside pair `{B,y}`, `m(y)=q`, and simplified clause `y or z`; it forces `z` after the terminal unit selects `q`.

Two A-type clauses would have the same outside pair because `a` has only one other neighbour in `K`; their square and third neighbours are then fixed. Two B-type clauses are likewise duplicates. Hence the two distinct C4 clauses must be one A-type and one B-type.

After the terminal units, their C4 clauses force the two third-neighbour vertices `p,z` to be selected. Minimality rules out `p` or `z` belonging to either terminal matching edge: if one equals a terminal-selected endpoint, its C4 clause is already satisfied by a terminal unit; if it equals the opposite endpoint, that terminal unit together with this one C4 clause is already inconsistent, leaving the other C4 clause redundant. Thus `p,z` lie on matching edges distinct from the two terminal edges. If they are not mates, a matching transversal can select both and satisfy the formula. If they are mates, the two C4 clauses force opposite endpoints of one third matching edge, making the formula unsatisfiable. Thus the Boolean structure consists of two distinct terminal units and two binary clauses joining each terminal variable to a common middle variable with opposite middle signs. This is Type III-B / B06.

The two alternating squares are vertex-disjoint: their anchor matching edges are distinct, and their non-anchor matching edges are the distinct terminal-unit variables. The matching edge joining `p,z` is the third Boolean variable in the chain.

This completes the proof of the unrestricted four-clause theorem. ∎

## Relation to the exhaustive Boolean enumeration

The 24 abstract classes from the Boolean enumerator reduce as follows:

| Filter | Classes remaining |
|---|---:|
| All abstract role-labelled four-clause MUS classes | 24 |
| Both C4 clauses binary, as forced by the raw-vertex argument | 13 |
| Terminal widths obey the graph dichotomy `(1,1)` or `(2,2)` | 5 |
| Graph-geometric case analysis | 2: B02 and B06 |

The five intermediate classes are:

- Adjacent anchor mates: B06.
- Nonadjacent anchor mates: B01, B02, B10 and B16.

The graph argument excludes B01, B10 and B16, leaving B02.

## What this theorem does not prove

This result is a universal classification of all four-clause MUSes with the specified clause composition. The proof establishes binarity from the graph-origin constraints, rather than assuming it. It does not classify MUSes of other sizes or compositions. Those remain separate questions for the broader Case-C matching-orientation conjecture.

The completed order-14/16/18 census found 49 MUSes in this target composition, all of which were binary and all of which mapped to B02 (15 instances) or B06 (34 instances). The structural theorem explains why no other class can occur for this exact four-clause composition, beyond those finite orders.

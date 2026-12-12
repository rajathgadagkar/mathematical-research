# Exact criterion for a locating-dominating matching transversal in Case C

## 1. Setting

Let H be a connected, twin-free, triangle-free graph in Case C:

- H has even order n;
- s,t are its two degree-2 vertices and st is an edge;
- a is the neighbour of s other than t, and b is the neighbour of t other than s;
- H has a 4-cycle, but no 4-cycle contains s or t.

Because H is twin-free, a != b. Because H is in Case C, ab is not an edge: otherwise s-t-b-a-s would be a 4-cycle containing both terminals.

Let K=H-{s,t}. Then a,b have degree 2 in K and every other vertex of K has degree 3. Suppose K has a perfect matching M. For each vertex v of K, write m(v) for its unique M-mate.

A matching transversal is a set D contained in V(K) that contains exactly one endpoint of every edge of M. We only consider transversals with a,b in D. Thus |D|=|M|=(n-2)/2=n/2-1.

## 2. The exact collision criterion

For a vertex v outside D, its matching mate m(v) belongs to D. Hence every vertex of K outside D is dominated. The two terminals have signatures

\\[
N(s)\cap D=\{a\},\qquad N(t)\cap D=\{b\}.
\\]

The only possible collisions are the following.

### Terminal collisions

Let a'=m(a). Since a' is outside D, its signature contains a. It has signature exactly {a} if and only if both its other neighbours are outside D. Thus s and a' have different signatures precisely when at least one of those two other neighbours belongs to D.

The same condition applies to b'=m(b).

### Collisions between two ordinary outside vertices

Suppose x,y are distinct vertices of K outside D and their signatures are equal. Their distinct matching mates m(x),m(y) both belong to this common signature. Consequently,

\\[
xm(x),quad m(x)y,quad ym(y),quad m(y)x
\\]

are the four edges of a 4-cycle. The two matching edges are opposite.

Let p_x be the third neighbour of x outside this 4-cycle, and let p_y be the third neighbour of y outside the cycle. These vertices exist because x,y are not a,b, and therefore have degree 3 in H. They are distinct: if p_x=p_y, then x and y have the same three neighbours, contradicting twin-freeness.

The signatures of x and y are therefore equal if and only if both p_x and p_y are outside D. If either is selected, it appears in exactly one of the two signatures and separates them.

We have proved the following.

**Lemma 2.1 (matching-transversal criterion).**  
Let M be a perfect matching of K and let D be a matching transversal containing a,b. Then D is a locating-dominating set of H if and only if both of the following conditions hold:

1. At least one of the two neighbours of m(a) other than a belongs to D, and at least one of the two neighbours of m(b) other than b belongs to D.
2. For every 4-cycle (x-m(x)-y-m(y)-x) whose opposite matching edges belong to M and whose outside vertices x,y are not in {a,b}, at least one of the two third neighbours p_x,p_y belongs to D.

In particular, the criterion lists every possible signature collision; there are no other obstructions for such a transversal.

**Proof.** Every outside core vertex is dominated by its matching mate. The terminal signatures are the distinct singletons {a} and {b}. The first condition is exactly what prevents the matching mates of a and b from having those same singleton signatures. If two other outside vertices have equal signatures, the argument above forces them to be opposite vertices of a 4-cycle alternating with M, and equality occurs exactly when both third neighbours are outside D. Conversely, either stated failure produces the corresponding equal signatures. This proves necessity and sufficiency. ∎

## 3. A Boolean constraint formulation for a fixed matching

For a fixed M, introduce one Boolean variable per matching edge, with its two values representing the two possible selected endpoints.

The terminal conditions are clauses of length at most two: for the two neighbours p,q of m(a) other than a, require

\\[
[p\in D]\lor[q\in D],
\\]

and impose the analogous condition at b.

For each alternating 4-cycle and each of its two possible opposite pairs x,y that can be outside D, let p_x,p_y be their third neighbours. Avoiding the corresponding collision is the clause

\\[
\neg\big(
[m(x)\in D]\land[m(y)\in D]\land
[m(p_x)\in D]\land[m(p_y)\in D]
\big).
\\]

Equivalently, at least one of those four specified matching endpoints must not be selected. If two listed vertices are mates, the conjunction is automatically impossible under a matching transversal; if a listed vertex is a or b, the same expression correctly reflects that its mate cannot also be selected.

Thus, for a fixed perfect matching, the orientation question is an exact CNF satisfiability problem with terminal clauses of length at most two and 4-cycle clauses of length at most four. This formulation is not generally 2-SAT.

## 4. The remaining existence problem

The finite census through order 18 found, for every Case-C graph tested, a perfect matching M and a matching transversal satisfying Lemma 2.1. This supports, but does not prove, the following statement.

**Case-C matching-orientation conjecture.**  
Every connected, twin-free, triangle-free Case-C graph H has a perfect matching M of K=H-{s,t} and a matching transversal D containing a,b that satisfies the two conditions of Lemma 2.1.

A proof of this conjecture would give γ_LD(H) <= n/2-1 in Case C immediately.

The existence of a suitable perfect matching and orientation for arbitrary order remains open in this project. The exhaustive finite census is evidence, not a substitute for that proof.

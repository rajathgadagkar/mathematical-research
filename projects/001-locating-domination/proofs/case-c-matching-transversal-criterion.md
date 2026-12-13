# Exact criterion for a locating-dominating matching transversal in Case C

## 1. Setting

Let H be a connected, twin-free, triangle-free graph in Case C:

- H has even order n;
- s,t are its two degree-2 vertices and st is an edge;
- a is the neighbour of s other than t, and b is the neighbour of t other than s;
- H has a 4-cycle, but no 4-cycle contains s or t.

Because H is twin-free, a != b. Because H is in Case C, ab is not an edge: otherwise s-t-b-a-s would be a 4-cycle containing both terminals.

Let K=H-{s,t}. Then a,b have degree 2 in K and every other vertex of K has degree 3. Suppose K has a perfect matching M. For each vertex v of K, write m(v) for its unique M-mate.

A matching transversal is a set D contained in V(K) that contains exactly one endpoint of every edge of M. We only consider transversals with a,b in D. Thus

\[
|D|=|M|=(n-2)/2=n/2-1.
\]

## 2. The exact collision criterion

For a vertex v in K outside D, its matching mate m(v) belongs to D. Hence every outside core vertex is dominated. The two terminals have signatures

\[
N(s)\\cap D=\\{a\\},\\qquad N(t)\\cap D=\\{b\\}.
\]

The only possible collisions are terminal collisions and collisions between two outside core vertices.

### Terminal collisions

Let a'=m(a). Since a' is outside D, its signature contains a. It has signature exactly {a} if and only if neither of its two other neighbours belongs to D. Thus s and a' have different signatures precisely when at least one of those two other neighbours belongs to D.

The same condition applies to b'=m(b) and t.

No other outside core vertex can have signature {a}: every core vertex x outside D has its matching mate m(x) in D, and if its signature were {a}, then necessarily m(x)=a, so x=m(a). The analogous statement holds for {b}.

### Collisions between two outside core vertices

Suppose x,y are distinct vertices of K outside D and have equal signatures. Their distinct matching mates m(x),m(y) both belong to this common signature. Hence x,m(x),y,m(y) form an alternating 4-cycle

\[
x-m(x)-y-m(y)-x.
\]

Conversely, consider any 4-cycle of this form, with opposite matching edges xm(x) and ym(y), and suppose x,y are both outside D. Let p_x and p_y be their respective third neighbours outside the cycle. These vertices exist because x,y are not a,b, and they are distinct: if p_x=p_y, then x and y would be open twins.

The signatures are

\[
N(x)\\cap D=\\{m(x),m(y)\\}\\cup (\\{p_x\\}\\cap D),
\]
\[
N(y)\\cap D=\\{m(x),m(y)\\}\\cup (\\{p_y\\}\\cap D).
\]

They are equal if and only if both p_x and p_y are outside D. If either x or y is selected, there is no outside pair to distinguish. Consequently, for each possible outside pair x,y on an alternating 4-cycle, the exact condition preventing a collision is

\[
x\\in D\\quad\\lor\\quad y\\in D\\quad\\lor\\quad
p_x\\in D\\quad\\lor\\quad p_y\\in D.
\]

We have proved the following.

**Lemma 2.1 (matching-transversal criterion).**  
Let M be a perfect matching of K and let D be a matching transversal containing a,b. Then D is a locating-dominating set of H if and only if both of the following hold:

1. At least one of the two neighbours of m(a) other than a belongs to D, and at least one of the two neighbours of m(b) other than b belongs to D.
2. For every alternating 4-cycle x-m(x)-y-m(y)-x whose possible outside pair x,y is disjoint from {a,b}, at least one of x,y,p_x,p_y belongs to D, where p_x,p_y are their third neighbours outside the cycle.

**Proof.** Every outside core vertex is dominated by its matching mate. The terminal signatures are the distinct singletons {a} and {b}. Condition 1 is exactly what prevents the matching mates of a and b from having those same singleton signatures. If two other outside core vertices have equal signatures, the argument above forces them to be opposite vertices of a 4-cycle alternating with M, and equality occurs exactly when both their third neighbours are outside D. This is exactly the failure of Condition 2. Conversely, failure of either condition gives the corresponding equal-signature pair. This proves necessity and sufficiency. ∎

## 3. The exact Boolean formulation for a fixed matching

For a fixed M, introduce one Boolean variable per matching edge, with its two values representing the two possible selected endpoints.

The terminal conditions are clauses of length at most two. For the two neighbours p,q of m(a) other than a, require

\[
[p\\in D]\\lor[q\\in D],
\]

and impose the analogous condition at b.

For each alternating 4-cycle, consider each of its two opposite vertex pairs x,y as a possible pair of outside vertices. Let p_x,p_y be the third neighbours of x,y outside the cycle. The exact collision-avoidance clause is

\[
[x\\in D]\\lor[y\\in D]\\lor[p_x\\in D]\\lor[p_y\\in D].
\]

The x and y literals are essential: selecting either vertex prevents x,y from being an outside pair in the first place. Omitting them would impose a stronger, non-equivalent condition. Thus the fixed-matching orientation problem is a Boolean satisfiability problem with clauses of length at most four; it is not generally 2-SAT.

Every literal is determined by the matching edge containing the corresponding vertex. If a literal is a forced selected vertex a or b, its clause is automatically satisfied; if a literal is s or t, it is false because the terminals are not in D.

## 4. The remaining existence problem

The finite census through order 18 found, for every Case-C graph tested, a perfect matching M and a matching transversal satisfying Lemma 2.1. This supports, but does not prove, the following statement.

**Case-C matching-orientation conjecture.**  
Every connected, twin-free, triangle-free Case-C graph H has a perfect matching M of K=H-{s,t} and a matching transversal D containing a,b that satisfies the two conditions of Lemma 2.1.

A proof of this conjecture would give gamma_LD(H) <= n/2-1 in Case C immediately.

The existence of a suitable perfect matching and orientation for arbitrary order remains open in this project. The exhaustive finite census is evidence, not a substitute for that proof.

# Exact interface criterion for a 2-edge sum of locating-dominating configurations

## 1. Setup

Let A and B be disjoint finite simple graphs. Let
\[
X=\{x_1,x_2\}\subseteq V(A),\qquad
Y=\{y_1,y_2\}\subseteq V(B),
\]
where the four terminals are distinct. Thus the two cut edges form a matching: they are vertex-disjoint, with one distinct endpoint on each side. Form G by adding exactly the two edges x1-y1 and x2-y2 between A and B, with no other cross-edges. The criterion below does not yet cover a 2-edge cut whose two edges share an endpoint.

Choose D_A subseteq V(A), D_B subseteq V(B), and put D = D_A union D_B.

For an unselected vertex z, write sigma_G(z) = N_G(z) intersect D. Define the side-effective signature of a vertex in A by
\[
\sigma_A^*(z)=
\begin{cases}
(N_A(z)\cap D_A)\cup\{y_i\},&
 z=x_i\notin D_A\text{ and }y_i\in D_B,\\
N_A(z)\cap D_A,&\text{otherwise},
\end{cases}
\]
and define sigma_B^* symmetrically.

Call (D_A,D_B) side-admissible if, on each side separately, all unselected vertices have nonempty pairwise distinct side-effective signatures. This is exactly the local validity condition checked by the two-terminal profiler for a chosen external-terminal mask.

For the two A-terminals and B-terminals, put
\[
L_i^A=N_A(x_i)\cap D_A,\qquad L_i^B=N_B(y_i)\cap D_B.
\]
An internal vertex of A means a vertex in V(A) minus X; an internal vertex of B means a vertex in V(B) minus Y.

For a selected terminal x_i in D_A, define its singleton-witness flag
\[
W_i^A=1
\quad\Longleftrightarrow\quad
\exists u\in V(A)\setminus(X\cup D_A):
N_A(u)\cap D_A=\{x_i\}.
\]
Define W_i^B analogously for a selected y_i in D_B.

## 2. Exact cross-collision criterion

**Theorem.** Suppose (D_A,D_B) is side-admissible. Then D = D_A union D_B is a locating-dominating set of G if and only if none of the following three types of cross-side collision occurs.

### Type I: an A-terminal and a B-internal vertex

For some i in {1,2}, all of the following hold:
\[
x_i\notin D_A,\qquad y_i\in D_B,\qquad
L_i^A=\varnothing,\qquad W_i^B=1.
\]
Then the signature of x_i in G is exactly {y_i}, and the B-internal witness has the same signature.

### Type II: an A-internal vertex and a B-terminal

For some i in {1,2}, all of the following hold:
\[
y_i\notin D_B,\qquad x_i\in D_A,\qquad
L_i^B=\varnothing,\qquad W_i^A=1.
\]
Then the signature of y_i in G is exactly {x_i}, and the A-internal witness has the same signature.

### Type III: an A-terminal and a B-terminal

For some i,j in {1,2} with i not equal to j, both x_i notin D_A and y_j notin D_B, and
\[
L_i^A=D_A\cap\{x_j\},\qquad
L_j^B=D_B\cap\{y_i\}.
\]
In that case the signatures of x_i and y_j are both
\[
(D_A\cap\{x_j\})\cup(D_B\cap\{y_i\}).
\]

There can be no collision between two internal vertices on opposite sides.

## 3. Proof

Side-admissibility already guarantees that all outside signatures are nonempty and pairwise distinct within A and within B. It remains only to compare one outside vertex from A with one outside vertex from B.

Let u be in V(A) minus D_A and v be in V(B) minus D_B.

**Internal–internal.** If u is not in X and v is not in Y, then
\[
\sigma_G(u)=N_A(u)\cap D_A,\qquad
\sigma_G(v)=N_B(v)\cap D_B.
\]
Both sets are nonempty by side-admissibility and lie in the disjoint sets V(A) and V(B). They therefore cannot be equal.

**A-terminal–B-internal.** Let u=x_i and v notin Y. Then
\[
\sigma_G(x_i)=L_i^A\cup
\begin{cases}
\{y_i\},&y_i\in D_B,\\
\varnothing,&y_i\notin D_B,
\end{cases}
\qquad
\sigma_G(v)=N_B(v)\cap D_B.
\]
The second signature is a nonempty subset of D_B. Since D_A and D_B are disjoint, equality is possible exactly when L_i^A is empty, y_i is selected, and N_B(v) intersect D_B is {y_i}. Existence of such an internal v is precisely W_i^B=1.

**A-internal–B-terminal.** The symmetric argument gives Type II.

**Terminal–terminal.** Let u=x_i and v=y_j. Their signatures split uniquely into their A-side and B-side portions:
\[
\sigma_G(x_i)=L_i^A\cup(D_B\cap\{y_i\}),
\qquad
\sigma_G(y_j)=L_j^B\cup(D_A\cap\{x_j\}).
\]
Because V(A) and V(B) are disjoint, equality holds exactly when
\[
L_i^A=D_A\cap\{x_j\},\qquad
L_j^B=D_B\cap\{y_i\}.
\]
If i=j, both terminals are outside D, so their opposite endpoints are unselected; side-admissibility then forces both local signatures to be nonempty, whereas the right-hand sides above are empty. Thus i=j is impossible, leaving precisely Type III.

These are all possible cross-side vertex pairs. Hence the three listed conditions are necessary and sufficient for a cross-side collision, proving the theorem. QED.

## 4. A finite compressed interface state

The theorem implies that complete internal signatures need not be retained when composing two side-admissible configurations. For the purpose of detecting cross-side collisions, a sufficient state for each side consists of:

1. **Terminal-selection mask:** which of its two cut terminals belong to the selected set.
2. **Unselected-terminal local-signature class:** for each unselected terminal x_i, record whether L_i is (a) empty, (b) exactly the singleton consisting of the other cut terminal, or (c) contains at least one selected internal vertex. These are the only distinctions needed by Type III.
3. **Selected-terminal singleton-witness mask:** for each selected terminal x_i, record whether W_i=1. These bits detect Types I and II.
4. **Cost and multiplicity:** the number of selected internal vertices and how many configurations realize the state.

The local side-admissibility condition must also be checked before a state is admitted. Given two such states, Types I–III decide exactly whether their union is locating-dominating.

This is an exact finite interface characterization for two-edge sums. It is not yet a bound on gamma_LD(G): to prove a one-unit saving, one must show that sufficiently cheap compatible states always exist for the relevant class of cubic components.

## 5. Relation to the five enumerated examples

In the five order-14/order-16 decompositions studied so far, the profiler's first reported collision in each invalid configuration pair was always terminal–internal. The current run has not yet counted every duplicate pair within an invalid configuration pair; the updated profiler does so. No terminal–terminal first collision appeared in those five examples, but a general composition theorem must include Type III because the theorem above shows that it is a logically possible boundary obstruction.

The previous first-conflict category totals (711 first-side-internal/second-side-terminal and 674 first-side-terminal/second-side-internal) count invalid configuration pairs by their first discovered duplicate, not the total number of duplicate vertex pairs. Do not use them as full collision-pair counts.

## 6. Research status

The theorem above gives an exact way to combine two already side-admissible configurations across a 2-edge cut. The next problem is to use the finite state to optimize cost and prove a general inequality for bridgeless twin-free cubic graphs with 2-edge cuts. The five finite examples suggest candidate states, but do not establish such an inequality.

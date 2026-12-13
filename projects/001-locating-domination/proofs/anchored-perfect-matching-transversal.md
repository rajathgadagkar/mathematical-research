# Anchored perfect-matching transversals in twin-free cubic graphs

## 1. Statement

Let G be a twin-free cubic graph, let ab be an edge of G, and let M be a perfect matching of G with ab not in M.

A **matching transversal** of M is a set D containing exactly one endpoint of every edge of M. It is **anchored at ab** if a,b are both in D.

**Proposition 1.1 (anchored cubic transversal).**  
There exists a matching transversal D of M, anchored at ab, that is a locating-dominating set of G.

The proposition is an anchored adaptation of the matching-minimization argument of Foucaud and Henning, *Location-domination and matching in cubic graphs* (Discrete Mathematics 339 (2016), 1221–1231), especially their Claim A.1(b), Claim A.3 and Claim A.4 in the proof of Theorem 3.

## 2. Proof strategy

Let \(\mathcal T_{ab}(M)\) be the family of matching transversals anchored at ab. This family is nonempty because M avoids ab. Choose \(D_0\in\mathcal T_{ab}(M)\) minimizing the number of \(D_0\)-bad pairs, where a bad pair is a pair of distinct vertices outside D_0 with equal signatures in D_0.

Suppose \(\{u,v\}\) is a bad pair. Since M is perfect, the M-mates \(u',v'\) of u,v both belong to D_0. They are distinct. A vertex outside D_0 cannot be 1-dominated by D_0 and belong to a bad pair: its unique selected neighbour would have to be its M-mate, and the same selected vertex cannot be the M-mate of both u and v. Nor can u and v be 3-dominated, since they would be open twins. Thus their common signature consists of exactly two vertices, u' and v'. These four vertices form an induced alternating 4-cycle

\[
R:u-u'-v-v'-u.
\]

At least one of u',v' is not in {a,b}. Indeed, if u'=a and v'=b, then u and v are common neighbours of a and b. As ab is an edge and G is cubic, this would give

\[
N[a]=N[b]=\{a,b,u,v\},
\]

contradicting twin-freeness.

Renaming u and v if necessary, assume \(u'\notin\{a,b\}\). The exchange

\[
D_u=(D_0\setminus\{u'\})\cup\{u\}
\]

is still a matching transversal of M and is still anchored at ab. The local exchange analysis in Foucaud–Henning, Claim A.1(b), applies to this exchange: the proof compares the number of bad pairs before and after replacing u' by its M-mate u, and shows that, if the number of bad pairs does not decrease, a new bad pair appears on another bad M-matched 4-cycle C such that R is dependent on C via u'.

Here the restricted minimization over \(\mathcal T_{ab}(M)\) supplies exactly the required inequality, because \(D_u\) remains in \(\mathcal T_{ab}(M)\). The use of Foucaud–Henning's Lemma 8 in their local argument is automatic in the present setting: M is perfect, so every vertex is M-matched. Thus every bad 4-cycle has at least one outgoing dependency, obtained by exchanging a selected vertex other than a,b.

Starting from R, repeatedly follow such a dependency. The same structural arguments as Foucaud–Henning Claims A.3 and A.4 apply:

- Distinct bad M-matched 4-cycles in this dependency family are vertex-disjoint.
- The dependency digraph has in-degree at most one.
- The root R has in-degree zero.
- Every non-root cycle has an incoming arc from the cycle that generated it.

Consequently, the reachable dependency digraph is a finite rooted tree. But every one of its vertices has an outgoing arc, because each bad cycle has two selected vertices and at most one of them can be a or b. A finite rooted tree has a leaf, a contradiction.

Therefore D_0 has no bad pair. It is already dominating, since every vertex outside D_0 is adjacent to its M-mate in D_0. Thus D_0 is a locating-dominating set of G, proving Proposition 1.1.

## 3. Application to the Case-C cubic completion

For a Case-C graph H, let s,t be its adjacent degree-2 terminals, let a,b be their respective other neighbours, and put K=H-{s,t}. Adding ab gives the cubic completion G=K+ab. If K has a perfect matching M, then M is also a perfect matching of G and ab is not in M.

If G is twin-free, Proposition 1.1 therefore gives a locating-dominating matching transversal D of G containing a,b.

This does **not yet** imply that D is locating-dominating in H. The two new outside vertices s,t have signatures

\[
N_H(s)\cap D=\{a\},\qquad
N_H(t)\cap D=\{b\}.
\]

Let \(a'=m(a)\) and \(b'=m(b)\). Since M is a perfect matching transversal, every core vertex outside D is dominated by its matching mate. The only core vertices that can have signatures {a} or {b} are \(a'\) and \(b'\), respectively. Hence D is an LD-set of H if and only if it additionally satisfies

\[
|N_H(a')\cap D|\geq 2,\qquad
|N_H(b')\cap D|\geq 2.
\]

These are precisely the two terminal clauses in Lemma 2.1 of
proofs/case-c-matching-transversal-criterion.md.

## 4. A simple obstruction for a fixed matching

Suppose \(a'=m(a)\) and \(b'=m(b)\) are adjacent in G. Let x be the third neighbour of a' other than a,b', and let y be the third neighbour of b' other than b,a'. If xy belongs to M, then no matching transversal anchored at ab can satisfy both terminal clauses: because a',b' are outside D, the terminal clauses force x and y both into D, contradicting that xy is a matching edge.

This is a sufficient obstruction for a fixed matching, not a complete characterization of all terminal-clause failures. The exact criterion remains the Boolean formulation in the matching-transversal criterion file.

## 5. Remaining problem

For the bridgeless Case-C graphs whose cubic completion is twin-free, Proposition 1.1 settles the anchored locating-domination problem in G for every perfect matching M of K. The remaining task is to choose M and its anchored transversal D so that the two terminal clauses also hold.

The finite census through order 18 finds such a matching and transversal in every Case-C graph. The arbitrary-order existence of a **terminal-clean anchored matching transversal** remains the unresolved step.

For Case-C graphs whose cubic completion has twins, Proposition 1.1 does not apply. Their finite instances are still covered by the exhaustive computational census, but they require a separate structural argument for a general proof.

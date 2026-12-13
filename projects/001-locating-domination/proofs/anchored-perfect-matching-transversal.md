# Anchored perfect-matching transversals in twin-free cubic graphs

## 1. Statement

Let G be a twin-free cubic graph, let ab be an edge of G, and let M be a perfect matching of G with ab not in M.

A **matching transversal** of M is a set D containing exactly one endpoint of every edge of M. It is **anchored at ab** if a,b are both in D.

**Proposition 1.1 (anchored cubic transversal).**  
There exists a matching transversal D of M, anchored at ab, that is a locating-dominating set of G.

This is an anchored adaptation of the matching-minimization proof of Foucaud and Henning, *Location-domination and matching in cubic graphs*, Discrete Mathematics 339 (2016), 1221–1231, especially Claim A.1 and Claims A.3–A.4 in their proof of Theorem 3.

## 2. Anchored minimization proof

Let

\[
\mathcal T_{ab}(M)=
\{D\subseteq V(G): |D\cap e|=1\text{ for every }e\in M,\ a,b\in D\}.
\]

Because ab is not an edge of M, this family is nonempty. Choose \(D_0\in\mathcal T_{ab}(M)\) minimizing the number of bad pairs, where a bad pair is a pair of distinct vertices outside D_0 with equal signatures in D_0.

Suppose \(\{u,v\}\) is a bad pair. Since M is perfect, the M-mates \(u',v'\) of u,v both belong to D_0. They are distinct. A vertex outside D_0 cannot be 1-dominated and belong to a bad pair: its unique selected neighbour would have to be its M-mate, and the same selected vertex cannot be the M-mate of both u and v. Nor can u and v be 3-dominated, since they would be open twins. Thus their common signature consists of exactly two vertices, u' and v'. These four vertices form an induced alternating 4-cycle

\[
R:u-u'-v-v'-u.
\]

At least one of u',v' is not in {a,b}. Indeed, if u'=a and v'=b, then u and v are common neighbours of a and b. Since ab is an edge and G is cubic, this would give

\[
N[a]=N[b]=\{a,b,u,v\},
\]

contradicting twin-freeness.

Renaming u and v if necessary, assume \(u'\notin\{a,b\}\). The exchange

\[
D_u=(D_0\setminus\{u'\})\cup\{u\}
\]

is still a matching transversal of the **same** perfect matching M and still contains a,b. Hence it belongs to \(\mathcal T_{ab}(M)\), and the minimality choice gives

\[
\#\operatorname{Bad}(D_u)\geq \#\operatorname{Bad}(D_0).
\]

We now use the local exchange analysis in Foucaud–Henning, Claim A.1(b). Its hypotheses are met: M is a maximum matching (it is perfect), and D_u is still a transversal. The only possible new bad pair after this exchange is of the form \(\{u'',z\}\), where u'' is the third neighbour of u' off R; this pair belongs to a further bad M-matched 4-cycle C, and R is dependent on C via u'.

There is an auxiliary matching switch in the proof of Claim A.1(b). In the notation of that proof it is

\[
M'=(M\setminus\{uu',vv'\})\cup\{uv',vu'\},
\qquad
D'=(D_0\setminus\{u'\})\cup\{v\}.
\]

This auxiliary step does not disturb the anchoring. The vertices u and v are outside D_0, while u' is not a or b, so D' still contains a,b. The matching M' is obtained by switching along R, hence is perfect. It also avoids ab: neither u nor v is an anchor, and u' is not an anchor, so neither new matching edge can be ab. Thus the auxiliary pair (M',D') remains in the anchored setting as well. The auxiliary switch is used only in the local location check; the minimizing comparison above is made with D_u, which belongs to the original fixed-M family.

The perfect-matching hypothesis also simplifies the use of Foucaud–Henning's Lemma 8 in Claim A.1: any vertex that must be shown M-matched is automatically matched. It follows that the only new bad pair is the one on C. Since the original bad pair {u,v} disappears and there is at most one new bad pair, the number of bad pairs is unchanged. In particular, D_u is itself another minimizer in \(\mathcal T_{ab}(M)\).

We can repeat this argument from any bad matched 4-cycle produced in this way. Each such cycle has two selected vertices (the M-mates of its outside pair). At most one of these selected vertices can be a or b: if both were a,b, the two outside vertices would again make a and b closed twins. Therefore every bad cycle has at least one selected vertex outside {a,b}; exchanging that non-anchor vertex preserves the anchored family and produces a dependent bad cycle.

Choose one such non-anchor dependency from each cycle. The resulting dependency digraph has the same structural properties established in Foucaud–Henning Claims A.3 and A.4:

- distinct cycles in the dependency family are vertex-disjoint;
- the root R has in-degree zero;
- every other cycle has exactly one incoming arc from its predecessor;
- there are no directed cycles.

Consequently, the dependency digraph is a finite directed tree rooted at R. By construction every vertex of this tree has at least one outgoing arc, because each bad cycle has a non-anchor selected vertex that can be exchanged. This is impossible: every finite rooted tree has a leaf.

Therefore D_0 has no bad pair. It is already dominating, since every vertex outside D_0 is adjacent to its M-mate in D_0. Thus D_0 is a locating-dominating set of G, proving Proposition 1.1.

## 3. Application to the Case-C cubic completion

For a Case-C graph H, let s,t be its adjacent degree-2 terminals, let a,b be their respective other neighbours, and put K=H-{s,t}. Adding ab gives the cubic completion G=K+ab. If K has a perfect matching M, then M is also a perfect matching of G and ab is not in M.

If G is twin-free, Proposition 1.1 gives a locating-dominating matching transversal D of G containing a,b.

This does **not yet** imply that D is locating-dominating in H. The two new outside vertices s,t have signatures

\[
N_H(s)\cap D=\{a\},\qquad
N_H(t)\cap D=\{b\}.
\]

Let \(a'=m(a)\) and \(b'=m(b)\). Every core vertex outside D is dominated by its matching mate. The only core vertices that can have signatures {a} or {b} are \(a'\) and \(b'\), respectively. Hence D is an LD-set of H if and only if it additionally satisfies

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

For bridgeless Case-C graphs whose cubic completion is twin-free, Proposition 1.1 settles the anchored locating-domination problem in G for every perfect matching M of K. The remaining task is to choose M and its anchored transversal D so that the two terminal clauses also hold.

The finite census through order 18 finds such a matching and transversal in every Case-C graph. The arbitrary-order existence of a **terminal-clean anchored matching transversal** remains the unresolved step.

For Case-C graphs whose cubic completion has twins, Proposition 1.1 does not apply. The completed order-10-through-18 all-matching census nevertheless finds a terminal-clean matching transversal directly in H for every such finite instance, just as it does for twin-free completions. A separate structural argument is still needed to prove the arbitrary-order statement for this twinful-completion subfamily.

## References

- F. Foucaud and M. A. Henning, “Location-domination and matching in cubic graphs,” Discrete Mathematics 339 (2016), 1221–1231. DOI: 10.1016/j.disc.2015.11.016. See the proof of Theorem 3, in particular Claim A.1(b), Claims A.3–A.4, and the associated dependency-tree argument.


## Finite obstruction audit (13 December 2026)

The sufficient obstruction above accounts for 700 of the 756 baseline-failing matchings in the all-starting-matchings audit: the mates (a',b') are adjacent and their third neighbours form a matching edge. The other 56 failures require the alternating-4-cycle clauses from the exact criterion. Of these, 45 have a terminal-rooted square whose C4 clause conflicts with the two terminal unit clauses, and 11 have a four-clause, two-variable MUS involving two C4 clauses.

This is a finite classification of the 756 failures among all perfect matchings of 160 recovery graphs, not a proof that these are the only possible obstructions in arbitrary Case-C graphs. Full details and examples are in `experiments/case-c-terminal-obstruction-classification.md`.

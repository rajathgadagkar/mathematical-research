# Type-III-B: disjoint-square chain obstruction

## Status

This note records two proved conditional statements and the finite evidence motivating them.

- The **Boolean chain lemma** is a general proposition about a four-clause minimally unsatisfiable formula with two unit clauses and two binary clauses.
- The **disjoint-square obstruction lemma** is a graph-theoretic sufficient condition for a fixed matching transversal formula to be unsatisfiable.
- The converse graph-theoretic classification (whether every such Type-III-B MUS must arise from this exact geometry in every Case-C graph) remains open. The complete order-14, order-16, and order-18 audits verify it for all 34 observed disjoint-square Type-III-B MUSes.

This is a fixed-matching obstruction result. It is not a counterexample to the graph-level Case-C matching-orientation conjecture, which asks for some suitable perfect matching and orientation.

## 1. Setting and notation

Let `H` be a Case-C graph, let `s,t` be its adjacent degree-2 vertices, and let `a,b` be their respective other neighbours. Put

\[
K=H-\{s,t\}.
\]

Let `M` be a perfect matching of `K`, and write `m(v)` for the matching mate of a vertex `v`. Set

\[
a'=m(a),\qquad b'=m(b).
\]

An **anchored matching transversal** is a set `D` containing `a,b` and exactly one endpoint of every edge of `M`.

We use the exact matching-transversal criterion: the two terminal clauses prevent `m(a)` and `m(b)` from copying the signatures of `s` and `t`; each alternating 4-cycle contributes a collision-avoidance clause for either possible outside pair. For an alternating square with outside pair `r,z` and third neighbours `p_r,p_z`, the clause is

\[
r\in D\;\lor\;z\in D\;\lor\;p_r\in D\;\lor\;p_z\in D.
\]

## 2. The disjoint-square chain configuration

Suppose there are vertices `x,y,p,q` such that the following are alternating 4-cycles of `H`:

\[
Q_a=x-m(x)-a'-a-x,
\]
\[
Q_b=y-m(y)-b'-b-y.
\]

Assume:

1. `Q_a` and `Q_b` are vertex-disjoint.
2. The possible outside pair of `Q_a` is `{x,a'}`, and its two third neighbours are `p` (at `x`) and `b'` (at `a'`).
3. The possible outside pair of `Q_b` is `{y,b'}`, and its two third neighbours are `q` (at `y`) and `a'` (at `b'`).
4. `pq` is an edge of the matching `M`.

Equivalently, the local neighbourhood data are

\[
N_H(a')=\{a,m(x),b'\},\qquad
N_H(b')=\{b,m(y),a'\},
\]

and the third neighbours at `x,y` are `p,q`, respectively, with `pq\in M`.

In particular, `a'b'\in E(H)`. The matching edges on the two squares are `aa'`, `xm(x)`, `bb'`, and `ym(y)`. The intermediate matching edge is `pq` and lies outside both squares.

## 3. Disjoint-square obstruction lemma

**Lemma 3.1.** Under the hypotheses in Section 2, no anchored matching transversal `D` for `M` is a locating-dominating set of `H`.

**Proof.** Since `D` contains `a,b` and is a matching transversal,

\[
a',b'\notin D.
\]

The terminal condition at `a'` requires at least one of its two neighbours other than `a` to be selected. Those neighbours are `m(x)` and `b'`. Since `b'\notin D`, we obtain

\[
m(x)\in D,\qquad x\notin D.
\]

Likewise, the terminal condition at `b'` has alternatives `m(y)` and `a'`. Since `a'\notin D`,

\[
m(y)\in D,\qquad y\notin D.
\]

Now apply the alternating-square criterion to `Q_a` with outside pair `{x,a'}`. Its third neighbours are `p,b'`, so

\[
x\in D\;\lor\;a'\in D\;\lor\;p\in D\;\lor\;b'\in D.
\]

The first, second, and fourth alternatives are false. Hence `p\in D`.

Similarly, the clause for `Q_b` and outside pair `{y,b'}` is

\[
y\in D\;\lor\;b'\in D\;\lor\;q\in D\;\lor\;a'\in D,
\]

so `q\in D`.

But `pq\in M`, and a matching transversal selects exactly one endpoint of each matching edge. It cannot contain both `p` and `q`. Contradiction. \(\square\)

The proof uses the exact terminal and alternating-square clauses. It does not depend on the order of `H` or on a finite census.

## 4. Boolean form

Let the Boolean variables record the following selection choices:

\[
U=[m(x)\in D],\qquad V=[m(y)\in D],\qquad W=[p\in D].
\]

The matching edges `xm(x)`, `ym(y)`, and `pq` imply

\[
[x\in D]=\neg U,\qquad [y\in D]=\neg V,
\qquad [q\in D]=\neg W.
\]

The two terminal clauses and the two square clauses reduce to

\[
F(U,V,W)=
U\;\land\;V\;\land\;(\neg U\lor W)
\;\land\;(\neg V\lor\neg W).
\]

The terminal units force `U=V=1`. The first square clause then forces `W=1`, while the second forces `W=0`.

This four-clause formula is inclusion-minimal unsatisfiable:

- deleting `U` permits `U=0,V=1,W=0`;
- deleting `V` permits `U=1,V=0,W=1`;
- deleting the first square clause permits `U=V=1,W=0`;
- deleting the second square clause permits `U=V=1,W=1`.

## 5. Boolean converse for the two-unit/two-binary case

**Lemma 5.1 (two-terminal Boolean chain).** Let

\[
F=\{T_a,T_b,C_a,C_b\}
\]

be an inclusion-minimal unsatisfiable formula, where `T_a,T_b` are unit clauses and `C_a,C_b` are binary clauses. Then, after renaming variables and complementing variables if necessary, the clauses have the form

\[
U,\qquad V,\qquad (\neg U\lor W),\qquad
(\neg V\lor\neg W),
\]

for three distinct variables `U,V,W`.

**Proof.** The two units must concern distinct variables: if they are complementary, they are already an unsatisfiable proper subformula; if they are identical, one is redundant. Normalize their fixed values to `U=1` and `V=1`.

Each binary clause must contain a literal falsified by these terminal assignments. Otherwise that clause is already satisfied whenever the two units hold, and deleting it preserves unsatisfiability, contrary to minimality. It cannot contain both terminal variables with both literals false, since that clause together with the two units would already be an unsatisfiable proper subformula. It follows that each binary clause contains exactly one terminal variable, with its literal false under the unit assignment, and one nonterminal variable.

The two binary clauses must attach to different terminal variables; otherwise the other terminal unit occurs nowhere else and is redundant. Write their nonterminal variables as `W_a,W_b`. They must be the same variable, since otherwise the two clauses can be satisfied independently after setting `U=V=1`. Finally, they must force opposite values of this common variable, since otherwise the full formula would be satisfiable. Renaming or complementing `W` gives the stated form. \(\square\)

This lemma classifies the Boolean shape only. It does not, by itself, prove that the corresponding graph squares must have the particular placement in Section 2.

## 6. The overlapping-square Boolean obstruction

The other observed Type-III pattern has four binary clauses on two variables `X,Y`, with all four sign patterns present:

\[
(X\lor Y),\quad (X\lor\neg Y),\quad
(\neg X\lor Y),\quad (\neg X\lor\neg Y).
\]

Here `X` and `Y` denote literals after fixing an orientation for the two variables; the displayed family contains every possible sign choice. Every assignment to `X,Y` falsifies exactly one of the four clauses. Therefore the conjunction is unsatisfiable. It is inclusion-minimal, since deleting any one clause leaves the assignment that falsifies only that deleted clause as a satisfying assignment.

In the complete finite census, this Boolean pattern occurs in 15 Type-III MUSes. In every one of those cases, the two alternating C4s share exactly one matching edge, and their cycle intersection is exactly that edge. The anchor mates are nonadjacent. The audit establishes this association for the finite inputs; the implication from that graph geometry to the four-sign pattern in arbitrary Case-C graphs remains to be proved.

## 7. Finite evidence from complete Case-C censuses

The all-matchings MUS census and the subsequent geometry audits covered every Case-C graph and every core perfect matching in the supplied order-14, order-16, and order-18 inputs:

| Order | Case-C graphs | Core perfect matchings |
|---:|---:|---:|
| 14 | 122 | 1,018 |
| 16 | 1,126 | 12,432 |
| 18 | 12,857 | 188,674 |

Among the 49 size-four MUSes with one `terminal_a`, one `terminal_b`, and two C4 clauses, the geometry audit found:

- 15 overlapping-square cases: the squares share exactly one matching edge; the four clauses are all four sign patterns on two variables. These have nonadjacent anchor mates in this census.
- 34 disjoint-square cases: the two squares are vertex-disjoint; both terminal clauses are units; the Boolean formula has the three-variable chain form in Lemma 5.1; and all conditions of the graph configuration in Section 2 hold.

For the 34 disjoint-square cases, the graph audit verified every listed local condition in all 34 cases, with zero failed checks. The 34 cases are distributed by order as 2 at order 14, 6 at order 16, and 26 at order 18.

These are exhaustive finite results for those three inputs. They do not establish the converse graph-geometric statement for arbitrary Case-C graphs, and they do not establish that every MUS at every order has size four or one of these two forms.

## 8. Open questions

1. **Geometric converse for Type III-B.** In an arbitrary Case-C graph, does every size-four MUS with two unit terminal clauses and two binary C4 clauses necessarily admit the precise two-square chain configuration of Section 2?
2. **Type III-A converse.** Does every size-four MUS with two binary terminal clauses and two binary C4 clauses necessarily have the all-four-sign-pattern form and the shared-matching-edge geometry observed in the finite census?
3. **Beyond size four.** Can an inclusion-minimal unsatisfiable matching-transversal formula have a different clause composition or larger size at higher orders?
4. **Graph-level existence.** Even when one matching is obstructed, can one prove that another perfect matching and orientation always provide a locating-dominating transversal?

No universal Type-III classification, bounded exchange theorem, or arbitrary-order Case-C matching-orientation theorem is claimed here.

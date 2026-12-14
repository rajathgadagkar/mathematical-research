# Project 001: Locating-domination in connected twin-free cubic graphs

## Research theme

Study the location-domination number of connected twin-free cubic graphs, with emphasis on extremal examples, structural characterizations, constructions, and asymptotic behaviour.

This is a mathematical research project, not merely an attempt to prove a named conjecture. It may lead to new lemmas, constructions, bounds, characterizations, algorithms, or a resolution of an open problem.

## Primary published open questions

Chakraborty, Hakanen and Lehtilä (2026), *The n/2-bound for locating-dominating sets in subcubic graphs*, arXiv:2406.19278v2, conclusion:

- **Open Problem 22:** Does there exist an infinite family of connected (twin-free) cubic graphs G with gamma_LD(G)=|V(G)|/2?
- The authors note that a single connected twin-free cubic graph on at least ten vertices attaining equality would already be interesting.
- **Open Problem 23:** What is the asymptotically tight upper bound for gamma_LD among connected twin-free cubic graphs on at least ten vertices?

The exact wording and scope are transcribed in `literature/2026-subcubic-paper-audit.md`.

## What is already known

- For a graph G and locating-dominating set D, every vertex outside D has a nonempty open-neighbourhood signature N(v) intersect D, and these signatures are pairwise distinct.
- Foucaud and Henning (2016) proved the n/2 upper bound for twin-free cubic graphs.
- Chakraborty, Hakanen and Lehtilä (2026) proved the n/2 bound for all connected cubic graphs except K4 and K3,3, including graphs with twins.
- Their Proposition 21 gives an infinite tight family among connected twin-free **subcubic** graphs, but those examples are not cubic.
- The 2026 article reports known connected twin-free cubic tight examples only on 6 and 8 vertices; the authors manually checked all connected twin-free cubic graphs on 10 vertices and found no tight examples.

Therefore, **we must not describe the n/2 upper bound for cubic graphs as open**. Our focus is tightness, classification, structural properties and asymptotics. In addition, a bridge-gluing lemma and Proposition 10 of the 2026 paper imply that every connected twin-free cubic graph containing a bridge satisfies the stronger bound gamma_LD(G) <= |V(G)|/2 - 1. The proof is in `proofs/bridge-deficit-bound.md`; hence any tight example for Open Problem 22 must be bridgeless.

## Definitions

Let G=(V,E) be a finite simple undirected graph. For v in V, N(v) is its open neighbourhood and N[v]=N(v) union {v}.

A set D subset V is locating-dominating if:
1. For every v in V\D, N(v) intersect D is nonempty.
2. For distinct u,v in V\D, N(u) intersect D is not equal to N(v) intersect D.

The minimum cardinality is gamma_LD(G).

A graph is cubic if every vertex has degree 3. In the source paper, twin-free means having neither:
- open twins u != v with N(u)=N(v);
- closed twins u != v with N[u]=N[v].

**Correction concerning locating signatures:** The paper defines I_G(D;v)=N[v] intersect D, using *closed* neighbourhoods for all vertices. For v outside D, this agrees with N(v) intersect D, which is the signature used in the locating condition. Domination, however, must also check vertices of D (each is in its own closed neighbourhood). Our software and Lean definitions must mirror this accurately.

## Computational milestones

The following connected-cubic graph censuses have been completed with nauty/geng and the primary exact checker. Each census count matched the expected connected-cubic count, and each was independently cross-checked using the NetworkX set-based implementation.

| Order n | Connected cubic graphs | Twin-free graphs | gamma_LD distribution among twin-free graphs | Maximum gamma_LD | Tight twin-free graphs |
|---:|---:|---:|---|---:|---:|
| 10 | 19 | 12 | 4: 12 | 4 | 0 |
| 12 | 85 | 52 | 4: 33; 5: 19 | 5 | 0 |
| 14 | 509 | 321 | 5: 301; 6: 20 | 6 | 0 |
| 16 | 4,060 | 2,720 | 6: 2,713; 7: 7 | 7 | 0 |

At each tested order n=10,12,14,16, the maximum gamma_LD among connected twin-free cubic graphs is n/2 - 1, and at least one graph attains this value. At order 16, exactly seven of the 2,720 twin-free graphs attain it.

The finite data motivates the working hypothesis below for the full class. Its bridge-containing subcase is already proved by the bridge-deficit theorem in `proofs/bridge-deficit-bound.md`; the unresolved subcase is bridgeless graphs:

**For every connected twin-free cubic graph G of order n >= 10, gamma_LD(G) <= n/2 - 1.**

This remains unproved for the full class, although the bridge-containing subcase is established. These four finite censuses do not resolve Open Problem 22 or establish an asymptotic theorem for Open Problem 23.

## Case-C status update (13 December 2026)

The complete two-terminal census through order 18 contains 14,125 triangle-free adjacent-terminal Case-C graphs. The bridge profile splits them into 14,116 bridgeless graphs and nine graphs with a single bridge different from st. The strict bridge reduction settles the nine bridge-containing examples. No graph in this finite census has st as a bridge; this is not a general exclusion theorem.

For the bridgeless branch, the core K=H-{s,t} has a perfect matching by the Tutte argument in `proofs/case-c-double-subdivision-and-core-matching.md`. The matching-orientation construction has been verified on all 14,125 finite Case-C graphs through order 18, but its arbitrary-order existence statement remains conjectural.

The cubic completion G=K+ab is the next route to investigate. The matching theorem of Foucaud and Henning (2016) assumes a twin-free cubic graph. The completion may create twins even when H is twin-free, so its twin-freeness must be audited. Even when the completion is twin-free, an anchored version of the matching argument is needed to force both a,b into the locating-dominating set.


## Case-C cubic completion update (13 December 2026)

The complete Case-C census through order 18 contains 14,116 bridgeless
graphs and nine graphs with a bridge other than st. The nine bridge-containing
examples are settled by the strict bridge reduction. No st-bridge example
occurs through order 18.

For the 14,116 bridgeless graphs, the cubic completion G=K+ab is twin-free
in 13,647 cases and has twins in 469. The Foucaud-Henning cubic matching
theorem applies to the 13,647 twin-free completions; triangle-freeness is
not required by that theorem.

An anchored extension of the Foucaud-Henning matching argument is recorded
in proofs/anchored-perfect-matching-transversal.md: for a fixed perfect
matching of a twin-free cubic graph that avoids an anchor edge ab, there is
a locating-dominating matching transversal containing both a,b. Small
exhaustive regression tests cover the cube, triangular prism and Petersen
graph.

A completion-LD transversal need not automatically be LD in H: the two
matching mates of a,b must avoid the singleton signatures {a} and {b}.
However, the follow-up all-matching audit directly checked the original H
and found a terminal-clean anchored matching transversal for every one of
the 14,125 Case-C graphs in the finite census, including the 469 bridgeless
graphs whose cubic completions have twins. The finite search therefore
handles both twin-free and twinful completions without invoking the
twin-free cubic theorem for each individual witness. The arbitrary-order
existence statement remains unproved.



## Case-C terminal-clean all-matching census (13 December 2026)

The one-matching diagnostic initially found a terminal-clean transversal
for 13,965 of the 14,125 Case-C graphs. The deterministic matching failed
for 160 graphs, distributed by order as 1, 1, 2, 14 and 142 at orders
10, 12, 14, 16 and 18 respectively.

The alternate-matching search then enumerated further perfect matchings of
the core for each of those 160 graphs and checked every anchored endpoint
orientation for each matching. It recovered all 160:

| Order | Case-C graphs | First matching succeeds | Recovered by another matching | No transversal after full search |
|---:|---:|---:|---:|---:|
| 10 | 3 | 2 | 1 | 0 |
| 12 | 17 | 16 | 1 | 0 |
| 14 | 122 | 120 | 2 | 0 |
| 16 | 1,126 | 1,112 | 14 | 0 |
| 18 | 12,857 | 12,715 | 142 | 0 |
| **Total** | **14,125** | **13,965** | **160** | **0** |

The run tested 14,335 perfect matchings in total and checked 12,604 additional
anchored orientations after initial-matching failures. It stopped at the
first witness for each recovered graph. Thus `exhausted_without_transversal=0`
means every initial failure was repaired; it does not mean that every
perfect matching of every graph was enumerated.

For each of the 14,125 graphs, the witness has the form
`D = {a,b}` together with exactly one endpoint of every edge of a core
perfect matching, and it was directly verified as an LD-set in the original
two-terminal graph H. Consequently,
`gamma_LD(H) <= |V(H)|/2 - 1` is computationally verified for every
Case-C graph in this finite census. The nine bridge-containing examples
are also covered by the independent strict bridge reduction.

The machine-readable aggregate is
`experiments/results/case-c-terminal-clean-all-matchings-summary.json`;
the reproducer is
`experiments/case_c_terminal_clean_all_matchings.py`. This is strong
finite evidence for the **terminal-clean Case-C matching-transversal
conjecture**, not a proof for arbitrary order. In particular, it does not
yet establish that every graph in Case C, at every even order, admits such
a matching and orientation.

## Next research objectives

1. Prove the arbitrary-order terminal-clean Case-C matching-transversal conjecture: find a perfect matching of K and an anchored orientation satisfying the two terminal clauses and every alternating-4-cycle clause.
2. Develop a matching-switch or potential-minimization argument that treats terminal failures and ordinary alternating-4-cycle collisions together, including cases where the cubic completion has twins.
3. Integrate the Case-C result with the no-4-cycle and common-terminal-4-cycle reductions to obtain the full triangle-free adjacent-terminal two-terminal bound.
4. Continue the bridgeless cubic investigation using the exact two-edge-cut interface criterion and other cut decompositions; the finite census through order 18 is complete, so larger censuses should be driven by a concrete structural question.
5. Formalize the bridge-gluing lemma, bridge-deficit theorem, and the strongest completed finite/structural criteria in Lean 4.

## Computation policy

- Use a canonical, documented generator (nauty/geng or an equivalent independently validated generator).
- Record generator version, command line, graph counts, filtering rules, and graph6/sparse6 data.
- Validate graph properties independently.
- Compute gamma_LD exactly by exhaustive subset search or a verifiably correct SAT/ILP encoding.
- Check each purported minimum with both a witness upper bound and a lower-bound certificate (exhaustion or solver certificate).
- Do not claim exhaustive coverage unless the generator's coverage and counts have been checked against an authoritative enumeration.
- Do not infer an infinite theorem from finite data.

## Formalization plan

Formalize finite simple graphs, open neighbourhood, degree, cubicity, open/closed twins, domination, locating signatures and locating-domination in Lean 4. Then formalize:
- correctness of the computational checker on finite graphs;
- explicit known graph witnesses and their exact gamma_LD;
- any new structural lemma or infinite-family theorem.

Lean formalization is an independent proof check, not a replacement for checking that theorem statements match the mathematical literature.

## Current status

**Four exhaustive finite-order censuses (10, 12, 14 and 16) have been completed and independently cross-checked.** No tight connected twin-free cubic graph appears at these orders. The one-unit-deficit bound is attained at every tested order, with seven order-16 extremal graphs. In addition, the bridge-containing subcase of the one-unit-deficit bound is now proved. The unresolved target is the bridgeless subfamily. No resolution of Open Problem 22 or Open Problem 23 is claimed.


## Case-C one-cycle exchange census update (13 December 2026)

The 160 Case-C graphs whose first deterministic core perfect matching failed in the previous all-matchings audit were subjected to an exhaustive one-cycle neighbourhood audit. Every simple alternating cycle relative to the stored initial matching was enumerated once, each cycle was flipped individually, and every anchored endpoint orientation was checked directly in the original graph H.

All 160 graphs admit a successful one-cycle repair. The audit examined 1,716 cycles and 104,532 anchored orientations; 1,246 single-cycle switches admitted at least one terminal-clean LD orientation. The shortest successful cycle has length at most 12 in every case, so at most six matching edges are replaced. The shortest-cycle histogram is 4:9 graphs, 6:66, 8:70, 10:14, and 12:1.

The aggregate is stored in `experiments/results/case-c-one-cycle-exchange-summary.json`. This conclusion is limited to the 160 stored deterministic starting matchings in the complete order-10-through-18 Case-C census. It is not a theorem about arbitrary starting perfect matchings or arbitrary order.


## Case-C all-starting-matchings one-cycle result (13 December 2026)

The 160 Case-C graphs whose first deterministic matching failed were subjected to a stronger audit: every core perfect matching of every one of these 160 graphs was enumerated, not merely the stored first matching. In total, 2,410 perfect matchings were checked. A direct anchored LD transversal of H existed for 1,654 of them. The remaining 756 failed at baseline.

For each baseline-failing matching, every simple alternating cycle was enumerated and flipped individually, and every anchored orientation of every switched matching was checked directly in H. **All 756 baseline failures had at least one successful one-cycle repair; none was unrepaired.** The run examined 7,519 alternating cycles, found 4,903 successful switches, and checked 464,392 anchored orientations after switching (plus 147,520 baseline orientation checks).

The shortest successful repair cycle had length at most 12, corresponding to at most six replaced matching edges. The shortest-repair histogram over the 756 failing matchings is: length 4: 116; length 6: 338; length 8: 240; length 10: 60; length 12: 2.

This gives exhaustive finite evidence for the one-cycle repair property for every core perfect matching of the 160 recovery graphs. It does not establish that property for every matching of the 13,965 other Case-C graphs whose deterministic matching already worked, nor does it establish an arbitrary-order theorem. Machine-readable totals and per-order histograms are in `experiments/results/case-c-all-starting-matchings-summary.json`; the per-graph/per-matching JSONL is retained in the local graph-census data directory.


## Case-C terminal-obstruction classification (13 December 2026)

The uploaded all-starting-matchings JSONL was analysed using the exact terminal and alternating-4-cycle criterion in `proofs/case-c-matching-transversal-criterion.md`. The Boolean formula was checked against direct locating-dominating verification for every anchored orientation of all 2,410 matchings; the two methods agreed exactly.

The 756 baseline failures have three observed obstruction forms:

1. **700 terminal-blocker cases.** The mates (a'=m(a)), (b'=m(b)) are adjacent, and their third neighbours (x,y) form an edge of M. The two terminal clauses force both endpoints of that matching edge.
2. **45 terminal-rooted-square cases.** The anchor mates are adjacent but (xy\notin M). The terminal clauses force (x,y), while one or both alternating squares on the a/b sides yield a C4 clause complementary to those terminal requirements. The side pattern is 24 a-side only, 13 b-side only and eight both.
3. **11 two-square cases.** The anchor mates are nonadjacent. Two binary terminal clauses and two C4 clauses form the four sign patterns on two Boolean variables, excluding all assignments.

All 764 inclusion-minimal unsatisfiable cores contain both terminal clauses: 700 have size two, 53 have size three, and 11 have size four. Every failure has one MUS except eight, which have two.

The input's 1,039 tied shortest-repair certificates all change the matching support of the corresponding obstruction. For the 700 terminal-blocker cases, every shortest repair switches at least one of (aa',bb',xy). For the terminal-rooted-square class, all shortest repairs meet a C4 clause vertex, and all 31 length-four repairs are the exact square in the MUS.

This suggests a **candidate obstruction-classification lemma**: every unsatisfiable anchored matching-transversal formula for a Case-C graph has one of these three MUS forms. It is not proved. The evidence covers only the 756 failures among the 2,410 matchings of the 160 recovery graphs; it does not cover other matchings in the remaining 13,965 Case-C graphs or arbitrary order. See `experiments/case-c-terminal-obstruction-classification.md` and `experiments/results/case-c-terminal-obstruction-summary.json`.


## Case-C MUS-support exchange lemma (13 December 2026)

A further general necessary condition has been proved in
`proofs/case-c-mus-support-exchange-lemma.md`. If (mathcal U) is an
unsatisfiable subfamily of the exact terminal/C4 clauses for a matching
(M), define its support to be the matching edges incident with the anchors
and with every raw vertex in the clauses of (mathcal U). Any other perfect
matching preserving all these support edges retains the same unsatisfiable
clauses. Therefore a successful one-cycle repair must flip at least one
support edge.

For the three obstruction forms observed in the 756 finite failures, the
support sets reduce to ({aa',bb',xy}),
({aa',bb',xx',yy'}), and ({aa',bb',e,f}), respectively. This
lemma narrows the exchange problem but does not prove that a suitable
support-intersecting cycle exists or repairs the full formula.


## Case-C MUS terminal implication-path census (14 December 2026)

The generic implication-path audit was run on the complete order-14 and
order-16 all-perfect-matchings MUS JSONL outputs. It analysed all 295 MUSes:
40 from order 14 and 255 from order 16. Every MUS had exactly one terminal-a
unit clause, one terminal-b unit clause, and zero, one, or two binary C4
clauses. In every case, the 2-SAT implication graph contains a path from one
terminal-forced literal to the complement of the other terminal literal.
Every path uses every C4 clause in the MUS exactly once.

The combined path-length histogram is:

| C4 clauses in the MUS | Implication-path length | MUS count |
|---:|---:|---:|
| 0 | 0 | 251 |
| 1 | 1 | 36 |
| 2 | 2 | 8 |
| **Total** | | **295** |

There were zero nonbinary C4 clauses inside these MUSes, zero missing paths,
zero incomplete path certificates, and zero other anomalies. The order-14
and order-16 input streams were both processed completely. The tracked
aggregate is
`experiments/results/case-c-mus-implication-path-summary-orders14-16.json`.

This is exhaustive finite evidence for the implication-path property on all
MUSes found by the generic all-matchings census at orders 14 and 16. It does
not prove the property for arbitrary Case-C graphs or arbitrary order. The
audit implementation accepts paths of arbitrary length and reports
nonbinary clauses, missing paths, and incomplete certificates rather than
assuming the observed zero/one/two-edge pattern.

The full Project 001 test suite passed 40 tests on the audit branch. The
implication-path script was also independently exercised on a synthetic
255-MUS JSONL fixture with the order-16 distribution and returned 255 valid
certificates with no anomalies.


## Case-C binary-MUS conjecture and general 2-SAT certificate (14 December 2026)

The terminal-unit implication-path pattern found in the complete order-14
and order-16 all-matchings censuses is not the only observed obstruction.
The existing nonadjacent-anchor-mate Type-III fixture has a four-clause
minimal unsatisfiable core with two binary terminal clauses and two binary
C4 clauses. These are all four sign patterns on two variables. Therefore
the earlier formulation requiring two terminal *unit* clauses is too narrow.

The general Boolean fact is the 2-SAT implication-graph criterion: an
unsatisfiable 2-CNF has a variable x for which x and not-x are mutually
reachable. If the 2-CNF is inclusion-minimal unsatisfiable, the two directed
paths can be chosen so that their combined clause support contains every
clause of the MUS. The proof is recorded in
`proofs/case-c-2sat-mus-implication-certificate.md`.

The revised candidate is the **Case-C binary-MUS conjecture**: whenever a
fixed-matching anchored formula for a Case-C graph is unsatisfiable, every
inclusion-minimal unsatisfiable subformula consists only of unit and binary
clauses. A stronger observed pattern is that every MUS contains both
terminal clauses, with any additional clauses being binary C4 clauses.

Finite evidence:
- The complete order-14 and order-16 all-matchings MUS censuses contain
  295 MUSes; all consist of two terminal units and zero, one, or two binary
  C4 clauses. The terminal-unit path audit verifies all 295.
- The earlier all-starting-matchings obstruction audit covered 756
  failing matchings among 2,410 perfect matchings of 160 recovery graphs
  and enumerated 764 MUSes. Its three classifier branches all produce
  binary/unit clauses, including 11 nonadjacent-anchor-mate Type-III
  four-clause MUSes with binary terminal clauses.

The datasets overlap in graph orders and are not independent samples.
The binary-MUS conjecture remains unproved. The exact Case-C criterion
allows C4 clauses of width three or four, so the unresolved graph-theoretic
task is to rule such clauses out of every MUS or find a counterexample.

The new generic experiment
`experiments/case_c_mus_2sat_certificate_audit.py`
constructs full implication graphs for all clauses in each MUS, tests
mutual reachability of complementary literals, and checks whether the
two paths cover the entire MUS clause set. It reports nonbinary MUSes and
incomplete certificates rather than assuming the conjecture.


The generic 2-SAT auditor also accepts the earlier clause-indexed
terminal-obstruction JSONL format. This enables an independent check of all
764 MUSes from the 160-recovery-graph sample, including the non-unit-terminal
Type-III class. The Type-III graph/matching and legacy record parser are
covered by regression tests; GitHub Actions Research checks runs 243, 245
and 246 passed on the audit branch. The actual 764-record path-pair run
remains to be executed against the local census output.


### Completed full 2-SAT MUS certificate audits (14 December 2026)

The generic 2-SAT contradiction-path-pair auditor was run on two complete
finite input collections.

**Complete generic all-matchings censuses at orders 14 and 16:**
- 295 MUSes analysed: 40 at order 14 and 255 at order 16.
- All 295 MUSes consist only of unit and binary clauses.
- All 295 have a contradictory path pair whose combined clause IDs cover
  every clause of the MUS.
- Clause-width incidence histogram: 590 unit clauses and 52 binary clauses.
- Total implication-edge count across the two selected paths: 2 (251 MUSes),
  4 (36 MUSes), and 6 (8 MUSes).
- Zero nonbinary clauses, incomplete certificates, or other anomalies.

**Earlier 160-recovery-graph obstruction sample:**
- 764 MUSes analysed across the 756 baseline-failing matchings among 2,410
  perfect matchings of the 160 recovery graphs.
- All 764 MUSes consist only of unit and binary clauses.
- All 764 have a contradictory path pair covering every clause.
- Clause-width incidence histogram: 1,506 unit clauses and 97 binary clauses.
- Total implication-edge count across the two selected paths: 2 (700 MUSes)
  and 4 (64 MUSes).
- Zero nonbinary clauses, incomplete certificates, or other anomalies.

The two collections overlap in graph orders and may contain some of the same
graphs/matching records. They are recorded separately and their MUS totals
must not be added as independent instances. The combined tracked result is
`experiments/results/case-c-mus-2sat-certificate-summary.json`.

This substantially supports the **Case-C binary-MUS conjecture** on these
finite samples, including the non-unit-terminal Type-III cores. It remains
unproved for arbitrary Case-C graphs and arbitrary order. In particular,
the full all-perfect-matchings census has not been run at order 18.

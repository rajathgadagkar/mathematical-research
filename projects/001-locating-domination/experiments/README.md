# Project 001 experiments

The exact graph6 verifier is `ld_audit.py` in this directory. The independent set-based implementation is `crosscheck_networkx.py`.

## Reproduce an exhaustive cubic census

Install nauty (on macOS with Homebrew, try `brew install nauty`) and verify that `geng` is on PATH.

For example, from the repository root, generate and audit order 16:

```bash
geng -cq -d3 -D3 16 > projects/001-locating-domination/experiments/results/cubic-16.g6

python3 projects/001-locating-domination/experiments/ld_audit.py \
  --file projects/001-locating-domination/experiments/results/cubic-16.g6 \
  --expected-count 4060 --require-connected-cubic \
  > projects/001-locating-domination/experiments/results/cubic-16-analysis.jsonl \
  2> projects/001-locating-domination/experiments/results/cubic-16-summary.json
```

The same workflow is used at orders 10, 12 and 14, with expected connected-cubic counts 19, 85 and 509 respectively. The order-16 expected count is 4,060. Preserve the raw graph6 stream, per-graph JSONL and summary JSON alongside the nauty version. The House of Graphs counts are census checks; a matching count is necessary validation, not by itself a formal proof that an external generator is correct.

## Independent exact cross-check

The NetworkX checker uses a separate set-based representation and exhaustive subset search:

```bash
.venv/bin/python projects/001-locating-domination/experiments/crosscheck_networkx.py \
  projects/001-locating-domination/experiments/results/cubic-16.g6 \
  --expected-count 4060 | tail -n 1
```

The virtual environment must have NetworkX installed. The primary checker itself uses only the Python standard library.

## What the primary checker computes

For each graph6 record it checks:
- graph6 encoding and simple adjacency;
- connectedness;
- degree 3 at every vertex;
- open- and closed-twin-freeness;
- exact locating-domination number by testing subsets in increasing size.

A set D is locating-dominating precisely when every vertex v outside D has a nonempty open-neighbourhood signature N(v) intersect D, and these signatures are pairwise distinct. The domination condition for vertices inside D is automatic because the closed neighbourhood of each selected vertex contains itself.

The primary script does not generate graphs: completeness depends on the external generator and the count/provenance checks.

## Structural profiling of extremal graphs

After producing the per-graph JSONL files for orders 10, 12, 14 and 16, compare all twin-free graphs attaining gamma_LD = n/2 - 1:

```bash
.venv/bin/python projects/001-locating-domination/experiments/structural_profile.py \
  projects/001-locating-domination/experiments/results/cubic-10-analysis.jsonl \
  projects/001-locating-domination/experiments/results/cubic-12-analysis.jsonl \
  projects/001-locating-domination/experiments/results/cubic-14-analysis.jsonl \
  projects/001-locating-domination/experiments/results/cubic-16-analysis.jsonl
```

The script prints each extremal graph's graph6 encoding and profiles:
- girth and diameter;
- vertex- and edge-connectivity;
- number of bridges and articulation points;
- number of triangles and simple 4-cycles (including cycles with chords);
- number of perfect matchings;
- automorphism-group size.

It also prints invariant distributions separately for each order. This is exploratory computational evidence. Any structural pattern must be checked against definitions, independently reproduced where feasible, and proved before being stated as a theorem.


## Two-terminal interface profiles for 2-edge cuts

The five documented bridgeless examples and their cut edges are stored in `two-edge-cut-cases.json`. Enumerate every component selection under all four possible external-terminal selection masks, and combine the configurations while checking signatures in the original graph:

```bash
.venv/bin/python projects/001-locating-domination/experiments/two_terminal_interface.py \
  > projects/001-locating-domination/experiments/results/two-terminal-interface-profiles.jsonl
```

A bit in an external mask indicates whether the opposite-side endpoint of the corresponding cut edge is selected. For each component and external mask, the output records the number of valid local configurations, the minimum number of selected internal vertices, and the number and terminal-selection patterns of minimizers. Whole-graph pairing then checks cross-component signature collisions explicitly.

The profiler is exhaustive for the five manifest entries. Its output is finite computational evidence for these decompositions, not a general 2-edge-cut theorem.


### Diagnose cross-component signature collisions

The two-terminal profiler classifies every locally feasible pair that fails the full-graph LD test. It distinguishes:
- a first-side terminal and a second-side terminal;
- a first-side terminal and a second-side internal vertex;
- a first-side internal vertex and a second-side terminal;
- a first-side internal vertex and a second-side internal vertex.

The current version retains one concrete witness per category and enumerates every duplicate-signature vertex pair, not just the first duplicate for a configuration pair. Since the component configurations have already passed local validation, an undominated vertex or within-side duplicate causes the script to stop with an error.

Inspect `invalid_configuration_pairs`, `cross_component_signature_conflicts`, `cross_component_conflict_categories`, and `conflict_examples_by_category`. The first field counts failing pairs of local configurations; the third and second fields count actual duplicate vertex pairs, grouped by role.


### Exact 2-edge-cut interface criterion and collision diagnostics

For a cut with edges x1-y1 and x2-y2, local admissibility means that after adding the selected opposite endpoint to each terminal's local signature, every unselected vertex on each side has a nonempty signature and the signatures within that side are pairwise distinct. Under this assumption, internal vertices on opposite sides cannot have equal signatures: their nonempty signatures are subsets of disjoint selected vertex sets. Cross-side collisions can therefore only involve at least one cut terminal.

The exact possibilities are proved in `proofs/two-edge-cut-interface-criterion.md`. The criterion shows that a complete finite interface state need only retain the selected-terminal mask, the local signature class of each unselected terminal (empty, exactly the other selected terminal, or containing an internal selected vertex), and for each selected terminal a flag recording whether an internal vertex has singleton signature consisting of that terminal. The program continues to check complete signatures directly, rather than trusting this compression.

The current profiler enumerates **all** duplicate-signature vertex pairs, not just the first duplicate in an invalid configuration pair. Its output distinguishes:
- `invalid_configuration_pairs`: number of locally compatible configuration pairs that fail the whole-graph LD test;
- `cross_component_signature_conflicts`: total number of duplicate-signature vertex pairs across all such configurations;
- `cross_component_conflict_categories`: counts of those duplicate vertex pairs by terminal/internal roles;
- `conflict_examples_by_category`: one witness per category.

Rerun after pulling the latest script. Earlier output from versions before this change classified only the first duplicate per invalid configuration pair and must not be interpreted as a full count of duplicate vertex pairs.


The newest version additionally reports `collision_multiplicity_histogram`, keyed by the number of distinct duplicate-signature vertex pairs in a failing configuration pair, and up to five `multiple_collision_examples`. This distinguishes the number of invalid pairs from the total number of collision pairs. For example, an invalid pair with two different duplicated-signature pairs contributes 1 to `invalid_configuration_pairs` and 2 to `cross_component_signature_conflicts`.


**Scope:** the current two-terminal criterion assumes the two cut edges are vertex-disjoint, so there are two distinct terminals on each side. This is the case for all five examples in the current manifest. A general treatment must separately handle 2-edge cuts whose edges share an endpoint.


## Independent compressed-state criterion checker

The script `two_terminal_interface_state_check.py` independently implements the exact finite interface state from `proofs/two-edge-cut-interface-criterion.md`. It does not import the original `two_terminal_interface.py` profiler. It groups side-admissible configurations by:
- the selected-terminal mask;
- the local-signature class of each unselected terminal (empty, exactly the other selected terminal, or containing an internal selected vertex);
- the singleton-witness mask for selected terminals;
- the number of selected internal vertices, with group multiplicity retaining how many concrete configurations realize the state.

It composes state pairs using Types I–III, then materializes the predicted colliding vertex pairs and compares them with a fresh direct signature computation on the original glued graph for **every concrete locally compatible configuration pair**.

Run from the repository root:

```bash
.venv/bin/python projects/001-locating-domination/experiments/two_terminal_interface_state_check.py \
  > projects/001-locating-domination/experiments/results/two-terminal-interface-state-check.jsonl
```

The stored run in `results/two-terminal-interface-state-check.jsonl` passes all five manifest cases. It reports zero pair-set mismatches, reproduces each full collision multiplicity histogram, and recovers the whole-graph gamma_LD values and minimum-set counts. This is a computational implementation check for the proved matching-2-edge-cut criterion, not a proof of a general one-unit-deficit bound. The four-distinct-terminal scope limitation still applies.


## A first reduction for matching 2-edge cuts

The proved standalone-set composition lemma and its one-unit-deficit corollary are in **proofs/matching-two-edge-cut-reduction.md**.

If at least one component's two cut terminals are nonadjacent, then the union of any locating-dominating set of the first component and any locating-dominating set of the second is locating-dominating in the glued graph. The Type I/II obstructions are impossible because standalone LD sets dominate each terminal locally; Type III requires the two terminal pairs to be adjacent in both components.

Consequently, when both components are twin-free, at least one component has a strict subcubic |V|/2 bound, and at least one terminal pair is nonadjacent, the whole cubic graph satisfies gamma_LD(G) <= |V(G)|/2 - 1.

The reduction does not yet cover components that acquire degree-2 open twins, pairs of components both tight at half-order, or the adjacent-terminal Type III case.


## Tight two-terminal component boundary-state census

The composition lemma in **proofs/tight-two-terminal-component-gluing.md** shows that a one-unit saving follows if one component has a robust cheap boundary state and the other has a minimum LD-set containing both terminals.

The exhaustive audit is `terminal_removal_audit.py`. It tests:
- Property P: a size `n/2-1` set avoiding both terminals is side-admissible with both external mates selected, and both terminals already have nonempty local signatures;
- Property Q: some minimum LD-set contains both terminals;
- Property R: for each terminal, deleting it from a minimum LD-set leaves a side-admissible set of size `n/2-1` when its external mate is selected.

The known component types P, Q, R, S and T, plus repeat occurrences, are stored in `results/two-terminal-component-fixtures.g6`.

### Generate broader graph classes with nauty

For each even order, geng produces all connected graphs with minimum degree at least 2 and maximum degree at most 3; the Python audit filters the exact degree sequence `2,2,3,...,3`.

```bash
for n in 4 6 8 10 12; do
  geng -cq -d2 -D3 "$n" > "/tmp/two-terminal-$n.g6"
done

.venv/bin/python projects/001-locating-domination/experiments/terminal_removal_audit.py \
  --files /tmp/two-terminal-4.g6 /tmp/two-terminal-6.g6 \
          /tmp/two-terminal-8.g6 /tmp/two-terminal-10.g6 \
          /tmp/two-terminal-12.g6 \
  > projects/001-locating-domination/experiments/results/terminal-removal-audit.jsonl
```

The audit outputs one record for every tight twin-free component and a final summary. The final summary includes per-order generator-record, degree-sequence, twin-free and tight-graph counts, so the coverage at each order can be inspected separately. Inspect `terminal_removal_property`, `robust_cheap_boundary_state_property`, and `both_terminal_minimum_property`. A zero count for either P or Q gives a concrete counterexample to the sufficient-state programme. The small fixtures only validate the implementation on known components; the nauty census is the substantive broader test.


### Completed census through order 12

The exhaustive terminal-state audit has been run on connected `(2,2,3,...,3))-degree graphs of orders 4, 6, 8, 10 and 12. The aggregate and per-order counts are stored in `results/terminal-removal-census-summary.json`.

There were 972 graphs with the target degree sequence, 622 twin-free graphs, and exactly three tight twin-free graphs (orders 6, 6 and 8). All three satisfy P, Q and R. No counterexample to these properties was found through order 12. This remains a finite-order observation, not a theorem for arbitrary order.


### Order-14 two-terminal component census

The complete `geng -cq -d2 -D3 14` run read 56,973 connected graph records. Of these, 7,589 had degree sequence `(2,2,3,...,3)); 2,376 had twins and 5,213 were twin-free. All 5,213 twin-free graphs were non-tight at order 14. Therefore no tight twin-free two-terminal component of order 14 was found, and P, Q and R have no cases at this order. Counts are stored in `results/terminal-removal-14-summary.json`.


### Faster tightness test in the terminal-state audit

The audit uses the published upper bound `gamma_LD(H) <= |V(H)|/2` for twin-free subcubic graphs without isolated vertices. It tests only whether an LD-set of size `n/2-1` exists. This is sufficient because the locating-dominating property is monotone under adding selected vertices: any smaller LD-set can be extended to size `n/2-1` without losing domination or separation. If no such set exists, the published upper bound forces `gamma_LD(H)=n/2`; only then does the script enumerate all minimum sets of size `n/2` for the P/Q/R audit.

This optimization is exact under the stated graph filter and the cited published upper bound. It replaces the earlier search through all subset sizes and is intended to make the order-16 component census more practical.


### Completed order-16 census and cumulative picture

The complete order-16 `geng -cq -d2 -D3 16` census produced 848,895 connected records, 82,944 with degree sequence `(2,2,3,...,3)`, 22,886 with twins and 60,058 twin-free. Every twin-free graph in the target class was non-tight: `gamma_LD <= 7 = 16/2-1`. Counts are in `results/terminal-removal-16-summary.json`.

Across orders 4,6,8,10,12,14,16 there are 910,966 generator records, 91,505 graphs with the exact degree sequence, 25,612 graphs with twins, and 65,893 twin-free graphs. Exactly three twin-free graphs are tight at half-order (orders 6,6,8); the remaining 65,890 are strict. The combined counts are in `results/terminal-removal-census-summary.json`.

**Scope caveat from the literature:** Chakraborty, Hakanen and Lehtilä, Proposition 16, construct infinitely many tight twin-free subcubic graphs, but those graphs contain leaves. Our census concerns minimum degree 2 with exactly two degree-2 vertices and all others degree 3. The conjectured strict bound must retain this minimum-degree restriction.


### Large-census input handling

The latest `terminal_removal_audit.py` streams graph6 input files one record at a time instead of reading each full file into memory or retaining all graph encodings in a duplicate set. This is intended for the larger order-18 generator stream. Supply each input path only once; nauty's `geng` output is already a canonical non-isomorphic graph census.


### Completed order-18 census

The complete order-18 run used:

```bash
geng -cq -d2 -D3 18 > /tmp/two-terminal-18.g6

.venv/bin/python projects/001-locating-domination/experiments/terminal_removal_audit.py \
  --files /tmp/two-terminal-18.g6 \
  > projects/001-locating-domination/experiments/results/terminal-removal-18.jsonl

tail -n 1 projects/001-locating-domination/experiments/results/terminal-removal-18.jsonl \
  | .venv/bin/python -m json.tool
```

The generator emitted 14,542,574 connected records. The audit found 1,057,680 graphs with exact degree sequence `(2,2,3,...,3)`; 258,836 had twins and 798,844 were twin-free. All 798,844 twin-free graphs were non-tight: none had `gamma_LD=9`. Thus every twin-free graph in this order-18 class satisfies `gamma_LD <= 8 = 18/2-1`.

No tight order-18 graph was found, so there were no order-18 instances for the P/Q/R property checks. The order-18 per-graph JSONL is generated by the command above; the cumulative aggregate is stored in `results/terminal-removal-census-summary.json`.

### Updated cumulative census through order 18

Across orders 4,6,8,10,12,14,16,18, the complete runs read 15,453,540 generator records, of which 1,149,185 had exact degree sequence `(2,2,3,...,3)`. There were 284,448 graphs with twins and 864,737 twin-free graphs. Exactly three twin-free graphs were tight at half-order (orders 6,6,8); the remaining 864,734 were strict. In particular, all twin-free graphs at each tested order 10,12,14,16,18 satisfy `gamma_LD <= n/2-1`.

These are exhaustive finite census results for the listed orders, not a proof for arbitrary order. The caveat about the known infinite tight subcubic family with leaves remains essential.


## A proved girth-at-least-five subcase

The proof in **proofs/girth-five-two-terminal-strict-bound.md** establishes
`gamma_LD(H) <= |V(H)|/2 - 1` for every connected bridgeless twin-free graph
H with exactly two degree-2 vertices, all other vertices degree 3, and no
3- or 4-cycles, provided `|V(H)| >= 10`.

The argument adds an edge between the degree-2 vertices, applies Petersen's
theorem to the resulting bridgeless cubic multigraph, and builds an LD-set
from either a perfect matching of H or a matching that leaves the two
degree-2 vertices uncovered. Triangle-freeness and 4-cycle-freeness prevent
matching-neighbourhood conflicts and duplicate signatures.

This is a proved structural subcase, not merely a census observation. It does
not cover components with triangles, 4-cycles, or bridges.


## Short-cycle and bridge classification

Before attacking the remaining two-terminal cases, classify the twin-free
graphs by their short cycles and bridges:

```bash
.venv/bin/python projects/001-locating-domination/experiments/short_cycle_profile.py \
  --files /tmp/two-terminal-16.g6 /tmp/two-terminal-18.g6 \
  > /tmp/two-terminal-short-cycle-profile.jsonl

tail -n 1 /tmp/two-terminal-short-cycle-profile.jsonl \
  | .venv/bin/python -m json.tool

grep '"record_type": "example"' /tmp/two-terminal-short-cycle-profile.jsonl
```

The streaming profiler separates four classes: bridgeless girth-at-least-five,
girth-at-least-five with bridges, triangle-free graphs with a 4-cycle, and
graphs containing a triangle. It also records the maximum number of degree-2
terminals on any triangle or 4-cycle. Its cycle detection counts 4-cycles even
when they have chords. This provides a finite structural map for prioritizing
the remaining proof cases; it does not compute locating-domination numbers.


### Results: structural classification at orders 16 and 18

The streaming profiler was run on the complete `geng -cq -d2 -D3 16` and
`geng -cq -d2 -D3 18` streams. It read 15,391,469 graph records, filtered
1,140,624 graphs with degree sequence `(2,2,3,...,3)`, and retained 858,902
twin-free graphs. The structural classes partition these twin-free graphs:

| Structural class | Order 16 | Order 18 | Total |
|---|---:|---:|---:|
| Bridgeless, girth at least 5 | 1,240 | 17,463 | 18,703 |
| Girth at least 5 with bridges | 0 | 0 | 0 |
| Triangle-free with a 4-cycle | 13,983 | 184,657 | 198,640 |
| Contains a triangle | 44,835 | 596,724 | 641,559 |
| **Total twin-free** | **60,058** | **798,844** | **858,902** |

There were 9,324 bridge-containing twin-free graphs (828 at order 16 and
8,496 at order 18). Since the girth-at-least-five-with-bridges class is empty,
all of these finite examples also contain a triangle or a 4-cycle. This is a
finite observation, not a general theorem.

The maximum number of degree-2 terminals lying on any triangle was 0 or 1;
no triangle contained both terminals. Across both orders, the maximum number
of terminals on any 4-cycle was 0 in 625,549 graphs, 1 in 226,824 graphs, and
2 in 6,529 graphs. The 4-cycle histogram includes graphs with triangles as
well; the class counts above prioritize the triangle-containing class.

The aggregate is stored in `results/short-cycle-census-summary.json`.
The short-cycle profiler now emits explicit zero counts for empty structural
classes, avoiding ambiguity from omitted dictionary keys.


### Refined terminal-on-cycle and bridge counts

The profiler also reports `terminal_cycle_histograms_by_class` and
`bridge_counts_by_class`. These distinguish, within the triangle-free
4-cycle class, graphs in which the maximum number of degree-2 terminals on a
4-cycle is 0, 1 or 2, and show which cycle classes contain bridges. Run the
same order-16/18 command after pulling the latest script to produce these
conditional counts.


### Refined conditional counts from the order-16/18 profiler run

The user's refined run gives the following breakdown inside the triangle-free
4-cycle class. Entries count graphs by the maximum number of degree-2
terminals lying together on any one 4-cycle:

| Number of terminals on a 4-cycle | Order 16 | Order 18 | Combined |
|---|---:|---:|---:|
| 0 | 9,184 | 126,664 | 135,848 |
| 1 | 4,647 | 56,620 | 61,267 |
| 2 | 152 | 1,373 | 1,525 |

The middle row means that at least one terminal lies on some 4-cycle, but no
single 4-cycle contains both; the two terminals may lie on separate 4-cycles.
The last row means that some 4-cycle contains both terminals. In that case,
they must be adjacent on the cycle: if they were opposite, their degree-2
neighbourhoods would be identical, making them open twins.

For the triangle-containing class, the maximum number of degree-2 terminals
on any one triangle is 0 for 516,918 graphs and 1 for 124,641 graphs. Thus no
triangle contains both terminals in these twin-free censuses. The latter count
means at least one triangle contains a terminal; the two terminals may occur
on separate triangles in the same graph.

Bridge-count distributions (number of bridges per graph) are:

| Class | Order 16 | Order 18 | Combined |
|---|---|---|---|
| Bridgeless girth at least five | 1,240 with 0 | 17,463 with 0 | 18,703 with 0 |
| Triangle-free with 4-cycle | 13,968 with 0; 15 with 1 | 184,438 with 0; 210 with 1; 9 with 2 | 198,406 with 0; 225 with 1; 9 with 2 |
| Contains triangle | 44,022 with 0; 756 with 1; 54 with 2; 3 with 3 | 588,447 with 0; 7,675 with 1; 576 with 2; 26 with 3 | 632,469 with 0; 8,431 with 1; 630 with 2; 29 with 3 |

Across all 858,902 twin-free graphs, 849,578 have no bridges, 8,656 have one,
639 have two and 29 have three. All counts are finite exhaustive results for
orders 16 and 18. The machine-readable conditional data are in
`results/short-cycle-census-summary.json`.


## Inductive reduction when both terminals lie on one 4-cycle

The reduction in **proofs/adjacent-terminal-four-cycle-reduction.md** removes
the two adjacent degree-2 terminals from a 4-cycle. The remaining graph is
connected, triangle-free, twin-free, and has the same degree sequence
(2,2,3,...,3), with its two new degree-2 terminals adjacent.

For every locating-dominating set D' of the reduced graph, at least one of
D' union {s} or D' union {t} locates the original graph. Hence
gamma_LD(H) <= gamma_LD(H') + 1. This makes the both-terminals-on-a-common-
4-cycle case an induction reduction, provided the strict bound is available
at order n-2.

Audit the order-8 adjacent-terminal base case exactly:

    .venv/bin/python projects/001-locating-domination/experiments/adjacent_terminal_order8_audit.py \
      --file /tmp/two-terminal-8.g6 \
      > /tmp/adjacent-terminal-order8.jsonl

    tail -n 1 /tmp/adjacent-terminal-order8.jsonl \
      | .venv/bin/python -m json.tool

The base audit uses exhaustive subset search and separately reports the
number of connected twin-free order-8 graphs with adjacent degree-2
terminals, their exact gamma_LD distribution, and any tight examples.


### Order-8 base case for the adjacent-terminal 4-cycle reduction

The complete `geng -cq -d2 -D3 8` stream has 60 records. Nineteen have the
target degree sequence, eight of those have twins, and eleven are twin-free.
Exactly two twin-free graphs have adjacent degree-2 terminals; exact exhaustive
search gives `gamma_LD=3` for both. Thus both attain the required base bound
`3=8/2-1`. This verifies a class broader than the required triangle-free
base, since the audit does not impose triangle-freeness.

The result is stored in `results/adjacent-terminal-order8-summary.json`.
It settles the common-4-cycle case at order 10. At every larger order, the
reduction lowers the problem to an arbitrary smaller triangle-free twin-free
two-terminal graph; the reduced graph need not itself have its terminals on
a common 4-cycle. Thus this is one branch of a strong-induction proof of the
full triangle-free statement, not a standalone proof of the common-cycle
subclass at all orders.


## Adjacent-terminal triangle-free census and proof case split

The adjacent-terminal class is audited by
projects/001-locating-domination/experiments/adjacent_terminal_census.py.
For each supplied nauty graph6 stream, it filters to connected twin-free
graphs with degree sequence (2,2,3,...,3), whose degree-2 vertices are
adjacent, then to triangle-free graphs. It partitions the triangle-free
graphs into:
- no 4-cycle;
- a 4-cycle containing both terminals;
- 4-cycles avoiding both terminals.

It performs an exact search for an LD-set of size n/2-1 in every
triangle-free adjacent-terminal graph. Locating-domination is monotone under
adding selected vertices, so any smaller LD-set would extend to this size.
Thus, if no such set exists at order n>=10, the published subcubic n/2 bound
forces gamma_LD=n/2.

Run on the existing streams:

    .venv/bin/python projects/001-locating-domination/experiments/adjacent_terminal_census.py \
      --files /tmp/two-terminal-8.g6 /tmp/two-terminal-10.g6 \
              /tmp/two-terminal-12.g6 /tmp/two-terminal-14.g6 \
              /tmp/two-terminal-16.g6 /tmp/two-terminal-18.g6 \
      > /tmp/adjacent-terminal-census.jsonl

    tail -n 1 /tmp/adjacent-terminal-census.jsonl \
      | .venv/bin/python -m json.tool

The formal structural split is in
proofs/adjacent-terminal-triangle-free-case-split.md. The no-4-cycle case
is proved by the matching-number theorem plus a perfect-matching construction.
The common-terminal 4-cycle case reduces to order n-2, with the order-8 base
already audited. The remaining unresolved case has at least one 4-cycle and
all 4-cycles avoid the two terminals.


### Adjacent-terminal census results through order 18

The exact script adjacent_terminal_census.py was run on the complete
geng -cq -d2 -D3 n streams for n=8,10,12,14,16,18.

Among the 864,735 twin-free graphs in this two-terminal degree class across
those orders, 67,188 have adjacent degree-2 terminals. Of those, 50,264
contain a triangle and are outside the triangle-free theorem being tested.
The remaining 16,924 are triangle-free and split as follows:

| Triangle-free adjacent-terminal class | Order 8 | 10 | 12 | 14 | 16 | 18 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| No 4-cycle | 0 | 0 | 1 | 9 | 95 | 1,145 | 1,250 |
| A 4-cycle contains both terminals | 0 | 0 | 3 | 21 | 152 | 1,373 | 1,549 |
| 4-cycles avoid both terminals | 0 | 3 | 17 | 122 | 1,126 | 12,857 | 14,125 |
| **Triangle-free adjacent-terminal total** | **0** | **3** | **21** | **152** | **1,373** | **15,375** | **16,924** |

The script found an LD-set of size n/2-1 in every one of the 16,924 graphs.
It emitted no tight examples. In particular, all 14,125 order-10-through-18
examples in the remaining Case C (at least one 4-cycle, all 4-cycles avoid
both terminals) passed the exact search.

This is a complete finite census for the listed nauty orders, not a proof
for arbitrary order. Case C remains the structural theorem target. The
50,264 adjacent-terminal graphs containing triangles are not covered by
this triangle-free census.

The per-order aggregate is stored in
results/adjacent-terminal-census-summary.json.


## Case-C structural reductions

The file proofs/case-c-double-subdivision-and-core-matching.md records the
cubic completion and bridge lemmas.

For a Case-C graph H, remove s,t to get K and add the missing edge ab to
obtain a cubic graph G=K+ab. Thus H is obtained by replacing ab with the
path a-s-t-b. The graph G can acquire twins when the edge ab is added, so
the twin-free hypothesis of the 2016 cubic matching theorem must be checked
rather than assumed.

The bridge census on the complete Case-C streams at orders 10,12,14,16,18
found:

| Case-C class | Count |
|---|---:|
| Bridgeless | 14,116 |
| Has a bridge other than st | 9 |
| st is a bridge (with or without other bridges) | 0 |
| **Total** | **14,125** |

All nine bridge-containing examples occur at order 18 and each has exactly
one bridge, distinct from st. The strict bridge reduction proves
gamma_LD(H) <= n/2-1 for all nine. Thus the one-leaf fragment branch does not
occur in this finite census (but its absence here is not a general theorem).

For every bridgeless Case-C graph, K=H-{s,t} has a perfect matching by the
Tutte argument in proofs/case-c-double-subdivision-and-core-matching.md.
The next diagnostic has been added to case_c_bridge_profile.py: it profiles
whether the cubic completion G is twin-free and triangle-free, in addition
to the bridge structure. This will tell us how much of the bridgeless census
falls directly under the hypotheses of Foucaud and Henning's 2016 cubic
matching theorem.

Run the bridge and cubic-completion profile:

    .venv/bin/python projects/001-locating-domination/experiments/case_c_bridge_profile.py --files ~/graph-census-data/two-terminal-10.g6 ~/graph-census-data/two-terminal-12.g6 ~/graph-census-data/two-terminal-14.g6 ~/graph-census-data/two-terminal-16.g6 ~/graph-census-data/two-terminal-18.g6 > ~/graph-census-data/case-c-bridge-profile.json

    .venv/bin/python -m json.tool < ~/graph-census-data/case-c-bridge-profile.json

The bridge-only aggregate is stored in
experiments/results/case-c-bridge-profile-summary.json. Regression tests for
the cubic-completion profile are in experiments/tests/test_case_c_bridge_profile.py:

    .venv/bin/python -m unittest discover -s projects/001-locating-domination/experiments/tests -p 'test_*.py' -v

The completion twin/triangle census remains to be run after this script
enhancement.
## Case-C structural reductions

The file proofs/case-c-double-subdivision-and-core-matching.md records two
additional structural reductions.

First, adding the edge ab to K=H-{s,t} gives a connected cubic completion G.
The original H is obtained by replacing the edge ab with the path a-s-t-b.
An LD-set D of H contained in K and containing a,b corresponds to an
edge-anchored LD-set of G, with the additional requirement that no outside
core vertex has signature {a} or {b}.

Second, the bridge structure is now separated:

- If H is bridgeless, K has a perfect matching by Tutte's theorem. The proof
  uses the degree-sum parity of odd components and the fact that a
  one-edge boundary with a,b on the same side would be a bridge of H.
- If H has any bridge e other than st, deleting e gives two odd-order
  twin-free subcubic components. Proposition 10 of Chakraborty, Hakanen and
  Lehtilä gives an LD-set of size at most (m-1)/2 in each; their union remains
  locating-dominating across the bridge. Therefore gamma_LD(H) <= n/2-1.
- If st is the unique bridge, deleting it gives two even-order fragments,
  each with exactly one leaf and all other vertices of degree 3. The
  one-leaf fragment bound gamma_LD(F) <= |V(F)|/2-1 would settle this branch,
  but it remains a separate conjectural lemma.

The experiment case_c_bridge_profile.py classifies the complete Case-C graph
streams into bridgeless, bridge-other-than-st, st-bridge-with-other-bridges,
and unique-st-bridge classes. It also checks the one-leaf degree sequences
after deleting st.

Run the bridge and cubic-completion profile on the persistent streams:

    .venv/bin/python projects/001-locating-domination/experiments/case_c_bridge_profile.py --files ~/graph-census-data/two-terminal-10.g6 ~/graph-census-data/two-terminal-12.g6 ~/graph-census-data/two-terminal-14.g6 ~/graph-census-data/two-terminal-16.g6 ~/graph-census-data/two-terminal-18.g6 > ~/graph-census-data/case-c-bridge-profile.json

    .venv/bin/python -m json.tool < ~/graph-census-data/case-c-bridge-profile.json

The one-leaf statement is not proved in this project. The bridge profile is
intended to determine how many finite Case-C examples fall into each
structural branch, not to replace the general proof.

### Cubic-completion twin profile

The enhanced bridge profile records both the core K and cubic completion
G=K+ab. Across all 14,125 Case-C graphs, 13,653 completions are twin-free
and 472 have twins. Restricting to the 14,116 bridgeless graphs gives
13,647 twin-free completions and 469 completions with twins. The remaining
nine graphs are exactly the bridge-containing examples settled by the
bridge reduction.

The 2016 Foucaud-Henning cubic theorem requires a twin-free cubic graph but
does not require triangle-freeness. Thus its graph hypotheses hold for
13,647 of the 14,116 bridgeless Case-C completions, including those that
contain triangles. There are 11,079 completions that are both twin-free and
triangle-free, but this smaller number is not the theorem-applicability
count.

The anchored matching-transversal adaptation is recorded in
proofs/anchored-perfect-matching-transversal.md. It asserts that for a
twin-free cubic graph G, any perfect matching M avoiding a distinguished
edge ab has a locating-dominating matching transversal containing a,b.
The proof adapts the bad-pair minimization and dependency-tree argument of
Foucaud-Henning. Exhaustive regression checks on the cube, triangular prism
and Petersen graph are in
experiments/tests/test_anchored_matching_transversal.py.

For H, this anchored LD-set of G is not automatically an LD-set: the
matching mates of a,b must each have at least one additional selected
neighbour, so neither terminal signature {a} nor {b} is duplicated.
This terminal-clean anchored transversal is the remaining obstacle for
the 13,647 twin-free bridgeless completions. The other 469 bridgeless
completions are twinful and need a separate argument.


### Measuring the terminal-clean gap

The script case_c_terminal_clean_audit.py fixes the deterministic maximum
matching returned for each core K and enumerates every endpoint orientation
containing a,b. It checks each transversal independently in the cubic
completion G=K+ab and in the original Case-C graph H.

It counts:
- orientations that are locating-dominating in G;
- among them, orientations that remain locating-dominating in H;
- failures caused by the terminal singleton signature {a}, {b}, or both.

This separates the anchored cubic locating problem from the two additional
terminal conditions. The script examines one perfect matching per graph, so
a graph with no terminal-clean orientation for that matching may still have
one for a different perfect matching.

Run it on the persistent graph streams:

    .venv/bin/python projects/001-locating-domination/experiments/case_c_terminal_clean_audit.py --files ~/graph-census-data/two-terminal-10.g6 ~/graph-census-data/two-terminal-12.g6 ~/graph-census-data/two-terminal-14.g6 ~/graph-census-data/two-terminal-16.g6 ~/graph-census-data/two-terminal-18.g6 > ~/graph-census-data/case-c-terminal-clean-audit.json

    .venv/bin/python -m json.tool < ~/graph-census-data/case-c-terminal-clean-audit.json

A regression test uses the order-10 graph6 example I?b@f@WF? to check that
three of its four anchored transversals locate-dominate the completion, while
two also satisfy the terminal conditions in H. It is in
experiments/tests/test_case_c_terminal_clean_audit.py.

For the full regression suite, including the anchored matching-transversal
tests on the cube, triangular prism and Petersen graph, run:

    .venv/bin/python -m unittest discover -s projects/001-locating-domination/experiments/tests -p 'test_*.py' -v

On the specified order-10 fixture and matching, the audit checks four
anchored transversals. Three locate-dominate G; two also locate-dominate H;
the remaining completion-LD transversal fails only by duplicating the
singleton signature {a}.

## Case-C matching-orientation diagnostic

The script case_c_matching_orientation_audit.py studies a structured
construction for triangle-free adjacent-terminal graphs in which all
4-cycles avoid both terminals.

Let s,t be the adjacent degree-2 vertices, and let a,b be their respective
other neighbours. If the core K=H-{s,t} has a perfect matching M, choose
a,b and exactly one endpoint of every edge of M. This gives a set of size
n/2-1. Every candidate is checked directly using the locating-dominating
predicate.

The 2-SAT attempt was replaced after discovering that its 4-cycle clauses
were too restrictive. The current program exhaustively checks every
orientation of each tested matching. With --exhaustive-matchings, it searches
additional core perfect matchings for any graph where the initial sample
fails, stopping at the first witness.

### Corrected finite census

On complete nauty streams for orders 10,12,14,16,18, the corrected program
found a suitable matching and orientation for all 14,125 Case-C graphs:

| Order | Case-C graphs | Verified construction witnesses |
|---:|---:|---:|
| 10 | 3 | 3 |
| 12 | 17 | 17 |
| 14 | 122 | 122 |
| 16 | 1,126 | 1,126 |
| 18 | 12,857 | 12,857 |
| **Total** | **14,125** | **14,125** |

All 14,125 cores have a perfect matching. The core with a,b deleted has
a perfect matching in 14,122 graphs. The first four matching candidates
found witnesses in 14,119 graphs; the other six order-18 graphs were solved
by searching additional perfect matchings. The fallback stops when it finds
a witness, so it does not enumerate every perfect matching of graphs already
solved.

This is a complete finite verification at the listed orders, not a proof for
arbitrary order. The result supports the **Case-C matching-orientation
conjecture**: every graph in Case C has a perfect matching M and a choice of
one endpoint from each M-edge, including a,b, that is an LD-set.

### Exact criterion for a fixed matching

The proof file
proofs/case-c-matching-transversal-criterion.md gives a
necessary-and-sufficient condition for a matching transversal D to be an
LD-set. It proves that the only possible signature collisions are:

- A terminal collision: the matching mate of a (or b) has both of its
  other neighbours outside D, duplicating the terminal signature {a} (or
  {b}).
- An ordinary-vertex collision: two outside vertices are opposite vertices
  of a 4-cycle whose other two edges belong to M. Their signatures coincide
  precisely when both of their third neighbours are outside D.

For fixed M, this gives a Boolean constraint problem with terminal clauses
of length at most two and alternating-4-cycle clauses of length at most four.
It is not generally 2-SAT. The remaining theorem problem is to show that some
perfect matching has a satisfying orientation for every graph in Case C.

Run the corrected diagnostic on the complete streams:

    .venv/bin/python projects/001-locating-domination/experiments/case_c_matching_orientation_audit.py --files /tmp/two-terminal-10.g6 /tmp/two-terminal-12.g6 /tmp/two-terminal-14.g6 /tmp/two-terminal-16.g6 /tmp/two-terminal-18.g6 --matching-trials 4 --exhaustive-matchings --examples-per-class 10 > /tmp/case-c-matching-orientation-all-matchings.jsonl

    tail -n 1 /tmp/case-c-matching-orientation-all-matchings.jsonl | .venv/bin/python -m json.tool

Regression tests:

    .venv/bin/python -m unittest discover -s projects/001-locating-domination/experiments -p 'test_case_c_matching_orientation.py'

The aggregate counts are stored in
experiments/results/case-c-matching-orientation-summary.json.

### Exhaustive alternate perfect-matching search for terminal-clean sets

The follow-up script `case_c_terminal_clean_all_matchings.py` addresses the
limitation above. For every Case-C graph whose first deterministic matching
has no terminal-clean orientation, it enumerates every other perfect matching
of the core and all anchored endpoint orientations for each one. It stops at
the first directly verified LD-set of the original graph, or reports that
the entire matching-transversal family was exhausted.

Run it on the persistent streams:

    .venv/bin/python projects/001-locating-domination/experiments/case_c_terminal_clean_all_matchings.py \
      --files ~/graph-census-data/two-terminal-10.g6 \
              ~/graph-census-data/two-terminal-12.g6 \
              ~/graph-census-data/two-terminal-14.g6 \
              ~/graph-census-data/two-terminal-16.g6 \
              ~/graph-census-data/two-terminal-18.g6 \
      > ~/graph-census-data/case-c-terminal-clean-all-matchings.json

    .venv/bin/python -m json.tool \
      < ~/graph-census-data/case-c-terminal-clean-all-matchings.json

The key totals are `initial_matching_failures`,
`recovered_by_alternate_matching`, and
`exhausted_without_transversal`. A fully exhausted graph is an obstruction
only to this particular anchored matching-transversal construction; it is
not a counterexample to the general locating-domination bound. Regression
tests use two order-18 examples where the first matching fails but an
alternative perfect matching succeeds.

### Completed all-matching terminal-clean census through order 18

The full run on the persistent order-10,12,14,16,18 graph6 streams produced
the following aggregate:

| Order | Case-C graphs | Initial matching failures | Recovered by another matching | Exhausted without a transversal |
|---:|---:|---:|---:|---:|
| 10 | 3 | 1 | 1 | 0 |
| 12 | 17 | 1 | 1 | 0 |
| 14 | 122 | 2 | 2 | 0 |
| 16 | 1,126 | 14 | 14 | 0 |
| 18 | 12,857 | 142 | 142 | 0 |
| **Total** | **14,125** | **160** | **160** | **0** |

The first deterministic matching already works for 13,965 graphs. For each
of the remaining 160 graphs, the script found a terminal-clean orientation
of a different perfect matching. Across the run, 14,335 perfect matchings
were tested (including the initial matching for every graph), and 12,604
additional anchored orientation assignments were checked after an initial
failure. The script stopped on the first witness for each recovered graph;
it did not enumerate every matching once a witness was found.

For every graph in this finite census, the resulting set was directly checked
in the original two-terminal graph H, not inferred only from its cubic
completion. Thus all 14,125 graphs have a verified locating-dominating set
of size |V(H)|/2-1 of this anchored matching-transversal form. This direct
verification also includes the finite examples whose cubic completions have
twins; the twin-free hypothesis of the separate cubic completion theorem is
not needed by the exhaustive checker.

The machine-readable aggregate is stored in
`results/case-c-terminal-clean-all-matchings-summary.json`. This is a
complete finite verification at the listed orders, not an all-orders proof.
The `exhausted_without_transversal=0` count means no initial failure remained
without a witness; because all 160 were recovered early, the program did not
need to exhaust every matching of those graphs.

### Alternating-cycle analysis of successful matching repairs

The all-matching audit now records the symmetric difference between the
initial deterministic matching and the first successful alternate matching.
Because both are perfect matchings, the symmetric difference is a disjoint
union of even alternating cycles. For every recovered graph, the output
contains the cycle vertices, initial/alternate edge labels, matching
distance, and rank of the first successful alternate matching.

It also enumerates every subset of the alternating cycles in that particular
symmetric difference. Each subset defines a valid hybrid perfect matching
obtained by switching only those cycles. The script checks all anchored
orientations of these hybrid matchings and records the smallest successful
partial switch, minimizing the number of replaced matching edges. This is a
local minimum within the symmetric difference of the first successful
alternate matching; it is not a global minimum over every perfect matching
of the core.

Rerun the same all-matching command above. Inspect
`recovery_analysis.histograms` for the distribution of:
- matching distance and alternating cycle count;
- individual alternating cycle lengths;
- rank of the first successful alternate matching;
- minimum number of matching edges that need to be replaced in a successful
  partial cycle switch.

The `recovery_records` array retains each graph6 encoding, both matchings,
the alternating cycles, and a directly verified LD witness for the smallest
partial switch. These data are intended to reveal whether a bounded local
matching-switch lemma can explain all 160 repairs.


## Exhaustive one-cycle exchange neighbourhood for failed Case-C matchings

The script `case_c_one_cycle_exchange_audit.py` studies the 160 graphs whose first deterministic core perfect matching failed in the preceding all-matchings audit. It enumerates every simple alternating cycle relative to that stored initial matching, flips each cycle individually, and checks every anchored endpoint orientation directly in the original graph H.

The input is the aggregate JSON created by `case_c_terminal_clean_all_matchings.py`:

```bash
.venv/bin/python projects/001-locating-domination/experiments/case_c_one_cycle_exchange_audit.py \
  --input ~/graph-census-data/case-c-terminal-clean-all-matchings.json \
  > ~/graph-census-data/case-c-one-cycle-exchange.jsonl
```

Inspect the final aggregate:

```bash
tail -n 1 ~/graph-census-data/case-c-one-cycle-exchange.jsonl \
  | .venv/bin/python -m json.tool
```

Important fields include:
- `graphs_with_one_cycle_repair` and `graphs_without_one_cycle_repair`;
- `total_alternating_cycles_examined`;
- `successful_single_cycle_switches`;
- `shortest_successful_cycle_length_histogram`;
- `shortest_successful_matching_edges_replaced_histogram`;
- `successful_cycle_length_histogram`;
- the corresponding per-order summaries.

The cycle enumerator identifies undirected cycles modulo rotation and reversal, so each simple alternating cycle is checked once. A successful cycle switch replaces exactly the matching edges on that cycle with its nonmatching edges and yields another perfect matching.

A positive result establishes a one-cycle repair relative to the stored initial matching. A negative result rules out only that matching's one-cycle exchange neighbourhood; it does not rule out multi-cycle switches, other perfect matchings, or other locating-dominating constructions. Do not promote finite census evidence to an arbitrary-order theorem.


### Completed one-cycle exchange census through order 18

The one-cycle exchange audit was run on all 160 graphs whose first deterministic core perfect matching failed in the preceding all-matchings audit. For each graph, every simple alternating cycle relative to that stored initial matching was enumerated exactly once; each cycle was flipped by itself, and every anchored orientation of the resulting matching was checked directly in the original graph.

All **160 of 160** graphs have a successful one-cycle repair; none is left unrepaired. The audit examined 1,716 alternating cycles, of which 1,246 single-cycle switches had at least one terminal-clean anchored LD orientation. It checked 104,532 anchored orientations in total.

The shortest successful cycle-length distribution is:
- length 4: 9 graphs;
- length 6: 66 graphs;
- length 8: 70 graphs;
- length 10: 14 graphs;
- length 12: 1 graph.

Thus every tested repair replaces at most six matching edges, and 145 of 160 graphs have a repair replacing at most four matching edges (cycle length at most 8). The full aggregate, including per-order and all-successful-cycle histograms, is stored in `results/case-c-one-cycle-exchange-summary.json`.

These results concern the stored deterministic starting matching for the 160 initial failures in the order-10-through-18 census. They do not establish a one-cycle repair theorem for arbitrary starting perfect matchings or arbitrary graph order.


### Case-C all-starting-matchings / one-cycle audit

The new `case_c_all_starting_matchings_audit.py` experiment enumerates every core perfect matching in each of the 160 recovery graphs. It checks every anchored orientation directly in the original graph. For each matching that fails at baseline, it exhausts every simple alternating-cycle switch and checks every orientation of every switched matching; the search does not stop after finding a repair.

See [case-c-all-starting-matchings-audit.md](case-c-all-starting-matchings-audit.md) for the exact run commands, output interpretation, regression fixture, and scope limitations. The exceptional order-18 regression fixture has 13 core perfect matchings; its expected audit result is five baseline successes and eight one-cycle-repaired failures.


### Completed Case-C all-starting-matchings / one-cycle audit (13 December 2026)

The full audit processed all 160 recovery graphs from the preceding Case-C census and enumerated every core perfect matching in each graph. It enumerated 2,410 perfect matchings in total. Of these, 1,654 already admitted an anchored locating-dominating transversal of the original graph H; 756 failed at baseline.

For every one of those 756 baseline-failing matchings, the program enumerated every simple alternating cycle relative to that matching, flipped each cycle individually, and checked every anchored orientation directly in H. **All 756 failures were repaired by at least one single-cycle switch; zero baseline-failing matchings remained unrepaired.** Across the failing matchings, 7,519 alternating cycles were examined, 4,903 switches were successful, and 464,392 anchored orientations were checked after cycle switches. The baseline orientation checks totalled 147,520.

The shortest successful repair-cycle length histogram across the 756 failing matchings is:
- length 4: 116;
- length 6: 338;
- length 8: 240;
- length 10: 60;
- length 12: 2.

Thus the shortest repair in this finite sample always replaces at most six matching edges. The aggregate and per-order counts and histograms are stored in `results/case-c-all-starting-matchings-summary.json`; the full per-graph/per-matching JSONL remains at `~/graph-census-data/case-c-all-starting-matchings.jsonl` on the machine that ran the experiment.

The audit is exhaustive for every core perfect matching of the **160 recovery graphs**. It does not test all perfect matchings of the other 13,965 Case-C graphs whose first deterministic matching already worked, and it is not an arbitrary-order theorem. See `case-c-all-starting-matchings-audit.md` for the reproducer and full scope statement.


### Case-C terminal-obstruction and MUS audit (13 December 2026)

The new `case_c_terminal_obstruction_audit.py` reconstructs all terminal and alternating-4-cycle clauses from the exact matching-transversal criterion. It checked every anchored orientation for all 2,410 matchings against direct LD verification in H; the Boolean and direct predicates agreed in every case.

For the 756 baseline-failing matchings, it enumerated every inclusion-minimal unsatisfiable subset (MUS). The 756 failures split into three forms:

- **700 terminal-blocker cases:** the matching mates (a'=m(a)), (b'=m(b)) are adjacent, and their third neighbours (x,y) are matched to each other. The terminal clauses alone force both endpoints of (xy\in M).
- **45 terminal-rooted-square cases:** (a'b'\in E), but (xy\notin M). The terminal clauses force (x,y); one or both sides contain an alternating square whose C4 clause is the complement of those two terminal unit clauses. There are 24 a-side-only, 13 b-side-only and eight with both squares.
- **11 two-square cases:** (a'b'\notin E). The MUS contains two binary terminal clauses and two C4 clauses, which are all four sign patterns on the same two variables.

The MUS census is: 700 cores of size 2, 53 of size 3 and 11 of size 4. There are 748 failing matchings with one MUS and eight with two. Every MUS contains both terminal clauses; the C4 clauses alone are satisfiable in all 756 cases.

The input JSONL stores only the tied shortest successful switches. Among its 1,039 shortest-repair certificates, all touch the classified obstruction support. In the 700 terminal-blocker cases, every shortest repair switches at least one of (aa',bb',xy). In the 45 terminal-rooted-square cases, all shortest repairs meet a C4 clause vertex, and all 31 length-four repairs are exactly the obstructing square. The 17 certificates in the two-square class also meet a C4 clause vertex.

The aggregate and per-order results are stored in `results/case-c-terminal-obstruction-summary.json`; the full obstruction classification and scope caveats are in [case-c-terminal-obstruction-classification.md](case-c-terminal-obstruction-classification.md). These are finite observations on the 756 failing matchings among the 160 recovery graphs, not an arbitrary-order theorem.


### MUS-support exchange lemma

The proof note [case-c-mus-support-exchange-lemma.md](../proofs/case-c-mus-support-exchange-lemma.md)
proves a necessary condition for repairing an unsatisfiable matching:
a new matching must change at least one matching edge incident with an
anchor or with a raw vertex in the MUS clauses. The obstruction classifier
now checks the full matching-edge support against every stored shortest
repair and reports the exact support-edge switch patterns. This is a
necessary condition only; it does not assert that every cycle hitting the
support succeeds.


### Dual terminal-rooted-square obstruction regression

The regression fixture \`tests/test_case_c_adjacent_anchor_mate_counterexample.py\`
records a 14-vertex Case-C graph in which the anchor mates are adjacent and
the two terminal clauses are compatible, but two terminal-rooted alternating
squares jointly force opposite endpoints of a third matching edge. The
corresponding four-clause MUS is a counterexample to the proposed
single-square adjacent-anchor-mate lemma.

The example is a fixed-matching obstruction, not a graph-level counterexample:
nine of the core's ten perfect matchings admit a terminal-clean anchored
locating-dominating transversal. The displayed failed matching is
repaired by flipping the other alternating 4-cycle `2-10-7-11-2`, with
unique witness `{0,1,2,3,4,11}`; this switch changes one edge in the MUS support. See
\`../proofs/case-c-adjacent-anchor-mate-obstruction-counterexample.md\`
for the graph6 encoding, matching, exact clauses, direct checks and scope.


## Generic all-perfect-matchings MUS census

The original \`case_c_terminal_obstruction_audit.py\` recognises only the three
obstruction forms found in its initial 756-failure sample. It is therefore
not suitable for discovering new MUS structures. The generic
\`case_c_all_matchings_mus_audit.py\` makes no obstruction-class assumptions.

For every Case-C graph in the input graph6 stream, it:

- enumerates every perfect matching of the core \(K=H-\{s,t\}\);
- checks every anchored orientation against both the exact terminal/C4
  formula and direct locating-domination in the original graph;
- enumerates every inclusion-minimal unsatisfiable clause subfamily;
- records the raw clause vertices, literal forms, MUS composition, and
  matching-edge support of each MUS;
- records terminal-clause satisfiability and which C4 clauses reject each
  terminal-feasible assignment.

Start with the complete order-14 stream:

\`\`\`bash
.venv/bin/python \\
  projects/001-locating-domination/experiments/case_c_all_matchings_mus_audit.py \\
  --files ~/graph-census-data/two-terminal-14.g6 \\
  > ~/graph-census-data/case-c-all-matchings-mus-order14.jsonl
\`\`\`

Inspect the summary record:

\`\`\`bash
tail -n 1 ~/graph-census-data/case-c-all-matchings-mus-order14.jsonl \\
  | .venv/bin/python -m json.tool
\`\`\`

The summary must report \`complete_case_c_input_processed: true\` and
122 Case-C graphs for a complete order-14 run. The output is JSONL: one
record per graph followed by one aggregate summary. Use the per-graph records
to identify every baseline-failing matching, and inspect the \`muses\` array
for the exact MUSes and their support edges.

For a quick smoke test, add \`--limit-graphs 2\`. Do not use the old
three-class obstruction classifier as a post-processing step for this
generic census: that classifier deliberately asserts the three forms from
its original finite sample and rejects newly discovered forms.

**MUS enumeration limit:** the current exact inclusion-minimal-core enumerator
requires at most 20 clauses in a fixed-matching formula. If a formula exceeds
that cap, the script stops with an explicit error rather than silently
truncating the MUS list. Record the maximum clause count in the aggregate
summary. This experiment is finite-order evidence, not an arbitrary-order
classification theorem.


### Case-C MUS implication-path audit

The separate \`case_c_mus_implication_path_audit.py\` experiment analyses the
MUS records emitted by \`case_c_all_matchings_mus_audit.py\`. It constructs
the standard 2-SAT implication graph from every binary C4 clause and searches
both directions between the terminal unit literals and the complements of
the opposite terminal literals.

The audit does not assume the implication-path conjecture or cap the path
length. It reports nonbinary C4 clauses, missing paths, and paths that fail
to use every C4 clause in a MUS. Each certificate preserves the literals,
directed implications, C4 clause IDs, matching, and graph6 record.

See [case-c-mus-implication-path-audit.md](case-c-mus-implication-path-audit.md)
for the Boolean convention, output schema, scope, and regression coverage.

Run on the order-14 and order-16 all-matchings MUS JSONL outputs:

\`\`\`bash
.venv/bin/python \\
  projects/001-locating-domination/experiments/case_c_mus_implication_path_audit.py \\
  --files \\
  ~/graph-census-data/case-c-all-matchings-mus-order14.jsonl \\
  ~/graph-census-data/case-c-all-matchings-mus-order16.jsonl \\
  > ~/graph-census-data/case-c-mus-implication-path-orders14-16.jsonl
\`\`\`

Inspect the aggregate summary with:

\`\`\`bash
tail -n 1 ~/graph-census-data/case-c-mus-implication-path-orders14-16.jsonl \\
  | .venv/bin/python -m json.tool
\`\`\`

The finite order-14 and order-16 samples previously showed 295 failing
matchings in total, with 251 terminal-only MUSes, 36 one-C4 MUSes and eight
two-C4 MUSes. A separate implication-graph check found a complete path
certificate for every one of the 255 order-16 MUSes. These are finite
observations, not an arbitrary-order theorem; the new audit is intended to
make the check reproducible and to expose future counterexamples.


#### Completed order-14 and order-16 implication-path audit (14 December 2026)

The new implication-path audit was run on the complete order-14 and order-16
all-matchings MUS JSONL files. Both files were processed completely. It
analysed 295 MUSes and found 295 valid implication-path certificates, with
zero anomalies.

| C4 clauses in the MUS | Path length | MUS count |
|---:|---:|---:|
| 0 | 0 | 251 |
| 1 | 1 | 36 |
| 2 | 2 | 8 |
| **Total** | | **295** |

All C4 clauses in these MUSes were binary, and each selected path used every
C4 clause exactly once. The tracked aggregate is
`results/case-c-mus-implication-path-summary-orders14-16.json`.
The user's full Project 001 test run passed all 40 tests.

This completes the finite implication-path audit for orders 14 and 16. It is
not an arbitrary-order proof. The implementation deliberately supports longer
paths and reports anomalies instead of treating the observed maximum length
of two as a theorem.


### Full 2-SAT contradiction-cycle audit for Case-C MUSes

The terminal-unit implication-path audit covers the common order-14/order-16
pattern, but it is not general enough for every observed Case-C obstruction.
The existing nonadjacent-anchor-mate Type-III regression fixture has two
binary terminal clauses and two binary C4 clauses. Its four clauses are all
four sign patterns on two variables, so the terminal clauses are not units.

The separate script
\`case_c_mus_2sat_certificate_audit.py\` handles the full 2-SAT setting.
It converts every unit clause \`l\` to the implication \`not-l -> l\`, and
every binary clause \`l1 OR l2\` to the standard two implications. It then
searches for a variable x with paths \`x -> not-x\` and \`not-x -> x\`.
The union of the clause IDs on these paths must cover every clause in the
MUS. Nonbinary clauses and incomplete certificates are reported.

See [case-c-2sat-mus-implication-certificate.md](../proofs/case-c-2sat-mus-implication-certificate.md)
for the proof of the general minimal-unsatisfiable-2-SAT path-pair lemma,
the Type-III counterexample to the terminal-unit-only formulation, and the
revised Case-C binary-MUS conjecture.

Run this audit on the complete order-14 and order-16 all-matchings MUS files:

\`\`\`bash
.venv/bin/python \\
  projects/001-locating-domination/experiments/case_c_mus_2sat_certificate_audit.py \\
  --files \\
  ~/graph-census-data/case-c-all-matchings-mus-order14.jsonl \\
  ~/graph-census-data/case-c-all-matchings-mus-order16.jsonl \\
  > ~/graph-census-data/case-c-mus-2sat-certificates-orders14-16.jsonl
\`\`\`

Inspect the final aggregate:

\`\`\`bash
tail -n 1 ~/graph-census-data/case-c-mus-2sat-certificates-orders14-16.jsonl \\
  | .venv/bin/python -m json.tool
\`\`\`

The Type-III graph and matching are tested directly in
\`tests/test_case_c_mus_2sat_certificate_audit.py\`. This matters because
the terminal-unit path pattern is only a special case of a general
contradictory strongly connected component. The new audit accepts binary
terminal clauses and does not assume that either terminal clause is a unit.


The reader accepts both the newer graph-level generic MUS records and the
older graph-level terminal-obstruction classifier records. To audit the
earlier 160-recovery-graph sample, first regenerate its clause-indexed MUS
output:

\`\`\`bash
.venv/bin/python \\
  projects/001-locating-domination/experiments/case_c_terminal_obstruction_audit.py \\
  --input ~/graph-census-data/case-c-all-starting-matchings.jsonl \\
  > ~/graph-census-data/case-c-terminal-obstruction.jsonl
\`\`\`

Then audit all recorded MUSes:

\`\`\`bash
.venv/bin/python \\
  projects/001-locating-domination/experiments/case_c_mus_2sat_certificate_audit.py \\
  --files ~/graph-census-data/case-c-terminal-obstruction.jsonl \\
  > ~/graph-census-data/case-c-mus-2sat-certificates-160-recovery-graphs.jsonl

tail -n 1 ~/graph-census-data/case-c-mus-2sat-certificates-160-recovery-graphs.jsonl \\
  | .venv/bin/python -m json.tool
\`\`\`

The earlier obstruction audit enumerated 764 MUSes across 756 failing
matchings (eight failures have two MUSes). The full 2-SAT audit should test
whether all 764 are 2-CNF and whether their contradictory path pairs cover
every clause. It includes the nonadjacent-anchor-mate Type-III cores, where
both terminal clauses are binary rather than units.


#### Completed full 2-SAT audits of the order-14/16 census and legacy recovery sample

The full-MUS 2-SAT auditor was run on the complete generic all-matchings
MUS files for orders 14 and 16:

- 295 MUSes analysed, all 295 with complete contradictory path-pair
  certificates.
- Every MUS clause has width one or two.
- Clause-width incidences: 590 unit, 52 binary.
- Total selected path-pair implication-edge counts: 2:251, 4:36, 6:8.
- No nonbinary clauses, missing SCC contradiction pairs, incomplete clause
  coverage or other anomalies.

The auditor was also run on the legacy terminal-obstruction output for the
160 recovery graphs:

- 764 MUSes analysed across 756 failing matchings among 2,410 perfect
  matchings.
- All 764 have complete contradictory path-pair certificates and only
  unit/binary clauses.
- Clause-width incidences: 1,506 unit, 97 binary.
- Total selected path-pair implication-edge counts: 2:700, 4:64.
- No anomalies.

The two data collections overlap and must not be added as independent
samples. The tracked machine-readable summary is
\`results/case-c-mus-2sat-certificate-summary.json\`. The user's full
Project 001 test run passed 49 tests, and GitHub Actions Research checks
run 247 passed.

These are exhaustive checks of the MUS records in the two stated input
collections. They support but do not prove the Case-C binary-MUS conjecture
for arbitrary order. The complete all-perfect-matchings census at order 18
has not yet been run.

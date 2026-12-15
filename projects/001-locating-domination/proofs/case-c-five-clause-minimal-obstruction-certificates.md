# Minimal local-obstruction certificates for five-clause Case-C MUSes

## 1. Purpose

The full abstract Boolean enumeration contains 212 canonical five-clause MUS classes:

- 12 classes with five C4 clauses and no terminal clause;
- 84 classes with one terminal clause and four C4 clauses;
- 116 classes with both terminal clauses and three C4 clauses.

The no-terminal classes do not specify whether the anchor mates `A=m(a)` and `B=m(b)` are adjacent. The local-geometry audit therefore splits those 12 classes into two branches, giving 224 local instances.

The previous experiment found no joint local square footprint for any of these 224 instances. This experiment extracts *minimal certificates* explaining the exclusions.

## 2. Meaning of a minimal obstruction core

Fix one abstract MUS class and its composition. Its terminal-neighbourhood incidences (when present) and the anchor-mate adjacency choice are held fixed as base constraints. The remaining constraints are its C4 clauses.

A subset `S` of the C4 clauses is a **local obstruction core** if no joint choice of raw alternating-square footprints for the clauses in `S` is compatible with:

- one fixed matching;
- four distinct raw vertices for each square clause;
- the required alternating cycle edges and third-neighbour incidences;
- nonmatching degree capacities (one at `a,b`, two at other core vertices);
- matching-edge and forbidden-anchor-edge consistency; and
- triangle-freeness of the forced-edge subgraph.

The core is **inclusion-minimal** if deleting any one of its C4 clauses makes the selected constraints locally feasible. The terminal base constraints are not deleted when testing minimality.

This is a local-footprint notion of minimality. The feasible witnesses after deletion are partial edge footprints, not necessarily complete Case-C graphs.

## 3. Certificate construction

For every class/branch, the program:

1. Independently rechecks the source formula as a five-clause Boolean MUS.
2. Enumerates subsets of its C4 clauses in increasing cardinality.
3. Uses monotonicity of infeasibility to skip supersets of already found minimal cores.
4. For every minimal core, records the complete search tree over the deduplicated per-clause square-footprint domains.
5. Records the exact reason and witness for each rejected branch: overloaded nonmatching-degree vertices, or a forced triangle.
6. Records a feasible partial footprint after deleting each core clause.
7. Replays the domain lists and exhaustive search trees and independently checks every deletion witness before writing the certificate.

The JSON stores each square-clause footprint domain once per class. Decision-tree branches refer to a domain option by integer ID, keeping the file smaller without dropping the raw vertices, outside pair, third neighbours, or forced edges from the domain records.

## 4. Results

The complete full-composition input was processed: 212 abstract classes and 224 local instances.

| Measure | Result |
|---|---:|
| Local instances | 224 |
| Abstract classes | 212 |
| Inclusion-minimal local obstruction cores | 723 |
| Cores with 1 C4 clause | 291 |
| Cores with 2 C4 clauses | 173 |
| Cores with 3 C4 clauses | 259 |
| Cores with 4 or 5 C4 clauses | 0 |
| Degree-capacity-only obstruction trees | 638 |
| Trees using both degree and triangle rejection branches | 85 |
| Triangle-only obstruction trees | 0 |
| Empty single-square footprint domains | 0 |
| Search nodes across stored core trees | 4,643 |

All 212 source classes were rechecked as Boolean MUSes. All 224 local instances have at least one minimal obstruction core. All per-clause footprint domains, exhaustive search trees, and minimality deletion witnesses replay-verified successfully.

### Composition breakdown

| Local composition | Instances | Minimal cores by size and obstruction type |
|---|---:|---|
| No terminals, `A-B` adjacent | 12 | 99 size-3, all degree-capacity-only |
| No terminals, `A-B` nonadjacent | 12 | 103 size-3 degree-only; 14 size-3 mixed degree/triangle |
| One terminal, adjacent anchors | 54 | 115 size-2 degree-only; 30 size-2 mixed; 6 size-3 degree-only; 26 size-3 mixed |
| One terminal, nonadjacent anchors | 30 | 65 size-1 degree-only; 10 size-3 mixed |
| Two terminals, adjacent anchors | 44 | 73 size-1 degree-only; 22 size-2 degree-only |
| Two terminals, nonadjacent anchors | 72 | 153 size-1 degree-only; 2 size-2 degree-only; 4 size-2 mixed; 1 size-3 mixed |

The size histogram and composition totals count obstruction cores, not distinct abstract MUS classes or distinct graph isomorphism types. A class can have several different minimal obstruction cores.

## 5. Interpretation

The main structural observation is that **every one of the 224 local instances has an obstruction core involving at most three C4 clauses**, even though an abstract five-clause formula can contain up to five C4 clauses.

Of the 723 minimal cores, 638 are already excluded by nonmatching degree capacity alone. The remaining 85 have exhaustive trees in which both degree-capacity and triangle-freeness rejections are needed. None is rejected solely by triangle-freeness, and none depends on an individual C4 clause having an empty footprint domain.

This suggests a proof strategy: classify the small recurring patterns of degree overload produced by one, two, or three alternating squares, then isolate the relatively small mixed degree/triangle cases. The certificate JSON retains the actual overloaded vertices and incident edges, and the actual triangle vertices, so those cases can be grouped into candidate lemmas.

## 6. Scope and limitations

These certificates are exhaustive only for the relaxed local-footprint model implemented in `case_c_five_clause_all_compositions_local_geometry_audit.py`. The current model does not complete every core vertex degree, establish global connectivity, or check global twin-freeness beyond the local distinct-third-neighbour consequence used in the model. It is not a Lean/Isabelle proof or an independently implemented verifier.

The raw-clause-to-square correspondence and terminal-neighbourhood translation remain mathematical proof obligations. The certificates make the finite local search auditable and preserve explicit branch failures, but a human proof must still justify that every Case-C square produces exactly one of the enumerated footprints.

Consequently, the experiment does **not** yet prove that five-clause MUSes are impossible in every Case-C graph, and it does not prove that every MUS has at most four clauses. MUSes of size six or greater remain outside the classification.

## 7. Reproduction

From the repository root:

```bash
.venv/bin/python projects/001-locating-domination/experiments/case_c_five_clause_obstruction_certificates.py \
  --input-json ~/graph-census-data/case-c-five-clause-full-composition-search.json \
  --output-json ~/graph-census-data/case-c-five-clause-obstruction-certificates.json \
  --report ~/graph-census-data/case-c-five-clause-obstruction-certificates.txt
```

The program requires the complete full-composition JSON and checks that it contains exactly 212 abstract classes and 224 local instances.

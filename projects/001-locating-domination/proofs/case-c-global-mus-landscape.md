# Global MUS landscape of the Case-C matching-transversal formula

## Purpose

This experiment aggregates the graph-level JSONL outputs already produced by `case_c_all_matchings_mus_audit.py`. It does **not** rerun the graph census, enumerate new perfect matchings, or reconstruct every fixed-matching formula from scratch.

A MUS occurrence is counted once for each inclusion-minimal unsatisfiable clause subset in one particular Case-C graph and one particular core perfect matching. The same abstract Boolean pattern may occur in multiple graph/matching records. Boolean variable indices are local to a matching and are never compared between matching records.

## Input and independent checks

For every graph-level record, the program reads every matching result and every stored MUS. It checks the matching count against the graph record, and for each MUS independently verifies:

1. the stored size equals the number of clauses;
2. clause identifiers are present and distinct;
3. literals are well formed, use valid matching-local variable indices, and do not repeat a variable within a clause;
4. the conjunction is unsatisfiable;
5. deleting any one clause makes it satisfiable.

At file level, the graph count, matching count, MUS occurrence count, baseline failure count, MUS-size histogram, and clause-composition histogram are reconciled against the summary record. A file is marked complete only if all of these checks and the original complete-input marker agree.

## Reported profiles

The JSON and text report include:

- graph, matching, baseline-failure, and MUS-occurrence counts;
- MUS size histogram and clause-composition histogram;
- composition by MUS size and by graph order;
- anchor-mate adjacency by composition;
- number of Boolean variables used and raw matching-edge support size;
- clause-width histograms by clause type;
- number of C4 clauses in each MUS;
- pairwise intersections of C4 cycle vertex sets, including disjoint squares and squares sharing one matching edge;
- number of MUSes per failing matching;
- bounded graph6/matching/clause witnesses for every size and composition;
- all independent validation errors and file-completeness results.

## Interpretation limits

All MUS and composition counts are occurrence-level unless they explicitly refer to graphs or graph/matching pairs. These counts do not claim that different occurrences are non-isomorphic. The program does not claim that an unobserved composition is impossible at arbitrary order. The census remains finite, and even a complete finite profile is evidence rather than an arbitrary-order classification theorem.

The experiment is designed to identify the smallest unexplained MUS size/composition families and provide concrete graph6 witnesses for subsequent structural arguments.

## Run

```bash
.venv/bin/python \
  projects/001-locating-domination/experiments/case_c_global_mus_landscape.py \
  --files \
  ~/graph-census-data/case-c-all-matchings-mus-order14.jsonl \
  ~/graph-census-data/case-c-all-matchings-mus-order16.jsonl \
  ~/graph-census-data/case-c-all-matchings-mus-order18.jsonl \
  --output-json \
  ~/graph-census-data/case-c-global-mus-landscape.json \
  --report \
  ~/graph-census-data/case-c-global-mus-landscape.txt
```

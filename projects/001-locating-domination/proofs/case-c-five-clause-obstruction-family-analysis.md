# Second-level structural families of five-clause local obstructions

## Purpose

The first pattern analysis reported 118 composite signatures. Those signatures
include procedural and fine-grained fields such as branch-depth histograms,
footprint-domain sizes, and event multiplicities. These are useful audit data,
but can split geometrically similar obstructions into separate groups.

This second-level analysis creates two coarser levels:

1. **Detailed mechanism families** retain the exact role-based degree and
   triangle witness templates, but forget event multiplicity, search depth,
   footprint-domain sizes, clause widths, free variable indices, and signs.
2. **Coarse mechanism schemas** retain only the overloaded vertex roles and
   triangle role shapes, along with core size, root kind, and obstruction kind.

These groups are descriptive proof candidates, not proven lemmas.

## Reproduction

```bash
.venv/bin/python \
  projects/001-locating-domination/experiments/case_c_five_clause_obstruction_family_analysis.py \
  --input-json ~/graph-census-data/case-c-five-clause-obstruction-certificates.json \
  --output-json ~/graph-census-data/case-c-five-clause-obstruction-family-analysis.json \
  --report ~/graph-census-data/case-c-five-clause-obstruction-family-analysis.txt
```

## Results from the current complete certificate file

Using the 723 minimal local-obstruction cores, this coarsening gives:

- 76 detailed mechanism families;
- 12 coarse mechanism schemas.

The 12 schemas aggregate by core size, joint-vs-single-square origin,
obstruction kind, overloaded vertex roles, and triangle role shapes. A schema
may combine cores from different terminal compositions; the report retains a
composition breakdown and representative examples for that reason.

The coarse role histogram is a schema-level description, not a literal graph
count. It deliberately forgets which specific free matching pair or endpoint
was involved.

## Logical scope

The source certificates verify exhaustive search in the relaxed local
footprint model. This analysis only reorganizes those verified records. It does
not prove that the schemas are universal graph lemmas, nor does it close the
gap between the local raw-square model and all Case-C graphs. Each proposed
lemma still requires a separate proof from the exact matching-transversal
criterion and Case-C graph hypotheses.

# Two-terminal nonadjacent multi-square obstruction audit

## Purpose

This audit targets the seven inclusion-minimal local obstruction cores of size
at least two in the two-terminal, nonadjacent-anchor branch of the complete
five-clause certificate census. The earlier saturated-anchor raw-square
isolation lemma accounts for the 153 singleton-square cores in this branch.

The seven remaining cores comprise six two-square cores and one three-square
core. The audit does not assume that their obstructions are degree-only: it
checks nonmatching-degree overloads and triangle witnesses independently for
every product of individually admissible square footprints.

## Method

For each source core the program:

1. Rechecks the source formula as a Boolean five-clause MUS.
2. Reconstructs and compares every stored square-footprint domain.
3. Replays the exhaustive infeasibility tree.
4. Verifies the feasible partial-footprint witness obtained by deleting each
   square clause, establishing inclusion-minimality in the local model.
5. Applies the two fixed nonadjacent terminal neighbourhoods and enumerates
   every square footprint that is individually admissible with that base.
6. Enumerates the full Cartesian product of those domains and records degree
   overloads, triangles, the clause indices contributing to each conflict,
   and the resulting canonical clause template.

The canonical signature retains the two binary terminal clauses in their
ordered roles (`T_a` first, `T_b` second). The clauses may share zero, one, or
two Boolean variables, so the canonicalizer does not presume that each terminal
clause is a unit or that the two clauses determine one variable apiece. It
quotients by arbitrary renaming and independent sign flips of the variables
that occur in the selected subformula, and by square-clause order.

## Expected source-census scope

The complete certificate census contains 72 two-terminal nonadjacent local
instances and 160 minimal obstruction cores in this branch:

- 153 singleton-square cores (covered by the existing isolation lemma);
- 6 two-square cores, of which 2 source trees are degree-capacity-only and 4
  are mixed degree/triangle;
- 1 three-square core, with a mixed degree/triangle source tree.

The script asserts these source counts when run in complete mode. It computes,
rather than presupposes, the number of admissible footprint products, their
conflict histogram, and the number of canonical multi-square templates. The
canonical signature always includes both ordered binary terminal clauses,
followed by the selected C4 clauses in canonical unordered order.

## Reproduced audit results

Running the complete audit against the supplied 212-class / 224-instance /
723-core certificate census produced:

- 72 two-terminal nonadjacent local instances and 160 branch cores: 153 singleton,
  six two-square, and one three-square.
- All seven target cores passed independent source-MUS validation, exhaustive
  search-tree replay, footprint-domain reconstruction, and deletion-witness replay.
- The seven selected cores produced seven distinct role-preserving canonical
  templates. Six have square-clause width pattern `3+3`; the three-square core
  has pattern `2+3+3`.
- Each selected square has exactly two individually base-admissible footprints.
  This gives 32 full products in total: 24 are mixed degree/triangle conflicts
  and eight are degree-capacity-only. There are no triangle-only or locally valid
  products. In particular, every one of the 32 products has a degree-capacity
  violation.

The source certificate tree's `obstruction_kind` and the full-product profile
are intentionally separate measurements. The former records the local search
tree's obstruction classification; the latter recomputes degree overloads and
triangles independently on every complete footprint product. For example, a
source tree labelled `degree_capacity_only` can have full products in which a
triangle is also present.

## Reproduction

From the repository root:

```bash
.venv/bin/python \
  projects/001-locating-domination/experiments/case_c_two_terminal_nonadjacent_multi_square_audit.py \
  --input-json ~/graph-census-data/case-c-five-clause-obstruction-certificates.json \
  --output-json ~/graph-census-data/case-c-two-terminal-nonadjacent-multi-square-audit.json \
  --report ~/graph-census-data/case-c-two-terminal-nonadjacent-multi-square-audit.txt
```

## Logical scope

The output is an exhaustive finite analysis of the seven stored cores in the
relaxed local-footprint model. Canonical templates and repeated conflict
patterns are proof candidates, not universal graph-theoretic lemmas. Any
arbitrary-order conclusion still requires a proof that the exact retained
C4 clauses correspond to the enumerated alternating-square footprints, with
the terminal-neighbourhood and matching constraints encoded correctly. The
audit is not a full graph-realizability proof and says nothing about MUSes of
six or more clauses.

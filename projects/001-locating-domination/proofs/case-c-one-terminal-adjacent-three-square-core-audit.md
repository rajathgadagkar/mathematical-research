# One-terminal adjacent: three-square obstruction audit

## Purpose

The one-terminal adjacent branch of the five-clause certificate census has 54
local instances and 177 inclusion-minimal local obstruction cores. Earlier
work analysed its 145 two-square cores, leaving 32 three-square cores.

This audit isolates those 32 cores and enumerates every product of three
per-clause footprint choices that is individually compatible with the fixed
terminal base. It records degree overloads and triangles simultaneously rather
than relying on the order in which the original search tree pruned a branch.

## Fixed base

For the one-terminal adjacent composition, the terminal constraints fix

\[
AB,\quad Ar,
\]

where \(r\) is the selected endpoint in the terminal unit clause. The matching
edges are fixed, and the nonmatching capacities are one at the degree-two
vertices \(a,b\), and two at the cubic core vertices.

Each C4 clause has a finite domain of raw alternating-square footprints. We
first retain only those options which, together with the terminal base, satisfy
matching consistency, forbidden-edge constraints, nonmatching degree caps and
triangle-freeness. We then take the Cartesian product of the three retained
domains for each three-square core.

## What the audit verifies

For each of the 32 cores the script:

1. rechecks the source five-clause formula as a Boolean MUS;
2. reconstructs and verifies the complete footprint domains;
3. replays the exhaustive three-square obstruction tree;
4. independently verifies all three deletion witnesses;
5. enumerates every triple of individually terminal-base-admissible square
   footprints;
6. records all overloaded vertices, all triangles, and which square clauses
   contribute edges to each overloaded vertex; and
7. canonicalizes the three-clause Boolean template while fixing the terminal
   variable and allowing permutation/complementation of the remaining matching
   variables.

The canonical template analysis is a finite reduction of the observed census.
The script deliberately stores the complete per-core counts and representative
conflict witnesses so a proposed structural lemma can be checked against the
actual footprint data.

## Important distinction in conflict labels

The original obstruction certificate labels a core `mixed_degree_and_triangle`
when its exhaustive search tree uses both kinds of rejection across its branches.
That does not imply every complete product of individually base-admissible
footprints needs triangle-freeness.

This audit evaluates degree capacity and triangle-freeness on every complete
product, without short-circuiting. Thus it distinguishes:

- `degree_capacity_only`: degree overload, no triangle;
- `triangle_only`: triangle, no degree overload;
- `mixed_degree_and_triangle`: both happen in that same full product; and
- `locally_valid`: neither obstruction (which would contradict the claimed
  local obstruction core and causes the audit to fail).

The aggregate may therefore clarify, or differ from, the original certificate
tree's obstruction-kind histogram.

## Scope

This is a finite audit of the 32 three-square cores in the complete abstract
five-clause certificate census. It is not a universal theorem for arbitrary
Case-C graphs. To turn any repeated conflict pattern into a graph-theoretic
lemma, one must prove the exact raw-clause-to-alternating-square correspondence
and the terminal-neighbourhood translation, then prove that the proposed
degree/triangle argument covers every footprint option in the pattern.

No claim is made about the 259 three-square cores in other compositions or
about MUSes with six or more clauses.

## Reproduction

From the repository root:

```bash
.venv/bin/python \\
  projects/001-locating-domination/experiments/case_c_one_terminal_adjacent_three_square_core_audit.py \\
  --input-json ~/graph-census-data/case-c-five-clause-obstruction-certificates.json \\
  --output-json ~/graph-census-data/case-c-one-terminal-adjacent-three-square-core-audit.json \\
  --report ~/graph-census-data/case-c-one-terminal-adjacent-three-square-core-audit.txt
```

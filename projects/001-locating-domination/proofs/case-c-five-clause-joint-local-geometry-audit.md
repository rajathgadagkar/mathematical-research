# Joint local-geometry audit of five-clause Case-C MUS candidates

## Status and question

The exhaustive abstract search found 96 five-clause MUS classes in the two
compositions omitted by the earlier both-terminal search:

- 12 classes with five C4 clauses and no terminal clause;
- 84 classes with one terminal clause and four C4 clauses.

This experiment asks whether the C4 clauses of any one of these abstract MUSes
can be realized **jointly**, using one fixed matching and one consistent set
of graph vertices, while satisfying necessary local Case-C graph conditions.

The result is a finite, exhaustive local-compatibility audit. It is not a
construction or full graph-realizability test, and it does not classify the
116 abstract classes containing both terminal clauses.

## Encoding

Write the anchors as `a,b` and their matching mates as `A=m(a), B=m(b)`.
For each Boolean variable `i`, use two vertex tokens `v_i+` and `v_i-` for
the endpoints of its free matching edge. The literal `(i,true)` corresponds
to `v_i+`, and `(i,false)` to `v_i-`. The matching is therefore fixed
consistently across all clauses:

\[
M=\{aA,bB\}\cup\{v_i^+v_i^-:0\le i<n\}.
\]

A retained C4 clause comes from an alternating square with outside pair
`x,y` and distinct third neighbours `p_x,p_y`. Its four raw vertices are

\[
\{x,y,p_x,p_y\}.
\]

They are distinct: the third neighbours are outside the square, and equality
of the third neighbours would make `x,y` false twins. A selected anchor `a`
or `b` cannot occur in a retained raw clause, since it would make the clause
true automatically. The only fixed-false vertices are `A,B`. Consequently,
if the simplified C4 clause has width `w`, its raw four-set consists of its
`w` free literal endpoints together with exactly `4-w` members of `{A,B}`.
The audit enumerates every such padding:

- width 2: add both `A,B`;
- width 3: add either `A` or `B`;
- width 4: add neither.

For each padded raw four-set, it enumerates every choice of two vertices as
the outside pair and both assignments of the remaining two vertices as the
outside pair's third neighbours. This is
\(\binom{4}{2}\cdot 2=12\) role assignments per padded raw set. The matching
mates of the selected outside vertices are then determined, not guessed.

For an outside pair `x,y`, the alternating square requires the two matching
edges `x m(x), y m(y)` and the two cross edges

\[
 m(x)y,\qquad m(y)x.
\]

The outside vertices also require the third-neighbour edges

\[
 xp_x,\qquad yp_y.
\]

Thus each square option contributes four forced nonmatching edges. Different
clauses are allowed to share edges. A backtracking search chooses one option
for every C4 clause and tests the *union* of all forced edges, so individually
possible squares are not mistakenly treated as jointly realizable.

## Necessary graph filters

Every vertex is already incident with its matching edge. In the core
\(K=H-\{s,t\}\), the anchors `a,b` have degree 2 and every other vertex has
degree 3. Hence the number of additional nonmatching edges incident with an
anchor is at most 1, and for every other core vertex it is at most 2. The
search checks these capacities after every choice.

The search also checks that the forced subgraph, together with the matching,
is triangle-free. Any triangle among forced edges would persist in every
completion and contradict the Case-C hypotheses.

### Terminal clause present

The one-terminal formula is represented by `T_a`.

- If `AB` is an edge, `T_a` is a unit: the raw neighbourhood of `A` other
  than `a` is `{B,r}`. The audit forces `AB` and `Ar`.
- If `AB` is not an edge, `T_a` is binary: the two other neighbours of `A`
  are its two free literal endpoints `r_1,r_2`. The audit forces `Ar_1`
  and `Ar_2`, and forbids `AB`.

The omitted `T_b` neighbourhood is not constrained. This deliberately relaxes
the graph problem: any exclusion obtained without imposing those additional
edges remains a valid necessary-condition exclusion.

### No terminal clause in the MUS

The no-terminal Boolean classes do not specify whether `AB` is an edge. The
audit therefore runs every class twice: once with `AB` forced present and
once with `AB` forbidden. It does not constrain either omitted terminal
neighbourhood. This is again a relaxation of full Case-C realizability.

## Exhaustive search and validation

For every abstract class, the program first independently rechecks that the
source formula is a five-clause minimally unsatisfiable formula. It then
enumerates all padded raw sets, all outside-pair choices, both third-neighbour
assignments, and all joint combinations of C4 options. The recursive search
ends only after every combination has either been rejected by a degree
capacity or triangle constraint, or a joint footprint has been found. A search
node limit is reported as `search_limit_reached`, never silently converted to
an exclusion.

The test suite includes positive controls reproducing the local two-square
geometry of the established Type III-A and Type III-B examples. Both are
accepted by the square-footprint generator. It also checks the anchor degree
caps, triangle detection, raw-set padding, source MUS rechecking, and explicit
search-limit handling.

## Results

The run on the complete abstract-class JSON found:

| Composition / anchor-mate case | Abstract classes | Local audit runs | Locally excluded |
|---|---:|---:|---:|
| No terminal, `AB` absent | 12 | 12 | 12 |
| No terminal, `AB` present | 12 | 12 | 12 |
| One terminal, `AB` present | 54 | 54 | 54 |
| One terminal, `AB` absent | 30 | 30 | 30 |
| **Total** | **96** | **108** | **108** |

All 108 source formulas were independently rechecked as MUSes. All 108 local
searches exhausted their search trees without hitting the node limit. Across
the runs, the search visited 588 recursive nodes (maximum 13 for one class).
It pruned 6,412 candidate branches for exceeding a nonmatching degree capacity
and 60 for creating a triangle. These are branch-pruning events, not counts of
unique graph edges or unique abstract classes.

**No class in the no-terminal or one-terminal compositions has a joint local
square footprint satisfying these necessary conditions.**

## Interpretation

The result is stronger than checking whether each C4 clause can occur
individually: every clause is considered in a single globally consistent
matching model, and all forced incidences are checked together.

The exclusion is sound for the encoded local model because every actual
Case-C realization must induce one of the enumerated raw-set, outside-pair,
and third-neighbour choices; its forced edges must respect the same degree
capacities and triangle-freeness. The search is an exhaustive finite check of
those choices for the 96 enumerated abstract classes.

However, the converse is not claimed. A locally feasible footprint would only
be a partial subgraph and would still need a connected, twin-free, exact-degree
Case-C completion. This experiment found no such survivors in its target
compositions, so no completion was attempted.

The following are **not** established by this experiment:

1. the exclusion of the 116 abstract five-clause classes containing both
   terminal clauses;
2. a universal theorem excluding all five-clause MUSes;
3. a bound on MUS sizes six or greater;
4. a machine-checked formal proof in a proof assistant.

The immediate next step is to run the same joint-footprint analysis on the
116 both-terminal classes. If those are also excluded, the complete abstract
five-clause landscape will have been checked against these local graph
constraints, though the general four-clause MUS bound will still require an
argument for arbitrary MUS size.

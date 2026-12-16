# Two-square obstruction templates in the one-terminal adjacent branch

## 1. Scope

This note studies the 145 inclusion-minimal two-square local-obstruction cores in the `one_terminal_adjacent` part of the complete five-clause abstract-MUS certificate census.

The branch contains 54 canonical abstract classes and 177 minimal local-obstruction cores in total:

- 145 cores with two C4 clauses;
- 32 cores with three C4 clauses.

Only the 145 two-square cores are treated here. The 32 three-square cores remain open for later analysis.

The audit reads the complete certificate JSON. For every source pair core it independently rechecks the five-clause Boolean MUS, reconstructs the exact square-footprint domains, replays the exhaustive obstruction tree, and verifies both minimality deletion witnesses.

## 2. Terminal base and notation

Let the unique terminal clause be the unit literal selecting one endpoint `r` of a matching edge `rz`. Write `A=m(a)` for the mate of the terminal anchor `a`, and let `B=m(b)` be the other anchor mate. In the adjacent branch, the terminal base forces

\[
AB,\ Ar\in E(K).
\]

Thus `A` already has its two allowed nonmatching neighbours, `B` and `r`. The vertex `B` has the edge `AB` and at most one further nonmatching neighbour available.

In canonical signatures below, `Z+` denotes the endpoint `z` complementary to the selected terminal literal `r`; `Z-` denotes `r`. The other variables `X,Y,W,...` name nonterminal matching pairs. Their labels may be permuted and their endpoints independently swapped. The two square clauses are unordered.

None of the 145 pair-core clauses contains `Z-`. Their widths are two or three.

## 3. Individually admissible footprint counts

For a width-two square clause, the raw set is necessarily

\[
\{A,B,x,y\}.
\]

Exactly two of its deduplicated square footprints are compatible with the terminal base, matching-edge consistency, and nonmatching degree capacities.

For a width-three clause, the two possible raw sets are obtained by padding with `A` or `B`. The raw set containing `A` but not `B` cannot be used: `A` is already adjacent to `B` and `r`, while neither is present in that raw set, so the required third-neighbour edge at `A` would create a fourth neighbour. The only possible raw set is the one padded with `B`. Exactly six of its deduplicated square footprints are individually compatible with the terminal base and degree constraints.

Consequently, a pair of widths `2+2`, `2+3`, or `3+3` has respectively `2*2=4`, `2*6=12`, or `6*6=36` products of individually admissible footprints.

## 4. Canonical pair templates

Canonicalization fixes the terminal variable as `Z`, treats its complement as `Z+`, and takes the lexicographically least representation over all permutations and endpoint swaps of the other matching variables. It also sorts the two clauses. The 145 source pair cores reduce to the following 15 templates.

| Template | Canonical clauses | Occurrences | Widths | Individually admissible options | Pair products | Degree-rejected products |
|---|---|---:|---:|---:|---:|---:|
| T01 | `(Z+ ∨ X- ∨ Y-) ; (X+ ∨ W-)` | 27 | 2+3 | 6, 2 | 12 | 12 |
| T02 | `(Z+ ∨ X-) ; (Z+ ∨ Y- ∨ W-)` | 18 | 2+3 | 2, 6 | 12 | 12 |
| T03 | `(Z+ ∨ X-) ; (Z+ ∨ Y-)` | 16 | 2+2 | 2, 2 | 4 | 4 |
| T04 | `(Z+ ∨ X- ∨ Y-) ; (Z+ ∨ X+ ∨ W-)` | 16 | 3+3 | 6, 6 | 36 | 36 |
| T05 | `(Z+ ∨ X- ∨ Y-) ; (Z+ ∨ X- ∨ Y+)` | 13 | 3+3 | 6, 6 | 36 | 36 |
| T06 | `(X- ∨ Y-) ; (X+ ∨ W-)` | 12 | 2+2 | 2, 2 | 4 | 4 |
| T07 | `(Z+ ∨ X- ∨ Y-) ; (X- ∨ Y+ ∨ W-)` | 11 | 3+3 | 6, 6 | 36 | 36 |
| T08 | `(X- ∨ Y-) ; (X- ∨ Y+)` | 7 | 2+2 | 2, 2 | 4 | 4 |
| T09 | `(Z+ ∨ X- ∨ Y-) ; (Z+ ∨ X- ∨ W-)` | 4 | 3+3 | 6, 6 | 36 | 36 |
| T10 | `(Z+ ∨ X- ∨ Y-) ; (Z+ ∨ X+ ∨ Y+)` | 4 | 3+3 | 6, 6 | 36 | 36 |
| T11 | `(Z+ ∨ X- ∨ Y-) ; (X- ∨ W-)` | 4 | 2+3 | 6, 2 | 12 | 12 |
| T12 | `(Z+ ∨ X- ∨ Y-) ; (X+ ∨ Y+)` | 4 | 2+3 | 6, 2 | 12 | 12 |
| T13 | `(X- ∨ Y-) ; (X- ∨ W-)` | 4 | 2+2 | 2, 2 | 4 | 4 |
| T14 | `(X- ∨ Y- ∨ W-) ; (X- ∨ Y- ∨ W+)` | 3 | 3+3 | 6, 6 | 36 | 36 |
| T15 | `(X- ∨ Y-) ; (X+ ∨ Y+)` | 2 | 2+2 | 2, 2 | 4 | 4 |

The occurrence totals are `41` templates of width `2+2`, `53` of width `2+3`, and `51` of width `3+3`, for 145 pair cores.

## 5. Degree-capacity result

For each of the 145 source pair cores, the audit takes every footprint for the first clause that is individually compatible with the terminal base, and every such footprint for the second clause. It forms the union of their forced nonmatching edges and counts the resulting nonmatching degree at every vertex.

The complete totals are:

| Width pattern | Pair cores | Products per core | Products checked | Degree rejected |
|---|---:|---:|---:|---:|
| 2+2 | 41 | 4 | 164 | 164 |
| 2+3 | 53 | 12 | 636 | 636 |
| 3+3 | 51 | 36 | 1,836 | 1,836 |
| **Total** | **145** |  | **2,636** | **2,636** |

There were zero triangle-only outcomes and zero locally valid pair outcomes among these individually admissible products. Thus every product pair is excluded by nonmatching degree capacity alone.

The original certificate generator labelled 30 of the 145 pair cores `mixed_degree_and_triangle` and 115 `degree_capacity_only`. This label records the rejection reasons encountered in its search tree, including branches pruned by triangle checks before a full pair is chosen. It does not contradict the stronger product check here: after first restricting each individual square to footprints compatible with the terminal base, every complete pair of such footprints is degree-infeasible.

## 6. Finite template proposition

**Proposition (one-terminal adjacent pair-template exclusion).** Suppose a pair of square clauses is one of the 15 canonical templates in Section 4, and each square is interpreted by one of the alternating-square footprints compatible individually with the one-terminal adjacent base. Then the two footprints cannot coexist under the nonmatching degree caps of the core.

**Verification.** The width-two and width-three footprint domains have sizes two and six as described in Section 3. For every template, enumerate the product of those domains, add the forced cycle and third-neighbour edges to the terminal base, and count nonmatching degrees. The table records the complete number of products and the number rejected by degree capacity; these numbers coincide for all 15 templates. The attached script reconstructs each domain from the raw clauses and performs this check, rather than trusting stored option IDs.

This is a finite case classification over the 15 observed canonical signatures. Extending it to a universal graph theorem requires proving that the Case-C matching-transversal criterion always induces exactly the encoded raw-square footprints and that the relevant abstract-MUS enumeration covers the intended theorem's hypotheses.

## 7. Audit results and limitations

The complete audit reports:

- 54 one-terminal adjacent abstract classes;
- 177 local obstruction cores in the branch, of which 145 have size two and 32 have size three;
- 15 canonical pair templates;
- 135 width-two clause occurrences with two individually admissible footprints each;
- 155 width-three clause occurrences with six individually admissible footprints each;
- 2,636 complete pair products, all rejected by degree capacity;
- all 145 source formulas independently rechecked as Boolean MUSes;
- all 145 source exhaustive trees replay-verified;
- all 290 deletion witnesses verified.

The result addresses the 145 two-square cores only. It does not classify the 32 three-square cores, the other terminal compositions, or MUSes with six or more clauses. The canonical table is an exhaustive finite reduction for this recorded five-clause abstract census, not an assertion that every arbitrary Case-C graph is covered by these 15 templates.

## 8. Reproduction

From the repository root:

```bash
.venv/bin/python \
  projects/001-locating-domination/experiments/case_c_one_terminal_adjacent_pair_template_audit.py \
  --input-json ~/graph-census-data/case-c-five-clause-obstruction-certificates.json \
  --output-json ~/graph-census-data/case-c-one-terminal-adjacent-pair-template-audit.json \
  --report ~/graph-census-data/case-c-one-terminal-adjacent-pair-template-audit.txt
```

The audit requires the complete certificate census (212 abstract classes, 224 local instances, 723 minimal obstruction cores) and independently replays the relevant source records.

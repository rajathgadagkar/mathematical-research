# Order-12 locating-domination census

**Run date:** 2026-12-11
**Generator:** nauty `geng`, installed by Homebrew (package version 2.9.3)
**Command:** `geng -cq -d3 -D3 12`
**Independent census reference:** House of Graphs, connected cubic graphs.

## Census validation

- Generated graph count: **85**
- Published connected-cubic census count: **85**
- Count comparison: **match**
- Every parsed graph passed the connectedness and 3-regularity checks.

House of Graphs reports 85 non-isomorphic connected cubic graphs on 12 vertices:
https://houseofgraphs.org/Cubic

## Exact locating-domination results

For every one of the 85 graphs, the bit-mask checker tests vertex subsets in increasing cardinality. The first locating-dominating set found is therefore minimum, provided the graph has been parsed correctly.

| Class | Count |
|---|---:|
| Connected cubic graphs | 85 |
| Twin-free connected cubic graphs | 52 |
| Graphs with open or closed twins | 33 |
| Tight twin-free graphs with gamma_LD = 6 | **0** |

Among the 52 twin-free graphs:

| Exact gamma_LD | Number of graphs |
|---:|---:|
| 4 | 33 |
| 5 | 19 |
| 6 | 0 |

For completeness, across all 85 connected cubic graphs (including those with twins), the distribution was:
- gamma_LD = 4: 38 graphs
- gamma_LD = 5: 46 graphs
- gamma_LD = 6: 1 graph

## Independent cross-check

I independently re-parsed all 85 graph6 encodings from the submitted terminal output using NetworkX and recomputed:
- connectedness;
- cubicity;
- open- and closed-twin-freeness;
- the exact locating-domination number by a second exhaustive subset search using set-based neighbourhood signatures.

The independent implementation agreed with the original checker on all 85 graphs:
- 85/85 connected and cubic;
- 52/85 twin-free;
- the same gamma_LD values for all 85 individual graph6 records;
- zero tight twin-free graphs.

The reproducible NetworkX cross-check script is `crosscheck_networkx.py`.

## Mathematical conclusion

**There is no connected twin-free cubic graph of order 12 with locating-domination number 6.**

This is a finite-order computational result, not a proof that no tight graph exists at any larger order, and not a resolution of Open Problem 22. It is useful negative evidence and a baseline for investigating Open Problem 23.

## Reproduction

Generate and retain the raw census:

```bash
geng -cq -d3 -D3 12 > cubic-12.g6
```

Run the primary exact checker:

```bash
python3 ../ld_audit.py --file cubic-12.g6 \
  --expected-count 85 --require-connected-cubic \
  > cubic-12-analysis.jsonl 2> cubic-12-summary.json
```

Run the independent checker (after installing NetworkX):

```bash
python3 -m pip install networkx
python3 crosscheck_networkx.py cubic-12.g6 --expected-count 85
```

Record the nauty package version with:

```bash
brew list --versions nauty
```

Note: `geng -V` is not a version query in the installed build; it prints usage. The Homebrew installation log recorded nauty 2.9.3.

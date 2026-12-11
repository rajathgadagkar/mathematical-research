# Order-14 locating-domination census

**Run date:** 2026-12-11  
**Generator:** nauty `geng`, Homebrew installation (2.9.3)  
**Command:** `geng -cq -d3 -D3 14`  
**Census reference:** House of Graphs, https://houseofgraphs.org/Cubic

## Census validation

- Generated graph count: **509**
- Published connected non-isomorphic cubic graph count: **509**
- Count comparison: **match**
- Raw graph6 file: `cubic-14.g6`
- Machine-readable primary-checker output: `cubic-14-analysis.jsonl`
- Summary: `cubic-14-summary.json`

Every record passed connectedness and 3-regularity checks.

## Exact locating-domination results

| Class | Count |
|---|---:|
| Connected cubic graphs | 509 |
| Twin-free connected cubic graphs | 321 |
| Graphs with an open or closed twin | 188 |
| Tight twin-free graphs with gamma_LD = 7 | **0** |

Among the 321 twin-free graphs:

| Exact gamma_LD | Number of graphs |
|---:|---:|
| 5 | 301 |
| 6 | 20 |
| 7 | 0 |

Across all 509 connected cubic graphs (including those with twins):

| Exact gamma_LD | Number of graphs |
|---:|---:|
| 5 | 416 |
| 6 | 93 |
| 7 | 0 |

## Independent cross-check

All 509 raw graph6 records were independently decoded in a second implementation using adjacency sets, rather than the primary checker's integer bit masks. The second implementation independently checked connectedness, degree 3, open- and closed-twin-freeness, and recomputed gamma_LD by exhaustive subset enumeration with set-valued signatures.

The independent calculation agreed with the primary JSONL output on every graph:
- 509/509 records parsed;
- all 509 were connected and cubic;
- 321 twin-free and 188 with at least one twin type;
- all 509 exact gamma_LD values matched;
- no tight twin-free graph.

The separate NetworkX script in this directory is also available for local reproduction, but the user's submitted Mac run did not execute it because NetworkX was not installed. The independent set-based cross-check described above was performed in the analysis environment from the committed graph6 census and primary JSONL.

## Mathematical conclusion

**There is no connected twin-free cubic graph of order 14 with locating-domination number 7.**

This is an exhaustive result for order 14 only. It is not a resolution of Open Problem 22 and does not establish an asymptotic theorem.

For the twin-free graphs at this order, the observed values satisfy
[
\gamma_{LD}(G) \in \{5,6\},
\qquad
7-\gamma_{LD}(G) \in \{1,2\}.
]

## Reproduction

Generate and validate the raw census:

```bash
geng -cq -d3 -D3 14 > cubic-14.g6
python3 ../ld_audit.py --file cubic-14.g6 \
  --expected-count 509 --require-connected-cubic \
  > cubic-14-analysis.jsonl 2> cubic-14-summary.json
```

For an independent local NetworkX check, create a virtual environment and install NetworkX:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install networkx
python3 crosscheck_networkx.py cubic-14.g6 --expected-count 509
```

The nauty version can be recorded using `brew list --versions nauty`. Do not use `geng -V` as a version query; in the installed build it prints usage.

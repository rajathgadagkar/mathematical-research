# Order-14 baseline

**Status:** Completed on 2026-12-11.

House of Graphs reports 509 non-isomorphic connected cubic graphs on 14 vertices:
https://houseofgraphs.org/Cubic

## Results

| Measurement | Result |
|---|---:|
| Connected cubic graphs generated | 509 |
| Twin-free connected cubic graphs | 321 |
| Graphs with open and/or closed twins | 188 |
| Twin-free graphs with gamma_LD = 5 | 301 |
| Twin-free graphs with gamma_LD = 6 | 20 |
| Twin-free graphs with gamma_LD = 7 | 0 |

Across all 509 connected cubic graphs, the distribution is:
- gamma_LD = 5: 416 graphs
- gamma_LD = 6: 93 graphs

The primary checker processed 509/509 records and matched the expected census count. An independent set-based implementation decoded the raw graph6 data and recomputed every exact locating-domination number; it agreed on every graph.

**Conclusion:** No connected twin-free cubic graph of order 14 has locating-domination number 7. This is an exhaustive finite-order result only.

See `order14-results.md` for details.

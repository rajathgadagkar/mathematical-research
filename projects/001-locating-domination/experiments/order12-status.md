# Order-12 baseline

**Status:** Completed on 2026-12-11.

The House of Graphs connected-cubic catalogue reports exactly 85 non-isomorphic connected cubic graphs on 12 vertices:
https://houseofgraphs.org/Cubic

## Results

| Measurement | Result |
|---|---:|
| Connected cubic graphs generated | 85 |
| Twin-free connected cubic graphs | 52 |
| Graphs with open and/or closed twins | 33 |
| Twin-free graphs with gamma_LD = 4 | 33 |
| Twin-free graphs with gamma_LD = 5 | 19 |
| Twin-free graphs with gamma_LD = 6 | 0 |

The primary exact bit-mask checker matched the expected graph count. An independent NetworkX-based graph6 parser and set-based exhaustive locating-domination checker agreed on all 85 individual graph records.

**Conclusion:** No connected twin-free cubic graph of order 12 has locating-domination number 6. This is an exhaustive finite-order result, not a resolution of Open Problem 22 and not an asymptotic theorem.

See `results/order12-results.md` for methods, limitations and reproduction commands.

## Remaining reproducibility task

The raw graph6 file has been generated locally but must still be committed to the repository together with machine-readable JSONL output and the generator version record.

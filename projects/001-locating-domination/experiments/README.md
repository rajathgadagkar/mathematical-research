# Project 001 experiments

The exact graph6 verifier is `ld_audit.py` in this directory.

## Reproduce the order-12 cubic census

Install nauty (on macOS with Homebrew, try `brew install nauty`) and verify that `geng` is on PATH.

From the repository root:

```bash
geng -cq -d3 -D3 12 | \
  python3 projects/001-locating-domination/experiments/ld_audit.py \
  --stdin --expected-count 85 --require-connected-cubic
```

The reported 85 count is the independently published House of Graphs count for connected non-isomorphic cubic graphs of order 12. Matching this count is a necessary census check, not by itself a formal proof that the output is correct. Preserve the raw graph6 stream and the nauty version alongside the JSON output.

## What the checker computes

For each graph6 record it independently checks:
- graph6 encoding and simple adjacency;
- connectedness;
- degree 3 at every vertex;
- open- and closed-twin-freeness;
- exact locating-domination number by testing subsets in increasing size.

A set D is locating-dominating precisely when every vertex v outside D has a nonempty open-neighbourhood signature N(v) intersect D, and these signatures are pairwise distinct. The domination condition for vertices inside D is automatic because the closed neighbourhood of each selected vertex contains itself.

The script uses only the Python standard library. It does not generate graphs: completeness depends on the external generator and the count/provenance checks.

# Project 001 experiments

The exact graph6 verifier is `ld_audit.py` in this directory. The independent set-based implementation is `crosscheck_networkx.py`.

## Reproduce an exhaustive cubic census

Install nauty (on macOS with Homebrew, try `brew install nauty`) and verify that `geng` is on PATH.

For example, from the repository root, generate and audit order 16:

```bash
geng -cq -d3 -D3 16 > projects/001-locating-domination/experiments/results/cubic-16.g6

python3 projects/001-locating-domination/experiments/ld_audit.py \
  --file projects/001-locating-domination/experiments/results/cubic-16.g6 \
  --expected-count 4060 --require-connected-cubic \
  > projects/001-locating-domination/experiments/results/cubic-16-analysis.jsonl \
  2> projects/001-locating-domination/experiments/results/cubic-16-summary.json
```

The same workflow is used at orders 10, 12 and 14, with expected connected-cubic counts 19, 85 and 509 respectively. The order-16 expected count is 4,060. Preserve the raw graph6 stream, per-graph JSONL and summary JSON alongside the nauty version. The House of Graphs counts are census checks; a matching count is necessary validation, not by itself a formal proof that an external generator is correct.

## Independent exact cross-check

The NetworkX checker uses a separate set-based representation and exhaustive subset search:

```bash
.venv/bin/python projects/001-locating-domination/experiments/crosscheck_networkx.py \
  projects/001-locating-domination/experiments/results/cubic-16.g6 \
  --expected-count 4060 | tail -n 1
```

The virtual environment must have NetworkX installed. The primary checker itself uses only the Python standard library.

## What the primary checker computes

For each graph6 record it checks:
- graph6 encoding and simple adjacency;
- connectedness;
- degree 3 at every vertex;
- open- and closed-twin-freeness;
- exact locating-domination number by testing subsets in increasing size.

A set D is locating-dominating precisely when every vertex v outside D has a nonempty open-neighbourhood signature N(v) intersect D, and these signatures are pairwise distinct. The domination condition for vertices inside D is automatic because the closed neighbourhood of each selected vertex contains itself.

The primary script does not generate graphs: completeness depends on the external generator and the count/provenance checks.

## Structural profiling of extremal graphs

After producing the per-graph JSONL files for orders 10, 12, 14 and 16, compare all twin-free graphs attaining gamma_LD = n/2 - 1:

```bash
.venv/bin/python projects/001-locating-domination/experiments/structural_profile.py \
  projects/001-locating-domination/experiments/results/cubic-10-analysis.jsonl \
  projects/001-locating-domination/experiments/results/cubic-12-analysis.jsonl \
  projects/001-locating-domination/experiments/results/cubic-14-analysis.jsonl \
  projects/001-locating-domination/experiments/results/cubic-16-analysis.jsonl
```

The script prints each extremal graph's graph6 encoding and profiles:
- girth and diameter;
- vertex- and edge-connectivity;
- number of bridges and articulation points;
- number of triangles and simple 4-cycles (including cycles with chords);
- number of perfect matchings;
- automorphism-group size.

It also prints invariant distributions separately for each order. This is exploratory computational evidence. Any structural pattern must be checked against definitions, independently reproduced where feasible, and proved before being stated as a theorem.


## Two-terminal interface profiles for 2-edge cuts

The five documented bridgeless examples and their cut edges are stored in `two-edge-cut-cases.json`. Enumerate every component selection under all four possible external-terminal selection masks, and combine the configurations while checking signatures in the original graph:

```bash
.venv/bin/python projects/001-locating-domination/experiments/two_terminal_interface.py \
  > projects/001-locating-domination/experiments/results/two-terminal-interface-profiles.jsonl
```

A bit in an external mask indicates whether the opposite-side endpoint of the corresponding cut edge is selected. For each component and external mask, the output records the number of valid local configurations, the minimum number of selected internal vertices, and the number and terminal-selection patterns of minimizers. Whole-graph pairing then checks cross-component signature collisions explicitly.

The profiler is exhaustive for the five manifest entries. Its output is finite computational evidence for these decompositions, not a general 2-edge-cut theorem.


### Diagnose cross-component signature collisions

The two-terminal profiler also classifies every locally feasible pair that fails the full-graph LD test. It reports whether the duplicated signatures belong to:
- an A-side terminal and B-side terminal;
- an A-side terminal and B-side internal vertex;
- an A-side internal vertex and B-side terminal;
- an A-side internal vertex and B-side internal vertex.

For each category, it retains one concrete witness: the two outside vertices, their common signature, the selected terminal masks, and the external masks. Since the component configurations have already passed local validation, any remaining failure should be a cross-component duplicate signature; an undominated vertex or within-side duplicate causes the script to stop with an error.

After pulling the latest script, rerun the same command and inspect the added `cross_component_conflict_categories` and `first_conflict_examples_by_category` fields. These diagnostics are intended to identify the minimal boundary information needed for a general composition theorem.

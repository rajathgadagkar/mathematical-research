# Project 001 — Locating-domination in connected twin-free cubic graphs

**Area:** Graph theory; domination; identification codes
**Status:** FOUNDATIONS / LITERATURE REVIEW
**Opened:** 2026-12-11
**Core object:** Finite connected, twin-free, cubic graphs

## Why this project belongs here

This is our first focused mathematical investigation. It begins from a published open question, but the scope is broader than attempting to answer that one question. We will study the locating-domination structure of cubic graphs, reproduce known examples and bounds, investigate constructions and structural lemmas, and determine whether the work leads to a new theorem, classification, family, or counterexample.

## Initial research question

Can we construct and characterize connected twin-free cubic graphs whose location-domination number is exactly half their order? In particular, can we find a new tight example beyond the small examples in the literature, and can any such example be extended to an infinite family?

This question is a starting point, not a claim that a new example or construction exists.

## Definitions

Let `G = (V,E)` be a finite simple undirected graph. For `v ∈ V`, let `N(v)` be its open neighbourhood and `N[v] = N(v) ∪ {v}` its closed neighbourhood.

A set `D ⊆ V` is a **locating-dominating set** if:

1. Every vertex `v ∈ V \ D` has at least one neighbour in `D`.
2. For distinct `u,v ∈ V \ D`, the sets `N(u) ∩ D` and `N(v) ∩ D` are different.

The minimum size of such a set is the **location-domination number**, denoted `γ_LD(G)`.

A graph is **cubic** if every vertex has degree three. It is **twin-free** if no distinct vertices have the same open neighbourhood and no distinct vertices have the same closed neighbourhood. We will state explicitly which twin convention each cited theorem uses.

## Initial known-results map

The literature includes a half-order upper bound for connected twin-free cubic graphs, small tight examples, and later work on subcubic graphs and related classes. A recent paper by Chakraborty, Hakanen and Lehtilä states further open questions about tight connected twin-free cubic graphs. We must verify every statement and its current status against the original paper and subsequent literature before treating it as open.

The working hypothesis is not that an infinite family must exist. We will investigate both constructive possibilities and structural obstructions.

## Initial work packages

1. Read the original locating-domination papers and reproduce the exact definitions and theorems.
2. Build a table of known connected twin-free cubic examples and exact `γ_LD` values.
3. Reproduce the known prism and cube examples computationally.
4. Validate the graph-generation and twin-detection pipeline against trusted small-order counts.
5. Perform exhaustive computations only when the full search space and generator configuration are verified.
6. Investigate structural features of tight and near-tight graphs.
7. Develop candidate lemmas and constructions; seek counterexamples before proving them.
8. Formalize stable definitions and central finite lemmas in Lean 4.
9. Reassess the research question and novelty against the latest literature.

## Possible outcomes

- A new tight example or infinite family.
- A structural characterization of equality or near-equality cases.
- A stronger upper bound or a new lower-bound construction.
- A useful lemma or proof technique applicable to a broader graph class.
- A carefully established obstruction or negative result.

A computational observation alone is not automatically a publication-level contribution.

## Suggested project structure

- `literature/`: original papers, notes, citation map.
- `notes/`: definitions, examples, derivations, ideas.
- `experiments/`: scripts, raw output, and experiment reports.
- `proofs/`: human-readable proof attempts and completed proofs.
- `lean/`: Lean 4 formalization.
- `manuscript/`: LaTeX source and figures.
- `audit/`: adversarial review, statement-fidelity and novelty checks.

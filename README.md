# Mathematical Research

A project-centred workspace for developing and publishing original mathematical research.

This repository is **not** merely a list of open problems or a collection of attempted conjecture solutions. A project may begin with a broad mathematical topic, a definition, an example, an existing theorem, a lemma, an unexpected computational pattern, a conjecture, or a gap in the literature. The aim is to develop a precise and potentially original mathematical contribution: a new definition, observation, construction, lemma, theorem, proof, counterexample, algorithm, generalization, or refutation.

## Relationship to `rajathgadagkar/conjectures`

The two repositories have different jobs:

- **`conjectures`** is the focused archive for work whose central purpose is proving or refuting previously published open problems and conjectures. It is a results-oriented collection.
- **`mathematical-research`** is the broader research workspace. It records the development of ideas, topic studies, exploratory mathematics, new definitions, intermediate lemmas, constructions, experiments, proofs, formalizations, manuscripts, and projects that may or may not concern a named open conjecture.

A project in this repository may eventually resolve a published conjecture. In that case, the polished conjecture-resolution package can be cross-linked from `conjectures`; do not maintain two divergent copies of the same research history. A novel theorem that is not a resolution of a pre-existing open problem belongs here without needing to be added to `conjectures`.

## Research principles

1. **Start from mathematics, not a publication target.** A project needs a meaningful question and a clear mathematical object of study, not necessarily a famous conjecture.
2. **Understand before extending.** Record definitions, canonical examples, known theorems, boundary cases, and relevant literature before making novelty claims.
3. **Separate discovery from proof.** Experiments and AI suggestions generate hypotheses; they do not establish unrestricted mathematical claims.
4. **Make contributions explicit.** State precisely what is new and how it differs from known results.
5. **Audit every argument.** Check quantifiers, hypotheses, edge cases, hidden assumptions, and dependence on previous lemmas.
6. **Use formal verification where useful.** Lean 4 formalizations must faithfully encode the intended theorem and compile under a pinned toolchain. Formalization is a check on a statement and proof, not a substitute for verifying that the statement is relevant and novel.
7. **Keep computation reproducible.** Record code, versions, parameters, graph/data sources, seeds, and the exact scope of exhaustive searches.
8. **Seek external mathematical criticism.** AI systems can help explore and attack arguments, but are not independent human peer review.
9. **Preserve the research path.** Keep failed approaches, counterexamples, revisions, and negative results in the project log.
10. **Disclose AI assistance accurately.** Follow the current policies of the intended archive or journal and remain responsible for every claim and authorship declaration.

## Python environment

The primary exact checker uses only the Python standard library. The
NetworkX-based cross-checks and structural profiling experiments require
NetworkX. Create a local virtual environment from the repository root:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
```

The `.venv/` directory is intentionally ignored by Git and must be created
separately on each machine. The repository's Python regression workflow uses
Python 3.12.

## Project-centred structure

```text
.
├── README.md
├── RESEARCH_CHARTER.md
├── WORKFLOW.md
├── REFERENCES.bib
├── docs/
│   ├── standards-for-proofs.md
│   ├── literature-review-method.md
│   └── publication-policy.md
├── templates/
│   └── PROJECT_TEMPLATE.md
├── projects/
│   └── 001-locating-domination/
│       ├── PROJECT.md
│       ├── research-log.md
│       ├── literature/
│       ├── notes/
│       ├── experiments/
│       ├── proofs/
│       ├── lean/
│       ├── manuscript/
│       └── audit/
├── publications/
│   └── README.md
└── assets/
```

## What can be a project?

Examples include:

- A sustained study of a mathematical structure or domain.
- A new theorem or family of lemmas about an established object.
- A generalization, strengthening, simplification, or alternative proof of a theorem.
- A construction or counterexample that reveals a boundary of a known result.
- An algorithm supported by mathematical analysis.
- A published open problem or conjecture.
- A computational pattern that motivates a precise new conjecture and a proof programme.

Each project should have one coherent mathematical theme. It can branch into subquestions as the research develops.

## Current project

**Project 001: Locating-domination in connected twin-free cubic graphs.** This is our first graph-theory investigation, motivated by a published open question about tight cubic graphs. It is one project inside a broader mathematical research programme; it does not define the purpose of this repository.

See [`projects/001-locating-domination/PROJECT.md`](projects/001-locating-domination/PROJECT.md).

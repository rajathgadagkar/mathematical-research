# Research Charter

## Mission

Develop original, rigorous, reproducible mathematics across selected domains. The output may be a theorem, lemma, definition, construction, counterexample, proof technique, algorithm, classification, or a carefully justified negative result.

## Research identity

This is a **mathematical research programme**, not an open-problem leaderboard, paper mill, or repository of unverified AI proofs. We select a topic or mathematical question, study it deeply, form our own ideas, test them, prove what can be proved, and prepare a manuscript only when there is a defensible contribution.

## Roles of tools and collaborators

- Researcher: chooses the direction, understands the mathematics, directs the work, and takes responsibility for the result.
- GPT and Gemini: literature-assisted reasoning, brainstorming, alternate proof strategies, counterexample attempts, exposition review, and adversarial critique.
- Python / C++ / SageMath: finite experiments, symbolic or numerical exploration, exhaustive searches where feasible, and independent checks.
- Lean 4: formal specification and kernel-checked proof of selected definitions, lemmas, and theorems.
- Human mathematical feedback: scrutiny of assumptions, significance, novelty, exposition, and correctness.

Model agreement is not proof. A Lean-checked result is only as relevant as its formal statement. Computation over finite ranges does not establish an unrestricted theorem.

## Acceptance standard for a claimed result

Before a result is described as new or ready for publication, the project must record:

1. Exact statement and definitions.
2. Literature comparison and closest known results.
3. Complete proof or precise computational scope.
4. Independent proof audit and counterexample search.
5. Formal verification status, where applicable.
6. A clear novelty statement.
7. Reproducibility and AI-use disclosures.
8. Human review or a documented attempt to obtain it for substantial claims.

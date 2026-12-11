# Standards for Mathematical Proofs

A proof record should include:

- The exact theorem statement, including all hypotheses and quantifiers.
- Definitions and conventions used.
- A dependency map for lemmas and propositions.
- The full argument, including boundary cases.
- A list of assumptions and any external results invoked.
- Attempts to find counterexamples or alternate derivations.
- An independent audit noting unresolved questions.

A computational experiment must state whether it is exhaustive or sampled. If exhaustive, specify the full search space and justify completeness. If sampled, record sampling method, seed, software, and limits. Never describe a finite check as proof of a universal claim.

Formal verification must be checked against the paper statement. Record the Lean and Mathlib versions, imported axioms, and the exact theorem name. A zero-`sorry` file is not by itself a novelty or statement-fidelity audit.

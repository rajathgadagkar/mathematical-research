# Exhaustive Boolean classification of four-clause Case-C-shaped MUSes

## Status and scope

This note concerns Boolean formulas with exactly four **distinct** clauses:

- one labelled `terminal_a` clause;
- one labelled `terminal_b` clause;
- two `c4` clauses, whose order is immaterial.

Every clause is assumed nonempty, non-tautological, and of width at most two. The two terminal roles are retained under equivalence; the two C4 clauses may be interchanged. Formulas are identified under variable renaming and independent complementation of variables.

This is a classification of abstract Boolean formulas. It is not, by itself, a classification theorem for which formulas can arise from Case-C graphs.

## 1. Why at most three variables need be considered

Tarsi's theorem states that if a CNF formula is minimally unsatisfiable, then its number of clauses is strictly greater than its number of variables:

\[
|F|>|\operatorname{var}(F)|.
\]

Therefore a minimally unsatisfiable formula with four clauses has at most three variables. This makes the Boolean enumeration finite and exhaustive under the scope above. A four-clause MUS cannot contain a repeated clause, a tautological clause, or an empty clause: each would make one of the four clauses redundant. A binary clause with a repeated variable is equivalent to a unit clause and is represented by its width-one normalization.

References for Tarsi's theorem:

- L. Trevisan, *Lecture Notes on Computational Complexity*, Theorem 104, “Tarsi's theorem,” which states that an inclusion-minimal unsatisfiable CNF on \(m\) clauses and \(n\) variables has \(m>n\).
- N. Alon and N. Linial's related hypergraph/CNF treatment is discussed in Aharoni and Linial, “Minimal non-two-colorable hypergraphs and minimal unsatisfiable formulas,” *Journal of Combinatorial Theory, Series A* 43(2), 1986, pp. 196–204, DOI: 10.1016/0097-3165(86)90060-9.

## 2. Exhaustive enumeration convention

For \(n\leq 3\), the clause pool contains:

- the two unit clauses \(x_i\) and \(\neg x_i\) for each variable;
- the four polarity choices for each pair of distinct variables.

The enumerator chooses an ordered pair `(terminal_a, terminal_b)` and an unordered pair of distinct C4 clauses. It retains only formulas that use all \(n\) variables, are unsatisfiable, and become satisfiable after deletion of any one clause. Canonicalization then quotients by:

1. permutations of the variables;
2. independent complementation of each variable;
3. swapping the two C4 clauses.

The terminal-a and terminal-b roles are not swapped by the canonicalizer.

## 3. Enumeration result

The executable enumerator reports:

| Variables | Labelled role-formulas that are MUSes | Canonical classes |
|---:|---:|---:|
| 1 | 0 | 0 |
| 2 | 12 | 2 |
| 3 | 936 | 22 |
| **Total** | **948** | **24** |

Among the 24 canonical role-labelled classes, the code identifies:

- one Type-III-A Boolean pattern: two complementary terminal clauses and two complementary C4 clauses, giving all four sign patterns on two variables;
- one Type-III-B Boolean chain: two terminal unit clauses and two binary clauses linking their variables through a third variable, forcing opposite values of the middle variable;
- one other two-variable full-sign class in which all four sign patterns occur but the terminal pair and C4 pair use a different role partition;
- 21 further canonical classes with other width/support patterns.

The class called “other two-variable full-sign class” is important: all four sign patterns alone do not characterize the Type-III-A role structure. The way the four clauses are divided between terminal and C4 roles also matters.

## 4. The two observed Boolean forms

### Type III-A

A representative is

\[
(\neg x\lor\neg y)\land(x\lor y)
\land(\neg x\lor y)\land(x\lor\neg y).
\]

The terminal pair is complementary, and the C4 pair is complementary. The four clauses realize all four sign patterns on \(x,y\).

### Type III-B

A representative is

\[
\neg u\land v\land(u\lor\neg w)\land(w\lor\neg v).
\]

The two terminal units force \(u=0\) and \(v=1\). The first binary clause then forces \(w=0\); the second forces \(w=1\). Every clause is necessary.

## 5. Mapping the graph census to the abstract classes

The classifier accepts the complete graph-level JSONL files from `case_c_all_matchings_mus_audit.py`. For each size-four MUS with clause composition `(terminal_a, terminal_b, c4, c4)`, it:

- parses and normalizes the four clauses;
- independently rechecks unsatisfiability and inclusion-minimality;
- checks the Tarsi variable bound;
- maps the formula to one canonical abstract class;
- counts classes by order and anchor-mate adjacency;
- verifies the graph-census completeness markers, including the matching-record count when present in the summary.

The expected mapping from the previously inspected order-14, order-16, and order-18 geometric audits is 15 Type-III-A MUSes and 34 Type-III-B MUSes. This expectation must be confirmed by running the classifier against the three local JSONL inputs; the abstract enumerator alone does not establish the graph-to-Boolean mapping.

## 6. What remains open

Even after the observed 49 MUSes map to the two indicated Boolean classes, the following implication is not established:

> Every four-clause MUS with two terminal clauses and two C4 clauses arising from an arbitrary Case-C graph and core perfect matching must belong to Type III-A or Type III-B.

The abstract enumeration deliberately includes 22 other classes. A graph-theoretic converse proof must show that the additional classes cannot be realized by the exact Case-C matching-transversal criterion, or else produce a graph realizing one of them.

The broader Case-C binary-MUS conjecture is also still open: unsatisfiable fixed-matching formulas may have MUSes of size other than four, and a general proof must address those as well.

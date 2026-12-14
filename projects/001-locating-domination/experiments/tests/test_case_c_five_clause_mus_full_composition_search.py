import itertools
import sys
import unittest
from pathlib import Path

EXPERIMENTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(EXPERIMENTS_DIR))

from case_c_five_clause_mus_full_composition_search import (
    canonical_signature,
    clause_false_mask,
    clause_pool,
    enumerate_all,
    is_mus_masks,
    width_profiles,
)


class CaseCFiveClauseFullCompositionSearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = enumerate_all()

    def test_all_five_clause_compositions_are_present(self):
        expected = {
            "no_terminal",
            "one_terminal_adjacent",
            "one_terminal_nonadjacent",
            "two_terminals_adjacent",
            "two_terminals_nonadjacent",
        }
        self.assertEqual(expected, {
            key for key, value in self.result.items() if isinstance(value, list)
        })

    def test_tarsi_bound_limits_search_to_four_variables(self):
        for key in (
            "no_terminal", "one_terminal_adjacent", "one_terminal_nonadjacent",
            "two_terminals_adjacent", "two_terminals_nonadjacent",
        ):
            self.assertTrue(all(1 <= row["variable_count"] <= 4 for row in self.result[key]))

    def test_every_c4_clause_has_width_two_to_four(self):
        for key, rows in self.result.items():
            if not isinstance(rows, list):
                continue
            for row in rows:
                for item in row.get("classes", []):
                    self.assertEqual(len(item["c4_widths"]), row.get("c4_clause_count", 5 - len(item["terminal_widths"])))
                    self.assertTrue(all(2 <= width <= 4 for width in item["c4_widths"]))

    def test_single_terminal_widths_follow_anchor_adjacency(self):
        for row in self.result["one_terminal_adjacent"]:
            self.assertEqual(row.get("terminal_widths", [1]), [1])
        for row in self.result["one_terminal_nonadjacent"]:
            self.assertEqual(row.get("terminal_widths", [2]), [2])

    def test_two_terminal_search_reproduces_previous_116_classes(self):
        adjacent = sum(row["canonical_five_clause_classes"] for row in self.result["two_terminals_adjacent"])
        nonadjacent = sum(row["canonical_five_clause_classes"] for row in self.result["two_terminals_nonadjacent"])
        self.assertEqual(adjacent, 44)
        self.assertEqual(nonadjacent, 72)
        self.assertEqual(adjacent + nonadjacent, 116)

    def test_additional_compositions_have_reported_classes(self):
        no_terminal = sum(row["canonical_five_clause_classes"] for row in self.result["no_terminal"])
        one_adjacent = sum(row["canonical_five_clause_classes"] for row in self.result["one_terminal_adjacent"])
        one_nonadjacent = sum(row["canonical_five_clause_classes"] for row in self.result["one_terminal_nonadjacent"])
        self.assertEqual(no_terminal, 12)
        self.assertEqual(one_adjacent, 54)
        self.assertEqual(one_nonadjacent, 30)

    def test_union_bound_profile_filter_is_necessary(self):
        # Five width-two clauses on four variables can cover all 16 assignments;
        # four width-three clauses cannot, since their falsifying sets total 8.
        self.assertIn((2, 2, 2, 2, 2), width_profiles(4, 5, ()))
        self.assertNotIn((3, 3, 3, 3), width_profiles(4, 4, ()))

    def test_no_terminal_example_is_a_genuine_five_clause_mus(self):
        # First canonical no-terminal order-3 class in the generated census.
        formula = (
            ((0, False), (1, False)),
            ((0, False), (1, True)),
            ((0, True), (1, False)),
            ((0, True), (1, True), (2, False)),
            ((0, True), (1, True), (2, True)),
        )
        masks = tuple(clause_false_mask(clause, 3) for clause in formula)
        self.assertTrue(is_mus_masks(masks, (1 << 8) - 1))

    def test_one_terminal_example_is_a_genuine_five_clause_mus(self):
        # Terminal unit plus four C4 clauses, in the adjacent-anchor abstract domain.
        formula = (
            ((0, False),),
            ((0, True), (1, False), (2, False)),
            ((0, True), (1, False), (2, True)),
            ((0, True), (1, True), (2, False)),
            ((0, True), (1, True), (2, True)),
        )
        masks = tuple(clause_false_mask(clause, 3) for clause in formula)
        self.assertTrue(is_mus_masks(masks, (1 << 8) - 1))

    def test_every_reported_class_rechecks_as_a_mus(self):
        for key, rows in self.result.items():
            if not isinstance(rows, list):
                continue
            for row in rows:
                for item in row.get("classes", []):
                    formula = tuple(
                        tuple((int(lit[0]), bool(lit[1])) for lit in clause)
                        for clause in item["canonical_formula"]
                    )
                    masks = tuple(clause_false_mask(clause, row["variable_count"]) for clause in formula)
                    full_mask = (1 << (1 << row["variable_count"])) - 1
                    self.assertTrue(is_mus_masks(masks, full_mask), (key, item["class_id"]))

    def test_canonicalization_preserves_terminal_role_position(self):
        terminals = (((0, False),),)
        c4s = (
            ((0, True), (1, False)),
            ((1, True), (2, False)),
            ((1, True), (2, True)),
            ((0, True), (2, False)),
        )
        sig = canonical_signature(terminals, c4s, 3)
        self.assertEqual(len(sig), 5)
        self.assertEqual(len(sig[0]), 1)

    def test_prefiltered_n3_search_matches_unfiltered_brute_force(self):
        # Independently enumerate every width-allowed n=3 combination, without
        # the width-capacity prefilter, for no-terminal and one-terminal cases.
        n = 3
        full_mask = (1 << (1 << n)) - 1
        pool = clause_pool(n, [2, 3])

        def brute_force(terminals, c4_count):
            term_set = set(terminals)
            term_masks = tuple(clause_false_mask(c, n) for c in terminals)
            signatures = set()
            for c4s in itertools.combinations([c for c in pool if c not in term_set], c4_count):
                clauses = (*terminals, *c4s)
                used = {v for clause in clauses for v, _ in clause}
                if used != set(range(n)):
                    continue
                masks = term_masks + tuple(clause_false_mask(c, n) for c in c4s)
                if is_mus_masks(masks, full_mask):
                    signatures.add(canonical_signature(terminals, c4s, n))
            return signatures

        cases = [
            ("no_terminal", (), 5),
            ("one_terminal_adjacent", ((0, False),), 4),
            ("one_terminal_nonadjacent", ((0, False), (1, False)), 4),
        ]
        for key, terminal_clause, c4_count in cases:
            terminals = (terminal_clause,) if terminal_clause else ()
            brute = brute_force(terminals, c4_count)
            row = next(r for r in self.result[key] if r["variable_count"] == n)
            recorded = {
                tuple(tuple(tuple(lit) for lit in clause) for clause in item["canonical_formula"])
                for item in row["classes"]
            }
            self.assertEqual(brute, recorded, key)

    def test_total_role_labelled_class_count_is_212(self):
        total = 0
        for key, rows in self.result.items():
            if isinstance(rows, list):
                total += sum(row["canonical_five_clause_classes"] for row in rows)
        self.assertEqual(total, 212)
        self.assertEqual(self.result["total_role_labelled_classes"], 212)


if __name__ == "__main__":
    unittest.main()

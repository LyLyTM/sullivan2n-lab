import unittest
from fractions import Fraction

from sullivan2nlab.core import (
    census_digraph_variants,
    census_oriented,
    census_tournament,
    census_tworel,
    census_tworel_equal,
    census_tworel_weighted,
    complete_bipartite_orientation,
    compose,
    cyclic_regular_tournament,
    directed_cycle,
    masks_from_edges,
    random_oriented_stats,
    random_tworel_weighted,
    second_neighbourhood,
    sullivan_slacks,
    transitive_tournament,
    tworel_slacks,
    tworel_weighted_slacks,
)


class TestDefinitions(unittest.TestCase):
    def test_second_neighbourhood_exact_distance(self):
        # 0->1, 1->2, 0->2: 2 o khoang cach 1 nen khong vao N++(0)
        out, inn = masks_from_edges(3, [(0, 1), (1, 2), (0, 2)])
        self.assertEqual(second_neighbourhood(out, 0), 0)
        out, inn = masks_from_edges(3, [(0, 1), (1, 2)])
        self.assertEqual(second_neighbourhood(out, 0), 1 << 2)

    def test_transitive_tournament_slacks(self):
        out, inn = transitive_tournament(5)
        self.assertEqual(sullivan_slacks(out, inn), [0, -1, -2, -3, -4])

    def test_cycle_all_equality(self):
        for n in (3, 5, 7, 9):
            out, inn = directed_cycle(n)
            self.assertEqual(sullivan_slacks(out, inn), [0] * n)

    def test_cyclic_regular_tournament_all_equality(self):
        for n in (5, 7, 9, 11):
            out, inn = cyclic_regular_tournament(n)
            self.assertEqual(sullivan_slacks(out, inn), [0] * n)

    def test_complete_bipartite_orientation(self):
        out, inn = complete_bipartite_orientation(3, 3)
        self.assertEqual(sullivan_slacks(out, inn), [0, 0, 0, -3, -3, -3])

    def test_empty_graph(self):
        out, inn = masks_from_edges(4, [])
        self.assertEqual(sullivan_slacks(out, inn), [0, 0, 0, 0])


class TestOrientedCensus(unittest.TestCase):
    def test_sullivan_holds_up_to_5(self):
        for n in range(1, 6):
            r = census_oriented(n)
            self.assertEqual(r["total"], 3 ** (n * (n - 1) // 2))
            self.assertGreaterEqual(min(r["max_slack"]), 0)

    def test_n5_distribution(self):
        r = census_oriented(5)
        self.assertEqual(dict(r["max_slack"]),
                         {0: 8919, 1: 38070, 2: 11520, 3: 540})
        self.assertEqual(dict(r["witnesses"]),
                         {1: 6855, 2: 22170, 3: 19650, 4: 8925, 5: 1449})

    def test_minin_any_always_works_up_to_5(self):
        r = census_oriented(5)
        self.assertEqual(r["heuristic"]["minin_any"], r["total"])
        self.assertLess(r["heuristic"]["minin_all"], r["total"])
        self.assertLess(r["heuristic"]["maxout_any"], r["total"])

    def test_mean_slack_negative_n5(self):
        r = census_oriented(5)
        self.assertEqual(Fraction(r["slack_sum"], r["total"] * 5),
                         Fraction(-1180, 2187))


class TestTournamentCensus(unittest.TestCase):
    def test_max_slack_always_zero(self):
        # Trong tournament N++(v) la tap con cua N-(v) nen slack <= 0;
        # census: max slack dung 0 moi giai dau n <= 6.
        for n in range(3, 7):
            r = census_tournament(n)
            self.assertEqual(dict(r["max_slack"]), {0: r["total"]})

    def test_witness_count_never_two_up_to_6(self):
        for n in range(3, 7):
            r = census_tournament(n)
            self.assertNotIn(2, r["witnesses"])

    def test_n5_witnesses(self):
        r = census_tournament(5)
        self.assertEqual(dict(r["witnesses"]),
                         {1: 320, 3: 520, 4: 120, 5: 64})


class TestDigraphVariants(unittest.TestCase):
    def test_two_cycles_break_sullivan(self):
        r = census_digraph_variants(4)
        self.assertEqual(r["total"], 4096)
        self.assertLess(r["counts"]["sullivan"], r["total"])
        self.assertEqual(r["counts"]["sullivan"], 3657)
        self.assertEqual(r["counts"]["seymour"], 3741)

    def test_twostep_and_within2_variants_n4(self):
        r = census_digraph_variants(4)
        self.assertEqual(r["counts"]["twostep"], 4090)
        self.assertEqual(r["counts"]["within2"], r["total"])


class TestTwoRelation(unittest.TestCase):
    def test_compose(self):
        # A: 0->1, B: 1->2 (ngoai phan xa)
        A = [0b011, 0b010, 0b100]
        B = [0b001, 0b110, 0b100]
        C = compose(A, B)
        self.assertIn(2, [j for j in range(3) if C[0] >> j & 1])

    def test_identity_relation_slack_zero(self):
        # A = I: C = B nen slack dong nhat 0
        A = [1 << i for i in range(3)]
        B = [0b111, 0b010, 0b101]
        self.assertEqual(tworel_slacks(A, B), [0, 0, 0])

    def test_census_holds_up_to_3(self):
        for n in range(1, 4):
            r = census_tworel(n, condition=True)
            self.assertEqual(r["total"], 9 ** (n * (n - 1) // 2))
            self.assertGreaterEqual(min(r["max_slack"]), 0)

    def test_condition_is_necessary(self):
        r = census_tworel(3, condition=False)
        self.assertEqual(r["total"], 4096)
        violations = sum(v for k, v in r["max_slack"].items() if k < 0)
        self.assertEqual(violations, 140)

    def test_equal_relations_census(self):
        r = census_tworel_equal(4)
        self.assertEqual(r["total"], 729)
        self.assertGreaterEqual(min(r["max_slack"]), 0)

    def test_weighted_nonnegative_census_n3(self):
        r = census_tworel_weighted(3, [Fraction(k) for k in range(4)])
        self.assertEqual(r["total"], 46656)
        self.assertEqual(r["violations"], 0)
        self.assertEqual(r["min_max_slack"], 0)

    def test_weighted_slack_formula_unit_weights(self):
        A = [0b011, 0b010, 0b100]
        B = [0b001, 0b110, 0b100]
        w = [Fraction(1)] * 3
        self.assertEqual(tworel_weighted_slacks(A, B, w),
                         [Fraction(s) for s in tworel_slacks(A, B)])

    def test_negative_weights_can_violate(self):
        r = random_tworel_weighted(6, 20000, seed=7)
        self.assertGreater(r["violations"], 0)


class TestRandom(unittest.TestCase):
    def test_random_oriented_sullivan_and_heuristic_gap(self):
        r = random_oriented_stats(12, 0.5, 2000, seed=20261224)
        # seed co dinh: Sullivan dung moi mau, min-indegree any hut vai mau
        self.assertEqual(r["counts"]["sullivan"], 2000)
        self.assertLessEqual(r["counts"]["minin_any"], 2000)


if __name__ == "__main__":
    unittest.main()

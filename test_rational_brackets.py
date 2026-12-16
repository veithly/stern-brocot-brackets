from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from math import gcd
import unittest

from rational_brackets import bracket, nearest, parents, verify


class TestBrackets(unittest.TestCase):
    def test_sorted_grid(self):
        # Independent oracle: explicitly sort an interval wider than [-2,2].
        count = 0
        for limit in range(1, 15):
            grid = sorted({F(a, b) for b in range(1, limit + 1)
                           for a in range(-3*b, 3*b+1)})
            for q in range(1, 38):
                for p in range(-2*q, 2*q+1):
                    x = F(p, q)
                    lo = grid[bisect_left(grid, x) - 1]
                    hi = grid[bisect_right(grid, x)]
                    self.assertEqual(bracket(x, limit), (lo, hi))
                    self.assertTrue(verify(x, limit, (lo, hi)))
                    oracle = x if x.denominator <= limit else min(
                        (lo, hi), key=lambda y: (abs(x-y), y))
                    self.assertEqual(nearest(x, limit), oracle)
                    count += 1
        self.assertEqual(count, 39886)

    def test_mediant_reconstruction(self):
        for q in range(2, 61):
            for p in range(-q, q+1):
                if gcd(p, q) != 1:
                    continue
                lo, hi = parents(F(p, q))
                self.assertEqual(lo.numerator + hi.numerator, p)
                self.assertEqual(lo.denominator + hi.denominator, q)
                self.assertEqual(hi.numerator*lo.denominator -
                                 lo.numerator*hi.denominator, 1)

    def test_integers_and_ties(self):
        self.assertEqual(bracket(-2, 4), (F(-9, 4), F(-7, 4)))
        self.assertEqual(nearest(-2, 4), -2)
        self.assertEqual(nearest(F(-1, 2), 1), -1)
        self.assertEqual(nearest(F(1, 2), 1), 0)
        self.assertEqual(nearest(F(3, 4), 2), F(1, 2))

    def test_run_compression(self):
        limit = 10**10000
        for x, expected in [(F(1, 5*limit), (0, F(1, limit))),
                            (F(-1, 5*limit), (F(-1, limit), 0))]:
            self.assertEqual(bracket(x, limit), expected)
            self.assertTrue(verify(x, limit, expected))
        self.assertTrue(verify(F(8, 13), limit, bracket(F(8, 13), limit)))

    def test_long_euclidean_chain(self):
        a, b = 1, 2
        for _ in range(2000):
            a, b = b, a+b
        x = F(a, b)
        for k in (b//3, b//2, b-2, b-1, b, b+1):
            self.assertTrue(verify(x, k, bracket(x, k)))

    def test_translation_and_reflection(self):
        for x in (F(5, 8), F(-31, 23), F(67, 5)):
            for k in (2, 4, 7, 100):
                a, b = bracket(x, k)
                self.assertEqual(bracket(-x, k), (-b, -a))
                self.assertEqual(bracket(x-23, k), (a-23, b-23))

    def test_invalid_certificates(self):
        x = F(3, 7)
        for pair in ((0, 1), (0, x), (F(1, 2), F(1, 3)), (F(2, 5), F(1, 2)),
                     (0.0, 1), (True, 1), (0, 1, 2), "01", None):
            self.assertFalse(verify(x, 3, pair))
        self.assertFalse(verify(x, 10, bracket(x, 3)))
        self.assertFalse(verify(x, 30, bracket(x, 10)))

    def test_contract(self):
        for bad in (3.0, True, "2", None):
            with self.assertRaises(TypeError):
                bracket(bad, 5)
            with self.assertRaises(TypeError):
                nearest(3, bad)
        for k in (-1, 0):
            with self.assertRaises(ValueError):
                bracket(F(1, 3), k)
            with self.assertRaises(ValueError):
                verify(0, k, (0, 1))
        with self.assertRaises(ValueError):
            parents(5)


if __name__ == "__main__":
    unittest.main()

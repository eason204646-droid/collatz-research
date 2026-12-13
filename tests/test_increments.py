import unittest
from fractions import Fraction as F

from collatz.collision import advance, exact_masses
from collatz.increments import exact_parts, excess, finite_parts


def first_hit(x, depth):
    for t in range(depth+1):
        if x == 1:
            return t
        x = 3*x+1
        while not x % 2:
            x //= 2
    return None


class IncrementTests(unittest.TestCase):
    def test_fixed_threshold_and_first_hit(self):
        for j in range(1, 11):
            m = exact_masses(1 << j, j)
            next_m = exact_masses(1 << j, j+1)
            direct = sum((F(1, x) for x in range(1, 1 << j, 2)
                          if first_hit(x, j+1) == j+1), F(0))
            for h in (F(1, j), F(1), F(1, 39), F(2, 87)):
                gain, loss, total = exact_parts(m, h)
                self.assertEqual(gain-loss, excess(next_m, h)-excess(m, h))
                self.assertEqual(total, direct)
                self.assertLessEqual(loss, total)
                self.assertGreaterEqual(gain, 0)

    def test_integer_enclosures(self):
        for j in range(1, 11):
            weights = exact_masses(1 << j, j)
            g, l, t = exact_parts(weights, F(1, j))
            for precision in (j, 32, 80):
                for band, value in zip(finite_parts(j, precision), (g, l, g-l, t),
                                       strict=True):
                    self.assertTrue(band.contains(value))
                    lo, hi = band.scaled(12)
                    self.assertLessEqual(lo, value*10**12)
                    self.assertLessEqual(value*10**12, hi)

    def test_cut_mass_equality_and_several_siblings(self):
        # U(3) = U(13) = U(53) = 5, U(5) = U(21) = 1.
        weights = {1: F(12), 3: F(1, 2), 13: F(1), 53: F(5, 2),
                   5: F(1), 21: F(3)}
        self.assertEqual(exact_parts(weights, F(1)), (F(3, 2), F(2), F(4)))
        self.assertEqual(excess(advance(weights)[0], F(1))-excess(weights, F(1)),
                         F(-1, 2))
        with self.assertRaises(ValueError):
            exact_parts(weights, F(0))

    def test_adjacent_depths_on_a_moving_orbit(self):
        weights = {x: F(1, x) for x in range(1, 201, 2)}
        for _ in range(28):
            next_weights = advance(weights)[0]
            for x, w in weights.items():
                y = 3*x+1
                while y % 2 == 0:
                    y //= 2
                self.assertGreaterEqual(next_weights[y], w)
            weights = next_weights

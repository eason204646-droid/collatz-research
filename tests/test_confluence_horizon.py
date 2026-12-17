"""Independent small checks of the loss bound and its scope."""

from collections import Counter
from fractions import Fraction
import unittest

from collatz.confluence_horizon import entry_bound, horizon_bound
from collatz.confluence_phases import block_maximum, late_entries, trace


class HorizonTests(unittest.TestCase):
    def test_exact_entry_bounds(self):
        self.assertEqual(entry_bound(0), 0)
        self.assertEqual(entry_bound(1), Fraction(4, 9))
        self.assertEqual(entry_bound(2), Fraction(20, 27))
        for n in range(1, 65):
            self.assertLess(entry_bound(n), Fraction(n, 2))
        with self.assertRaises(ValueError):
            entry_bound(-1)

    def test_bound_for_actual_mechanical_phases(self):
        for rho0 in (Fraction(1), Fraction(4, 3), Fraction(149, 100)):
            rho = rho0
            weighted_sum = Fraction(0)
            for n in range(1, 65):
                a = 1 if 3 * rho < 4 else 2
                rho *= Fraction(3, 2**a)
                weighted_sum += rho0 / (3 * rho)
                self.assertLessEqual(weighted_sum, entry_bound(n))

    def test_small_finite_root_certificates(self):
        for width in (1, 3, 4, 7, 8, 16, 32):
            first, horizon, loss = horizon_bound(width)
            roots = [4 + 6 * k for k in range(len(range(5, 2 * width, 8)))]
            self.assertEqual(roots, list(range(4, first, 6)))
            self.assertLessEqual(loss, first)
            maximum, _ = block_maximum(64)
            self.assertGreater(loss + Fraction(3, 2) * maximum, first)
            self.assertEqual(horizon % 64, 0)
            counts = late_entries(width)
            self.assertEqual(counts['starts'], len(roots))
            self.assertEqual(counts['starts'] + counts['splits'], counts['stops'])
        with self.assertRaises(ValueError):
            horizon_bound(0)

    def test_full_certificate_arithmetic(self):
        first, horizon, loss = horizon_bound(1 << 18)
        self.assertEqual((first, horizon), (393220, 1074880))
        self.assertEqual(horizon // 64, 16795)
        self.assertLess(loss, first)
        # For 33A both signs of the crossing time require the original
        # width, a stricter check than the offset bound used in 34B.
        maximum, _ = block_maximum(64)
        margin = (1 << 18) - (horizon // 64) * maximum
        self.assertGreater(margin, 0)
        self.assertEqual(margin, Fraction(56659522257556418834467767237059,
                                         4823171785980154710959722177536))

    def test_two_step_infinite_families(self):
        for t in list(range(100)) + [2**128, 2**128 + 1, 3**500]:
            for h in (10 + 48 * t, 40 + 48 * t):
                counts = Counter()
                trace(0, h, counts, all_phases=True, limit=3)
                self.assertEqual(counts['starts'] + counts['splits'], counts['stops'])
                self.assertEqual(counts['max_depth'], 2)
                self.assertEqual(counts['stops'], 2)

    def test_arbitrary_word_can_align_from_legal_offset(self):
        word = [int(a) for a in '12121122222222']
        g, h, rho = 0, 4, Fraction(1)
        original = Fraction(h, 1)
        loss = Fraction(0)
        exponents = []
        lo, hi, power, total = Fraction(1), Fraction(3, 2), 1, 0
        first_empty = None
        for n, a in enumerate(word, 1):
            residual = 3 * h + 1 - 2**g
            self.assertGreater(residual, 0)
            order = (residual & -residual).bit_length() - 1
            ceiling = g + a
            self.assertNotEqual(order, ceiling)
            loss += (1 - Fraction(1, 2**g)) / (3 * rho)
            e = min(order, ceiling)
            exponents.append(e)
            g, h = ceiling - e, residual >> e
            rho *= Fraction(3, 2**a)
            self.assertEqual(Fraction(h, 2**g) / rho, original - loss)
            total += a
            power *= 3
            lo = max(lo, Fraction(2**total, power))
            hi = min(hi, Fraction(2**(total + 1), power))
            if lo >= hi and first_empty is None:
                first_empty = n
        self.assertEqual(exponents, [1, 1, 1, 1, 1, 1, 1, 2, 2, 4, 1, 1, 2, 3])
        self.assertEqual((g, h), (2, 1))
        self.assertEqual(3 * h + 1 - 2**g, 0)
        self.assertEqual(first_empty, 6)


if __name__ == '__main__':
    unittest.main()

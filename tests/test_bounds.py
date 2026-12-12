import unittest
from fractions import Fraction as F

from collatz.bounds import (WEAK, STRONG, check_small, alpha_bounds,
                            make_bands, verify_bands, verify_tail,
                            verify_asymptotic, log_ratio_bounds)
from collatz.intervals import log_bounds


class ProofTests(unittest.TestCase):
    def test_rational_logs(self):
        for z in (3, 17):
            v, w = log_ratio_bounds(z, 120)
            a, b = log_bounds(F(z + 1, z - 1), 100)
            self.assertLess(v, a * 2**120)
            self.assertLess(b * 2**120, w)
        lo, hi = alpha_bounds(120)
        self.assertLess(F(1054, 665), lo)
        self.assertLess(hi, F(9971, 6291))

    def test_tilts_and_long_tail(self):
        WEAK.verify()
        STRONG.verify()
        verify_tail(WEAK, F("14.3"), 8, 26000)
        verify_tail(STRONG, F("5.055"), 1, 26000)
        verify_asymptotic(F(1, 5), F("0.14643"), F(3))
        with self.assertRaises(ArithmeticError):
            verify_asymptotic(F(1, 5), F("0.14644"), F(3))

    def test_all_early_scales(self):
        bands = make_bands(15, 25999)
        self.assertEqual((bands[0][0], bands[-1][-1]), (15, 25999))
        brackets = verify_bands(bands, STRONG, 18000)
        self.assertEqual(len(brackets), 72)
        lo, hi = alpha_bounds(18000)
        w = brackets[2]
        self.assertFalse(w.valid(lo, hi, 17, w.b + w.d))
        self.assertTrue(w.valid(lo, hi, 17, w.b + w.d - 1))

    def test_small(self):
        self.assertEqual(check_small(), (1195742, 224))


if __name__ == "__main__":
    unittest.main()

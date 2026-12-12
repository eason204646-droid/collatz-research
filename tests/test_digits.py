import unittest
from fractions import Fraction as F

from collatz.digits import (constructed, family_counts, top_fraction,
                            fraction_digits, leading_data)
from collatz.words import odd_path


class DigitsTests(unittest.TestCase):
    def test_radices_and_rotation(self):
        for base in (2, 3, 6):
            for x in range(1, 1025):
                k, power = leading_data(x, base)
                self.assertTrue(power <= x < base*power)
                self.assertEqual(power, base**k)
                if base == 2:
                    self.assertEqual(fraction_digits(x, 2, 6), top_fraction(x, 6))
                correction = F(3*x+1, 3*x) if x % 2 else 1
                # y/x = (rotation factor) * correction * base**integer.
                if base == 2:
                    if x % 2 == 0:
                        continue
                    y = odd_path(x, 1)[1]
                    correction *= 3
                elif base == 3:
                    y = (3*x+1)//2 if x % 2 else x//2
                    correction *= F(1, 2)
                else:
                    y = 3*x+1 if x % 2 else x//2
                    correction *= F(1, 2)
                ratio = F(y, x)/correction
                self.assertEqual(ratio.numerator, leading_data(ratio.numerator, base)[1])
                self.assertEqual(ratio.denominator, leading_data(ratio.denominator, base)[1])

    def test_dyadic_conventions(self):
        self.assertEqual(top_fraction(1, 4), 0)
        self.assertEqual(top_fraction(7, 3), 6)
        self.assertEqual(top_fraction(35, 4), 1)
        for x in range(1, 256):
            for k in range(12):
                self.assertEqual(top_fraction(x, k),
                                 int((bin(x)[3:] + '0'*k)[:k] or '0', 2))

    def test_opposite_families(self):
        for n in range(2, 100):
            for v in (1, 2):
                path = list(constructed(n, v))
                self.assertEqual(odd_path(path[0], n-1), path)
                self.assertEqual(len(set(path)), n)
                result = family_counts(n, v)
                self.assertEqual(n, sum(result["hamming_histogram"]))
                self.assertEqual(F(result["ones_fraction"]),
                                 F(sum(result["ones_per_position"]),
                                   n*result["positions"]))


if __name__ == "__main__":
    unittest.main()

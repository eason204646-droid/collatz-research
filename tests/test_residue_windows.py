import unittest
from collections import Counter
from fractions import Fraction


def first_hit(n, z):
    for t in range(500):
        if n <= z:
            return n, t
        n = (3 * n + 1) // 2 if n % 2 else n // 2
    raise ArithmeticError('finite test trajectory did not hit the threshold')


class ResidueWindowTests(unittest.TestCase):
    def test_renormalizing_branches_give_full_symbol_codes(self):
        # Enumerate lifts and verify the itinerary, not just the mod-9 table.
        for precision in range(2, 9):
            modulus = 3**precision
            codes = set()
            for z in range(1, modulus, 3):
                code = []
                for _ in range(precision - 1):
                    code.append(z % 9)
                    a, shifted = next((a, z << a) for a in range(6)
                                      if (z << a) % 9 == 2)
                    self.assertLessEqual(a, 5)
                    z = (2 * shifted - 1) // 3
                    self.assertEqual(z % 3, 1)
                codes.add(tuple(code))
            self.assertEqual(len(codes), 3**(precision - 1))

    def test_shifted_clock_on_image_progressions(self):
        # Independently enumerate the forward labels and the labels obtained
        # from the exact affine image of each starting congruence class.
        z, lower, upper = 23, 192, 900
        for k, j in ((1, 1), (2, 0), (3, 1)):
            scale, q = 2**k, 2**k * 3**j
            for r in range(q):
                first = lower + 1 + (r - lower - 1) % q
                slope, intercept = 1, 0
                x = first
                for i in range(k):
                    if x % 2:
                        slope *= 3
                        intercept = 3 * intercept + 2**i
                        x = (3 * x + 1) // 2
                    else:
                        x //= 2
                period = slope * 3**j
                limit = (slope * upper + intercept) // scale
                original = [(n, *first_hit(n, z)) for n in range(first, upper + 1, q)]
                images = [(y, *first_hit(y, z)) for y in range(x, limit + 1, period)]
                for w in (2, 5, 9):
                    for h in range(w):
                        a = Counter()
                        for n, hit, t in original:
                            a[hit, (t + h) // w] += Fraction(1, n)
                        b = Counter()
                        shift, offset = divmod(h + k, w)
                        for y, hit, t in images:
                            b[hit, shift + (t + offset) // w] += Fraction(
                                slope, scale * y - intercept)
                        self.assertEqual(a, b, (k, j, r, w, h))

    def test_each_finite_clock_crosses_one_offset(self):
        w = 11
        for z in (1, 11, 23):
            for n in range(z + 1, 180):
                y = (3 * n + 1) // 2 if n % 2 else n // 2
                hit, t = first_hit(n, z)
                next_hit, next_t = first_hit(y, z)
                self.assertEqual(hit, next_hit)
                self.assertEqual(sum((t + h) // w != (next_t + h) // w
                                     for h in range(w)), 1)

import unittest
from itertools import product
from fractions import Fraction as F

from collatz.windows import (
    check_constants, affine, address, contribution, stop, witnesses,
)


class WindowTests(unittest.TestCase):
    def test_constants(self):
        check_constants()

    def test_parity_address(self):
        for x in range(1 << 11):
            z = x
            bits = []
            for _ in range(11):
                bits.append(z % 2)
                z = (3*z+1)//2 if z % 2 else z//2
            self.assertEqual(address(bits), x)
            count, b = affine(bits)
            self.assertEqual((z << 11) - b, 3**count*x)
            for i, j in ((1, 4), (2, 9), (4, 10)):
                result = sum(contribution(bits, s, t)
                             for s, t in ((0, i), (i, j), (j, 11)))
                self.assertEqual(result % (1 << 11), x)

    def test_stopping_and_sliding(self):
        for bits in product((0, 1), repeat=10):
            for target in (1, 3, 5, 7):
                last = None
                for i in range(11-target):
                    spec = stop(bits, i, target)
                    j = spec.end
                    values = [2**(r-i)*3**sum(bits[r:j]) for r in range(i, j+1)]
                    self.assertEqual(max(values), spec.size)
                    self.assertEqual(values.index(spec.size)+i, spec.cut)
                    self.assertLess(max(2**(r-i)*3**sum(bits[r:j-1])
                                        for r in range(i, j)), 1 << target)
                    self.assertTrue(1 << target <= spec.size < 3 << target)
                    self.assertLessEqual(j-i, target)
                    _, b = affine(bits[i:j])
                    self.assertLessEqual(b, (j-i)*spec.size)
                    cut = spec.cut
                    self.assertEqual(b, 3**spec.after*affine(bits[i:cut])[1]
                                     + 2**(cut-i)*affine(bits[cut:j])[1])
                    if last is not None:
                        self.assertGreaterEqual(spec.end, last.end)
                        self.assertIn(spec.total_to_end-last.total_to_end, (0, 1))
                    last = spec

    def test_adjacent_resonances(self):
        # Miniature version: D <= 2^(p-3), step 1. Here (3+2)/8 < 1.
        p = 7
        pairs = 0

        def data(m, n):
            return witnesses(m, n, 1 << (p-3), 3**n >> p, 1 << (m-p))

        for m in range(p+1, 3*p):
            for n in range(5, 13):
                for inc in (0, 1):
                    left, right = data(m, n), data(m-1, n+inc)
                    if left and right:
                        pairs += 1
                    for a, _, d in left:
                        for aa, _, dd in right:
                            self.assertEqual(F(d, a), 2*F(dd, aa))
        self.assertGreater(pairs, 0)

    def test_binary_and_ternary_first_digit(self):
        # Exact finite test with an illustrative rational tilt.
        p = F(631, 1000)
        for mod, plus in [(2, p), (3, (1-p)/(2-p))]:
            for q in (4, 6):
                for units in product(range(1, mod), repeat=q):
                    law = [F(0)]*mod
                    law[0] = F(1)
                    for u in units:
                        negative = 0 if mod == 2 else -u
                        law = [plus*law[(i-u) % mod] + (1-plus)*law[(i-negative) % mod]
                               for i in range(mod)]
                    cap = ((1+abs(1-2*p)**q)/2 if mod == 2 else
                           (1+2*((1+3*(p/(2-p))**2)/4)**(q//2))/3)
                    self.assertLessEqual(max(law), cap)


if __name__ == "__main__":
    unittest.main()

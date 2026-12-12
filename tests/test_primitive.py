import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from collatz.primitive import (
    SCALE, TABLE, binary_weights, check_moments, primitive_fourth,
    read_record, scan_ternary, square_cyclic, upper_ternary, verify_increment,
)
from collatz.windows import affine, address, stop


class PrimitiveTests(unittest.TestCase):
    def test_records(self):
        values = check_moments()
        self.assertLess(values[0]**4, F(".00461"))
        self.assertLess(values[1]**4, F(".000061"))
        self.assertLess(values[2]**4, F(".00081"))
        raw = Path(TABLE).read_text(encoding="ascii")
        depth, denominator, mass, value = read_record(raw)
        self.assertEqual(depth, 16)
        self.assertEqual(denominator, SCALE)
        self.assertEqual(mass, SCALE+45956638)
        self.assertEqual(value,
                         112741441824948226287674017907319093410322251880752058)
        with self.assertRaises(ArithmeticError):
            verify_increment(3, depth, denominator, mass, value,
                             F("1.004"), F(".004"))
        with self.assertRaises(ArithmeticError):
            read_record(raw.replace("86093443 4 ", "86093443 1 "))

    def test_primitive_with_naive_convolution(self):
        for base, f in [(2, binary_weights(5, 63, 37)), (3, scan_ternary(4))]:
            n = len(f)
            c = [sum(f[j]*f[(i-j) % n] for j in range(n)) for i in range(n)]
            self.assertEqual(c, square_cyclic(f))
            m = n//base
            diffs = sum((c[i]-c[j])**2 for i in range(n)
                        for j in range(i+m, n, m))
            self.assertEqual(primitive_fourth(f, base), m*diffs)

    def test_two_ternary_calculations(self):
        for depth in range(1, 6):
            f = scan_ternary(depth)
            self.assertEqual(f, upper_ternary(depth))
            self.assertGreaterEqual(sum(f), SCALE)

    def test_binary_coordinates(self):
        for n in range(1, 8):
            f = binary_weights(n, 7, 4)
            for word in product((0, 1), repeat=n):
                s = sum(word)
                self.assertEqual(f[address(word)], 7**s*4**(n-s))
                for k in range(n):
                    a, b = affine(word[:k])
                    mod = 1 << n
                    y = ((address(word[k:]) << k) - b)*pow(3**a, -1, mod)
                    self.assertEqual(address(word), y % mod)

    def test_four_window_geometry(self):
        # Small integer stand-ins: only check stopping, shape and separation
        # of the windows in time. No use of a finite Subspace threshold.
        p, r, s = 4, 4, 17
        cutoff = sum((3**j).bit_length() <= p for j in range(p+1))
        seen = set()
        for word in product((0, 1), repeat=s):
            if 3**sum(word) < 1 << s:
                continue
            first = [j+1 for j, bit in enumerate(word) if bit][cutoff-1]
            left = max(i for i in range(first) if max(
                2**(t-i)*3**sum(word[t:first]) for t in range(i, first+1)
            ) >= 1 << r)
            end = first
            for _ in range(2):
                self.assertGreaterEqual(s-end, p)
                self.assertGreater(3**sum(word[:end]), 1 << p)
                end = stop(word, end, r).end
            self.assertLess(left, first)
            last = max(s-p, end)
            seen.add(s-last)
            self.assertLess(last, s)
            # With the external prefix fixed, the final block is a unit
            # multiple of its own address at its native binary precision.
            mod = 1 << (s-last)
            _, b = affine(word[last:])
            z = (-b*pow(3**sum(word), -1, mod)) % mod
            self.assertEqual(z, pow(3**sum(word[:last]), -1, mod)
                             * address(word[last:]) % mod)
        self.assertIn(p, seen)
        self.assertTrue(any(0 < m < p for m in seen))


if __name__ == "__main__":
    unittest.main()

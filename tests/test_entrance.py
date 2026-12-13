import unittest
from fractions import Fraction as F
from itertools import product


def forward_entrances(z, steps):
    # T(x) >= x/2 gives a finite search that cannot omit a short entrance.
    found = set()
    for x in range(z + 1, (z << steps) + 1):
        y = x
        for t in range(1, steps + 1):
            y = (3*y + 1)//2 if y % 2 else y//2
            if y <= z:
                found.add((x, t, y))
                break
    return found


def reversed_entrances(z, steps):
    found = set()
    for t in range(1, steps + 1):
        for word in product((0, 1), repeat=t):
            ends = [i for i, bit in enumerate(word, 1) if bit]
            v = F(0)
            constraints = []
            for a, e in enumerate(ends, 1):
                v += F(3**(a - 1), 2**e)
                constraints.append(v + F(z * 3**a, 2**e))
            a = len(ends)
            modulus = 3**a
            residue = v.numerator * pow(v.denominator, -1, modulus) % modulus
            for y in range(z//2 + 1, z + 1):
                if y % modulus != residue or any(y <= c for c in constraints):
                    continue
                x = F(2**t, modulus) * (y - v)
                if x.denominator != 1:
                    raise ArithmeticError('congruence accepted a noninteger')
                found.add((int(x), t, y))
    return found


class EntranceTests(unittest.TestCase):
    def test_reverse_prefix_and_residue(self):
        for z in (1, 2, 3, 4, 5, 8, 9, 16, 25, 42):
            with self.subTest(z=z):
                actual = reversed_entrances(z, 9)
                self.assertEqual(actual, forward_entrances(z, 9))
                self.assertTrue(all(x == y << t for x, t, y in actual if y % 3 == 0))

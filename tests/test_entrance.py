import unittest
from collections import Counter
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
    def test_two_entrances_with_lifted_residue_and_clocks(self):
        for high, low in ((16, 8), (25, 9), (42, 11)):
            old_steps, new_steps, modulus = 7, 6, 9
            expected, actual = Counter(), Counter()
            for x, t, y in forward_entrances(high, old_steps):
                v = y
                for s in range(1, new_steps + 1):
                    v = (3*v + 1)//2 if v % 2 else v//2
                    if v <= low:
                        expected[t, y % modulus, s, v] += F(1, x)
                        break

            sources = {}
            for x, t, y in reversed_entrances(high, old_steps):
                sources.setdefault(y, Counter())[t] += F(1, x)
            for s in range(1, new_steps + 1):
                scale = 1 << s
                for word in product((0, 1), repeat=s):
                    power, offset = 1, 0
                    for i, bit in enumerate(word):
                        if bit:
                            power *= 3
                            offset = 3*offset + (1 << i)
                    lifted = power * modulus
                    inverse = pow(scale, -1, lifted)
                    for r in range(modulus):
                        residue = inverse*(offset + power*r) % lifted
                        for v in range(low//2 + 1, low + 1):
                            if v % lifted != residue:
                                continue
                            # Undo the middle segment, enforcing first entrance.
                            y = v
                            for bit in reversed(word):
                                if bit:
                                    predecessor, remainder = divmod(2*y - 1, 3)
                                    if remainder or predecessor % 2 != 1:
                                        break
                                else:
                                    predecessor = 2*y
                                if predecessor <= low:
                                    break
                                y = predecessor
                            else:
                                self.assertEqual(y % modulus, r)
                                for t, weight in sources.get(y, {}).items():
                                    actual[t, r, s, v] += weight
            self.assertTrue(expected)
            self.assertEqual(actual, expected, (high, low))

    def test_reverse_prefix_and_residue(self):
        for z in (1, 2, 3, 4, 5, 8, 9, 16, 25, 42):
            with self.subTest(z=z):
                actual = reversed_entrances(z, 9)
                self.assertEqual(actual, forward_entrances(z, 9))
                self.assertTrue(all(x == y << t for x, t, y in actual if y % 3 == 0))

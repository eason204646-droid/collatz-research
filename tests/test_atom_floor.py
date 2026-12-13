import unittest
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb

from collatz.collision import odd_image
from collatz.flux import density, step


def transport(words, tail):
    d = len(words[0])
    size = 3**d*len(tail)
    law = [F(0)]*size
    for word in words:
        b = 0
        for i, e in enumerate(word):
            b = (b << e) + 3**i
        inv = pow(2, -sum(word), size)
        for z, weight in enumerate(tail):
            r = (b + 3**d*z)*inv % size
            law[r] += F(3**d, 1 << sum(word))*weight
    return law


class AtomFloorTests(unittest.TestCase):
    def test_word_transport_and_inverse(self):
        for d in (1, 2, 3):
            words = [w for w in product(range(1, 6), repeat=d)
                     if 19*d <= 10*sum(w) <= 30*d]
            for k in (0, 1, 2):
                tail = density(k)
                actual = transport(words, tail)
                self.assertEqual(sum(actual)/len(actual),
                                 sum(F(1, 1 << sum(w)) for w in words))
                direct = []
                for y in range(len(actual)):
                    val = F(0)
                    for w in words:
                        z = y
                        for e in w:
                            z, rem = divmod((z << e)-1, 3)
                            if rem:
                                break
                        else:
                            val += F(3**d, 1 << sum(w))*tail[z % len(tail)]
                    direct.append(val)
                self.assertEqual(actual, direct)
                self.assertTrue(all(a <= b for a, b in zip(actual, density(d+k))))

    def test_increment_and_lifting(self):
        first = [(1, 3), (2, 2), (3, 1), (2, 4)]
        second = [(2,), (3,)]
        joined = [a+b for a in first for b in second]
        f = density(1)
        g = transport(second, f)
        low = transport(first, f)
        self.assertEqual(transport(first, f*3), low*3)
        high = transport(joined, f)
        self.assertEqual(transport(first, g), high)
        self.assertEqual(transport(first, [a-b for a, b in zip(g, f*3)]),
                         [a-b for a, b in zip(high, low*3)])

    def test_integer_fibre_bound(self):
        for d in range(1, 6):
            groups = defaultdict(set)
            for w in product(range(1, 5), repeat=d):
                e = sum(w)
                numerator = sum(3**i << sum(w[i+1:]) for i in range(d))
                self.assertNotIn(numerator, groups[e])
                groups[e].add(numerator)
            for e, nums in groups.items():
                for q in range(3):
                    modulus = 3**(d+q)
                    if modulus > 1 << e:
                        continue
                    by_residue = defaultdict(int)
                    for b in nums:
                        by_residue[b % modulus] += 1
                    self.assertLessEqual(max(by_residue.values()),
                                         max(nums)//modulus + 1)

    def test_routing_and_two_unit_predecessors(self):
        for k in range(1, 8):
            modulus = 3**k
            powers = {pow(2, e, modulus) for e in range(1, 2*modulus//3+1)}
            self.assertEqual(powers, {r for r in range(modulus) if r % 3})
        for y in range(1, 4097, 2):
            if not y % 3:
                continue
            pred = [((y << e)-1)//3 for e in range(1, 7) if (y << e) % 3 == 1]
            self.assertEqual({x % 3 for x in pred}, {0, 1, 2})
            self.assertTrue(all(x < 22*y and odd_image(x) == y for x in pred))

    def test_period_shift_and_threshold_exception(self):
        for n in range(1, 13):
            masses = [F(comb(m-1, n-1), 1 << m) for m in range(n, 7*n+1)]
            variation = sum(abs(a-b) for a, b in zip([0]+masses, masses+[0]))
            self.assertEqual(variation, 2*max(masses))
        # With T the first entry into [1,4] from 5 is 4, but U(5)=1.
        self.assertEqual((step(5), step(step(5)), odd_image(5)), (8, 4, 1))
        for z in (4, 15, 99):
            for x in range(z+1, 800):
                if x % 2 == 0 or odd_image(x) <= z:
                    continue
                v = step(x)
                while not v % 2:
                    self.assertGreater(v, z)
                    v = step(v)
                self.assertEqual(v, odd_image(x))

import unittest
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product

from collatz.blocks import branches


def direct(lo, hi, q, r, steps, z):
    out = set()
    for x in range(int(lo)+1, int(hi)+1):
        if x % q != r:
            continue
        y, word = x, 0
        for t in range(1, steps+1):
            word = 2*word + y % 2
            y = (3*y+1)//2 if y % 2 else y//2
            if z is not None and y <= z:
                out.add((t, word, y))
                break
        else:
            if z is None:
                out.add((steps, word, y))
    return out


def signed(k, q):
    return (k + q//2) % q - q//2


class BlockTests(unittest.TestCase):
    def test_inverse_with_odd_progressions(self):
        for lo, hi, z in [(0, 200, None), (F(21, 2), F(39, 2), 7),
                          (10, 220, 10), (F(99, 2), 50, 24),
                          (2**60, 2**60+137, 2**59)]:
            for steps in (0, 4, 8):
                parts = list(branches(lo, hi, steps, threshold=z, exact=True))
                for q in (1, 3, 5, 9, 15, 35):
                    for r in range(q):
                        image = {(b.length, b.word, y) for b in parts
                                 for y in b.endpoints(q, r, exact=True)}
                        self.assertEqual(image, direct(lo, hi, q, r, steps, z),
                                         (lo, hi, q, r, steps, z))

    def test_interval_endpoint_charge(self):
        # Lattice-point errors include words that disappear or newly appear.
        for lo, hi, z in [(100, 207, 54), (F(11, 2), 36, 4), (1, 180, None)]:
            for q, r in [(1, 0), (5, 2), (9, 8), (21, 3)]:
                variants = []
                for exact in (True, False):
                    variants.append({
                        (b.length, b.word): set(b.endpoints(q, r, exact=exact))
                        for b in branches(lo, hi, 10, threshold=z, exact=exact)
                    })
                for key in variants[0].keys() | variants[1].keys():
                    self.assertLessEqual(len(variants[0].get(key, set()) ^
                                             variants[1].get(key, set())), 4)

    def test_projection_equals_uniform_lift(self):
        for b in branches(60, 1019, 8, exact=False, threshold=42):
            a = b.word.bit_count()
            positions = [j+1 for j in range(b.length) if (b.word >> j) & 1]
            v = sum((F(3**j, 1 << t) for j, t in enumerate(positions)), F(0))
            self.assertEqual(v, F(b.offset, 1 << b.length))
            for m in range(min(3, a)+1):
                grid, weight = b.projected(m)
                mod, rho = b.progression(5, 3)
                n = mod // 3**m
                expected = Counter()
                for j in range(n):
                    start = (rho + j*3**m) % mod
                    for y in range(start, int(b.hi*b.power/(1 << b.length))+1, mod):
                        if y*(1 << b.length) > b.power*b.lo:
                            expected[y] += F(5, n)
                self.assertEqual({y: weight for y in grid}, dict(expected))

    def test_multilevel_real_cuts(self):
        # Compare three successive interval splittings with one global fair
        # bit string. Use half-integral cuts and inclusive landings.
        thresholds = (30, 15, 7)
        limit = 11
        hist = Counter()
        nodes = [(F(32), F(64), (), 0, F(1))]
        for z in thresholds:
            following = []
            for lo, hi, past, used, factor in nodes:
                for b in branches(lo, hi, limit-used, threshold=z, exact=False):
                    g = F(b.power, 1 << b.length)
                    following.append((g*b.lo, g*b.hi, past+((b.length, b.word),),
                                      used+b.length, factor*g))
            nodes = following
        for lo, hi, past, used, factor in nodes:
            hist[past] += (hi-lo)/factor/(1 << used)
        expected = Counter()
        for bits in product((0, 1), repeat=limit):
            # thresholds/g are all possible changes of the real history.
            factors = [F(1)]
            for bit in bits:
                factors.append(factors[-1]*(3 if bit else 1)/2)
            cuts = sorted({F(32), F(64)} | {z/g for z in thresholds
                          for g in factors if 32 < z/g < 64})
            for left, right in zip(cuts, cuts[1:]):
                past, word, t = (), 0, 0
                for bit, g in zip(bits, factors[1:]):
                    word, t = 2*word+bit, t+1
                    if g*right <= thresholds[len(past)]:
                        past += ((t, word),)
                        word, t = 0, 0
                        if len(past) == len(thresholds):
                            expected[past] += (right-left)/(1 << limit)
                            break
        self.assertTrue(hist)
        self.assertEqual(hist, expected)

    def test_black_triangles_with_extra_primes(self):
        # Group points from modular exponentiation. Rebuild each group by
        # the integer form of (4), even after the ternary conductor runs out.
        for q in (3**9, 5*3**7, 7*11*3**4, 65537):
            for xi in (1, 2, q-1):
                groups = defaultdict(set)
                for j in range(1, 25):
                    for l in range(-5, 100):
                        k = signed(xi*9**(j-1)*pow(2, 1-l, q), q)
                        if 0 < abs(k)*32 <= q:
                            d = (k & -k).bit_length()-1
                            groups[l+d, F(k >> d, 9**(j-1))].add((j, l))
                self.assertTrue(groups)
                for (top, core), points in groups.items():
                    predicted = set()
                    for j in range(1, 25):
                        odd = 9**(j-1)*core
                        if odd.denominator != 1 or (
                                odd - xi*9**(j-1)*pow(2, 1-top, q)) % q:
                            continue
                        for l in range(-5, min(100, top+1)):
                            if 32*abs(odd)*2**(top-l) <= q:
                                predicted.add((j, l))
                    self.assertEqual(predicted, points)

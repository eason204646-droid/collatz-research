import unittest
from collections import Counter
from fractions import Fraction
from itertools import product
from math import prod

from collatz.words import (
    code_capacity, decode, encode, fold, level, odd_path, odd_step,
    partition, source_class,
)


def paths(rs, h=0):
    if not rs:
        if h == 0:
            yield (0,)
    else:
        for nxt in range(h + rs[0] + 1):
            for tail in paths(rs[1:], nxt):
                yield (h, *tail)


class CodeTests(unittest.TestCase):
    def test_all_small_folded_paths(self):
        for length in range(8):
            for rs in product(range(2), repeat=length):
                seen = set()
                counts = Counter()
                for heights in paths(rs):
                    bits = encode(rs, heights)
                    self.assertNotIn(bits, seen)
                    seen.add(bits)
                    high = sum(h > 0 for h in heights)
                    counts[high] += 1
                    self.assertEqual(bits.count("1"), high)
                    self.assertEqual(bits.count("0"), sum(rs))
                    self.assertFalse(bits.endswith("1"))
                    self.assertEqual(decode(rs, bits), list(heights))
                for high, number in counts.items():
                    self.assertLessEqual(number, code_capacity(sum(rs), high))
                for t in (Fraction(1, 5), Fraction(2, 3)):
                    w = partition(rs, t)
                    self.assertEqual(w[0], sum(n * t**k for k, n in counts.items()))
                    u = 1 / (1 - t)
                    self.assertEqual(sum(v * u**b for b, v in w.items()), u**sum(rs))

    def test_actual_transitions_and_residues(self):
        for x in range(1, 8192, 2):
            states = odd_path(x, 14)
            vs = [odd_step(z)[1] for z in states[:-1]]
            res, mod = source_class(vs)
            self.assertEqual(res, x % mod)
            self.assertEqual(mod, 2 * prod(2**v for v in vs))
            floor = min(states)
            rs, bs = fold(states, floor)
            self.assertEqual(vs, [1 + r + a - b
                                  for r, a, b in zip(rs, bs, bs[1:])])
            lo = [i for i, b in enumerate(bs) if b == 0]
            i, j = lo[0], lo[-1]
            encoded = encode(rs[i:j], bs[i:j+1])
            self.assertEqual(decode(rs[i:j], encoded), bs[i:j+1])
            self.assertGreater(source_class(vs[i:j])[1], 3**(j-i))

    def test_rejections(self):
        for rs, bits in [([1], "1"), ([0], "0"), ([1], ""), ([1], "z")]:
            with self.assertRaises(ValueError):
                decode(rs, bits)
        with self.assertRaises(ValueError):
            encode([0, 0], [0, 1, 0])
        with self.assertRaises(ValueError):
            level(8, 9)
        with self.assertRaises(ValueError):
            fold([5, 7], 1)
        with self.assertRaises(ValueError):
            odd_step(4)
        with self.assertRaises(ValueError):
            source_class([1, 0])


if __name__ == "__main__":
    unittest.main()

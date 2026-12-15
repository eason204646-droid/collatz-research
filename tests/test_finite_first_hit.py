"""Check the two distinct starting points in notes/finite-first-hit.md."""

import unittest
from math import isqrt


def heads(d):
    """Generate (x_w,w) by inverting d steps from every allowed branch."""
    def invert(x, word, remaining):
        if len(word) == d:
            yield x, word
            return
        for e in range(1, remaining - (d - len(word)) + 2):
            predecessor, rem = divmod((x << e) - 1, 3)
            if not rem:
                yield from invert(predecessor, word + (e,), remaining - e)

    for r in range(2, 2*d + 1):
        yield from invert((4**r - 1)//3, (), 10*d)


def forward(z, d):
    # For d = 1, 2, 3 the tail consists of exactly one odd step.
    x = 3*z + 1
    x //= x & -x
    if x < 32:
        return None
    y = x
    word = []
    for _ in range(d):
        y = 3*y + 1
        e = (y & -y).bit_length() - 1
        y >>= e
        word.append(e)
    t = 3*y + 1
    if y == 1 or t & (t - 1) or t > 4**(2*d) or sum(word) > 10*d:
        return None
    return x, tuple(reversed(word))


class FiniteFirstHitTest(unittest.TestCase):
    def test_head_counts(self):
        expected = [(5, 3), (60, 59), (669, 667), (8399, 8382)]
        for d, counts in enumerate(expected, 1):
            xs = [x for x, _ in heads(d)]
            self.assertEqual(len(xs), len(set(xs)))
            self.assertEqual((len(xs), sum(x >= 2**(5*isqrt(d)) for x in xs)), counts)

    def test_full_start_vs_head(self):
        for d, head_count, full_count in [(1, 1, 1), (2, 20, 31), (3, 182, 341)]:
            limit = 2**(7*d)
            selected = [(x, w) for x, w in heads(d) if x >= 32]
            self.assertEqual(sum(x <= limit for x, _ in selected), head_count)
            inverse = {}
            for x, w in selected:
                t = 2*x
                while t <= 3*limit + 1:
                    z, rem = divmod(t-1, 3)
                    if not rem:
                        self.assertNotIn(z, inverse)
                        inverse[z] = (x, w)
                    t *= 2
            direct = {z: row for z in range(1, limit+1, 2)
                      if (row := forward(z, d)) is not None}
            self.assertEqual(len(direct), full_count)
            self.assertEqual(inverse, direct)

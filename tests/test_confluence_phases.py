"""Boundary checks for mechanical phases and odd trajectories in [m,2m)."""

from collections import Counter
from fractions import Fraction
from math import gcd
import unittest

from collatz.confluence_phases import block_maximum, trace
from collatz.words import odd_step


class PhaseTests(unittest.TestCase):
    def test_right_continuous_block(self):
        # At 4/3 the second phase resets to 1. At 1 it is 3/2.
        self.assertEqual(block_maximum(2), (Fraction(7, 12), Fraction(4, 3)))
        with self.assertRaises(ValueError):
            block_maximum(0)

    def test_inadmissible_offset_and_timeout_fail_closed(self):
        # h=6 is even but cannot equal (3d+1)/4. A real mechanical suffix
        # from t=6 reaches Q=0, so the phase test must reject this root.
        with self.assertRaisesRegex(SystemExit, r'\(20, 2, 1, 0,'):
            trace(0, 6, Counter(), all_phases=True)
        with self.assertRaisesRegex(SystemExit, r'\(0, 4, 1, -12,'):
            trace(4, 1, Counter(), all_phases=False)
        with self.assertRaisesRegex(SystemExit, 'unresolved'):
            trace(0, 4, Counter(), all_phases=True, limit=0)

    def test_two_sided_mechanical_sources(self):
        def level(t):
            if t >= 0:
                return (3**t).bit_length() - 1
            return -(3**(-t)).bit_length()

        for horizon, depth in ((1, 4), (3, 3), (4, 2), (5, 3)):
            times = range(-depth, horizon + 1)
            exps = [level(t) - level(-depth) for t in times]
            transitions = horizon + depth
            modulus = 2 << exps[-1]
            constant = sum(3**(transitions - i - 1) << e
                           for i, e in enumerate(exps[:-1]))
            residue = ((modulus // 2 - constant) *
                       pow(3**transitions, -1, modulus)) % modulus
            source = modulus + residue
            orbit = [source]
            for i in range(transitions):
                nxt, exponent = odd_step(orbit[-1])
                self.assertEqual(exponent, exps[i + 1] - exps[i])
                orbit.append(nxt)

            m = orbit[depth]
            self.assertEqual(m, min(orbit))
            self.assertLess(max(orbit), 2 * m)
            targets = set(orbit[depth:])
            for z in range(1, m, 2):
                x = z
                for _ in range(depth):
                    x, _ = odd_step(x)
                    self.assertNotIn(x, targets)

    def test_narrow_band_on_actual_integers(self):
        for m in range(2, 401):
            q = 1
            while 3**q < m:
                q += 1
            words = set()
            for start in range(m | 1, 2 * m, 2):
                x, word = start, []
                for _ in range(2 * q + 1):
                    x, e = odd_step(x)
                    if not m <= x < 2 * m:
                        break
                    word.append(e)
                    if len(word) == q:
                        self.assertNotIn(tuple(word), words)
                        words.add(tuple(word))
                else:
                    self.fail(f'band did not exit: {(m, start)}')
            self.assertLessEqual(len(words), q + 1)

    def test_adjacent_cycle_words(self):
        # Form every transitive rank rotation of these lengths, and compute
        # constants of the full words directly, without a Collatz orbit.
        for u in range(2, 65):
            for shift in range(1, u):
                if gcd(shift, u) != 1:
                    continue
                def code(rank):
                    word = [1 + ((rank + i * shift) % u >= u - shift) for i in range(u)]
                    return word, sum(3**(u - i - 1) << sum(word[:i]) for i in range(u))

                left, c1 = code(u - shift - 1)
                right, c2 = code(u - shift)
                self.assertEqual(left[:2], [1, 2])
                self.assertEqual(right[:2], [2, 1])
                self.assertEqual(left[2:], right[2:])
                self.assertEqual(c2 - c1, 2 * 3**(u - 2))

    def test_real_band_cycle_requires_integer_scope(self):
        # The real branch map can have cycles. The integer-cycle proof uses
        # the integer gap between adjacent ranks in its divisibility step.
        m = 4
        cycle = [Fraction(23, 5), Fraction(37, 5), Fraction(29, 5)]
        threshold = Fraction(4 * m - 1, 3)
        word = []
        for x, y in zip(cycle, cycle[1:] + cycle[:1]):
            self.assertTrue(m <= x < 2 * m)
            e = 1 if x < threshold else 2
            word.append(e)
            self.assertEqual((3 * x + 1) / 2**e, y)
        self.assertEqual(word, [1, 2, 2])
        self.assertEqual((2**sum(word) - 3**len(word)) *
                         (cycle[2] - cycle[0]), 2 * 3**(len(word) - 2))

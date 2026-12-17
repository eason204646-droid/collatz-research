"""Small exact checks of the all-phase residue sieve in proposition 34D."""

from fractions import Fraction
from itertools import combinations, product
from math import comb
import unittest


def phase_words(steps: int) -> dict[tuple[int, ...], Fraction]:
    """Return one exact phase for every word, sampling cuts and open cells."""
    cuts = {Fraction(1)}
    for i in range(1, steps + 1):
        for j in range(2 * steps + 3):
            phase = Fraction(1 << j, 3**i)
            if 1 < phase < Fraction(3, 2):
                cuts.add(phase)

    ordered = sorted(cuts)
    samples = set(ordered)
    samples.update((left + right) / 2
                   for left, right in zip(ordered, ordered[1:] + [Fraction(3, 2)]))

    words = {}
    for initial in samples:
        phase = initial
        word = []
        for _ in range(steps):
            a = 1 if 3 * phase < 4 else 2
            word.append(a)
            phase *= Fraction(3, 2**a)
        words.setdefault(tuple(word), initial)
    return words


def interval_phase_words(steps: int) -> dict[tuple[int, ...], tuple[Fraction, Fraction]]:
    """Independently intersect the phase constraints of each binary word."""
    result = {}
    for word in product((1, 2), repeat=steps):
        left, right = Fraction(1), Fraction(3, 2)
        cumulative = 0
        for i, a in enumerate(word, start=1):
            cut = Fraction(4 * 2**cumulative, 3**i)
            if a == 1:
                right = min(right, cut)
            else:
                left = max(left, cut)
            cumulative += a
        if left < right:
            result[word] = (left, right)
    return result


def positive_compositions(parts: int, total: int):
    """Yield ordered positive integer compositions of total."""
    for cuts in combinations(range(1, total), parts - 1):
        endpoints = (0, *cuts, total)
        yield tuple(right - left for left, right in zip(endpoints, endpoints[1:]))


def successful_prefix(
    g: int, h: int, word: tuple[int, ...]
) -> tuple[bool, tuple[int, ...], int]:
    """Check whether the prescribed mechanical word gives a success prefix."""
    exponents = []
    for a in word:
        residual = 3 * h + 1 - (1 << g)
        if residual <= 0:
            return False, (), h
        order = (residual & -residual).bit_length() - 1
        ceiling = g + a
        if order == ceiling:
            return False, (), h
        exponent = min(order, ceiling)
        exponents.append(exponent)
        g = ceiling - exponent
        h = residual >> exponent
    return True, tuple(exponents), h


def residue_union(steps: int, length: int, words: tuple[tuple[int, ...], ...]) -> set[int]:
    """Build the necessary k classes for all feasible exponent compositions."""
    modulus = 1 << length
    residues = set()
    for word in words:
        a_prefix = [0]
        for a in word:
            a_prefix.append(a_prefix[-1] + a)
        for total in range(steps, min(length, a_prefix[-1]) + 1):
            for exponents in positive_compositions(steps, total):
                e_prefix = [0]
                for exponent in exponents:
                    e_prefix.append(e_prefix[-1] + exponent)
                terminal_parity = int(total < a_prefix[-1])
                constant = sum(
                    3 ** (steps - 1 - i) * (2**e_prefix[i] - 2**a_prefix[i])
                    for i in range(steps)
                )
                if constant % 2:
                    raise RuntimeError('the expansion constant must be even')
                right = (2 ** (total - 1) * terminal_parity
                         - constant // 2 - 2 * 3**steps) % (1 << total)
                residue = right * pow(3 ** (steps + 1), -1, 1 << total) % (1 << total)
                residues.update(range(residue, modulus, 1 << total))
    return residues


class DensitySieveTests(unittest.TestCase):
    def test_long_successes_for_every_phase(self):
        # The finite sieve can retain a k even when n = floor(log_3 K).
        # Take K = 3**n and use all left endpoints of the phase partition.
        for n in range(1, 101):
            length = (3 ** (n + 1)).bit_length() - 2
            k = (-2 * pow(3, -1, 1 << length)) % (1 << length)
            self.assertLess(k, 3**n)
            self.assertEqual((4 + 6*k) % (2 << length), 0)
            phases = {Fraction(1)}
            for i in range(1, n + 1):
                power = 3**i
                phase = Fraction(1 << power.bit_length(), power)
                if 2 * phase < 3:
                    phases.add(phase)
            for phase in phases:
                totals = [(3**i * phase.numerator // phase.denominator).bit_length() - 1
                          for i in range(n + 1)]
                word = tuple(v-u for u, v in zip(totals, totals[1:]))
                success, exponents, _ = successful_prefix(0, 4 + 6*k, word)
                self.assertTrue(success, (n, phase))
                self.assertEqual(exponents, word)

    def test_phase_words_against_all_binary_word_intervals(self):
        for steps in range(9):
            with self.subTest(steps=steps):
                words = phase_words(steps)
                intervals = interval_phase_words(steps)
                self.assertEqual(set(words), set(intervals))
                self.assertLessEqual(len(words), steps + 1)
                ordered = sorted(intervals.values())
                self.assertEqual(ordered[0][0], 1)
                self.assertEqual(ordered[-1][1], Fraction(3, 2))
                for previous, current in zip(ordered, ordered[1:]):
                    self.assertEqual(previous[1], current[0])
                for word, phase in words.items():
                    left, right = intervals[word]
                    self.assertGreaterEqual(phase, left)
                    self.assertLess(phase, right)

    def test_residue_union_against_direct_numerator_congruences(self):
        expected_sizes = (4, 6, 26, 42, 183, 713)
        for steps, expected_size in enumerate(expected_sizes, start=1):
            with self.subTest(steps=steps):
                length = (3 ** (steps + 1)).bit_length() - 2
                words = tuple(interval_phase_words(steps))
                direct = set()
                for word in words:
                    for total in range(steps, sum(word) + 1):
                        count = 0
                        for exponents in positive_compositions(steps, total):
                            count += 1
                            numerator, cumulative_a, cumulative_e = 4, 0, 0
                            for a, exponent in zip(word, exponents):
                                numerator = (3 * numerator + (1 << cumulative_e)
                                             - (1 << cumulative_a))
                                cumulative_a += a
                                cumulative_e += exponent
                            parity = int(total < cumulative_a)
                            matches = [
                                offset for offset in range(1 << total)
                                if (numerator + 6 * 3**steps * offset) % (1 << (total + 1))
                                == parity * (1 << total)
                            ]
                            self.assertEqual(len(matches), 1)
                            direct.update(range(matches[0], 1 << length, 1 << total))
                        self.assertEqual(count, comb(total - 1, steps - 1))
                candidates = residue_union(steps, length, words)
                self.assertEqual(candidates, direct)
                self.assertEqual(len(candidates), expected_size)
                if steps == 2:
                    self.assertEqual(candidates, {0, 2, 3, 4, 5, 7})

    def test_binomial_tail_and_integer_parameter_bounds(self):
        self.assertLess(3**5, 2**8)
        self.assertLess(Fraction(8, 5), Fraction(13, 8))
        for steps in range(1, 81):
            for length in range(steps, 2 * steps + 1):
                tail = sum(comb(length, j) for j in range(steps, length + 1))
                weighted = sum(
                    comb(total - 1, steps - 1) * 2 ** (length - total)
                    for total in range(steps, length + 1)
                )
                self.assertEqual(tail, weighted)
                self.assertLessEqual((1 << steps) * tail, 3**length)
        for steps in range(1001):
            early_count = sum(8 + 12 * offset < steps
                              for offset in range(steps // 12 + 1))
            self.assertEqual(early_count, max(0, (steps + 3) // 12))
        for bits in range(2, 2001):
            steps = 5 * bits // 8
            length = (3 ** (steps + 1)).bit_length() - 2
            self.assertGreaterEqual(steps, 1)
            self.assertGreaterEqual(length, steps)
            self.assertLessEqual(length, bits)
            self.assertGreater(8 * (steps + 1), 5 * bits)

    def test_all_phase_successes_lie_in_the_residue_union(self):
        for steps in range(1, 9):
            with self.subTest(steps=steps):
                length = (3 ** (steps + 1)).bit_length() - 2
                words = phase_words(steps)
                self.assertLessEqual(len(words), steps + 1)
                candidates = residue_union(steps, length, tuple(words))

                for offset in range(1 << length):
                    for word in words:
                        initial_h = 4 + 6 * offset
                        success, exponents, terminal_h = successful_prefix(0, initial_h, word)
                        if success:
                            self.assertIn(offset, candidates)
                            total = sum(exponents)
                            self.assertGreaterEqual(total, steps)

                            a_prefix = [0]
                            e_prefix = [0]
                            for a, exponent in zip(word, exponents):
                                a_prefix.append(a_prefix[-1] + a)
                                e_prefix.append(e_prefix[-1] + exponent)
                            constant = sum(
                                3 ** (steps - 1 - i)
                                * (2**e_prefix[i] - 2**a_prefix[i])
                                for i in range(steps)
                            )
                            self.assertEqual(constant % 2, 0)
                            self.assertEqual(
                                2**total * terminal_h,
                                3**steps * initial_h + constant,
                            )

                            terminal_parity = int(total < a_prefix[-1])
                            self.assertEqual(terminal_h % 2, terminal_parity)
                            self.assertLessEqual(total, a_prefix[-1])
                            self.assertLessEqual(a_prefix[-1], length)
                            right = (
                                2 ** (total - 1) * terminal_parity
                                - constant // 2 - 2 * 3**steps
                            )
                            self.assertEqual(
                                (3 ** (steps + 1) * offset - right) % (1 << total),
                                0,
                            )

                tail = sum(comb(length, j) for j in range(steps, length + 1))
                weighted = sum(
                    comb(total - 1, steps - 1) * 2 ** (length - total)
                    for total in range(steps, length + 1)
                )
                self.assertEqual(tail, weighted)
                self.assertLessEqual(len(candidates), (steps + 1) * tail)


if __name__ == '__main__':
    unittest.main()

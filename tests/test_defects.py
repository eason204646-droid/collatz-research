import unittest
from fractions import Fraction as F
from itertools import product
from math import floor, prod

from collatz.defects import bound_fourth, configurations, odd_range
from collatz.narrow import moment
from collatz.windows import address


def mechanical_blocks(slope, phase, count):
    """Build by taking consecutive mechanical increments through each 2."""
    j = 0
    sizes = []
    for _ in range(count):
        size = 0
        while True:
            step = floor(phase + (j + 1) * slope) - floor(phase + j * slope)
            j += 1
            size += 1
            if step == 2:
                break
        sizes.append(size)
    return tuple(sizes)


class DefectTests(unittest.TestCase):
    def test_phase_partition(self):
        for slope in (F(8, 5), F(19, 12), F(84, 53), F(485, 306)):
            beta = slope - 1
            for count in (1, 2, 7, 14):
                cuts = sorted({0, beta, *(i % beta for i in range(1, count + 1))})
                for a, b in zip(cuts, cuts[1:]):
                    blocks = mechanical_blocks(slope, a, count)
                    self.assertEqual(blocks, mechanical_blocks(slope, (a + b) / 2, count))
                    for i in range(count):
                        for j in range(i + 1, count + 1):
                            self.assertIn(sum(blocks[i:j]), odd_range(j - i, slope, slope))

    def test_fixed_address_translation(self):
        steps = (2, 1, 2, 2, 2)
        times = [sum(steps[:j]) for j in range(len(steps) + 1)]
        k = times[-1]
        shifts = {}
        profiles = set()
        for heights in product(range(4), repeat=len(times)):
            if heights[0] > 1 or heights[-1] > 1:
                continue
            actual = [a + 1 - d for a, d in zip(times, heights)]
            if any(a >= b for a, b in zip(actual, actual[1:])):
                continue
            clipped = [max(a, b) for a, b in zip(actual, times)]
            self.assertTrue(all(a < b for a, b in zip(clipped, clipped[1:])))
            self.assertEqual((actual[0], actual[-1]), (clipped[0], clipped[-1]))
            self.assertTrue(all(0 <= a < k for a in actual[:-1]))
            original_word = tuple(int(t in actual) for t in range(k))
            clipped_word = tuple(int(t in clipped) for t in range(k))
            self.assertEqual(tuple(sum(clipped_word[a:b]) for a, b in
                                   ((0, 2), (2, 5), (5, 7), (7, 9))), (1, 2, 1, 1))
            profile = tuple((i, d) for i, d in enumerate(heights) if d >= 2)
            shift = (address(original_word) - address(clipped_word)) % (1 << k)
            self.assertEqual(shift, shifts.setdefault(profile, shift))
            profiles.add(profile)
        self.assertGreater(len(profiles), 4)
        for budget in range(len(times) - 1):
            self.assertLessEqual(sum(len(p) <= budget for p in profiles),
                                 configurations(len(times) - 2, budget))

    def test_uniform_moment(self):
        slope = F(19, 12)
        for count in (4, 8):
            cuts = [j * count // 4 for j in range(5)]
            for width in (1, 20, 113):
                bound = bound_fourth(count, width, slope, slope)
                for i in range(7):
                    blocks = mechanical_blocks(slope, F(i, 12), count)
                    exact = 16 * prod(moment(blocks, a, b, width)
                                      for a, b in zip(cuts, cuts[1:]))
                    self.assertGreaterEqual(bound, exact)

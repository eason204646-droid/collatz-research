import unittest
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import ceil
from pathlib import Path

from collatz.collision import advance, energy, exact_masses, finite_row
from collatz.flux import density, step


def predecessors(y, cap):
    # Generate odd preimages by U(4*x+1) = U(x).
    if y % 3 == 0:
        return
    x = ((4 if y % 3 == 1 else 2)*y-1)//3
    while x <= cap:
        yield x
        x = 4*x+1


def inverse_weight(y, depth, cutoff):
    if depth == 0:
        return F(1, y) if y <= cutoff else F(0)
    cap = cutoff*(1 << (depth-1))
    return sum((inverse_weight(x, depth-1, cutoff)
                for x in predecessors(y, cap)), F(0))


def physical(x, t):
    for _ in range(t):
        x = 3*x+1
        while x % 2 == 0:
            x //= 2
    return x


class CollisionTests(unittest.TestCase):
    def test_inverse_weighted_pairs(self):
        for cutoff in (1, 9, 24, 41):
            for j in range(5):
                cap = cutoff << j
                expected = {y: inverse_weight(y, j, cutoff)
                            for y in range(1, cap+1, 2)}
                actual = exact_masses(cutoff, j)
                self.assertEqual(actual, {y: v for y, v in expected.items() if v})
                targets = {x: physical(x, j) for x in range(1, cutoff+1, 2)}
                ordered = sum((F(1, x*z) for x, z in product(targets, repeat=2)
                               if targets[x] == targets[z] != 1), F(0))
                self.assertEqual(energy(actual), ordered)

    def test_finite_cutoff_boundary(self):
        for j in range(1, 11):
            old = exact_masses(1 << (j-1), j-1)
            current = exact_masses(1 << j, j)
            fixed = exact_masses(1 << (j-1), j)
            inflow = sum((u*v for a, u in old.items() for b, v in old.items()
                          if a != b and physical(a, 1) == physical(b, 1) != 1), F(0))
            outflow = sum((v*v for x, v in old.items()
                           if x > 1 and physical(x, 1) == 1), F(0))
            added = energy(current)-energy(fixed)
            self.assertEqual(energy(current)-energy(old), inflow-outflow+added)
            for precision in (j, 48, 80):
                row = finite_row(j, precision)
                for band, target in zip((row.total, row.gain, row.loss, row.extra),
                                        (energy(current), inflow, outflow, added),
                                        strict=True):
                    self.assertTrue(band.contains(target))
                    lo, hi = band.scaled(10)
                    self.assertLessEqual(lo, target*10**10)
                    self.assertLessEqual(ceil(target*10**10), hi)

    def test_discounted_trace_by_geometric_period(self):
        for j in range(1, 6):
            old, new = density(j-1), density(j)
            period = 2*len(old)
            # Include representatives of both parities of the exponent.
            for y in range(1, 82, 2):
                subtotal = F(0)
                for e in range(1, period+1):
                    x, remainder = divmod((y << e)-1, 3)
                    if not remainder:
                        subtotal += F(3, 3*x+1)*old[x % len(old)]
                self.assertEqual(subtotal/(1-F(1, 1 << period)), new[y % len(new)]/y)
        self.assertEqual(density(1), [0, 1, 2])

    def test_energy_increases_with_fixed_sources(self):
        # Check the depth-20 counterexample without using advance or odd_image.
        # The lower bound at the next depth exceeds the old upper bound.
        scale = 10**14
        old_upper, new_lower = Counter(), Counter()
        for x in range(1, 1 << 19, 2):
            y = physical(x, 19)
            z = physical(y, 1)
            if y > 1:
                old_upper[y] += (scale+x-1)//x
            if z > 1:
                new_lower[z] += scale//x
        self.assertGreater(sum(w*w for w in new_lower.values()),
                           sum(w*w for w in old_upper.values()))

        table = Path(__file__).resolve().parents[1] / "results" / "collision.txt"
        last = list(map(int, table.read_text(encoding="utf-8").splitlines()[-1].split()))
        self.assertEqual(last[0], 20)
        self.assertGreater(last[3], last[6])
        row = finite_row(20)
        for band, i in zip((row.total, row.gain, row.loss, row.extra), (1, 3, 5, 7),
                           strict=True):
            self.assertEqual(band.scaled(12), tuple(last[i:i+2]))

    def test_delayed_signed_blocks(self):
        # Finite telescoping identity in section 2.3. Counter's binary '+'
        # would silently drop negative entries, so use update/subtract.
        masses = {x: F(1, x) for x in range(1, 128, 2)}
        diff = Counter(advance(masses)[0])
        diff.subtract(masses)
        for depth in (1, 3, 7):
            result = Counter(masses)
            for k in range(8):
                layer = {x: w for x, w in diff.items() if x.bit_length() == k+1}
                lag = k//2
                for i in range(depth+lag):
                    if i >= lag:
                        result.update(layer)
                    if i < lag:
                        result.update(layer)
                    if i >= depth:
                        result.subtract(layer)
                    layer = advance(layer)[0]
            self.assertEqual(result, Counter(exact_masses(127, depth)))

    def test_negative_cycle_keeps_its_period(self):
        self.assertEqual([step(x) for x in (-5, -7, -10)], [-7, -10, -5])
        self.assertEqual([physical(-5, k) for k in range(5)], [-5, -7, -5, -7, -5])
        for n in range(1, 11):
            counts = Counter(physical(-5, k) for k in range(2*n))
            self.assertEqual(sum(v*v for v in counts.values()), 2*n*n)

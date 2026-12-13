"""Independent finite checks for notes/record-bound.md."""

from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb
import unittest

from collatz.flux import reversed_sum, step
from collatz.record_bound import (
    CLAIMS, LIMIT, ballot_counts, check_constants, inverse_mass, mass_error, record_path,
    terminal_candidates, upper_bounds,
)


def score(bits):
    out = [0]
    for bit in bits:
        out.append(out[-1] + 8*bit-5)
    return out


def projected(bits, k, budget):
    """Density of one inverse word, averaged over unknown ternary digits."""
    a = sum(bits)
    size = 3**min(a, k)
    y = reversed_sum(tuple(reversed(bits)))
    z = y.numerator * pow(y.denominator, -1, size) % size
    weight = F(size, 2**len(bits))
    # budget is 2^v. The residual kernel is 2^(s-v) for s <= v.
    clock = F(2**len(bits), 3**a)
    weight *= clock/budget if clock <= budget else 0
    return [weight if j % size == z else F() for j in range(3**k)]


class RecordTests(unittest.TestCase):
    def test_all_ballot_counts_via_first_loss(self):
        # Without a prefix constraint, let tails[n][b] count final scores < b.
        # A first loss at t has score -b in [-5,-1] and -b == 3*t mod 8.
        # Hence it has just one possible depth, and later bits are free.
        rows = ballot_counts(LIMIT)
        tails = []
        losses = []
        surviving = 1
        below = 0
        for n in range(LIMIT+1):
            if n:
                # Pascal identity for sum_{j < 5n/8} binom(n,j).
                last = (5*(n-1)-1)//8
                if (5*n-1)//8 == last:
                    below = 2*below - comb(n-1, last)
                else:
                    below = 2*below + comb(n-1, last+1)
            extra = (-5*n) % 8
            at_boundary = comb(n, (5*n+7)//8) if extra < 5 else 0
            tails.append([below + (at_boundary if extra < b else 0)
                          for b in range(6)])
            if n == 0:
                continue
            depth = (5*n) % 8
            lost = 0
            if 1 <= depth <= 5:
                lost = below - sum(count*tails[n-t][b] for t, b, count in losses)
                self.assertGreaterEqual(lost, 0)
                losses.append((n, depth, lost))
            surviving = 2*surviving - lost
            self.assertEqual(surviving, rows[n], n)

    def test_terminal_partition_from_forward_orbits(self):
        labels = set(terminal_candidates(13, 16))
        self.assertEqual(len(labels), 5919 + 47)
        for start in range(8192, 65536, 5):
            trajectory = [start]
            walk = [0]
            while trajectory[-1] > 1:
                x = trajectory[-1]
                walk.append(walk[-1] + 8*(x % 2)-5)
                trajectory.append(step(x))
            direct = [(t, y) for t, y in enumerate(trajectory)
                      if y >= 8192 and (not t or walk[t] < min(walk[:t]))]
            self.assertEqual(record_path(start), direct)
            self.assertIn(direct[-1][1], labels)
            self.assertTrue(all(y not in labels for _, y in direct[:-1]))
            self.assertEqual(start in labels, len(direct) == 1)
        self.assertEqual(record_path(8191), [])
        self.assertRaises(ValueError, record_path, 1, 12)

    def test_inverse_mass_via_periodic_gaps(self):
        # Sum the geometrically weighted gaps modulo their full periods.
        # This uses neither the density recurrence nor the inverse stack.
        laws = [[F(1)]]
        for q in range(1, 5):
            size = 3**q
            period = 2*size//3
            law = [F()] * size
            for e in range(1, period+1):
                mass = F(3 << (period-e), (1 << period)-1)
                for residue, weight in enumerate(laws[-1]):
                    law[(3*residue+1)*pow(2, -e, size) % size] += mass*weight
            laws.append(law)
        for length in range(7):
            for y in (8193, 8195, 8197, 8219):
                expected = F()
                for word in product((0, 1), repeat=length):
                    if any(v >= 0 for v in score(word)[1:]):
                        continue
                    ones = sum(word)
                    offset = reversed_sum(tuple(reversed(word)))
                    x = (y-offset)*(1 << length)/3**ones
                    if x.denominator == 1:
                        row = laws[4-ones]
                        expected += row[int(x) % len(row)] / x
                self.assertEqual(inverse_mass(y, length, 4), expected)
        self.assertRaises(ValueError, inverse_mass, 8193, 8, 4)
        self.assertRaises(ValueError, mass_error, 8192, 8999)
        self.assertLess(mass_error(8192, 10**40), F(1, 10**12))

    def test_intermediate_segment_need_not_be_strict(self):
        bits = (0, 0, 1, 1)
        self.assertTrue(all(s < 0 for s in score(bits)[1:]))
        self.assertGreater(score(bits[2:])[-1], 0)
        # Test the earlier split used to price newly rejected prefixes.
        found = False
        for word in product((0, 1), repeat=11):
            walk = score(word)
            if max(walk[1:9]) >= 0 or max(walk[9:]) < 0:
                continue
            found = True
            end = next(j for j in range(9, 12) if walk[j] >= 0)
            self.assertGreater(8*sum(word[5:end]), 5*(end-5))
        self.assertTrue(found)

    def test_ballot_from_actual_positive_integers(self):
        counts = ballot_counts(14)
        for k, expected in enumerate(counts):
            survived = 0
            for x in range(2**k, 2**(k+1)):
                odds = 0
                for t in range(1, k+1):
                    odds += x % 2
                    x = step(x)
                    if 8*odds < 5*t:
                        break
                else:
                    survived += 1
            self.assertEqual(survived, expected)
        self.assertRaises(ValueError, ballot_counts, -1)

    def test_record_and_strict_tie(self):
        ties = 0
        for bits in product((0, 1), repeat=12):
            walk = score(bits)
            t = walk.index(min(walk))
            ties += walk.count(walk[t]) > 1
            self.assertTrue(all(s < 0 for s in score(reversed(bits[:t]))[1:]))
            self.assertTrue(all(s >= 0 for s in score(bits[t:])))
            if t < len(bits):
                self.assertEqual(bits[t], 1)
        self.assertGreater(ties, 0)

    def test_count_with_moving_clock(self):
        # Compare all true preimages with an independent sum over inverse words.
        for y in (25, 37, 45, 71):
            for limit in (41, 107, 513):
                budget = F(limit, y-22)
                for t in range(9):
                    actual = 0
                    for x in range(1, limit+1):
                        bits = []
                        for _ in range(t):
                            bits.append(x % 2)
                            x = step(x)
                        if x == y and score(bits).index(min(score(bits))) == t:
                            actual += 1
                    exact, enlarged = 0, 0
                    for bits in product((0, 1), repeat=t):
                        if any(s >= 0 for s in score(bits)[1:]):
                            continue
                        z = y
                        for digit in bits:
                            z = 2*z
                            if digit:
                                z, r = divmod(z-1, 3)
                                if r:
                                    break
                        else:
                            g = F(3**sum(bits), 2**t)
                            off = reversed_sum(tuple(reversed(bits)))
                            self.assertEqual(y, off+g*z)
                            self.assertLess(off, 22)
                            exact += z <= limit
                            enlarged += g*budget >= 1
                    self.assertEqual(actual, exact)
                    self.assertLessEqual(exact, enlarged)

    def test_affine_projection(self):
        # A head with i ones consumes i digits before the tail projection.
        for length in range(7):
            for bits in product((0, 1), repeat=length):
                for cut in range(length+1):
                    head = bits[:cut]
                    a = sum(head)
                    y = reversed_sum(tuple(reversed(head)))
                    g = F(3**a, 2**cut)
                    for k in (0, 2):
                        budget = F(17, 5)
                        direct = projected(bits, a+k, budget)
                        tail = projected(bits[cut:], k, budget*g)
                        assembled = [F()] * len(direct)
                        for z, value in enumerate(tail):
                            r = y+g*z
                            idx = r.numerator*pow(r.denominator, -1, len(direct))
                            assembled[idx % len(direct)] += g*value
                        self.assertEqual(direct, assembled)

    def test_weighted_renewal(self):
        # On a finite binary tree, count all lengths by their number of ones.
        for budget in (F(1, 3), F(1), F(11, 2), F(17)):
            frontier = Counter({F(1): 1})
            total = F()
            for t in range(41):
                nxt = Counter()
                for stride, multiplicity in frontier.items():
                    if stride <= budget:
                        total += multiplicity * stride / (budget * 2**t)
                    nxt[2*stride] += multiplicity
                    nxt[2*stride/3] += multiplicity
                frontier = nxt
            self.assertLess(total, 14)

    def test_certificate_and_remainder(self):
        check_constants()
        bounds = upper_bounds([73, *CLAIMS])
        self.assertGreater(bounds[73], 1)
        for k, goal in CLAIMS.items():
            self.assertLess(bounds[k], goal)
        self.assertLess(upper_bounds([20], 90)[20], upper_bounds([20], 60)[20])
        self.assertRaises(ValueError, upper_bounds, [12])
        self.assertRaises(ValueError, upper_bounds, [26], 21)


if __name__ == "__main__":
    unittest.main()

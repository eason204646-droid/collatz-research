import unittest
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product

from collatz.flux import crossing, density, net_flow, reversed_sum, step
from collatz.windows import affine


class FluxTests(unittest.TestCase):
    def test_reverse_word_and_lift(self):
        for t in range(12):
            numerators = defaultdict(set)
            for bits in product((0, 1), repeat=t):
                a, b = affine(bits)
                modulus = 3**a
                value = reversed_sum(bits)
                self.assertEqual(2**t*value, b)
                self.assertNotIn(b, numerators[a])
                numerators[a].add(b)
                residue = b*pow(2, -t, modulus) % modulus
                y = residue + 2**t*modulus
                x, remainder = divmod((y << t) - b, modulus)
                self.assertEqual(remainder, 0)
                self.assertGreater(x, 0)
                for digit in bits:
                    self.assertEqual(digit, x % 2)
                    x = step(x)
                self.assertEqual(y, x)
                for d in {0, t//2, t}:
                    head, tail = bits[t-d:], bits[:t-d]
                    self.assertEqual(value, reversed_sum(head) +
                                     F(3**sum(head), 1 << d)*reversed_sum(tail))

    def test_geometric_gaps(self):
        # Disjoint cylinder probabilities vs direct counting on words.
        for t in range(11):
            direct = Counter()
            renewal = Counter()
            for bits in product((0, 1), repeat=t):
                a, b = affine(bits)
                direct[a, b*pow(2, -t, 3**a) % 3**a] += F(1, 1 << t)
            renewal[0, 0] = F(1, 1 << t)

            def extend(r, s, value, mass):
                for gap in range(1, t-s+1):
                    point = s+gap
                    updated = value+F(3**r, 2**point)
                    weight = mass/2**gap
                    modulus = 3**(r+1)
                    residue = (updated.numerator *
                               pow(updated.denominator, -1, modulus)) % modulus
                    renewal[r+1, residue] += weight/2**(t-point)
                    extend(r+1, point, updated, weight)

            extend(0, 0, F(0), F(1))
            self.assertEqual(direct, renewal)

    def test_both_directions(self):
        signs = set()
        for start in range(34, 500):
            x = start
            total = 0
            for _ in range(80):
                sign = crossing(x, 33)
                signs.add(sign)
                total += sign
                x = step(x)
                self.assertEqual(total, 1-int(x > 33))
        self.assertEqual(signs, {-1, 0, 1})

    def test_density_and_conservation(self):
        last = density(0)
        self.assertEqual(density(1), [0, 1, 2])
        for j in range(1, 7):
            law = density(j)
            for v in range(len(last)):
                self.assertEqual(sum(law[v::len(last)]), 3*last[v])
            for u in (1, 2, 3, 7, 11, 27, 55, 243):
                exact = sum((law[x % len(law)]/x -
                             3*last[x % len(last)]/(3*x+1)
                             for x in range(1, u+1, 2) if step(x) <= u), F(0))
                self.assertEqual(net_flow(u, law), exact)
            last = law


if __name__ == "__main__":
    unittest.main()

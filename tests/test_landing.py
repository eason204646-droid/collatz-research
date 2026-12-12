import unittest
from collections import Counter
from itertools import product
from fractions import Fraction as F

from collatz.flux import step
from collatz.windows import affine


class LandingTests(unittest.TestCase):
    def test_first_entrance(self):
        witnessed = 0
        for z in [7, 19, 41, 53, 96, 257, 719]:
            for x in range(z+1, z*10+1):
                path = [x]
                while len(path) < 26 and path[-1] > z:
                    path.append(step(path[-1]))
                y = path[-1]
                if y > z:
                    continue
                witnessed += 1
                self.assertGreater(2*y, z)
                steps = 0
                prefix = F(0)
                for e, node in enumerate(reversed(path[:-1]), 1):
                    if node % 2:
                        prefix += F(3**steps, 2**e)
                        steps += 1
                        self.assertGreater(2**e, 3**steps)
                        self.assertLess(3*prefix, steps)
                        self.assertEqual(node, F(2**e, 3**steps)*(y-prefix))
                self.assertEqual(y % 3**steps,
                                 prefix.numerator *
                                 pow(prefix.denominator, -1, 3**steps) % 3**steps)
            odds = list(range(1, z+1, 2))
            self.assertEqual(sorted(y//(y & -y) for y in range(z//2+1, z+1)),
                             odds)
        self.assertGreater(witnessed, 5000)

    def test_difference_after_summing_times(self):
        # Use complete finite Geometric(1/2) cylinders, with an explicit
        # finite cutoff on each gap. Weights are not renormalized.
        limit = 3
        top = 6
        base = 2
        r = 1

        def clock(a, total):
            return int(3**a <= 2**total <= 11*3**a)

        def residue(gaps):
            word = tuple(bit for gap in reversed(gaps)
                         for bit in [1]+[0]*(gap-1))
            a, b = affine(word)
            return b*pow(2, -len(word), 3**a) % 3**a

        gaps = range(1, limit+1)

        def admissible(u):
            return all(2**sum(u[:i]) > 3**i for i in range(1, r+1))

        for y in range(1, 51):
            direct = F(0)
            telescoped = F(0)
            for j in range(base, top+1):
                tail = Counter()
                for d in range(top-j+1):
                    for other in product(gaps, repeat=d):
                        tail[d, sum(other)] += F(1, 2**sum(other))
                for u in product(gaps, repeat=j):
                    if not admissible(u):
                        continue
                    s = sum(u)
                    mod = 3**j
                    a = residue(u)
                    current = mod*int((y-a) % mod == 0)
                    direct += F(current*clock(j, s), 2**s)
                    if j > base:
                        current -= (mod//3)*int((y-a) % (mod//3) == 0)
                    if current:
                        averaged = sum(mass*clock(j+d, s+extra)
                                       for (d, extra), mass in tail.items())
                        telescoped += F(current, 2**s)*averaged
            self.assertEqual(telescoped, direct)


if __name__ == "__main__":
    unittest.main()

import unittest
from fractions import Fraction as F
from itertools import combinations
from math import floor

from collatz.returns import (
    SMALL, count_periodic, direct_proof, large_proof, length_cap, phase_words,
    residue_list, verify_short_rotations,
)
from collatz.words import decode, fold, odd_path, source_class


class ReturnTests(unittest.TestCase):
    def test_phase_partition(self):
        for length in (1, 4, 11, 23, 42, 100):
            words = phase_words(length)
            self.assertEqual(len(words), length + 1)
            for x, y, word in words:
                self.assertLess(x, y)
                for z in (x, (x+y)/2):
                    self.assertEqual(
                        word, tuple(floor(z * 3**i).bit_length()-1 for i in range(length+1))
                    )
        self.assertEqual(verify_short_rotations(), F(2349463, 3145728))

    def test_actual_phases(self):
        # Allow an arbitrary initial height, as in the reciprocal estimate.
        length = 30
        lookup = {word: (a, b) for a, b, word in phase_words(length)}
        for x in [3**80 + j for j in range(2, 6000, 6)]:
            path = odd_path(x, length)
            m = min(path)
            self.assertGreater(m, SMALL)
            rs, bs = fold(path, m)
            xi = F(x, 2**bs[0])
            word = [0]
            for r in rs:
                word.append(word[-1]+r+1)
            left, right = lookup[tuple(word)]
            self.assertLessEqual(left*m - F(2*length, 3), xi)
            self.assertLess(xi, right*m)
        # The lemma really needs a lower bound on every departure.
        small_path = odd_path(4782995, length)
        self.assertEqual(min(small_path), 1)
        rs, _ = fold(small_path, 1)
        self.assertNotIn(tuple(i+sum(rs[:i]) for i in range(length+1)), lookup)

    def test_periodic_multisets(self):
        residues = [0, 0, 2, 4, 9]
        for a in range(-14, 15):
            for b in range(a, 40):
                actual = sum(residues.count(x % 10) for x in range(a, b))
                self.assertEqual(count_periodic(residues, 10, a, b), actual)

    def test_independent_residues_at_exception(self):
        # A second approach for all q=25 windows: generate the binary
        # codes directly, then decode and solve the affine congruence.
        for r in range(5):
            length = 19+r
            for _, _, word in phase_words(length):
                rs = [j-i-1 for i, j in zip(word, word[1:])]
                bits = sum(rs)+r
                expected = []
                for ones in combinations(range(bits-1), r):
                    code = ["0"]*bits
                    for index in ones:
                        code[index] = "1"
                    try:
                        bs = decode(rs, "".join(code))
                    except ValueError:
                        continue
                    exps = [1+s+a-b for s, a, b in zip(rs, bs, bs[1:])]
                    x, mod = source_class(exps)
                    self.assertEqual(mod, 2 << word[-1])
                    expected.extend(y for y in (x, x+mod, x+2*mod) if y % 3)
                self.assertEqual(residue_list(word, r), sorted(expected))

    def test_certificates(self):
        rows = direct_proof()
        self.assertEqual(len(rows), 516)
        self.assertEqual([r.cap for r in rows if r.q == 25], [158365])
        self.assertEqual(length_cap(3**43, 30, 11, 4, True), 13368540136)
        self.assertEqual(large_proof(), 157)


if __name__ == "__main__":
    unittest.main()

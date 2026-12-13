import unittest
from collections import Counter
from fractions import Fraction as F
from itertools import product

from collatz.narrow import (WORDS, NUMS, schedule, points, moment, histogram,
                            difference_count, grid_bound, phase_table, retained)
from collatz.windows import affine, address, contribution


def codes(blocks):
    for words in product(*(WORDS[k] for k in blocks)):
        yield tuple(map(int, ''.join(words)))


class NarrowTests(unittest.TestCase):
    def test_phase(self):
        for p,q in [(8,5), (11,7), (19,12), (7,4)]:
            for j in range(p-q):
                phase = F(j,q)
                blocks = schedule(F(p,q),phase,2*(p-q))
                self.assertEqual(sum(blocks),2*q)
                steps = [a for k in blocks for a in ((1,2) if k == 2 else (2,))]
                self.assertEqual(steps, [((i+1)*p+j)//q-(i*p+j)//q for i in range(2*q)])
            with self.assertRaises(ValueError):
                schedule(F(p,q), F(p-q,q), 1)

    def test_addresses(self):
        for k in WORDS:
            self.assertEqual([affine(w) for w in codes([k])], [(k,b) for b in NUMS[k]])
        for blocks in [(1,2), (2,1,2), (2,2,1,2)]:
            length = sum(blocks)+len(blocks)
            q = 1 << length
            actual = set()
            for start in range(q):
                x = start
                for k in blocks:
                    ones = 0
                    for _ in range(k+1):
                        ones += x%2
                        x = (3*x+1)//2 if x%2 else x//2
                    if ones != k:
                        break
                else:
                    actual.add(start)
            residues = [address(w) for w in codes(blocks)]
            self.assertEqual(sorted(residues),sorted(actual))
            self.assertEqual(histogram(blocks,length),[int(i in actual) for i in range(q)])
            for width in (1,7,29):
                bound = grid_bound(blocks,length-1,width)
                self.assertTrue(all(sum((x-a)%q <= width for x in actual) <= bound
                                    for a in actual))
        x = -5
        for y in (-7,-10,-5):
            x = (3*x+1)//2 if x%2 else x//2
            self.assertEqual(x,y)
        self.assertEqual(schedule(F(8,5), F(0),1), (2,))
        self.assertEqual(address((1,1,0)), -5%8)

    def test_spoiled_windows(self):
        # Repeated phases, both sides of a wrap, and a spoiled terminal slot.
        for p,q in [(84,53), (485,306), (1054,665)]:
            slope = F(p,q)
            u = 2*q
            blocks,rows = phase_table(24,slope,slope,F(0))
            for i,(scaled,gap) in enumerate(rows,1):
                h = F(scaled,1<<40)
                n = sum(blocks[:i])
                if not h or not gap:
                    continue
                starts = [j for j in range(u) if j*slope%1 < h]
                self.assertGreaterEqual(len(starts),h*u)
                spoiled = Counter((j+a)%u for j in starts for a in range(n+1))
                self.assertLessEqual(max(spoiled.values()), (h-retained(h,gap,1))*125000)
                for j in starts:
                    self.assertEqual(schedule(slope,j*slope%1,i),blocks[:i])

    def test_triangle_count(self):
        # Direct count over every circular interval, including odd diameters.
        for blocks in [(2,2,1,2), (1,2,2,1,2,2,1,2)]:
            q = 1 << (sum(blocks)+len(blocks))
            sources = sorted(address(w) for w in codes(blocks))
            for width in (1,3,30,q//5):
                most = max(sum((x-a)%q <= width for x in sources) for a in sources)
                for depth in (None,0,1):
                    value = 16
                    for j in range(4):
                        step = len(blocks)//4
                        value *= moment(blocks,j*step,(j+1)*step,width,depth)
                    self.assertGreaterEqual(value, most**4)

    def test_lattice(self):
        for m,n,h,r in product(range(1,10), range(1,9), (1,13,50), (1,5,19)):
            ref = [(b,d) for b in range(r) for d in range(-h,h+1) if (3**n*b+d)%(1<<m)==0]
            self.assertEqual(sorted(points(m,n,h,r)),ref)

    def test_quadruples(self):
        group = (1,2,1)
        nums = [affine(w)[1] for w in codes(group)]
        counts = Counter(a+b-c-d for a,b,c,d in product(nums,repeat=4))
        for d,v in counts.items():
            self.assertEqual(difference_count(group,d),v)
            for depth in (0,1,2):
                self.assertGreaterEqual(difference_count(group,d,depth),v)
        blocks = (2,)+group+(1,)
        q = 1 << (sum(blocks)+len(blocks))
        z = [contribution((1,1,0)+w+(0,1),3,10) for w in codes(group)]
        for width in (1,16,113,511):
            s = sum(max(0,width-abs((a+b-c-d+q//2)%q-q//2))
                    for a,b,c,d in product(z,repeat=4))
            self.assertLessEqual(F(s,width),moment(blocks,1,4,width))
            if width%8 == 0:
                self.assertEqual(F(s,width),moment(blocks,1,4,width))

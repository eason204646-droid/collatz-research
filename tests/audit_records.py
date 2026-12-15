"""Independent checks of the record witnesses, small targets and cutoff gap.

Run python -O -m tests.audit_records. This reads the archived table. Rebuild
prefix_dp separately to check exhaustiveness beyond the small direct scan.
"""

from collections import Counter
from fractions import Fraction as F
from pathlib import Path

from collatz.record_bound import upper_bounds


def check(ok, message):
    if not ok:
        raise ArithmeticError(message)


def trace(start, *, until_one=False):
    x = start
    odds = 0
    first = None
    for t in range(1, 8193):
        if x % 2:
            odds += 1
            x = (3*x + 1) // 2
        else:
            x //= 2
        if first is None and 8*odds < 5*t:
            first = (t, x)
            if not until_one:
                return first
        if until_one and x == 1:
            return first, t
    raise ArithmeticError(f'unresolved start {start}')


def audit():
    path = Path(__file__).resolve().parents[1] / 'results' / 'prefix_dp.txt'
    rows = [list(map(int, line.split())) for line in
            path.read_text(encoding='utf-8').splitlines()[1:]]
    check([r[0] for r in rows] == list(range(15, 40)), 'coverage')
    # Count words by score, without lifting residue classes.
    scores = Counter({0: 1})
    for k in range(1, 40):
        nxt = Counter()
        for score, count in scores.items():
            for new in (score + 3, score - 5):
                if new >= 0:
                    nxt[new] += count
        scores = nxt
        if k >= 15:
            _, survivors, _, last, y, _, passed = rows[k-15]
            check(survivors == sum(scores.values()), f'word count at {k}')
            check(y.bit_length() == k+1 and trace(y)[0] == last, f'witness at {k}')
            check(passed == (8 if k == 15 else 0), f'candidate count at {k}')
    lengths = [r[3] - 1 for r in rows if r[0] >= 26]
    check((min(lengths), max(lengths)) == (401, 622), 'summary range')
    candidates = []
    for y in range(1 << 15, 1 << 16):
        t, x = trace(y)
        if t > 100:
            candidates.append((y, t, x))
    check(len(candidates) == 8 and all(x >= 8192 for _, _, x in candidates),
          'small candidates')
    print('k=15:', candidates)

    # Every high record reached from below 2**40 is at most the start.
    # The table leaves only the two lowest bins of possible terminal targets.
    for k, count, longest in [(13, 5919, 171), (14, 47, 143)]:
        times = []
        for y in range(1 << k, 1 << (k+1)):
            first, steps = trace(y, until_one=True)
            if first is None or first[1] < 8192:
                times.append(steps)
        check((len(times), max(times)) == (count, longest), f'targets at {k}')
        print(f'k={k}: {len(times)} targets, at most {max(times)} T steps to 1')
    check(max(trace(y, until_one=True)[1] for y in range(2, 8192)) == 165,
          'small starts')

    # Exact decreasing partial sums as lower bounds. upper_bounds also adds
    # an infinite geometric remainder, the same for the three cutoffs.
    bounds = upper_bounds([73, 501, 502])
    z = F(16, 15)
    ratio = (z**3 + z**-5) / 2
    remainder = 216_000_000 * ratio**2601 / (1 - ratio)
    check(7_762_029 < bounds[73] - remainder <= bounds[73] < 7_762_030,
          'K=73')
    check(bounds[501] - remainder > 1 > bounds[502], 'first useful cutoff')
    print('19A: 7762029 < bound(73) < 7762030, bound(501) > 1 > bound(502)')


if __name__ == '__main__':
    audit()

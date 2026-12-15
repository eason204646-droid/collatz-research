"""Recount the middle-band fourfold differences from the low binary bits.

Run with python -O -m tests.audit_binary. The phase parameters and lattice
generator are shared with narrow.py, but the multiplicity DP works from the
opposite end and does not use NUMS, DIFF or a depth cutoff.
"""

from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import ceil, prod

from collatz.bounds import alpha_bounds, bracket_sequence, require
from collatz.narrow import (
    GRID, MIDDLE, difference_count, phase_table, points, setup,
)
from tests.audit_lattice import floors


def local_weights(k):
    # One even departure in k+1 positions. Build 2**(k+1) T**(k+1)(0)
    # using the specified affine branches, irrespective of parity at 0.
    values = []
    for even in range(k + 1):
        numerator = 0
        for t in range(k + 1):
            if t != even:
                numerator = 3 * numerator + (1 << t)
        values.append(numerator)
    return Counter(a + b - c - d for a, b, c, d in product(values, repeat=4))


WEIGHTS = {k: local_weights(k) for k in (1, 2)}


def count_binary(group, target):
    """Strip each first block by divisibility by 2**(k+1)."""
    remaining = sum(group)
    states = {target: 1}
    for k in group:
        remaining -= k
        factor = 3**remaining
        following = Counter()
        for residual, mass in states.items():
            for delta, weight in WEIGHTS[k].items():
                quotient, remainder = divmod(residual - factor * delta, 1 << (k + 1))
                if not remainder:
                    following[quotient] += mass * weight
        states = following
        if not states:
            return 0
    return states.get(0, 0)


def audit_group(blocks, start, end, width, depth):
    group = blocks[start:end]
    offset = sum(blocks[:start]) + start
    m = sum(blocks) + len(blocks) - offset
    n = sum(blocks[:end])
    radius = ceil(F(width, 1 << offset))
    limit = sum(
        max(WEIGHTS[k]) * 2**(i + sum(group[:i])) * 3**sum(group[i + 1:])
        for i, k in enumerate(group)
    )
    q, a = 2**m, 3**n
    expected = floors(radius, q, a, limit) - floors(radius, q, a, -limit - 1)
    pairs = list(points(m, n, limit, radius))
    require(len(set(pairs)) == len(pairs) == expected, 'incomplete lattice')
    moment = F(0)
    nonzero = 0
    for b, d in pairs:
        require(0 <= b < radius and abs(d) <= limit and (a*b + d) % q == 0,
                'invalid lattice point')
        exact = count_binary(group, d)
        require(exact == difference_count(group, d), f'exact mismatch: {group}, {d}')
        bound = (difference_count(group, d, depth) if d else
                 prod(6 if k == 1 else 15 for k in group))
        require(exact <= bound, f'underestimate: {group}, {d}, {depth}')
        nonzero += int(exact > 0)
        # Use the actual triangular weight, before rounding the radius up.
        moment += (2 if b else 1) * exact * F(width - (b << offset), width)
    return moment, expected, nonzero


def audit():
    lo, hi = alpha_bounds(40100)
    caps = [1 << e for e, _, _ in MIDDLE]
    blocks, phases = phase_table(max(s for _, s, _ in MIDDLE),
                                 *alpha_bounds(128), F(1, 2**44))
    lower = GRID[-1][0] + 1
    total = supported = 0
    weakest = (F(0), None)
    for cap, br, (e, size, depth) in zip(
            caps, bracket_sequence(lo, caps), MIDDLE, strict=True):
        scaled, gap = phases[size - 1]
        h = F(scaled, 2**40)
        width = cap + ceil(3*h / (4*setup(cap, br, lo, hi)))
        needed = lower * (h - F(ceil(h/gap), 125000))
        require(needed > 0 and 2*width < 2**(size + sum(blocks[:size])),
                'phase or triangle bound')
        cuts = [round(F(size*j, 4)) for j in range(5)]
        ratio = 16 / needed**4
        for start, end in zip(cuts, cuts[1:]):
            moment, count, positive = audit_group(blocks[:size], start, end, width, depth)
            ratio *= moment
            total += count
            supported += positive
        require(0 < ratio < 1, f'fourth moment bound failed at exponent {e}')
        weakest = max(weakest, (ratio, e))
        lower = cap + 1
    worst, exponent = weakest
    print(f'{len(MIDDLE)} bands, {4*len(MIDDLE)} groups, {total} lattice points, '
          f'{supported} with positive multiplicity.')
    print(f'Largest fourth-power ratio at 2^{exponent}, '
          f'rounded up to {ceil(worst * 10**6)}/1000000.')


if __name__ == '__main__':
    audit()

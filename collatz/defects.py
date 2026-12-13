"""Finite certificates for cycles allowing internal height defects."""

from fractions import Fraction as F
from math import ceil, floor

from .bounds import alpha_bounds, bracket_sequence, check_small, require
from .narrow import rectangle, setup


DENOMINATOR = 700
FIRST = 300
LAST = 40000
PHASE_BINS = 1000


def odd_range(blocks, lo, hi):
    """Possible odd counts in a complete run of blocks, at any phase."""
    least = floor(blocks / (hi - 1))
    most = ceil(blocks / (lo - 1))
    return range(least, most + 1)


def configurations(slots, defects):
    """Sum binomial(slots,j)*4**j for j <= defects, exactly."""
    term = total = 1
    for j in range(1, defects + 1):
        term = term * (slots - j + 1) * 4 // j
        total += term
    return total


def bound_fourth(count, width, lo, hi):
    """Fourth power of a uniform bound on clean addresses per interval."""
    cuts = [j * count // 4 for j in range(5)]
    possible = [odd_range(c, lo, hi) for c in cuts]
    total = 16
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        size = b - a
        best = 0
        for p in possible[i]:
            t = p + a
            radius = ((width - 1) >> t) + 1
            for n in possible[i + 1]:
                odds = n - p
                if odds not in odd_range(size, lo, hi):
                    continue
                doubles = odds - size
                require(0 <= doubles <= size, 'block count')
                # Every local 2^t/3^j is below 4 by the drift check in band().
                limit = 5 * size * 3**odds
                energy = 6**(size - doubles) * 15**doubles
                for end in possible[-1]:
                    m = end + count - t
                    if end - n not in odd_range(count - b, lo, hi):
                        continue
                    _, _, r, s = rectangle(m, n, limit, radius)
                    best = max(best, energy * (2*r + 1) * (2*s + 1))
        require(best > 0, 'group moment domain')
        total *= best
    return total


def band(lower, upper, delta, lo, hi):
    radius = F(4, lower)
    upper_slope = hi + radius
    width = 2 * upper + ceil(F(3, 2 * PHASE_BINS) / delta)
    estimate = (width.bit_length() + 12) * 492 // 1000
    for blocks in range(max(4, estimate - 4), estimate + 13, 2):
        odds = odd_range(blocks, lo, upper_slope)
        if (2 * width >= 1 << (odds.start + blocks)
                or radius * (odds.stop - 1) >= 1):
            continue
        slots = odds.stop - 2  # maximum J-1 interior indices
        defects = blocks // 200
        retained = (F(1, 2) - F(2, DENOMINATOR)
                    - F(slots, DENOMINATOR * (defects + 1)))
        if retained <= 0:
            continue
        factor = (blocks + PHASE_BINS) * configurations(slots, defects)
        value = bound_fourth(blocks, width, lo, upper_slope)
        if value * factor**4 < (retained * lower)**4:
            return blocks, defects
    return None


def prove(first=FIRST, last=LAST):
    require(10 <= first < last, 'exponent range')
    lo, hi = alpha_bounds(2 * last + 100)
    short = alpha_bounds(128)
    exponents = [first]
    while exponents[-1] < last:
        e = exponents[-1]
        exponents.append(min(last, max(e + 1, e * 101 // 100)))
    caps = [1 << e for e in exponents[1:]]
    lower = (1 << first) + 1
    for exponent, upper, bracket in zip(exponents[1:], caps,
                                        bracket_sequence(lo, caps), strict=True):
        delta = setup(upper, bracket, lo, hi)
        result = band(lower, upper, delta, *short)
        require(result is not None, f'defect certificate failed at 2^{exponent}')
        yield exponent, *result
        lower = upper + 1
    require(lower == (1 << last) + 1, 'end of defect coverage')


if __name__ == '__main__':
    check_small()
    rows = list(prove())
    print(f'{len(rows)} defect bands verified: 2^{FIRST} < u <= 2^{LAST}; '
          f'B > u/{DENOMINATOR}.')

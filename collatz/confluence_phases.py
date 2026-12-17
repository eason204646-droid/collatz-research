"""Uniform mechanical phase checks for first crossings, including time zero.

Run with python -O -m collatz.confluence_phases.  The bounds, scope and
relation to odd Collatz steps are in notes/confluence-prefix.md, section 6.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction


BLOCK = 64
WIDTH = 1 << 18
HEIGHT = 4 * WIDTH
LIMIT = 512  # Reaching this depth raises an error.


def check(ok: bool, detail: object) -> None:
    if not ok:
        raise SystemExit(f'phase check failed: {detail}')


def block_maximum(length: int) -> tuple[Fraction, Fraction]:
    """Maximum of the normalized offset sum and a maximizing starting phase."""
    if length < 1:
        raise ValueError('expected a positive block length')
    phases = [Fraction(1)]
    for i in range(1, length):
        power = 3**i
        phases.append(Fraction(1 << power.bit_length(), power))
    best = (Fraction(0), Fraction(1))
    for start in phases:
        phase, total = start, Fraction(0)
        for _ in range(length):
            total += 1 / (3 * phase)
            phase *= Fraction(3, 4) if 3 * phase >= 4 else Fraction(3, 2)
        best = max(best, (total, start))
    return best


def trace(g: int, h: int, counts: Counter, *, all_phases: bool, limit: int = LIMIT) -> None:
    """Trace [1,3/2) or the singleton {1} until every branch divides too far."""
    check(g >= 0 and h > 0 and h % 2 == int(g > 0), ('entry', g, h))
    counts['starts'] += 1
    # (g, h, lower numerator, upper numerator, denominator, elapsed steps).
    # For a singleton the two numerators remain equal. Otherwise the right
    # endpoint is excluded, even if it is exactly a cutting point.
    stack = [(g, h, 2, 3 if all_phases else 2, 2, 0)]
    while stack:
        gap, offset, lo, hi, den, depth = stack.pop()
        residual = 3 * offset + 1 - (1 << gap)
        if depth >= limit or residual <= 0:
            raise SystemExit(f'unresolved {(g, h, all_phases)} at '
                             f'{(depth, gap, offset, residual, lo, hi, den)}')
        order = (residual & -residual).bit_length() - 1
        lo *= 3
        hi *= 3
        cut = 4 * den
        if lo >= cut:
            branches = ((2, lo, hi),)
        elif hi <= cut:
            branches = ((1, lo, hi),)
        else:
            branches = ((1, lo, cut), (2, cut, hi))
            counts['splits'] += 1
        for a, left, right in branches:
            counts['edges'] += 1
            ceiling = gap + a
            if order == ceiling:
                counts['stops'] += 1
                counts['max_depth'] = max(counts['max_depth'], depth + 1)
                continue
            e = min(order, ceiling)
            if e == 0:
                raise SystemExit(f'invalid parity at {(gap, offset)}')
            stack.append((ceiling - e, residual >> e, left, right, den << a, depth + 1))


def late_entries(width: int) -> Counter:
    counts = Counter()
    for d in range(5, 2 * width, 8):
        trace(0, (3 * d + 1) // 4, counts, all_phases=True)
    check(counts['starts'] + counts['splits'] == counts['stops'], counts)
    return counts


def early_entries(width: int) -> Counter:
    counts = Counter()
    for p in range(1, width, 2):
        x, total, power = p, 0, 1
        for k in range(1, LIMIT + 1):
            numerator = 3 * x + 1
            e = (numerator & -numerator).bit_length() - 1
            total += e
            x = numerator >> e
            power *= 3
            gap = power.bit_length() - 1 - total
            if gap == 0:
                counts['odd_at_zero'] += 1
            elif gap > 0:
                trace(gap, x, counts, all_phases=False)
            else:
                trace(0, x << -gap, counts, all_phases=False)
                counts['sources'] += 1
                counts['sum_L'] += k
                counts['max_L'] = max(counts['max_L'], k)
                break
        else:
            raise SystemExit(f'no stopping bound for p={p}')
    check(counts['sources'] == width // 2 and counts['sum_L'] ==
          counts['odd_at_zero'] + counts['starts'] and
          counts['starts'] == counts['stops'] and not counts['splits'], counts)
    return counts


def main() -> None:
    bound, phase = block_maximum(BLOCK)
    check(HEIGHT % BLOCK == 0 and HEIGHT // BLOCK * bound < WIDTH, (bound, phase))
    print(f'block={BLOCK}, maximum={bound} at {phase}, width={WIDTH}', flush=True)
    late = late_entries(WIDTH)
    check(late == Counter(starts=65536, splits=166117, edges=1402078,
                          stops=231653, max_depth=184), late)
    print('s >= 0:', dict(late), flush=True)
    early = early_entries(WIDTH)
    check(early == Counter(starts=324906, edges=2032908, stops=324906,
                           max_depth=151, sources=131072, sum_L=455920,
                           max_L=85, odd_at_zero=131014), early)
    print('s < 0: ', dict(early), flush=True)
    print(f'All entries excluded for min(H, B) <= {HEIGHT}.')


if __name__ == '__main__':
    main()

"""Check first slope crossings for the 4096-step mechanical prefix.

Run with python -O -m collatz.confluence_crossing. The coverage argument is
in notes/confluence-prefix.md. No CRT representative or inverse tree is used.
"""

from __future__ import annotations

from collections import Counter


HEIGHT = 4096
STOP_LIMIT = 51


def require(condition: bool, detail: object) -> None:
    if not condition:
        raise SystemExit(f"crossing check failed: {detail}")


def valuation(value: int) -> int:
    """2-adic valuation of a strictly positive integer."""
    return (value & -value).bit_length() - 1


def prefix(height: int) -> tuple[list[int], int]:
    word = []
    power, total, constant = 1, 0, 0
    for _ in range(height):
        constant = 3 * constant + (1 << total)
        power *= 3
        next_total = power.bit_length() - 1
        word.append(next_total - total)
        total = next_total
    return word, constant // power + 1


def trace(word: list[int], time: int, g: int, h: int, counts: Counter) -> None:
    """Follow x = 2^g y_time + h until a necessary condition fails."""
    require(g >= 0 and h > 0 and h % 2 == int(g > 0), (time, g, h))
    counts['starts'] += 1
    for t in range(time, len(word)):
        counts['steps'] += 1
        limit = g + word[t]
        residual = 3 * h + 1 - (1 << g)
        if residual == 0:
            raise SystemExit(f"possible alignment at t={t + 1}, from {(t, g, h)}")
        if residual < 0:
            raise SystemExit(f"unresolved negative residual at {(t, g, h)}")
        order = valuation(residual)
        if order == limit:
            # Both terms are odd after dividing by 2^limit, forcing g' < 0.
            counts['excess'] += 1
            return
        exponent = min(order, limit)
        g, h = limit - exponent, residual >> exponent
        require(exponent >= 1 and h > 0 and h % 2 == int(g > 0), (t + 1, g, h))
    counts['end'] += 1


def nonnegative_starts(word: list[int], width: int) -> Counter:
    counts = Counter()
    for s, exponent in enumerate(word):
        if exponent == 2:
            # 2*x = y_s + d. The first step must give an even offset.
            for d in range(5, 2 * width, 8):
                trace(word, s + 1, 0, (3 * d + 1) // 4, counts)
    return counts


def negative_starts(word: list[int], width: int) -> tuple[Counter, Counter]:
    counts, lengths = Counter(), Counter()
    for p in range(1, width, 2):
        x, total, power = p, 0, 1
        for k in range(1, STOP_LIMIT + 1):
            numerator = 3 * x + 1
            exponent = valuation(numerator)
            total += exponent
            x = numerator >> exponent
            power *= 3
            gap = power.bit_length() - 1 - total
            if gap > 0:
                trace(word, 0, gap, x, counts)
            elif gap == 0:
                counts['odd_at_zero'] += 1
            else:
                # The final step can consume only N_k - F_{k-1} powers of two.
                trace(word, 0, 0, x << -gap, counts)
                lengths[k] += 1
                break
        else:
            raise SystemExit(f"missing stopping bound for p={p}")
    return counts, lengths


def main() -> None:
    word, width = prefix(HEIGHT)
    require(set(word) == {1, 2} and len(word) == 4096, 'mechanical word')
    require((sum(word), word.count(2), width) == (6492, 2396, 986), 'prefix')
    late = nonnegative_starts(word, width)
    early, lengths = negative_starts(word, width)
    length_stats = sum(lengths.values()), max(lengths), sum(k * n for k, n in lengths.items())
    require(length_stats == (493, 51, 1770), length_stats)
    require(late == Counter(starts=589416, steps=2429652, excess=588636, end=780), late)
    require(early == Counter(starts=1297, steps=8829, excess=1297, odd_at_zero=473), early)
    print(f'H={HEIGHT}, N={sum(word)}, W={width}; number, max, sum of L: {length_stats}')
    print('s >= 0:', dict(late))
    print('s < 0: ', dict(early))
    print('No aligned zero offset through the final time.')


if __name__ == '__main__':
    main()

"""Exact experiments for leading bits on two opposite families.

The trajectories are finite, with prescribed valuations. Using them to
estimate the frequency of those valuations for random starts is invalid.
"""
from fractions import Fraction as F
import json

from .bounds import require
from .words import odd_step


def leading_data(x: int, base: int) -> tuple[int, int]:
    """Return k, base**k with base**k <= x < base**(k+1)."""
    if x < 1 or base < 2:
        raise ValueError("invalid radix or input")
    lo, hi = 0, x.bit_length()
    while lo + 1 < hi:
        mid = (lo+hi)//2
        if base**mid <= x:
            lo = mid
        else:
            hi = mid
    return lo, base**lo


def fraction_digits(x: int, base: int, width: int) -> int:
    """The radix fraction after discarding the first significant digit."""
    if width < 0:
        raise ValueError("negative width")
    _, place = leading_data(x, base)
    return (x % place) * base**width // place


def top_fraction(x: int, count: int) -> int:
    """Take count bits after the leading 1. Right pad with zeros if needed."""
    if x < 1 or count < 0:
        raise ValueError("invalid bit request")
    shift = x.bit_length()-1-count
    high = x >> shift if shift >= 0 else x << -shift
    return high - (1 << count)


def constructed(count: int, valuation: int):
    """Yield x_0,...,x_(count-1) with all internal valuations 1 or 2."""
    if count <= 0 or valuation not in (1, 2):
        raise ValueError("invalid family")
    offset = -1 if valuation == 1 else 1
    power = 1
    for j in range(count):
        yield (power << (valuation*(count-j))) + offset
        power *= 3


def family_counts(n: int, v: int) -> dict:
    width = n.bit_length()-1
    require(width > 0, "at least two states needed")
    weights = [0] * (width+1)
    columns = [0] * width
    prev = 0
    for j, x in enumerate(constructed(n, v)):
        if j:
            require(odd_step(prev) == (x, v), "valuation disagrees")
            require((x > prev) == (v == 1) and x != prev, "nonmonotone family")
        prev = x
        high = top_fraction(x, width)
        weights[high.bit_count()] += 1
        for pos in range(width):
            columns[pos] += (high >> (width-1-pos)) & 1
    # Mean and second moment of (2*ones - width)/sqrt(width).
    ones = sum(i*c for i, c in enumerate(weights))
    second = F(sum((2*i-width)**2*c for i, c in enumerate(weights)), n*width)
    return {
        "n": n, "v": v, "positions": width, "ones_per_position": columns,
        "hamming_histogram": weights,
        "ones_fraction": str(F(ones, n * width)),
        "second_moment": str(second),
    }


def main():
    results = [family_counts(n, v) for n in (256, 4096, 32768) for v in (1, 2)]
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

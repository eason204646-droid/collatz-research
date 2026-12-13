"""Rigorous finite bounds for the odd-step threshold increment at h=1/j."""

import argparse
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction as F

from .collision import advance, odd_image


def excess(weights: Mapping[int, F], h: F) -> F:
    return sum((w-h for x, w in weights.items() if x != 1 and w > h), F(0))


def exact_parts(weights: Mapping[int, F], h: F) -> tuple[F, F, F]:
    """Return the merger gain, threshold loss, and unthresholded loss."""
    if h <= 0:
        raise ValueError("expected a positive threshold")
    groups = defaultdict(list)
    for x, w in weights.items():
        if x != 1:
            groups[odd_image(x)].append(w)
    first = groups.pop(1, [])
    loss = sum((w-h for w in first if w > h), F(0))
    gain = F(0)
    for group in groups.values():
        gain += sum(min(w, h) for w in group) - min(sum(group), h)
    return gain, loss, sum(first, F(0))


@dataclass(frozen=True)
class Bounds:
    lo: int
    hi: int
    scale: int

    def scaled(self, decimals: int) -> tuple[int, int]:
        n = 10**decimals
        return self.lo*n//self.scale, -(-self.hi*n//self.scale)

    def contains(self, value: F) -> bool:
        return self.lo <= value*self.scale <= self.hi


def finite_parts(j: int, precision: int = 80) -> tuple[Bounds, Bounds, Bounds, Bounds]:
    """G_j(1/j), L_j(1/j), D_j(1/j), T_j for x <= 2**j.

    Use a common denominator j * 2**precision, making h exact. For each
    monotone sum of excesses the rounding error is at most 2**(j-1) units.
    """
    if not (1 <= j <= precision):
        raise ValueError("require 1 <= j <= precision")
    h = 1 << precision
    scale = j*h
    err = 1 << (j-1)
    before = defaultdict(int)
    for x in range(1, 1 << j, 2):
        y = x
        for _ in range(j):
            if y == 1:
                break
            y = odd_image(y)
        if y != 1:
            before[y] += scale//x
    after = advance(before)[0]
    old = sum(max(w-h, 0) for w in before.values())
    new = sum(max(w-h, 0) for x, w in after.items() if x != 1)
    loss = sum(max(w-h, 0) for x, w in before.items() if odd_image(x) == 1)
    first = after.get(1, 0)
    diff = new - old
    gain = diff + loss
    if gain < 0 or not (0 <= loss <= first):
        raise ArithmeticError("invalid threshold accounting")
    return (Bounds(max(gain-err, 0), gain+2*err, scale),
            Bounds(loss, loss+err, scale),
            Bounds(diff-err, diff+err, scale),
            Bounds(first, first+err, scale))


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-bits", type=int, default=20)
    parser.add_argument("--precision", type=int, default=80)
    parser.add_argument("--decimals", type=int, default=12)
    args = parser.parse_args(argv)
    if not (1 <= args.max_bits <= args.precision) or args.decimals < 0:
        parser.error("require 1 <= max-bits <= precision and decimals >= 0")
    print(f"lambda=1 h=1/j precision={args.precision} unit=10^-{args.decimals}")
    print("j gain_lo gain_hi loss_lo loss_hi diff_lo diff_hi first_lo first_hi")
    for j in range(1, args.max_bits + 1):
        bands = finite_parts(j, args.precision)
        print(j, *(v for band in bands for v in band.scaled(args.decimals)))


if __name__ == "__main__":
    main()

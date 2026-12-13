"""Finite harmonic collision measures on positive odd Collatz states.

Run python -O -m collatz.collision --max-bits 20. All displayed intervals
refer to finite cutoffs. They have no error allowance for larger sources.
"""

import argparse
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction as F
from typing import TypeVar

Weight = TypeVar("Weight", int, F)


def odd_image(x: int) -> int:
    if x < 1 or x % 2 == 0:
        raise ValueError("expected a positive odd integer")
    z = 3*x+1
    return z // (z & -z)


def energy(masses: Mapping[int, Weight]) -> Weight:
    return sum(m*m for x, m in masses.items() if x != 1)


def advance(masses: Mapping[int, Weight]) -> tuple[dict[int, Weight], Weight, Weight]:
    """Push once, counting off-diagonal gains and losses at 1 separately."""
    out = {}
    gain = loss = 0
    for x, mass in masses.items():
        y = odd_image(x)
        previous = out.get(y, 0)
        if y != 1:
            gain += 2*previous*mass
        elif x != 1:
            loss += mass*mass
        out[y] = previous+mass
    return out, gain, loss


def exact_masses(cutoff: int, depth: int) -> dict[int, F]:
    if cutoff < 1 or depth < 0:
        raise ValueError("invalid cutoff or depth")
    masses = {x: F(1, x) for x in range(1, cutoff+1, 2)}
    for _ in range(depth):
        masses = advance(masses)[0]
    return masses


@dataclass(frozen=True)
class Band:
    """An interval [lo, hi] scaled by 2**(2*precision)."""
    lo: int
    hi: int
    precision: int

    def contains(self, value: F) -> bool:
        return self.lo <= value*(1 << (2*self.precision)) <= self.hi

    def scaled(self, decimals: int) -> tuple[int, int]:
        denom = 1 << (2*self.precision)
        factor = 10**decimals
        return self.lo*factor//denom, -(-self.hi*factor//denom)


@dataclass(frozen=True)
class Row:
    depth: int
    total: Band
    gain: Band
    loss: Band
    extra: Band


def finite_row(depth: int, precision: int = 80) -> Row:
    """Bound E_j and split E_j-E_{j-1}, for lambda=1, j>=1.

    Each input is rounded down by less than one unit of 2**(-precision).
    Each reported quantity is a sum of a subset of ordered-pair weights.
    """
    if depth < 1 or precision < depth:
        raise ValueError("require 1 <= depth <= precision")
    limit = 1 << depth
    scale = 1 << precision
    before = defaultdict(int)
    extra = defaultdict(int)
    mass = 0
    for x in range(1, limit, 2):
        w = scale//x
        mass += w
        y = x
        for _ in range(depth-1):
            y = odd_image(y)
            if y == 1:
                break
        if y != 1:
            if x <= limit//2:
                before[y] += w
            else:
                extra[odd_image(y)] += w

    old = energy(before)
    after, gain, loss = advance(before)
    added = sum(w*(w+2*after.get(y, 0)) for y, w in extra.items() if y != 1)
    for y, w in extra.items():
        after[y] = after.get(y, 0) + w
    total = energy(after)
    if total != old + gain - loss + added:
        raise ArithmeticError("finite growth identity failed")
    error = (limit//2)*(2*mass + limit//2)

    def interval(value):
        return Band(value, value+error, precision)

    return Row(depth, interval(total), interval(gain), interval(loss), interval(added))


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-bits", type=int, default=20)
    parser.add_argument("--precision", type=int, default=80)
    parser.add_argument("--decimals", type=int, default=12)
    args = parser.parse_args(argv)
    if args.max_bits < 1 or args.max_bits > args.precision or args.decimals < 0:
        parser.error("require 1 <= max-bits <= precision and decimals >= 0")
    print(f"lambda=1 precision={args.precision} unit=10^-{args.decimals}")
    print("j energy_lo energy_hi gain_lo gain_hi loss_lo loss_hi extra_lo extra_hi")
    for j in range(1, args.max_bits+1):
        row = finite_row(j, args.precision)
        print(j, *(i for band in (row.total, row.gain, row.loss, row.extra)
                   for i in band.scaled(args.decimals)))


if __name__ == "__main__":
    main()

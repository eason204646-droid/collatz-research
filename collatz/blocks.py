"""Exact finite checks for the interval transport in notes/blocks.md.

Endpoints use (lo, hi]. The projected kernel is a finite measure. Its
normalization and comparison to the true law are asymptotic statements.
"""

from collections.abc import Iterator
from dataclasses import dataclass
from fractions import Fraction as F


@dataclass(frozen=True)
class Branch:
    length: int
    word: int  # first step is the most significant bit
    power: int  # 3**(odd count)
    offset: int  # y = (power*x + offset)/2**length
    lo: F  # interval of eligible sources
    hi: F

    def progression(self, q: int, r: int) -> tuple[int, int]:
        """Image of the source condition x == r mod q, including integrality."""
        if q <= 0 or q % 2 == 0:
            raise ValueError("expected an odd positive modulus")
        step = self.power * q
        residue = (self.offset + self.power*r)*pow(2, -self.length, step) % step
        return step, residue

    def endpoints(self, q: int, r: int, *, exact: bool) -> range:
        """Enumerate image integers with the given source progression."""
        step, residue = self.progression(q, r)
        b = self.offset if exact else 0
        scale = 1 << self.length
        lower = (self.power*self.lo + b)//scale
        upper = (self.power*self.hi + b)//scale
        return range(lower + 1 + (residue - lower - 1) % step, upper + 1, step)

    def projected(self, digits: int) -> tuple[range, F]:
        """Multiplicative image with only the low ternary address retained."""
        if digits < 0:
            raise ValueError("expected nonnegative precision")
        step = 3**digits
        residue = self.offset*pow(2, -self.length, step) % step
        scale = 1 << self.length
        lower = (self.power*self.lo)//scale
        upper = (self.power*self.hi)//scale
        grid = range(lower + 1 + (residue - lower - 1) % step, upper + 1, step)
        return grid, F(step, self.power)


def branches(lo: F | int, hi: F | int, steps: int, *, exact: bool,
             threshold: int | None = None) -> Iterator[Branch]:
    """Fixed duration, or first entrance into [1, threshold] by that time.

    With exact=False only the real inequalities use multiplication alone.
    The affine offset is retained for the modular condition in both cases.
    """
    if steps < 0 or lo < 0 or hi < lo:
        raise ValueError("invalid interval or time")
    if threshold is not None and not 0 < threshold <= lo:
        raise ValueError("sources must start above a positive threshold")
    stack = [Branch(0, 0, 1, 0, F(lo), F(hi))]
    while stack:
        part = stack.pop()
        n, lower, upper = part.length, part.lo, part.hi
        if threshold is not None and n:
            b = part.offset if exact else 0
            cut = F((threshold << n) - b, part.power)
            if lower < min(upper, cut):
                yield Branch(n, part.word, part.power, part.offset,
                             lower, min(upper, cut))
            lower = max(lower, cut)
        if lower >= upper:
            continue
        if n == steps:
            if threshold is None:
                yield part
            continue
        stack.append(Branch(n+1, 2*part.word+1, 3*part.power,
                            3*part.offset + (1 << n), lower, upper))
        stack.append(Branch(n+1, 2*part.word, part.power, part.offset, lower, upper))

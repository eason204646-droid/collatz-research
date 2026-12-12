"""Exact certificates for sparse high states. See notes/height.md.

No use of assert for the certificate checks: -O must not disable them.
"""

from dataclasses import dataclass
from fractions import Fraction as F
from math import lcm


def require(test: bool, message: str) -> None:
    if not test:
        raise ArithmeticError(message)


def check_small(limit: int = 3**14) -> tuple[int, int]:
    """Verify descent by strong induction for all starts through limit.

    Even numbers and odd numbers 1 mod 4 above 1 descend in at most two
    shortcut steps. The others are tested with no overflow or step guessing.
    """
    checked = max_steps = 0
    for start in range(3, limit + 1, 4):
        x = start
        steps = 0
        while x >= start:
            x = (3 * x + 1) // 2 if x % 2 else x // 2
            steps += 1
            if steps > 100000:
                raise ArithmeticError(f"unresolved small start {start}")
        checked += 1
        max_steps = max(max_steps, steps)
    return checked, max_steps


def log_ratio_bounds(z: int, bits: int) -> tuple[int, int]:
    """Strict scaled bounds for log((z+1)/(z-1)) via 2 atanh(1/z).

    Add floors in units of 2^-bits. The discarded tail is below one unit:
    at the first omitted j, 2^(bits+1)/z^(2j+1) is below one.
    """
    if z < 2 or bits < 1:
        raise ValueError("expected z>=2, bits>=1")
    v, t, j = 0, (2 << bits) // z, 0
    while t:
        v += t // (2 * j + 1)
        t //= z * z
        j += 1
    # Once t==0, 2^(bits+1)/z^(2j+1)<1. With j>=1 the
    # remaining sum is < (1-1/z^2)^(-1)/(2j+1)<1.
    if not j:
        raise ValueError("use more bits")
    return v, v + j + 1


def alpha_bounds(bits: int) -> tuple[F, F]:
    """Return strict rational bounds around log_2(3)."""
    l2, u2 = log_ratio_bounds(3, bits)
    l98, u98 = log_ratio_bounds(17, bits)
    return (F(3, 2) + F(l98, 2 * u2), F(3, 2) + F(u98, 2 * l2))


@dataclass(frozen=True)
class Bracket:
    # a/b < alpha < c/d, with determinant 1
    a: int
    b: int
    c: int
    d: int

    def valid(self, lo: F, hi: F, first: int, max_den: int) -> bool:
        """Verify this bracket excludes ALL denominators through max_den."""
        return self.excludes(lo, hi, F(3, 2 * 3**first), max_den)

    def excludes(self, lo: F, hi: F, radius: F, max_den: int) -> bool:
        """Check that (alpha,alpha+radius) lies between Farey neighbors."""
        return (
            radius > 0 and self.b > 0 and self.d > 0
            and self.c * self.b - self.a * self.d == 1
            and self.a * lo.denominator < self.b * lo.numerator
            and radius.denominator * (self.c * hi.denominator - self.d * hi.numerator)
            > radius.numerator * self.d * hi.denominator
            and self.b + self.d > max_den
        )


def bracket_sequence(lo: F, denominator_caps: list[int]) -> list[Bracket]:
    """Walk the Stern-Brocot tree in quotient batches. Caps must increase."""
    a, b, c, d = 1, 1, 2, 1
    x, y = lo.numerator, lo.denominator
    left, right = x - y, 2 * y - x
    result = []
    for cap in denominator_caps:
        while b + d <= cap:
            if left == right:
                raise ArithmeticError("log enclosure too coarse")
            if left > right:
                k = min((left - 1) // right, (cap - b) // d)
                a, b, left = a + k*c, b + k*d, left - k*right
            else:
                k = min((right - 1) // left, (cap - d) // b)
                c, d, right = c + k*a, d + k*b, right - k*left
        result.append(Bracket(a, b, c, d))
    return result


@dataclass(frozen=True)
class Tilt:
    """t, high fraction p, and a majorant C (q+1) 2^(rate*q)."""
    t: F
    p: F
    rate: F
    coefficient: F

    def verify(self, first: int = 15) -> None:
        t, p, rate, c = self.t, self.p, self.rate, self.coefficient
        require(0 < t < F(1, 3) and 0 < p < 1 and first >= 15, "tilt domain")
        u = 1 / (1-t)
        # 0.58 < beta < 0.585. Round the exponent of u down only
        # in the loss from the boundary windows.
        require(3**50 > 2**79 and 3**200 < 2**317, "beta interval")
        b = int(F(58, 100) * first)
        a = int((1 - p) * (first + 1))
        base = (4*u**2 / (1-3*t)**2 + 1/u**b) / (1-t**a)
        require(base**p.denominator < c**p.denominator * t**p.numerator,
                "coefficient too small")
        e = lcm(200, p.denominator, rate.denominator)
        require(u**(117*(e//200)) < t**int(e*p) * 2**int(e*rate),
                "rate too small")

    def rounded_cap(self, q: int) -> int:
        v = q * self.rate
        exp = -(-v.numerator // v.denominator)
        return int(self.coefficient * (q + 1) * 2**exp)


WEAK = Tilt(F(1, 36), F(1, 60), F(11, 100), F(123, 10))
STRONG = Tilt(F(1, 10), F(1, 15), F(311, 1000), F(123, 10))


def make_bands(first: int, last: int) -> list[tuple[int, int]]:
    """One at a time at small scales, geometric intervals afterwards."""
    bands = []
    while first <= last:
        end = min(last, first if first < 60 else first * 5 // 4)
        bands.append((first, end))
        first = end + 1
    return bands


def verify_bands(bands: list[tuple[int, int]], tilt: Tilt, bits: int):
    """Generate fractions, then verify every interval by determinants."""
    lo, hi = alpha_bounds(bits)
    caps = [tilt.rounded_cap(b) for a, b in bands]
    proofs = bracket_sequence(lo, caps)
    prev = bands[0][0] - 1
    for (a, b), cap, w in zip(bands, caps, proofs, strict=True):
        require(a == prev + 1 and a <= b, "gap or inversion in q ranges")
        require(w.valid(lo, hi, a, cap), f"failed bracket at {a}..{b}")
        prev = b
    return proofs


def verify_tail(tilt: Tilt, power: F, log2_prefactor: int, first: int):
    """Check that m < 2^log2_prefactor n^power beats the tilted bound.

    Only the stated linear-form input is external. The start and derivative
    tests below are rational versions of the comparison in notes/height.md.
    """
    require(3**125 > 2**198, "alpha >= 1.584")
    lower = F(198, 125)
    slope = lower / power - tilt.rate
    allowance = (lower + log2_prefactor) / power
    u = tilt.coefficient * (first + 1)
    ceil_log = ((u.numerator-1)//u.denominator).bit_length()
    require(slope * first > allowance + ceil_log, "tail value")
    require(slope * (first+1) > F(3, 2), "tail derivative")


def verify_asymptotic(t: F, p: F, power: F) -> None:
    """Check power * (beta*ln u - p*ln t) < ln 3 by fixed intervals."""
    from .intervals import log_bounds
    require(0 < t < F(1, 3) and 0 < p < 1, "asymptotic domain")
    l2, _ = log_bounds(F(2))
    l3, h3 = log_bounds(F(3))
    beta = h3 / l2 - 1
    _, hu = log_bounds(1 / (1-t))
    _, hi = log_bounds(1 / t)
    require(power * (beta * hu + p * hi) < l3, "asymptotic threshold")

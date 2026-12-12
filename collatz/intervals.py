"""Strict rational enclosures by an atanh expansion, no floating point."""

from fractions import Fraction as F


def _log_small(r: F, terms: int) -> tuple[F, F]:
    if not 1 < r <= 2 or terms <= 0:
        raise ValueError("expected 1 < r <= 2 and positive term count")
    v = (r - 1) / (r + 1)
    total = F(0)
    x = v
    for j in range(terms):
        total += 2 * x / (2*j+1)
        x *= v*v
    return total, total + 2 * x / ((2*terms+1) * (1 - v*v))


def log_bounds(r: F, terms: int = 40) -> tuple[F, F]:
    """Bounds enclosing log(r), exact at 1. Uses range reduction."""
    if r <= 0:
        raise ValueError("log domain")
    if r < 1:
        lo, hi = log_bounds(1/r, terms)
        return -hi, -lo
    n = (r.numerator // r.denominator).bit_length()-1
    v = r / 2**n
    a, b = _log_small(F(2), terms)
    l, h = _log_small(v, terms) if v > 1 else (0, 0)
    return n*a + l, n*b + h

"""Exact finite interfaces of the moving-window argument in notes/effective.md.

A parity bit is one on an odd departure. No gigantic 2^k trajectory lists
are constructed. The asymptotic steps and the cited 3-adic theorem are proofs
on paper, outside the scope of the finite checks below.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache

from .bounds import require

COPIES = 12
LOG_SCALE = 100000


def parameters(k: int) -> tuple[int, int, int]:
    """Return P,S,R, with P rounded down to a multiple of 100."""
    if k < (1 << (LOG_SCALE+100)):
        raise ValueError("outside stated effective range")
    p = 100 * ((k >> LOG_SCALE) // 100)
    return p, k+p, 97*p//100


def check_constants() -> None:
    """Finite integer inequalities behind the choice of the constants."""
    p, s, r = parameters(1 << (LOG_SCALE+100))
    require(p >= 1 << 99 and p % 100 == 0 and 100*r == 97*p,
            "scale at threshold")
    require((p << LOG_SCALE) <= s <= (p << (LOG_SCALE+2)), "rank ratio")
    require(2**10000 > 3**6309 and 3**631 > 2**1000, "log_3(2)")
    require(2**9500 * 6309**6309 * 3691**3691 > 10000**10000,
            "binary entropy at 6309/10000")
    require(3**5 > 2**7 and 3**3 > 2**4 and 3**5 < 2**8, "radix")
    require(3**30 > 2**47, "entropy lower bound")
    p_hi = F(631, 1000)
    r2 = (1 + 3*(p_hi/(2-p_hi))**2)/4
    binary = (1+(2*p_hi-1)**COPIES)/2
    ternary = (1+2*r2**(COPIES//2))/3
    require(binary**100 * 2**99 < 1, "binary moment")
    require(ternary**100 * 3**99 < 1, "ternary moment")
    require(72*4*100010**2 < 2**42, "3-adic linear forms")
    require(43*1201+2400+6 < LOG_SCALE, "bad run amplification")
    require(44*1201+2400+6 < LOG_SCALE, "rounding margin")
    require(99*97 > 9580+10, "concentration margin")
    require(4 + 60*(LOG_SCALE+3+99) < 2**99//1000, "shape costs")
    require(16*3**100 < 2**200, "adjacent separation at P=10000")
    require(36*10000 < 2**100, "numerator at P=10000")
    require(F(1, 250) > F(1, 256), "power gain")


def affine(bits: Sequence[int]) -> tuple[int, int]:
    """Return (number of ones, B) in 2^t T^t(x) = 3^s x + B."""
    s, b = 0, 0
    for i, digit in enumerate(bits):
        if digit not in (0, 1):
            raise ValueError("nonbinary parity bit")
        if digit:
            s += 1
            b = 3*b + (1 << i)
    return s, b


def address(bits: Sequence[int]) -> int:
    """Residue of an initial value producing these bits."""
    a, b = affine(bits)
    modulus = 1 << len(bits)
    return (-b*pow(3**a, -1, modulus)) % modulus


@dataclass(frozen=True)
class Window:
    start: int
    end: int
    cut: int
    before: int
    after: int
    total_to_end: int
    size: int  # 2^W, an integer even when W is not integral


def stop(bits: Sequence[int], start: int, target: int) -> Window:
    """Stop at the first endpoint with 2^W >= 2^target. Use the first maximizer."""
    if start < 0 or target < 1 or start+target > len(bits):
        raise ValueError("invalid window parameters")
    size = 1
    cut = start
    for j in range(start, start+target):
        if bits[j]:
            size *= 3
        boundary = 1 << (j+1-start)
        if boundary > size:
            size = boundary
            cut = j+1
        if size >= 1 << target:
            return Window(start, j+1, cut, sum(bits[start:cut]),
                          sum(bits[cut:j+1]), sum(bits[:j+1]), size)
    raise ArithmeticError("stopping endpoint missing")


def contribution(bits: Sequence[int], i: int, j: int) -> int:
    """Contribution to the full inverse parity address from positions [i,j)."""
    if not 0 <= i < j <= len(bits):
        raise ValueError("invalid contribution interval")
    n = sum(bits[:j])
    m = 1 << (len(bits)-i)
    _, b = affine(bits[i:j])
    return ((-b * pow(3**n, -1, m)) % m) << i


@cache
def witnesses(m: int, n: int, limit_d: int, limit_a: int, limit_b: int):
    """Small-scale independent audit of resonances by exhaustive enumeration.

    Used only in miniature tests. A witness is returned as (a,b,D).
    """
    if min(m, n, limit_d, limit_a, limit_b) < 0:
        raise ValueError("negative scale or limit")
    two, three = 2**m, 3**n
    out = []
    for a in range(-limit_a, limit_a+1):
        low = max(-limit_b, -((limit_d-two*a)//three))
        high = min(limit_b, (limit_d+two*a)//three)
        for b in range(low, high+1):
            d = two*a-three*b
            if d != 0:
                out.append((a, b, d))
    return tuple(out)

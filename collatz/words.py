"""Odd-to-odd trajectories and the binary code of a folded height path.

Only integer arithmetic is used.  The 'supply' in a step is its folded
increment minus one.  In the paper the variables are called r, b and d.
"""

from collections.abc import Iterable, Sequence
from fractions import Fraction
from itertools import pairwise
from math import comb


def odd_step(x: int) -> tuple[int, int]:
    """Return (next odd, valuation) for a positive odd input."""
    if x < 1 or x % 2 == 0:
        raise ValueError("expected a positive odd input")
    z = 3 * x + 1
    v = (z & -z).bit_length() - 1
    return z >> v, v


def odd_path(x: int, transitions: int) -> list[int]:
    if transitions < 0 or x < 1 or x % 2 == 0:
        raise ValueError("expected an odd start and nonnegative length")
    out = [x]
    for _ in range(transitions):
        out.append(odd_step(out[-1])[0])
    return out


def level(x: int, floor: int) -> int:
    if not 0 < floor <= x:
        raise ValueError("value below floor")
    return (x // floor).bit_length() - 1


def fold(path: Sequence[int], floor: int) -> tuple[list[int], list[int]]:
    """Return list of supplies r_i and heights b_i."""
    if not path or path[0] < 1 or path[0] % 2 == 0:
        raise ValueError("expected a nonempty path of odd states")
    heights = [level(x, floor) for x in path]
    supply = []
    for i, (x, y) in enumerate(pairwise(path)):
        successor, v = odd_step(x)
        if y != successor:
            raise ValueError("broken trajectory")
        r = heights[i + 1] - heights[i] + v - 1
        if r not in (0, 1):
            raise ArithmeticError("folded increment outside {1, 2}")
        supply.append(r)
    return supply, heights


def encode(supply: Sequence[int], heights: Sequence[int]) -> str:
    """Encode a path with both ends at level zero, for fixed r_i."""
    if len(heights) != len(supply) + 1 or heights[0] or heights[-1]:
        raise ValueError("require one more height than supply and zero endpoints")
    pieces = []
    for r, (a, b) in zip(supply, pairwise(heights), strict=True):
        if r not in (0, 1) or not 0 <= b <= a + r:
            raise ValueError("infeasible height increment")
        pieces.append("0" * (a + r - b))
        if b:
            pieces.append("1")
    return "".join(pieces)


def decode(supply: Iterable[int], code: str) -> list[int]:
    """Decode without separators. Unused bits or unfinished steps are invalid."""
    index = 0
    out = [0]
    for r in supply:
        if r not in (0, 1):
            raise ValueError("bad supply")
        b = out[-1] + r
        while b:
            if index == len(code) or code[index] not in "01":
                raise ValueError("malformed or truncated code")
            bit = code[index]
            index += 1
            if bit == "1":
                break
            b -= 1
        out.append(b)
    if index != len(code) or out[-1]:
        raise ValueError("trailing bits or nonzero endpoint")
    return out


def code_capacity(total: int, high: int) -> int:
    """All codes with the given counts, including possibly infeasible codes."""
    if total < 0 or high < 0:
        raise ValueError("negative count")
    return comb(total + high - 1, high) if total else int(high == 0)


def partition(supply: Iterable[int], t: Fraction) -> dict[int, Fraction]:
    """Sum t^(number of high arrivals) over paths with each final height."""
    weights = {0: Fraction(1)}
    for r in supply:
        if r not in (0, 1):
            raise ValueError("bad supply")
        updated = {}
        for a, weight in weights.items():
            for b in range(a + r + 1):
                updated[b] = updated.get(b, 0) + (t if b else 1) * weight
        weights = updated
    return weights


def source_class(valuations: Iterable[int]) -> tuple[int, int]:
    """Unique odd source residue and modulus for an exact valuation word."""
    a, b, d = 1, 0, 1
    for v in valuations:
        if v < 1:
            raise ValueError("valuations must be positive")
        a, b, d = 3 * a, 3 * b + d, d << v
    modulus = d << 1
    return (d - b) * pow(a, -1, modulus) % modulus, modulus

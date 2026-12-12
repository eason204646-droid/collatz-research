"""Integer bounds for windows between returns to [m,2m). See notes/returns.md."""

from bisect import bisect_left
from collections.abc import Iterator
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache
from itertools import pairwise
from math import ceil, comb

from .bounds import (
    Tilt, alpha_bounds, bracket_sequence, require, verify_bands,
)

QUARTER = Tilt(F(2, 7), F(1, 4), F("0.736"), F(600))
LAST_DIRECT = 529
SMALL = 3**14


@cache
def phase_words(length: int) -> tuple[tuple[F, F, tuple[int, ...]], ...]:
    """Partition [1,2) by the jumps of floor(log2(x*3**i)), i=1..length."""
    if length < 1:
        raise ValueError("positive length required")
    powers = [3**i for i in range(length + 1)]
    indices = [v.bit_length() - 1 for v in powers]
    cuts = [(F(1), 0), (F(2), length + 1)]
    cuts.extend((F(1 << (indices[i]+1), powers[i]), i) for i in range(1, length+1))
    cuts.sort()
    out = []
    for (left, j), (right, _) in pairwise(cuts):
        if j:
            indices[j] += 1
        out.append((left, right, tuple(indices)))
    return tuple(out)


def verify_short_rotations() -> F:
    """Check separation, the initial n>5000, and an upper mean of 3/4."""
    lo, hi = alpha_bounds(160)
    eps = F(LAST_DIRECT, 2 * SMALL)
    for d in range(1, LAST_DIRECT + 1):
        j = int(d * lo)
        require(j + eps < d * lo and d * hi < j + 1 - eps, f"gap {d}")
    proof, = bracket_sequence(lo, [5000])
    require(proof.excludes(lo, hi, F(1, 2*SMALL), 5000), "short n")
    # On each phase interval the unperturbed sum decreases in x.
    upper = max(sum(F(1 << v, 3**i) / left for i, v in enumerate(word)) / 12
                for left, _, word in phase_words(11))
    # exp(z) <= 1/(1-z). At most 11 odd terms remain after blocking.
    require(upper / (1 - F(11, 3*SMALL)) + F(11, 5000) < F(3, 4),
            "folded reciprocal bound")
    return upper


@cache
def phase_capacities(max_m: int, length: int) -> tuple[int, int, int]:
    """Group the slots by the two possible final values K, K+1."""
    k = (3**length).bit_length() - 1 - length
    counts = [0, 0]
    for left, right, word in phase_words(length):
        width = max_m * (right-left) + F(2*length, 3)
        slots = 1 + int(width / (2 << word[-1]))
        # Apart from the very first departure, the source is not 0 mod 3.
        counts[word[-1] - length - k] += slots - slots//3
    return k, counts[0], counts[1]


def window_count(max_m: int, length: int, high: int, detailed: bool) -> int:
    """Upper bound for a low-to-low interval with a fixed number of highs."""
    if not 4 <= length <= LAST_DIRECT or high < 0:
        raise ValueError("window outside verified domain")
    if detailed:
        k, a, b = phase_capacities(max_m, length)
        return a * comb(k+high-1, high) + b * comb(k+high, high)
    # Sum the widths before rounding. The +1 also covers all widening errors.
    k = (3**length).bit_length() - length
    slots = length + 2 + max_m // 3**length
    return slots * comb(k+high-1, high)


def residue_list(word: tuple[int, ...], high: int) -> list[int]:
    """Enumerate all formal height paths and emit their possible sources mod 3M."""
    length = len(word) - 1
    modulus = 2 << word[-1]
    inverse = pow(3**length, -1, modulus)

    def visit(i: int, height: int, needed: int, add: int) -> Iterator[int]:
        if i == length:
            if height == 0 and needed == 0:
                x = ((modulus//2 - add) * inverse) % modulus
                for j in range(3):
                    y = x + j * modulus
                    if y % 3:
                        yield y
            return
        # V_i = J_i - b_i.  Update 2^V_i y_i = 3^i y_0 + add.
        next_add = 3 * add + (1 << (word[i] - height))
        top = height + word[i + 1] - word[i] - 1
        if needed == 0 or i + 1 == length:
            top = 0
        for nxt in range(top + 1):
            missing = needed - int(nxt > 0)
            if missing <= length - i - 1:
                yield from visit(i + 1, nxt, missing, next_add)

    return sorted(visit(0, 0, high, 0))


def count_periodic(residues: list[int], period: int, lower: int, upper: int) -> int:
    """Count hits of a sorted multiset of residues in [lower, upper)."""
    start, a = divmod(lower, period)
    stop, b = divmod(upper, period)
    return (stop-start)*len(residues) + bisect_left(residues, b) - bisect_left(residues, a)


def exceptional_sums() -> list[tuple[int, int, int]]:
    """Cover q=25 by bins of width 10^10 and use the actual residue classes."""
    jumps, h, width = 19, 5, 10**10
    bins = [(x, min(3**25, x+width-1)) for x in range(3**24+1, 3**25+1, width)]
    weights = [(jumps+1)*h] * len(bins)
    for high in range(h):
        length = jumps + high
        for left, right, word in phase_words(length):
            period = 3 * (2 << word[-1])
            residues = residue_list(word, high)
            for i, (a, b) in enumerate(bins):
                lower = ceil(a * left - F(2*length, 3))
                upper = ceil(b * right)
                weights[i] += (h-high) * count_periodic(residues, period, lower, upper)
    require(bins[0][0] == 3**24+1 and bins[-1][1] == 3**25
            and all(a[1]+1 == b[0] for a, b in pairwise(bins)), "q=25 coverage")
    return [(a, b, w) for (a, b), w in zip(bins, weights, strict=True)]


def length_cap(max_m: int, jumps: int, h: int, divisor: int, detailed: bool) -> int:
    """Bound n assuming H/n <= 1/divisor. Treat the first source separately."""
    excess = (divisor-1)*h - jumps
    require(excess > 0 and jumps >= 4, "nonpositive denominator")
    weight = (jumps+1)*h + sum(
        (h-r)*window_count(max_m, jumps+r, r, detailed) for r in range(h)
    )
    return divisor * weight // excess


def choose_window(q: int, max_m: int, divisor: int) -> tuple[int, int, int]:
    """Minimize the certified cap in a small grid. Optimality is not needed."""
    return min(
        (length_cap(max_m, w-h, h, divisor, q <= 100), w-h, h)
        for w in range(q-6, q+1)
        for h in range(w//divisor+1, w//divisor+3)
        if w-h >= 4
    )


@dataclass(frozen=True)
class Entry:
    q: int
    lower: int  # strict
    upper: int  # inclusive
    divisor: int
    jumps: int
    h: int
    cap: int


def direct_proof() -> list[Entry]:
    """Verify every small scale, including the split at q=48."""
    verify_short_rotations()
    rows = []
    for q in range(15, LAST_DIRECT+1):
        divisor = 5 if q < 44 else 4
        cuts = [3**(q-1), 3**q]
        if q == 48:
            cuts.insert(1, 3**q//2)
        for a, b in pairwise(cuts):
            if q == 25:
                jumps, h = 19, 5
                cap = 5 * max(w for _, _, w in exceptional_sums())
            else:
                cap, jumps, h = choose_window(q, b, divisor)
            rows.append(Entry(q, a, b, divisor, jumps, h, cap))
    require(rows[0].lower == SMALL and rows[-1].upper == 3**LAST_DIRECT
            and all(a.upper == b.lower for a, b in pairwise(rows)), "direct coverage")
    lo, hi = alpha_bounds(1100)
    small_proof, = bracket_sequence(lo, [190536])
    require(small_proof.excludes(lo, hi, F(3, 8*3**24), 190536),
            "exceptional denominator")
    ordered = sorted(rows, key=lambda row: row.cap)
    proofs = bracket_sequence(lo, [row.cap for row in ordered])
    for row, proof in zip(ordered, proofs, strict=True):
        require(proof.excludes(lo, hi, F(3, 8*row.lower), row.cap),
                f"return bracket failed for {row}")
    # Additional implication for all m <= 3^43 when n >= 2^34.
    require(length_cap(3**43, 30, 11, 4, True) < 2**34, "small m, large n")
    return rows


def large_proof() -> int:
    """Check 530..25999, and show n <= 2^20000 implies m <= 3^25999."""
    q = LAST_DIRECT+1
    QUARTER.verify(q)
    bands = []
    while q <= 25999:
        end = min(25999, q + q//40)
        bands.append((q, end))
        q = end + 1
    require(bands[0][0] == LAST_DIRECT + 1 and bands[-1][-1] == 25999,
            "large scales")
    verify_bands(bands, QUARTER, 41000)
    lo, hi = alpha_bounds(41000)
    proof, = bracket_sequence(lo, [2**20000])
    require(proof.valid(lo, hi, 26000, 2**20000), "large n threshold")
    return len(bands)

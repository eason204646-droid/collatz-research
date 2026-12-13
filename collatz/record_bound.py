"""Rational certificates for the finite Collatz entrance bound.

The external marked Fourier estimate is a hypothesis, not checked here.
See notes/record-bound.md for the infinite parts of the argument.
"""

from fractions import Fraction as F
from math import factorial, isqrt

from .flux import density, step


START = 9_000
LIMIT = 2600
FACTOR = 216_000_000
OFFSET = F(557, 26)
CLAIMS = {
    512: F(71, 100),
    576: F(8, 100),
    640: F(1, 100),
    768: F(1, 8000),
    1024: F(1, 39_000_000),
    1536: F(1, 7*10**14),
    2048: F(1, 2**73),
}


def require(condition: bool, why: str) -> None:
    if not condition:
        raise ArithmeticError(why)


def record_path(x: int, k: int = 13) -> list[tuple[int, int]]:
    """All strict record times at or above 2**k, including time zero.

    A first record below 2**k rules out any subsequent high record.
    The deterministic time bound does not assume eventual descent.
    """
    if k < 13 or x < 1:
        raise ValueError("need k >= 13 and x positive")
    if x < 1 << k:
        return []
    path = [(0, x)]
    low = score = 0
    for t in range(1, 107*(x.bit_length()-k)+1):
        score += 3 if x % 2 else -5
        x = step(x)
        if score < low:
            if x < 1 << k:
                break
            path.append((t, x))
            low = score
    return path


def terminal_candidates(start_bits: int, stop_bits: int):
    """Generate the finite terminal set in [2**start_bits, 2**stop_bits)."""
    if not 13 <= start_bits <= stop_bits:
        raise ValueError("invalid bit interval")
    for y in range(1 << start_bits, 1 << stop_bits):
        x = y
        score = 0
        for _ in range(107*(y.bit_length()-13)):
            score += 3 if x % 2 else -5
            x = step(x)
            if score < 0:
                break
        if score >= 0 or x < 1 << 13:
            yield y


def ballot_counts(stop: int) -> list[int]:
    """Count fair T-words satisfying 8*A_j >= 5*j at every prefix."""
    if stop < 0:
        raise ValueError("negative length")
    # row[r] counts endpoints with ceil(5*j/8) + r odd departures.
    row = [1]
    counts = [1]
    floor = 0
    for j in range(1, stop + 1):
        low = (5*j + 7)//8
        both = [row[0]] + [a+b for a, b in zip(row, row[1:])] + [row[-1]]
        row = both[low-floor:]
        floor = low
        counts.append(sum(row))
    return counts


def upper_bounds(cutoffs: list[int], stop: int = LIMIT) -> dict[int, F]:
    """Uncapped upper bounds, including the sum for all lengths > stop."""
    if any(k < 13 or k-4 > stop for k in cutoffs):
        raise ValueError("need 13 <= K <= stop + 4")
    counts = ballot_counts(stop)
    z = F(16, 15)
    ratio = (z**3 + z**-5)/2
    require(0 < ratio < 1, "invalid infinite tail")
    tail = ratio**(stop+1)/(1-ratio)
    # A common power-of-two denominator for the finite part.
    numer = 0
    wanted = set(cutoffs)
    bounds = {}
    for j in range(stop, -1, -1):
        numer += counts[j] << (stop-j)
        if j+4 in wanted:
            bounds[j+4] = FACTOR * (F(numer, 1 << stop) + tail)
    return bounds


def exp_lower(x: F) -> F:
    if x < 0:
        raise ValueError("negative exponent")
    return sum((x**n/factorial(n) for n in range(81)), F())


def inverse_mass(y: int, length: int, precision: int) -> F:
    """Finite numerator c*M of §8 for small-scale checks.

    Exponential cost. The error theorem only applies to the prescribed
    large (length, precision) pairs, not to the illustrative small cases.
    """
    if y < 23 or length < 0 or precision < (5*length+7)//8:
        raise ValueError("invalid target, length, or ternary precision")
    # Since g/(y-Y) = 1/x, only the inverse integer x is needed.
    rows = {}
    stack = [(y, 0, 0)]
    total = F()
    while stack:
        x, t, ones = stack.pop()
        if t == length:
            q = precision-ones
            if q not in rows:
                rows[q] = density(q)
            total += rows[q][x % len(rows[q])] / x
            continue
        stack.append((2*x, t+1, ones))
        z, r = divmod(2*x-1, 3)
        if not r and 8*(ones+1) < 5*(t+1):
            stack.append((z, t+1, ones+1))
    return total


def mass_error(y: int, m: int) -> F:
    """Rational outward rounding of (12) for any m >= 9000."""
    if y < 8192 or m < START:
        raise ValueError("outside the error theorem")
    err = F(6_100_000_000, isqrt(m)) + F(12*10**28, m**3)
    # 2^(-3*176*m/320) <= 1/m^3 for m >= 9000.
    gap = y-OFFSET
    return err/gap + F(430_000_000*64, m**3)/gap**2


def check_constants() -> None:
    """Finite comparisons used at the lower end of the analytic estimates."""
    k = START
    rho = F(317, 200)
    require(3**125 > 2**198 and 3**200 < 2**317
            and 1-5*rho/8 == F(3, 320), "slope")
    offset = sum(F(3**(j-1), 2**(8*j//5+1)) for j in range(1, 6))
    offset /= 1-F(3**5, 2**8)
    require(offset == OFFSET < 22, "strict reverse prefixes")
    require((1+offset)*110 < 2470 and (1+offset)*F(3, 2) < 34
            and 1+offset < F(45, 2),
            "prefix spacing")
    require((1 << 13)-22 > F(255, 256)*(1 << 13)
            and 256**100 < 2*255**100, "deadline rounding")
    require(F(1414, 1000)**2 < 2 < F(1415, 1000)**2, "square root")
    require(F(1, 2*F(1414, 1000)-1) < F(55, 100)
            and 2*(1-F(1415, 1000)*F(55, 100)) > F(3, 7),
            "renewal barrier")
    require(4*F(13, 100) < 3*F(10985, 10000)-4*F(6932, 10000),
            "stopped martingale")
    # exp(1.0985) < 3 by Taylor with geometric remainder.
    x = F(10985, 10000)
    require(exp_lower(x) + 2*x**81/factorial(81) < 3
            and exp_lower(F(6932, 10000)) > 2, "log bounds")
    require(rho*F(26, 25)+F(1, k) <= F(33, 20)
            and F(2, 25)+F(1, k) <= F(1, 12)
            and F(27*k, 200) >= 1158, "head width")
    require(exp_lower((F(k, 115)-1)/4) > F(3*k*k, 2), "collision")
    # Square the coefficient of k^(-3/2) before comparing.
    require(F(200000, 27)**5 < 1272**2 * 10**10 * 12 * 115, "Fourier band")
    require(exp_lower(F(k, 516)) > F(k**2, 4), "head deviation")
    require(exp_lower(F(k, 30)) > k**4, "short high-count words")
    require(2*(2*k)*F(1, k**4) + 28*F(9, k**2)
            < 14*F(28, k*95), "discarded heads")
    require(F(11104, 100)*rho < 176 and 111*25 == 2775,
            "available ternary digits")
    require(k >= 3*2775 and F(3, 4*2775) >= F(1, 3700)
            and F(7401, 7402)**2 >= F(3700, 3701), "schedule")
    require(94**2 < k < 95**2, "square-root rounding")
    total = 34*176*k + 14*2470*k + 14*45*1300*F(7402, 94)
    require(total < 430_000_000, "all-depth bound")
    require(F(11104, 100)*rho <= 176-F(1, 1000)
            and F(176, 2775)+F(1, 1000) < 1, "earlier split")
    require(2470*14*32*F(32, 31) < 1_200_000, "rejected extensions")
    require(14*45*1300*7402 < 6_100_000_000
            and 3701*1_200_000*24*32000**4 < 12*10**28, "two-sided tail")
    require(193**320 < 8*192**320 and 256**320 < 8*255**320,
            "offset tail and no strict returns")
    require(2**k > k**3 and (k+1)**3 < 2*k**3, "rational rounding")
    require((3*(1 << 13)+1)**5 < 256*(1 << 13)**5, "global minimum")
    for missing in range(3):
        cost = sum(1/(16+j-F(1, 16)) for j in range(16) if j % 3 != missing)
        require(cost < F(1, 2), "unit classes")
    require(430_000_000//2 + 2 <= FACTOR, "all-even words")


def main() -> None:
    check_constants()
    bounds = upper_bounds([73, *CLAIMS])
    for k, goal in CLAIMS.items():
        require(bounds[k] < goal, f"certificate failed at {k}")
        print(f"K={k}: bound < {goal}")
    require(bounds[73] > 1, "reassess the verification threshold")
    print("K=73: bound > 1 (vacuous)")


if __name__ == "__main__":
    main()

"""Exact rational checks for the explicit discounted cutoff tail bound.

Run from the repository root with:
    python collatz/verify_cutoff_tail.py

The script checks finite base cases and rational constants. The infinite
induction and orbit-counting argument are proved in notes/discounted-cutoff.md.
"""
from fractions import Fraction


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"verification failed: {message}")


def f(a: int) -> Fraction:
    return Fraction(3**a) + Fraction(3**a, 2**a) - 1


def main() -> None:
    b = Fraction(969, 500)
    q = Fraction(969, 1000)

    expected_bases = [
        (0, Fraction(1), 2),
        (0, Fraction(1), 4),
        (1, Fraction(7, 2), 8),
        (2, Fraction(41, 4), 16),
        (2, Fraction(41, 4), 32),
        (3, Fraction(235, 8), 64),
        (4, Fraction(1361, 16), 128),
        (4, Fraction(1361, 16), 256),
    ]
    actual_bases = []
    for k in range(2, 10):
        a = 5 * k // 8 - 1
        value = f(a)
        bound = 2 ** (k - 1)
        require(value < bound, f"threshold base case k={k}")
        actual_bases.append((a, value, bound))
    require(actual_bases == expected_bases, "threshold base-case table")

    # Exact identity used to propagate the threshold from k to k+8.
    require(
        Fraction(13) + Fraction(7949, 32) - 255 == Fraction(205, 32) > 0,
        "positive recurrence margin at a=0",
    )
    for a in range(65):
        lhs = 256 * f(a) - f(a + 5)
        rhs = 13 * 3**a + Fraction(7949, 32) * Fraction(3, 2) ** a - 255
        require(lhs == rhs and rhs >= Fraction(205, 32), f"recurrence identity a={a}")

    # Chernoff prefactor and exponential base, compared by integer powers.
    require(5**7 < 2**8 * 3**7, "Chernoff prefactor (5/3)^(7/8) < 2")
    chernoff_difference = 969**8 * 3**3 * 5**5 - 2**24 * 500**8
    require(
        chernoff_difference == 48921376396169518859084375 > 0,
        "integer comparison for Chernoff base",
    )

    # N_k induction condition and geometric tail constant.
    require(4 * b - 6 == Fraction(219, 125), "N_k recurrence coefficient")
    require(b > Fraction(3, 2), "ratio decreases after k=2")
    recurrence_margins = {1: Fraction(94, 125), 2: Fraction(87211, 62500)}
    for k, margin in recurrence_margins.items():
        require(Fraction(k) <= (4 * b - 6) * b ** (k - 1), f"N_k base k={k}")
        require((4 * b - 6) * b ** (k - 1) - k == margin, f"N_k margin k={k}")
    tail_constant = 6 * q / (1 - q)
    require(tail_constant == Fraction(5814, 31), "R_K tail constant")

    reference_bounds = {
        73: Fraction(19),
        256: Fraction(3, 50),
        512: Fraction(19, 10**6),
        1024: Fraction(2, 10**12),
    }
    for k, upper in reference_bounds.items():
        exact = tail_constant * q**k
        require(exact < upper, f"R_{k} < {upper}")
        print(f"R_{k} < {upper} (exact rational comparison passed)")

    print("Exact cutoff-tail checks passed; infinite steps use the written proof.")


if __name__ == "__main__":
    main()

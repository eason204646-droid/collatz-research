"""Exact small-level examples for the signed crossing argument."""

from fractions import Fraction


def step(x: int) -> int:
    return (3*x+1)//2 if x % 2 else x//2


def reversed_sum(bits: tuple[int, ...]) -> Fraction:
    """Read a parity word in reverse, returning the real rational sum."""
    total = 0
    stride = 1
    for bit in reversed(bits):
        total = 2*total + bit*stride
        if bit:
            stride *= 3
    return Fraction(total, 2**len(bits))


def density(depth: int) -> list[Fraction]:
    """Return 3^depth times the residue law of Y_depth with fair bits.

    Solve 2 h(v) - h(2v) = 3 h_previous((2v-1)/3) on the unit cycle,
    with the right side zero when the argument is not integral.
    """
    if depth < 0:
        raise ValueError("negative depth")
    law = [Fraction(1)]
    for _ in range(depth):
        size = 3*len(law)
        period = 2*len(law)
        rhs = [Fraction(0)]*size
        for u, weight in enumerate(law):
            rhs[((1 + 3*u)*pow(2, -1, size)) % size] = 3*weight
        v = 1
        numer = Fraction(0)
        for _ in range(period):
            numer = 2*numer + rhs[v]
            v = 2*v % size
        if v != 1:
            raise ArithmeticError("unexpected unit period")
        law = [Fraction(0)]*size
        start = current = numer/(2**period - 1)
        for _ in range(period):
            law[v] = current
            current = 2*current - rhs[v]
            v = 2*v % size
        if current != start or min(law) < 0 or sum(law) != size:
            raise ArithmeticError("invalid residue law")
    return law


def crossing(y: int, u: int) -> int:
    """Positive for a down-crossing, negative for an up-crossing."""
    return int(y > u) - int(step(y) > u)


def net_flow(u: int, law: list[Fraction]) -> Fraction:
    """Exact net flow across u with constant label."""
    return sum((crossing(y, u)*law[y % len(law)]/y
                for y in range(1, 2*u+1)), start=Fraction(0))

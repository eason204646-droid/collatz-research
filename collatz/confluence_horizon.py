"""Finite-time coverage of all admissible offsets, including unbounded ones.

Run with python -B -O -m collatz.confluence_horizon. The proof and the
limits of the certificate are in notes/confluence-horizon.md.
"""

from collections import Counter
from fractions import Fraction

from collatz.confluence_phases import BLOCK, WIDTH, block_maximum, check, late_entries


def entry_bound(steps: int) -> Fraction:
    """Strict upper bound on h0 if Q <= 0 after at most steps updates.

    This is exact rational arithmetic. Large steps create large integers.
    The block estimate below avoids this cost for the main certificate.
    """
    if steps < 0:
        raise ValueError('expected nonnegative steps')
    total = Fraction(0)
    power = 3
    for _ in range(steps):
        power *= 3
        total += Fraction(1 << (power.bit_length() - 2), power)
    return total


def horizon_bound(width: int, block: int = BLOCK) -> tuple[int, int, Fraction]:
    """Return the first unchecked h0, covered time, and block loss bound.

    Coverage is conditional on late_entries(width) completing successfully.
    The time counts successful updates before the tested residual Q_n.
    """
    if width < 1:
        raise ValueError('expected positive width')
    first_unchecked = 4 + 6 * len(range(5, 2 * width, 8))
    maximum, _ = block_maximum(block)
    blocks = Fraction(2 * first_unchecked, 3) // maximum
    return first_unchecked, block * blocks, Fraction(3 * blocks, 2) * maximum


def main() -> None:
    counts = late_entries(WIDTH)
    check(counts == Counter(starts=65536, splits=166117, edges=1402078,
                            stops=231653, max_depth=184), counts)
    first, horizon, loss = horizon_bound(WIDTH)
    maximum, _ = block_maximum(BLOCK)
    check((first, horizon) == (393220, 1074880), (first, horizon))
    check(loss <= first < loss + Fraction(3, 2) * maximum, (first, loss))
    print(f'checked finite roots: {dict(counts)}', flush=True)
    print(f'first unchecked admissible offset = {first}')
    print(f'exact loss bound = {loss}')
    print(f'All h0=4+6k and phases in [1,3/2): Q_n > 0 for n <= {horizon},')
    print('provided no earlier extra division occurred. Later times remain open.')


if __name__ == '__main__':
    main()

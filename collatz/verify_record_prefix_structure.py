"""Exact integer checks for rational bounds used in the stage 29 note.

Run from the repository root with:
    python collatz/verify_record_prefix_structure.py

This checks the power comparisons behind the rational bounds for log_2(3).
It does not verify the cited external theorems or the subspace argument.
"""

from fractions import Fraction


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"verification failed: {message}")


def main() -> None:
    # 2**(1054/665) < 3, hence 1054/665 < log_2(3).
    lower_power_gap = 3**665 - 2**1054
    require(lower_power_gap > 0, "lower rational bound for log_2(3)")

    # 3**200 < 2**317, hence log_2(3) < 317/200.
    upper_power_gap = 2**317 - 3**200
    require(upper_power_gap > 0, "upper rational bound for log_2(3)")

    lower_rho = Fraction(1054, 665)
    upper_rho = Fraction(317, 200)
    delta_at_upper_rho = 1 - Fraction(5, 8) * upper_rho
    delta_at_lower_rho = 1 - Fraction(5, 8) * lower_rho
    require(delta_at_upper_rho == Fraction(3, 320), "lower bound for delta")
    require(delta_at_lower_rho == Fraction(5, 532), "upper bound for delta")

    # At delta=5/532 and n=100(k-14), this is an identity.
    coefficient = 1 - Fraction(500, 532)
    constant = Fraction(7000, 532)
    require(coefficient == Fraction(8, 133), "exponential decay coefficient")
    require(constant == Fraction(1750, 133), "exponential decay constant")

    print(f"3^665 - 2^1054 = {lower_power_gap} > 0")
    print(f"2^317 - 3^200 = {upper_power_gap} > 0")
    print("3/320 < delta < 5/532; k-delta*100(k-14) > (8k+1750)/133")
    print("Exact record-prefix constant checks passed.")


if __name__ == "__main__":
    main()

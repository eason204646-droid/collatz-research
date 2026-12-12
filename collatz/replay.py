"""Replay all finite and elementary inequality checks for the height proof."""
from fractions import Fraction as F

from .bounds import (
    WEAK, STRONG, require, check_small, make_bands, verify_bands, verify_tail,
    verify_asymptotic,
)


def main():
    n, t = check_small()
    print(f"通过 3^14 = {3**14:,} 以内的下降验证，逐个检查 {n:,} 个起点，最长 {t} 步。")
    for tilt in [WEAK, STRONG]:
        tilt.verify()
    print("两组权重上界通过。")
    bands = make_bands(15, 25999)
    require(bands[0][0] == 15 and bands[-1][-1] == 25999, "range endpoints")
    witnesses = verify_bands(bands, STRONG, 18000)
    print(f"q = 15 至 25999 的 {len(witnesses)} 段分数证书通过。")
    verify_tail(WEAK, F("14.3"), 8, 26000)
    verify_tail(STRONG, F("5.055"), 1, 26000)
    verify_asymptotic(F(1, 5), F("0.14643"), F(3))
    print("两个无限尾部及渐近常数的不等式通过。")
    print("外部对数线性形式定理、纸面证明和原猜想不属于上述程序的验证范围。")


if __name__ == "__main__":
    main()

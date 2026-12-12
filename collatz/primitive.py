"""Check primitive Fourier fourth moments. See notes/primitive.md.

The small binary calculations are done directly. The full ternary
calculation can be regenerated with native/primitive.cpp and --native.
"""

import argparse
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
import subprocess

from .bounds import alpha_bounds, require

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "results" / "primitive.txt"
SCALE = 1 << 46


def upper_ternary(depth: int) -> list[int]:
    """A small independent implementation of the upper lattice probabilities.

    Iterate all entries simultaneously for extra rounds. This is for testing,
    and the rounding scheme need not agree with the circular scan until it
    stabilizes. For comparing the exact C++ result use scan_ternary().
    """
    f = [SCALE]
    for j in range(1, depth+1):
        n = 3**j
        g = [0 if u % 3 == 0 else SCALE for u in range(n)]
        for _ in range(90):
            out = [0]*n
            for u in range(n):
                v = (2*u) % n
                a = f[v//3] if v % 3 == 1 else 0
                out[u] = min(SCALE, (31867*a + 50507)//50508
                             + (27767*g[v] + 75234)//75235)
            g = out
        f = g
    return f


def scan_ternary(depth: int) -> list[int]:
    f = [SCALE]
    for j in range(1, depth+1):
        n = 3**j
        v = pow(2, 60, n)
        bound = SCALE
        g = [0]*n
        for t in range(-60, 2*(n//3)):
            a = f[v//3] if v % 3 == 1 else 0
            v = v * ((n+1)//2) % n
            bound = min(SCALE, -((-31867*a)//50508) - ((-27767*bound)//75235))
            if t >= 0:
                require(not g[v] and v % 3 and bound > 0, "ternary scan")
                g[v] = bound
        require(v == 1, "period of 2")
        f = g
    return f


def binary_weights(depth: int, odd: int, even: int) -> list[int]:
    """Unnormalized product weights indexed by starting residue, not parity."""
    weights = [1]
    for _ in range(depth):
        n = len(weights)
        weights = [even*weights[x//2] if x % 2 == 0
                   else odd*weights[((3*x+1)//2) % n] for x in range(2*n)]
    return weights


def square_cyclic(weights: list[int]) -> list[int]:
    """Kronecker substitution in a power-of-256 base, without carries."""
    n = len(weights)
    width = max(1, ((sum(weights)**2).bit_length() + 7)//8)
    x = int.from_bytes(b"".join(z.to_bytes(width, "little") for z in weights), "little")
    data = (x*x).to_bytes(2*n*width, "little")
    values = [int.from_bytes(data[i:i+width], "little")
              for i in range(0, len(data), width)]
    result = [a+b for a, b in zip(values[:n], values[n:], strict=True)]
    require(sum(result) == sum(weights)**2, "convolution mass")
    return result


def primitive_fourth(weights: list[int], base: int) -> int:
    """Parseval, subtracting frequencies divisible by the prime base."""
    n = len(weights)
    require(n % base == 0, "wrong transform length")
    c = square_cyclic(weights)
    m = n//base
    return n*sum(t*t for t in c) - m*sum(sum(c[i::m])**2 for i in range(m))


def prime(x: int) -> bool:
    return x >= 2 and all(x % d for d in range(2, isqrt(x)+1))


def read_record(raw: str) -> tuple[int, int, int, int]:
    """Check the moduli and invert the CRT using a proved size bound."""
    rows = [tuple(map(int, line.split())) for line in raw.strip().splitlines()]
    depth, denominator, mass = rows[0]
    require(1 <= depth <= 16 and denominator == SCALE, "unexpected table")
    require(SCALE <= mass <= 2*SCALE, "mass")
    n = 3**depth
    value, product = 0, 1
    for modulus, root, residue in rows[1:]:
        require(prime(modulus) and product % modulus, "bad CRT modulus")
        require(0 <= residue < modulus, "bad residue")
        require(pow(root, n, modulus) == 1 and pow(root, n//3, modulus) != 1,
                "nonprimitive root")
        step = ((residue-value)*pow(product, -1, modulus)) % modulus
        value += product * step
        product *= modulus
    require(0 <= value <= n*mass**4 < product, "CRT size")
    return depth, denominator, mass, value


def ceil_root4(n: int) -> int:
    require(n >= 0, "root domain")
    return 0 if not n else 1+isqrt(isqrt(n-1))


def verify_increment(base: int, depth: int, denominator: int, mass: int,
                     value: int, lam: F, loss: F) -> F:
    """Minkowski bound on the fourth root of the primitive increment."""
    n = base**depth
    require(denominator <= mass and value >= 0, "upper weights")
    upper = F(ceil_root4(value) + ceil_root4(n-n//base)*(mass-denominator),
              denominator)
    require(upper**4 < (lam-1)*lam**(depth-1), "recursion inequality")
    require(lam**loss.denominator < base**loss.numerator, "dimension loss")
    return upper


def check_moments() -> tuple[F, F, F]:
    lo, hi = alpha_bounds(120)
    require(F(1, hi) < F(31867, 50508) and 1-1/lo < F(27767, 75235),
            "ternary tilt")
    require(F(63092975, 10**8) < 1/hi and 1/lo < F(63092976, 10**8),
            "binary tilt")
    depth, denominator, mass, value = read_record(TABLE.read_text(encoding="ascii"))
    require(depth == 16, "expected depth 16")
    result = [verify_increment(3, depth, denominator, mass, value,
                               F("1.0044"), F("0.004"))]
    for odd, even, denom, lam, loss in [
            (63092976, 36907025, 10**8, F("1.000065"), F(".0001")),
            (69, 31, 100, F("1.001"), F(".0015"))]:
        weights = binary_weights(12, odd, even)
        result.append(verify_increment(2, 12, denom**12, sum(weights),
                                       primitive_fourth(weights, 2), lam, loss))
    # Terminal tilt. log_2(.69*(1-p)/(.31*p)) > .3806;
    # log_2(.31/(1-p)) > -.2517.
    require((69*36907)**5000 > 2**1903 * (31*63093)**5000, "odds ratio")
    require(31000**10000 * 2**2517 > 36908**10000, "even weight")
    terminal = 4*F("1.05")*F(".63092")*F(".3806")+F(".9985")-4*F(".2517")
    require(terminal > 1, "terminal exponent")
    d = (3*F(".996")*F(".99999") + F(".9999"))/4
    require(d > F(".95") + F("3.05")/65, "high-odd exponent")
    return tuple(result)


def verify_native(path: Path) -> None:
    for depth in (1, 2, 3, 4, 5, 6, 7, 16):
        raw = subprocess.check_output([str(path.resolve()), str(depth)], text=True)
        d, scale, mass, value = read_record(raw)
        require(d == depth and scale == SCALE, "native header")
        if depth < 16:
            f = scan_ternary(depth)
            require(mass == sum(f) and value == primitive_fourth(f, 3),
                    f"independent convolution mismatch at {d}")
        else:
            require(raw.split() == TABLE.read_text(encoding="ascii").split(),
                    "stored depth 16 residues changed")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--native", type=Path,
                        help="rerun all seven transforms with a compiled helper")
    args = parser.parse_args()
    if args.native:
        verify_native(args.native)
        print("小规模独立卷积与第 16 层全部模数的重新计算均通过。")
    else:
        print("使用已存第 16 层余数。用 --native 指定编译好的程序可从头复算。")
    roots = check_moments()
    for label, root in zip(("三进制", "二进制", "二进制改权"), roots, strict=True):
        print(f"{label}的四阶矩增量上界约为 {float(root**4):.9g}，比较已用精确分数完成。")
    print("1/65 指数所需的数值不等式通过。")


if __name__ == "__main__":
    main()

"""Independent integer replay: python -O tests/audit_confluence_crossing.py.

Use a single large CRT representative and broader candidate sets, without
importing the difference check. Also lift the exponent for the power-of-three
corollary using modular arithmetic. The replay alone does not certify other m.
"""


H = 4096


def check(condition: bool, detail: object) -> None:
    if not condition:
        raise SystemExit(f"integer audit failed: {detail}")


def step(x: int) -> int:
    value = 3 * x + 1
    return value // (value & -value)


def check_power_class(residue: int, bits: int) -> None:
    """Lift 3**n == residue from mod 8 to mod 2**bits, one bit at a time."""
    modulus = 1 << bits
    check(residue % 8 == 3, 'power class modulo 8')
    n, value, jump = 1, 3, 9
    for d in range(3, bits):
        # jump = 3**(2**(d-2)) modulo the final modulus.
        check(jump % (2 << d) == 1 + (1 << d), ('order', d))
        if (residue ^ value) & (1 << d):
            n += 1 << (d - 2)
            value = value * jump % modulus
        jump = jump * jump % modulus
    check(0 <= n < 1 << (bits - 2) and jump == 1, 'exponent period')
    check(value == pow(3, n, modulus) == residue, 'power residue')
    check((n.bit_length(), n % 2**46) == (6490, 29006492661259), 'exponent class')
    print(f'Power class verified modulo 2^{bits}; exponent period 2^{bits - 2}.')


def main() -> None:
    totals = [(3**j).bit_length() - 1 for j in range(H + 1)]
    constant = sum((3 ** (H - 1 - j)) << totals[j] for j in range(H))
    width = constant // 3**H + 1
    check((totals[-1], width) == (6492, 986), 'prefix parameters')
    modulus = 2 << totals[-1]
    divisor = 3**51
    multiplier = ((1 << totals[-1]) - constant) * pow(3**H * divisor, -1, modulus)
    m = divisor * (multiplier % modulus + modulus)
    check(m % 2 == 1 and m >= 2**40 and m % divisor == 0, 'CRT start')
    states = [m]
    for j in range(1, H + 1):
        y = step(states[-1])
        check(y << (totals[j] - totals[j - 1]) == 3 * states[-1] + 1, ('valuation', j))
        check(m <= y < 4 * m, ('height', j))
        states.append(y)
    print(f'Checked all {H} odd steps and heights; start has {m.bit_length()} bits.')
    check_power_class(m % modulus, totals[-1] + 1)

    def replay(start_time: int, x: int) -> int:
        check(0 < x < m and x % 2 == 1, ('candidate', start_time))
        for t in range(start_time + 1, H + 1):
            x = step(x)
            if t >= 0 and x == states[t]:
                raise SystemExit(f'alignment from {start_time} at {t}')
            if x < m:
                return t - start_time
        return H - start_time

    starts = steps = 0
    for s in range(H):
        y = states[s]
        for d in range(1, 2 * width, 2):
            if (y + d) % 4 == 2:
                starts += 1
                steps += replay(s, (y + d) // 2)
    check((starts, steps) == (2019328, 4448980), (starts, steps))
    print(f's >= 0: {starts} candidates, {steps} steps')

    starts = steps = longest = 0
    for p in range(1, width, 2):
        x, denominator = p, 1
        for k in range(1, 52):
            y = step(x)
            denominator *= (3 * x + 1) // y
            x = y
            starts += 1
            steps += replay(-k, ((m // 3**k) << totals[k]) + p)
            if denominator > 3**k:
                longest = max(longest, k)
                break
        else:
            raise SystemExit(f'no bound at p={p}')
    check((starts, steps, longest) == (1770, 11456, 51), (starts, steps, longest))
    print(f's < 0: {starts} candidates, {steps} steps, max L={longest}; no alignment')


if __name__ == '__main__':
    main()

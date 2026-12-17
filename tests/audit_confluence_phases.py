"""Independent replay: python -O tests/audit_confluence_phases.py.

Enumerate the complete phase partition at the certified depth.
Realize each suffix by a positive odd integer. Compare two actual odd orbits
and their cumulative valuations, without a residual update or project imports.
"""

from fractions import Fraction


H = 1 << 20
W = 1 << 18


def check(ok, detail):
    if not ok:
        raise SystemExit(f'phase replay failed: {detail}')


def cuts(length):
    # Include 1 itself and the internal points where r * 3**i is a power of 2.
    return sorted(Fraction(1 << (3**i - 1).bit_length(), 3**i)
                  for i in range(length + 1))


def totals(r, length):
    return [(r.numerator * 3**i // r.denominator).bit_length() - 1
            for i in range(length + 1)]


def block_audit():
    values = []
    for r in cuts(63):
        exps = totals(r, 63)
        num = sum(3**(63 - i) << e for i, e in enumerate(exps))
        values.append((Fraction(num, 3**64) / r, r))
    maximum, phase = max(values)
    expected = Fraction(75278885688700453714259657203975,
                        4823171785980154710959722177536)
    check(phase == Fraction(1024, 729) and maximum == expected < 16,
          (maximum, phase))
    check(H % 64 == 0 and H // 64 * maximum < W, 'block sum')
    n_h = (3**H).bit_length() - 1
    check(n_h == 1661953, n_h)
    print(f'block maximum={maximum} at {phase}, N_H={n_h}', flush=True)


def reference(exps, divisor=1):
    """Construct one odd source and check its actual cumulative exponents."""
    n = len(exps) - 1
    constant = sum(3**(n - 1 - i) << e for i, e in enumerate(exps[:-1]))
    period = 2 << exps[-1]
    residue = ((1 << exps[-1]) - constant) * pow(3**n * divisor, -1, period)
    x = divisor * (period + residue % period)
    check(x & 1 and x % divisor == 0, 'representative')
    orbit = [x]
    for i in range(n):
        num = 3 * orbit[-1] + 1
        check(num & -num == 1 << (exps[i + 1] - exps[i]), ('word', i))
        orbit.append(num // (num & -num))
    return orbit


def compare(x, spent, orbit, exps):
    """spent is the second orbit's total relative to the time-zero budget."""
    check(spent <= 0 and x > orbit[0] << -spent, ('start', x, spent))
    for t in range(1, len(orbit)):
        num = 3 * x + 1
        spent += (num & -num).bit_length() - 1
        x = num // (num & -num)
        gap = exps[t] - spent
        if gap < 0:
            check(x < orbit[t], ('excess', t, x))
            return t
        if x <= orbit[t] << gap:
            raise SystemExit(f'nonpositive offset at step {t}, gap {gap}')
    raise SystemExit('no excess division within the claimed depth')


def late_audit():
    phases = [r for r in cuts(184) if 2 * r < 3]
    cases = steps = longest = 0
    for r in phases:
        exps = totals(r, 184)
        orbit = reference(exps)
        for h in range(4, 3 * W // 2 + 1, 6):
            length = compare(orbit[0] + h, 0, orbit, exps)
            cases += 1
            steps += length
            longest = max(longest, length)
    check((len(phases), cases, steps, longest) == (109, 7143424, 29016176, 184),
          (len(phases), cases, steps, longest))
    print(f'late: {len(phases)} cells, {cases} cases, {steps} steps, max={longest}', flush=True)


def early_audit():
    exps = totals(Fraction(1), 151)
    orbit = reference(exps, 3**85)
    m = orbit[0]
    count = skipped = steps = max_k = longest = 0
    for p in range(1, W, 2):
        small, denominator = p, 1
        for k in range(1, 86):
            num = 3 * small + 1
            denominator *= num & -num
            small = num // (num & -num)
            x = ((m // 3**k) << exps[k]) + p
            spent = -exps[k]
            for _ in range(k):
                num = 3 * x + 1
                spent += (num & -num).bit_length() - 1
                x = num // (num & -num)
            count += 1
            if denominator == 1 << exps[k]:
                check(spent > 0, ('extra division', p, k))
                skipped += 1
            else:
                length = compare(x, spent, orbit, exps)
                steps += length
                longest = max(longest, length)
            if denominator > 3**k:
                max_k = max(max_k, k)
                break
        else:
            raise SystemExit(f'unbounded source in audit: {p}')
    stats = (count, skipped, steps, max_k, longest)
    check(stats == (455920, 131014, 2032908, 85, 151), stats)
    print(f'early: {count} cases, {skipped} extra divisions, {steps} steps, '
          f'max L={max_k}, max depth={longest}')


if __name__ == '__main__':
    block_audit()
    late_audit()
    early_audit()

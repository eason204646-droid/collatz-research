"""Read-only check of all inverse-tree layers using one traversal per target.

Run with python -B -O tests/audit_confluence_witness.py from the repo root.
No generator or project imports. The slope calculation uses rational numbers.
"""

from fractions import Fraction
from itertools import accumulate
import json
from pathlib import Path


def check(ok, detail):
    if not ok:
        raise SystemExit(f"witness audit failed: {detail}")


def step(x):
    value = 3 * x + 1
    return value // (value & -value)


def layers(y, m, depth):
    # A node after r steps with surplus E-r occurs in exactly those trees
    # of final depth b where b >= r and b > surplus. Count it at the first
    # eligible b, then take prefix sums. No cap E < 2r on partial paths.
    first = [0] * (depth + 1)
    paths = [0] * (depth + 1)
    minimum = [None] * (depth + 1)
    pending = [(y, 0, 0)]
    while pending:
        x, r, surplus = pending.pop()
        first[max(r, surplus + 1)] += 1
        if r > surplus:
            check(x >= m, ("smaller source", m, y, r, x))
            paths[r] += 1
            if minimum[r] is None or x - m < minimum[r]:
                minimum[r] = x - m
            z = x
            for _ in range(r):
                z = step(z)
            check(z == y, ("forward", x, r, y))
        if r < depth:
            for extra in range(depth - surplus):
                source, rem = divmod((x << (extra + 1)) - 1, 3)
                if rem == 0:
                    pending.append((source, r + 1, surplus + extra))
    return list(accumulate(first)), paths, minimum


def audit_case(case, height, depth, original=False):
    m = case["m"]
    check((case["H"], case["B"]) == (height, depth), "case parameters")
    check(m >= 2**40 and m % 2, ("start", m))
    states = [m]
    cumulative = [0]
    word = ""
    for _ in range(height):
        x = states[-1]
        y = step(x)
        e = ((3 * x + 1) // y).bit_length() - 1
        word += str(e)
        cumulative.append(cumulative[-1] + e)
        states.append(y)
    check(case["states"] == states and case["word"] == word, ("orbit", m))
    check(min(states) == m and max(states) < 4 * m, ("band", m))
    if original:
        check(m == 2**40 + 47 and word == "11122121", "original example")
    else:
        check(all(2**e <= 3**j < 2**(e+1) for j, e in enumerate(cumulative)),
              ("mechanical", m))
        modulus = 2 << cumulative[-1]
        check((case["binary_modulus"], case["binary_residue"]) ==
              (modulus, m % modulus), ("residue", m))
        check(m % 3**depth == 0 and m - modulus * 3**depth < 2**40, ("CRT", m))
    count = (height + 1) * depth
    check(len(case["layers"]) == case["checked_layers"] == count, ("layers", m))
    nodes = terminals = 0
    for j, y in enumerate(states):
        visits, paths, minimum = layers(y, m, depth)
        for b in range(1, depth + 1):
            row = case["layers"][(b-1) * (height+1) + j]
            check(row == dict(j=j, b=b, inverse_nodes=visits[b], terminal_paths=paths[b],
                              minimum_source_minus_m=minimum[b], sources_below_m=0),
                  ("layer", m, j, b))
        nodes += sum(visits)
        terminals += sum(paths)
    check((case["inverse_nodes"], case["terminal_paths"], case["sources_below_m"]) ==
          (nodes, terminals, 0), ("summary", m))
    return count, nodes, terminals


def audit_lift(record):
    # Compute D_j by summing the individual increments instead of the
    # generator's affine recurrence. Check the gap at every allowed slope.
    index = [(3**j).bit_length() - 1 for j in range(31)]
    offset = sum(Fraction(2**index[j], 3**(j+1)) for j in range(30))
    gaps = []
    for j, total in enumerate(index):
        for b in range(1, 31):
            for e in range(b, 2*b):
                gap = 1 - Fraction(3**j * 2**e, 2**total * 3**b)
                if gap > 0:
                    gaps.append((gap, [j, b, e]))
    smallest, witness = min(gaps)
    check(offset < 8 < 2**40 * smallest, "lift inequalities")
    check(record == dict(H=30, B=30, normalized_constant_numerator=offset.numerator,
                         normalized_constant_denominator=offset.denominator,
                         normalized_constant_maximum_index=30,
                         normalized_constant_below_8=True, subunit_slope_cases=len(gaps),
                         minimum_gap_tuple_j_b_E=witness, minimum_gap_numerator=smallest.numerator,
                         minimum_gap_denominator=smallest.denominator,
                         gap_times_2_40_exceeds_8=True), "lift record")


def main():
    data = json.loads(Path("results/confluence_witnesses.json").read_text(encoding="utf-8"))
    audit_lift(data["crt_family_lift_check"])
    params = [(8, 8)] + [(h, h) for h in range(4, 31, 2)] + [(8, b) for b in range(10, 31, 2)]
    rows = [audit_case(case, h, b, i == 0)
            for i, (case, (h, b)) in enumerate(zip(data["cases"], params, strict=True))]
    totals = tuple(map(sum, zip(*rows)))
    check(totals == (7246, 81265794, 301296), totals)
    print(f"{len(rows)} cases, {totals[0]} layers, {totals[1]} node visits, "
          f"{totals[2]} terminal paths. No smaller source. Lift verified.")


if __name__ == "__main__":
    main()

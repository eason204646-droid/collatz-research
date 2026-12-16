"""Exact inverse-tree checks for bounded odd-step confluence claims.

Run from the repository root with:
    python -O -m collatz.confluence_witness

The search uses the necessary bound E < 2b for a branch of depth b that
starts below m and ends at a state y >= m. The output is finite evidence only.
"""

from __future__ import annotations

import json
from pathlib import Path

from collatz.words import odd_step, source_class


MIN_START = 1 << 40


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"verification failed: {message}")


def mechanical_word(length: int) -> list[int]:
    """Return a_i=floor(i log_2 3)-floor((i-1) log_2 3), exactly."""
    totals = [pow(3, i).bit_length() - 1 for i in range(length + 1)]
    word = [totals[i] - totals[i - 1] for i in range(1, length + 1)]
    require(all(value in (1, 2) for value in word), "mechanical word values")
    return word


def crt_start(word: list[int], divisibility_depth: int) -> tuple[int, int, int]:
    """Choose the least m >= 2^40 in the word class and 3^B | m."""
    residue, modulus = source_class(word)
    three_power = 3**divisibility_depth
    multiplier = (residue * pow(three_power, -1, modulus)) % modulus
    period = three_power * modulus
    start = three_power * multiplier
    if start < MIN_START:
        start += ((MIN_START - start + period - 1) // period) * period
    require(start >= MIN_START, "CRT representative lower bound")
    require(start % modulus == residue, "CRT binary residue")
    require(start % three_power == 0, "CRT ternary divisibility")
    return start, residue, modulus


def inverse_layer(target: int, depth: int) -> tuple[set[int], int, int]:
    """Enumerate odd sources at exact depth with total exponent below 2*depth."""
    sources: set[int] = set()
    visited_nodes = 0
    terminal_paths = 0
    exponent_cap = 2 * depth - 1

    def visit(value: int, level: int, exponent_sum: int) -> None:
        nonlocal visited_nodes, terminal_paths
        visited_nodes += 1
        remaining = depth - level
        if remaining == 0:
            require(exponent_sum <= exponent_cap, "terminal exponent cap")
            terminal_paths += 1
            sources.add(value)
            return

        if value % 3 == 0:
            return

        # 2^e value == 1 (mod 3): e is even for value == 1, odd for 2.
        first_exponent = 2 if value % 3 == 1 else 1
        max_exponent = exponent_cap - exponent_sum - (remaining - 1)
        for exponent in range(first_exponent, max_exponent + 1, 2):
            numerator = (1 << exponent) * value - 1
            if numerator % 3:
                continue
            predecessor = numerator // 3
            if predecessor > 0 and predecessor % 2 == 1:
                visit(predecessor, level + 1, exponent_sum + exponent)

    visit(target, 0, 0)

    # U is deterministic, so each source has a unique exponent word.
    require(terminal_paths == len(sources), "duplicate inverse source")
    for source in sources:
        state = source
        for _ in range(depth):
            state, _ = odd_step(state)
        require(state == target, "inverse branch does not replay forward")
    return sources, visited_nodes, terminal_paths


def inspect_case(
    label: str,
    start: int,
    expected_word: list[int],
    height: int,
    depth: int,
    residue: int | None = None,
    modulus: int | None = None,
) -> dict[str, object]:
    """Check the height premise and every bounded inverse branch."""
    require(start > 0 and start % 2 == 1, f"{label}: odd positive start")
    require(len(expected_word) == height, f"{label}: word length")

    states = [start]
    observed_word: list[int] = []
    for _ in range(height):
        successor, valuation = odd_step(states[-1])
        states.append(successor)
        observed_word.append(valuation)
    require(observed_word == expected_word, f"{label}: exact forward valuation word")
    require(
        all(start <= state < 4 * start for state in states),
        f"{label}: state outside [m,4m)",
    )

    layer_rows = []
    total_nodes = 0
    total_paths = 0
    for branch_depth in range(1, depth + 1):
        for index, target in enumerate(states):
            sources, nodes, paths = inverse_layer(target, branch_depth)
            below = sorted(source for source in sources if source < start)
            if below:
                raise SystemExit(
                    f"verification failed: {label}: smaller source {below[0]} "
                    f"reaches y_{index} in {branch_depth} steps"
                )
            total_nodes += nodes
            total_paths += paths
            layer_rows.append(
                {
                    "j": index,
                    "b": branch_depth,
                    "inverse_nodes": nodes,
                    "terminal_paths": paths,
                    "minimum_source_minus_m": (
                        min(sources) - start if sources else None
                    ),
                    "sources_below_m": len(below),
                }
            )

    return {
        "label": label,
        "H": height,
        "B": depth,
        "m": start,
        "word": "".join(map(str, observed_word)),
        "binary_residue": residue,
        "binary_modulus": modulus,
        "states": states,
        "checked_layers": len(layer_rows),
        "inverse_nodes": total_nodes,
        "terminal_paths": total_paths,
        "sources_below_m": 0,
        "layers": layer_rows,
    }


def generated_case(height: int, depth: int) -> dict[str, object]:
    word = mechanical_word(height)
    start, residue, modulus = crt_start(word, depth)
    return inspect_case(
        f"CRT H={height} B={depth}",
        start,
        word,
        height,
        depth,
        residue,
        modulus,
    )


def crt_family_lift_check(height: int, depth: int) -> dict[str, object]:
    """Verify the rational bounds used to lift a bounded witness class."""
    require((height, depth) == (30, 30), "class lift bound is recorded for H=B=30")
    totals = [pow(3, index).bit_length() - 1 for index in range(height + 1)]
    constants = [0]
    for index in range(height):
        constants.append(3 * constants[-1] + (1 << totals[index]))
    three_power = 3**height
    require(
        all(
            constants[index] < 8 * 3**index
            for index in range(height + 1)
        ),
        "all normalized affine prefix constants are below 8",
    )
    require(
        all(
            constants[index] * 3 ** (index - 1) > constants[index - 1] * 3**index
            for index in range(1, height + 1)
        ),
        "normalized affine prefix constants increase",
    )

    minimum = None
    minimum_tuple = None
    checked_slopes = 0
    for index in range(height + 1):
        for branch_depth in range(1, depth + 1):
            for exponent_sum in range(branch_depth, 2 * branch_depth):
                numerator = 1 << max(exponent_sum - totals[index], 0)
                denominator = 1 << max(totals[index] - exponent_sum, 0)
                if index >= branch_depth:
                    numerator *= 3 ** (index - branch_depth)
                else:
                    denominator *= 3 ** (branch_depth - index)
                if numerator >= denominator:
                    continue

                checked_slopes += 1
                gap_numerator = denominator - numerator
                if (
                    minimum is None
                    or gap_numerator * minimum[1] < minimum[0] * denominator
                ):
                    minimum = (gap_numerator, denominator)
                    minimum_tuple = (index, branch_depth, exponent_sum)

    require(minimum is not None, "at least one subunit slope was checked")
    gap_numerator, gap_denominator = minimum
    require(
        (checked_slopes, minimum_tuple, gap_numerator, gap_denominator)
        == (8432, (0, 12, 19), 7153, 531441),
        "exact minimum slope gap",
    )
    require(
        (1 << 40) * gap_numerator > 8 * gap_denominator,
        "every subunit slope has gap greater than 8 at m >= 2^40",
    )
    return {
        "H": height,
        "B": depth,
        "normalized_constant_numerator": constants[-1],
        "normalized_constant_denominator": three_power,
        "normalized_constant_maximum_index": height,
        "normalized_constant_below_8": True,
        "subunit_slope_cases": checked_slopes,
        "minimum_gap_tuple_j_b_E": list(minimum_tuple),
        "minimum_gap_numerator": gap_numerator,
        "minimum_gap_denominator": gap_denominator,
        "gap_times_2_40_exceeds_8": True,
    }


def main() -> None:
    cases = []

    # Recheck the H=B=8 example already recorded in README.md.
    existing_start = (1 << 40) + 47
    existing_word = [1, 1, 1, 2, 2, 1, 2, 1]
    cases.append(
        inspect_case(
            "README H=8 B=8",
            existing_start,
            existing_word,
            8,
            8,
        )
    )

    for height in range(4, 31, 2):
        cases.append(generated_case(height, height))
    for depth in (10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30):
        cases.append(generated_case(8, depth))

    certificate = {
        "description": "Exact finite inverse-branch checks",
        "crt_family_lift_check": crt_family_lift_check(30, 30),
        "cases": cases,
    }
    output = Path("results/confluence_witnesses.json")
    output.write_text(
        json.dumps(certificate, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    for case in cases:
        print(
            "{label}: m={m}, word={word}, checked={checked_layers} layers, "
            "inverse nodes={inverse_nodes}, terminal paths={terminal_paths}, "
            "smaller={sources_below_m}".format(**case)
        )
    lift = certificate["crt_family_lift_check"]
    print(
        "CRT family lift: H={H}, B={B}, subunit slopes={subunit_slope_cases}, "
        "minimum at (j,b,E)={minimum_gap_tuple_j_b_E}, "
        "2^40 gap > 8={gap_times_2_40_exceeds_8}".format(**lift)
    )
    print(f"Wrote exact certificate summary to {output}")


if __name__ == "__main__":
    main()

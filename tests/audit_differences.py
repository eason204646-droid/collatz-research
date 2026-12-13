"""Independent forward-DP audit of narrow-cycle fourfold differences."""

from collections import Counter
from itertools import product

from collatz.narrow import NUMS, difference_count


def forward_difference_counts(group):
    """Build the exact difference distribution by adding weighted local terms."""
    prefix_lengths = [0] * len(group)
    prefix = 0
    for i, k in enumerate(group):
        prefix_lengths[i] = prefix
        prefix += k + 1
    suffix_odds = [0] * len(group)
    following_odds = 0
    for i in range(len(group) - 1, -1, -1):
        suffix_odds[i] = following_odds
        following_odds += group[i]

    distribution = Counter({0: 1})
    for k, before, after in zip(group, prefix_lengths, suffix_odds,
                                 strict=True):
        local = Counter(a + b - c - d
                        for a, b, c, d in product(NUMS[k], repeat=4))
        scale = (1 << before) * (3 ** after)
        following = Counter()
        for old, old_count in distribution.items():
            for delta, local_count in local.items():
                following[old + scale * delta] += old_count * local_count
        distribution = following
    return distribution


def audit():
    groups = [tuple(group) for length in range(1, 5)
              for group in product((1, 2), repeat=length)]
    checked_targets = 0
    for group in groups:
        expected = forward_difference_counts(group)
        for target, count in expected.items():
            actual = difference_count(group, target)
            if actual != count:
                raise ArithmeticError(
                    f'exact mismatch for group={group}, D={target}: '
                    f'{actual} != {count}')
            checked_targets += 1

        # Include gaps in the support and exercise every cutoff depth used by
        # the recursion on these short groups. Truncation must remain an upper
        # bound at every integer target.
        lower, upper = min(expected), max(expected)
        targets = range(lower, upper + 1) if len(group) <= 3 else (
            lower, -1, 0, 1, upper)
        for target in targets:
            exact = expected.get(target, 0)
            for depth in range(len(group) + 1):
                bound = difference_count(group, target, depth)
                if bound < exact:
                    raise ArithmeticError(
                        f'truncated bound failed for group={group}, D={target}, '
                        f'depth={depth}: {bound} < {exact}')

    # Longer deterministic stress cases check the exact recursion on complete
    # supports without making the dense truncated-bound sweep prohibitively
    # expensive.
    for group in ((1, 1, 1, 1, 1), (1, 2, 1, 2, 1), (2, 2, 2, 2, 2)):
        expected = forward_difference_counts(group)
        for target, count in expected.items():
            actual = difference_count(group, target)
            if actual != count:
                raise ArithmeticError(
                    f'exact mismatch for group={group}, D={target}: '
                    f'{actual} != {count}')
            checked_targets += 1
        for target in (min(expected), -1, 0, 1, max(expected)):
            exact = expected.get(target, 0)
            for depth in range(len(group) + 1):
                bound = difference_count(group, target, depth)
                if bound < exact:
                    raise ArithmeticError(
                        f'truncated bound failed for group={group}, D={target}, '
                        f'depth={depth}: {bound} < {exact}')

    return len(groups) + 3, checked_targets


if __name__ == '__main__':
    group_count, target_count = audit()
    print(f'Forward difference audit passed: {group_count} groups, '
          f'{target_count} supported integer differences.')

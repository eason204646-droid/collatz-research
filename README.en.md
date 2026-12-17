# Research on the Collatz conjecture

[简体中文](README.md) · **English** · [MIT License](LICENSE)

Start with any positive integer. If it is even, divide it by 2. If it is odd, multiply it by 3 and add 1. Does repeating this rule always lead to 1?

**This project has neither proved nor disproved the conjecture.** The repository contains research notes, certificates for finite computations, and independent verification programs from 34 stages of work. Our current question is whether the orbit of every odd integer greater than 1 eventually meets the orbit of some smaller positive odd integer. The arguments have yet to undergo external peer review or full formal verification.

[Try an example](#try-an-example) · [Results](#results) · [Research handoff](#research-handoff) · [Verification](#verification) · [Contributing](CONTRIBUTING.en.md)

The detailed research notes are in Chinese. The [Chinese research handoff](README.md#研究交接) is the primary record of ongoing work.

## Try an example

Starting at 45055, it takes 70 odd steps to fall below the starting value for the first time. Yet after just 13 odd steps, the orbit meets the one starting at 37503. From that point on, the two orbits coincide. We call this **confluence**. The two orbits can take different numbers of steps to reach the same value.

Start **Python 3.11 or later** in the repository root and paste the code below. It uses only the standard library. One odd step computes $3x+1$ and then divides out every factor of 2.

```python
from collatz.words import odd_path

a = odd_path(45055, 70)
b = odd_path(37503, 22)
print(a[13], b[22])
print(next(i for i, x in enumerate(a) if x < a[0]))
```

```text
1096097 1096097
70
```

The [orbit function](collatz/words.py) puts the starting value at index 0. In this example, confluence lets us invoke the induction hypothesis earlier than a direct descent would. For [the starting value 35655](notes/confluence-guide.md#合流检查与固定深度的边界), the first meeting with any smaller starting value’s orbit occurs only at the first descent.

## Results

| Question | Project result | What remains open |
| --- | --- | --- |
| [Which starting values do our certificates cover?](notes/review-29.md#2-哪些结果确实缩小了范围) | Every $1\le x<2^{40}$ reaches 1 within 3060 combined steps. This conservative bound uses [prefix enumeration](notes/prefix-finite.md). | Larger inputs lie beyond this certificate. See the [literature review](notes/baseline.md) for the scope of external computations. |
| [Can we bound both step counts uniformly?](notes/review-34.md#2-现有证书可以直接扩大窗口范围) | Under the height restriction below, every pair of positive bounds with the smaller bound at most 1,074,880 misses infinitely many starting values. | The missed values can depend on the bounds. We have no fixed starting value that avoids confluence forever. |
| [What has density one in Stage 34?](notes/confluence-horizon.md#5-几乎所有入口参数都对所有相位停止于额外除二) | For a set of entry parameters $k$ of natural density one, every admissible phase triggers an extra division by 2, ending the candidate inverse path. | A zero-density exceptional set may remain. Here $k$ indexes an auxiliary system. The result does not establish the density of Collatz inputs that reach 1. |

The [index of Stages 1–34](notes/stages.md) groups arguments, counterexamples, and limitations by topic. For recent work, start with the [full confluence problem](notes/confluence-guide.md) and the [review of Stages 30–34](notes/review-34.md).

Browse the [Python algorithms](collatz/), [C++17 enumeration programs](native/), [tests and independent checkers](tests/), and [archived results](results/).

## Iteration conventions

For odd inputs, a **combined step** $T$ combines the original $3n+1$ operation with the next division by 2. An **odd step** $U$ takes a positive odd integer to the next odd integer by computing $3x+1$ and dividing out all factors of 2.

$$
T(n)=
\begin{cases}
n/2 & (2\mid n),\\
(3n+1)/2 & (2\nmid n),
\end{cases}
\qquad
U(x)=\frac{3x+1}{2^{v_2(3x+1)}}.
$$

Here $v_2(a)$ counts the factors of 2 in a positive integer $a$. Before iterating $U$, remove all factors of 2 from the starting value. Both conventions preserve whether the original orbit reaches 1.

## Research handoff

**Goal.** For every positive odd $m>1$, find a positive odd $z<m$ and nonnegative integers $j,b$ such that $U^j(m)=U^b(z)$. The step counts $j,b$ may depend on the starting value. By strong induction, $z$ reaches 1, so the common point and hence $m$ also reach 1. Conversely, if the conjecture holds, take $z=1,b=0$. Another equivalent goal is to prove that for every $n>1$ some $t\ge1$ satisfies $T^t(n)<n$.

### Next steps

A least counterexample $m$ would satisfy $m\ge2^{40}$. Its orbit could neither fall below $m$ nor meet the orbit of any smaller positive integer. The priority is to understand **how the orbit of this fixed $m$ returns after leaving the interval $[m,2m)$**.

1. [Proposition 33C](notes/confluence-prefix.md#8-固定起点离开二倍高度带) bounds the number of consecutive odd states inside this interval. For a least counterexample, a single odd step from outside the interval into $[m,3m/2)$ must start at or above $4m$. See [Section 4 of the review](notes/review-34.md#4-对原猜想更直接的用途).
2. Fix $2^k\le m<2^{k+1}$. Use the [record-point filter](notes/record-bound.md#9-把全部起点分到可有限判定的目标) to investigate whether these jumps can recur infinitely often without any smaller orbit joining. If $A_t$ counts odd inputs among the first $t$ combined steps, then $8A_t\ge5t$ must hold at every step. Start with the first $100(k-14)$ steps.
3. Account for orbits that eventually stop returning. A repeated state leads to a nontrivial cycle whose minimum may exceed $m$. If no state repeats, the orbit visits each bounded interval only finitely often and tends to infinity. Both possibilities must be excluded.

### Limits of fixed search depths

The [height-restricted confluence problem](notes/confluence-prefix.md) assumes that $m\ge2^{40}$ is odd and $U^i(m)\in[m,4m)$ for all $0\le i\le H$. Can we then impose uniform bounds $j\le H,b\le B$? For example, $m=2^{40}+47$ defeats the bounds $H=B=8$ but falls below its starting value on odd step 34.

The [sharpened phase bound](notes/review-34.md#2-现有证书可以直接扩大窗口范围) rules out every positive integer pair with $\min(H,B)\le1{,}074{,}880$. For the construction using two-sided mechanical words, the remaining question is whether any admissible entry hits $Q=0$ before either an extra division by 2 or the first occurrence of $Q<0$. The [limits of the prefix sieve](notes/review-34.md#3-密度筛的力度和局限) explain why the density estimate alone cannot settle this.

### Other approaches

In the [first-hit criterion](notes/first-hit-target.md), $H_j$ sums the reciprocals of the positive odd starting values that first reach 1 after exactly $j$ odd steps. The missing absolute lower bound is $\limsup H_j\ge\ln(4/3)/2$. The [density reduction](notes/baseline.md#从正比例结果到全称命题的逻辑) explains how a density result could exclude even a single counterexample. Other open questions concern [cycle certificates, interval estimates, and prefix structure](notes/stages.md#备选方向).

## Verification

### Routine checks

```sh
python -B -O -m unittest discover -v
```

For the full routine suite, run `python run_tests.py`. It includes the unit tests above, replays integer certificates, runs cross-checks, and compares the [collision table](results/collision.txt) and [one-step increment table](results/increments.txt) line by line against the archives. PowerShell users can also run `./run_tests.ps1`. See [all ten commands](notes/verification.md#常规检查).

### Additional checks

These commands replay the inverse-tree, phase, and time-horizon certificates without modifying [results/](results/).

```sh
python -B -O tests/audit_confluence_witness.py
python -B -O -m collatz.confluence_phases
python -B -O -m collatz.confluence_horizon
```

The [additional checks](notes/verification.md#专项检查) cover independent integer-orbit replay, record-point tables, and error bounds. A C++17 compiler is required only to recompute the [prefix enumeration](notes/prefix-finite.md#4-重放与独立核验) or [fourth moments](notes/verification.md#原生四阶矩重算) from scratch.

### Verification log

**2026-12-17 · Public release checks.** All ten routine checks passed on Windows under both Python 3.11.16 and 3.13.13, including 96 unit tests. Both tables matched the archives line by line. All three additional confluence checks above passed under 3.13.13. Both C++17 programs were rebuilt with MSVC 2022. Prefix enumeration with arguments `40 10` matched all 25 data rows, and the fourth-moment recomputation passed. The [parameter notes](notes/verification.md#专项检查) explain why the phase and time-horizon programs report different bounds.

**2026-12-17 · Review after Stage 34.** The [read-only checker](tests/audit_confluence_witness.py) verified 26 cases, 7,246 layers, and 301,296 terminal paths. All 96 unit tests passed. The [review report](notes/review-34.md#5-复核范围与归属) and [previous verification logs](notes/verification.md#复核记录) document the scope of the phase certificates and independent orbit replay. Finite checks cannot validate general proofs, external theorems, or the conjecture itself.

To continue the research, follow the [handoff procedure](AGENTS.md) and check the [literature and assumptions](notes/baseline.md). Record progress, limitations, verification, and next steps in the [Chinese README](README.md#研究交接). Keep detailed derivations in the relevant notes.

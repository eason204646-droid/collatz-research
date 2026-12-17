# Research on the Collatz conjecture

[简体中文](README.md) · **English** · [MIT License](LICENSE)

[Browse the manuscripts](https://eason204646-droid.github.io/collatz-research/en.html) · [Read this overview with typeset equations](https://eason204646-droid.github.io/collatz-research/README.en.html)

Start with any positive integer. If it is even, divide it by 2. If it is odd, multiply it by 3 and add 1. Does repeating this rule always lead to 1?

**This project has neither proved nor disproved the conjecture.** The repository contains research notes, certificates for finite computations, and independent verification programs from 34 stages of work. Our current question is whether the orbit of every odd integer greater than 1 eventually meets the orbit of some smaller positive odd integer. The arguments have yet to undergo external peer review or full formal verification.

[Try an example](#try-an-example) · [Results](#results) · [Earlier highlights](#earlier-research-highlights) · [Research handoff](#research-handoff) · [Verification](#verification) · [Contributing](CONTRIBUTING.en.md)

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

## Earlier research highlights

These results from the research notes constrain different kinds of potential counterexamples. Stages 5, 10, and 11 include replayable integer certificates. The general arguments and their assumptions still need independent review. See the [review after Stage 29](notes/review-29.md).

### How much must a nontrivial cycle fluctuate?

Suppose the shortest period of a nontrivial cycle contains $u$ odd values, with minimum $m$. [Stage 5](notes/returns.md) gives a direct restriction. If $u\le2^{20000}$, **more than one fifth** of those odd values must exceed $2m$. If also $u\ge2^{34}$, the fraction must exceed one quarter.

[Stage 10](notes/narrow.md) and [Stage 11](notes/defects.md) track the cumulative number of divisions by 2. They compare that count with a line growing at the average rate over the whole cycle, using the starting point and rounding convention in the notes. For $2^{300}<u\le2^{40000}$, the count must lag by at least 2 at more than $u/700$ positions. Together the certificates exclude nontrivial cycles with **both $u\le2^{40000}$ and normalized height at most 1**. Cycles of the same length with larger deviations remain possible.

### How many starting values are still at least half their original size?

Take any interval of $N=2^k$ consecutive positive integers. The [fourth-moment estimate in Stage 7](notes/primitive.md) bounds the number whose value at combined step $k+\lfloor20k/61\rfloor$ is at least half the starting value by $O(N^{0.934571})$. The bound is uniform in the location of the interval. Its threshold of validity has not been computed.

[Stage 8](notes/flux.md) considers the entire orbit. Among $1\le n\le X$, at most $O(XZ^{-\eta})$ starting values never enter $[1,Z]$, where $\eta=0.06542908\ldots$. Raising the threshold reduces the bound on the exceptional fraction. Setting $Z=1$ still leaves room for individual counterexamples.

### How many successive descents can we track on the same orbit?

[Stage 14](notes/clocked-entrance.md) retains the exact times at which one orbit first crosses two thresholds. [Stage 15](notes/blocks.md#2-多轮首达命题) extends the joint distribution estimate to any fixed number of rounds. Starting in $(X,2X]$, raise the previous scale to the power $4/5$ at each round. After $n$ rounds the estimate reaches $X^{(4/5)^n}$, tracking elapsed times, odd steps, and the final landing point. For fixed $n$, that last threshold still tends to infinity with $X$.

### Why would density one rule out even a single counterexample here?

Let $H_j$ sum the reciprocals of positive odd starting values that first reach 1 on odd step $j$. Let $d_1$ be the natural density among all positive integers of those that eventually reach 1. [Stage 17](notes/increments.md#6-首次到达-1-的独立表达) and [Stage 18](notes/atom-floor.md) give

$$
\lim_{j\to\infty} H_j=\frac{\ln(4/3)}{2}\,d_1.
$$

If any orbit avoids 1, remove all factors of 2 from its starting value and take one odd step. The resulting target is coprime to 6. Every starting value that reaches it must also avoid 1, and the [positive-density result for predecessors](notes/baseline.md#从正比例结果到全称命题的逻辑) gives them a positive share of all inputs. A lower bound of $\ln(4/3)/2$ on the left would therefore exclude both nontrivial cycles and escape. **That absolute lower bound is still missing.** This density concerns the original inputs, unlike the density of entry parameters in Stage 34.

### How much can high states contribute?

Take any segment of distinct positive odd states and sum the reciprocals of those at or above $2^K$. Let $R_K$ be the supremum of these sums over all such orbit segments. The [cutoff estimates from Stages 23–28](notes/discounted-cutoff.md#31-一个完全显式但较粗的尾界) give

$$
R_K\le\frac{5814}{31}\left(\frac{969}{1000}\right)^K.
$$

For example, $R_{512}<1.9\times10^{-5}$, whereas at $K=73$ the estimate gives only $R_{73}<19$. The [rational-arithmetic checker](collatz/verify_cutoff_tail.py) reproduces these bounds. Even with a small error from high states, the retained contribution from low states still needs a sufficiently strong lower bound.

### Could a least counterexample keep repeating a simple parity pattern?

[Stages 19 and 20](notes/prefix-finite.md) give a necessary test for a least counterexample in $[2^k,2^{k+1})$. In every prefix of its first $100(k-14)$ combined steps, at least $5/8$ of the inputs must be odd. Eight starting values passed the initial test in bin 15, and further checks ruled out all eight. None passed the initial test in bins 16 through 39.

[Stage 29](notes/record-prefix-structure.md) constrains candidates in higher bins. Split a surviving parity sequence into a bounded number of periodic pieces, allowing an incomplete final repetition in each. For any fixed bound on the number of pieces, the sum of their period lengths must grow at least linearly with $k$. In particular, the number of parity changes must tend to infinity along any sequence of candidates whose bin indices tend to infinity. The argument gives no computable threshold and still allows complex nonperiodic prefixes.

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

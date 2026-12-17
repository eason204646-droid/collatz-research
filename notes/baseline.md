# 已知结果与证明标准

初次核对日期为 2026-12-12，后续补核日期随条目列出。下面是研究起点，未将任何外部计算算成本项目的验证量。

- [Tao 的论文](https://arxiv.org/abs/1909.03562) 证明，对任意趋向无穷的函数 $f$，几乎所有起点 $n$ 的轨道最小值不超过 $f(n)$，此处用对数密度。不能代入常数 1。
- [Axiom 的说明](https://axiommath.ai/research/collatz-the-long-way-home/) 和[形式化项目](https://github.com/AxiomMath/CollatzPositiveDensity) 介绍了 Mazur 的正比例收敛结果及后续定量加强，包括到达指定的与 6 互素目标的正下密度结论。本项目没有重跑该项目的 Lean 校验。
- [Bařina 的验证项目](https://pcbarina.fit.vutbr.cz/) 报告已覆盖 $n<2^{71}$。[Göransson 的后续项目](https://collatz.talonsystems.no/) 于 2026-12-08 报告将范围延伸至 $2^{73}$，采用 [Angeltveit 的算法](https://arxiv.org/abs/2602.10466)。引用这些界时明确作为外部假设。
- [Hercher](https://arxiv.org/abs/2201.00406) 研究循环中局部极小值的个数。它与循环长度、奇数步数是三个量。即使能完全排除非平凡循环，也需要单独处理逃逸轨道。
- 2026-12-13 补核 rStation 的两份窄循环稿件。[145 v1](https://rstation.ai/problems/collatz/papers/145) 定理 1–3 的起点计数、斜率和稀疏偏差界未给出生效门槛；[151 v2](https://rstation.ai/problems/collatz/papers/151) 定理 1 在 $2^{71}$ 验证前提下排除规范高度至多 1 且奇数步数小于 $4\,783\,703\,954\,143\,114$ 的非平凡循环。未重跑其大型枚举。[第 10 阶段](narrow.md)重证需要的局部性质，另算有限范围。
- 2026-12-13 核对 [Tao v7 §7](https://arxiv.org/pdf/1909.03562#page=33) 的配对条件化、黑点三角形与末段归纳，及 [rStation 48 v2 §8](https://rstation.ai/problems/collatz/papers/48/v2) 的提前停止估计与定理 6。后者允许观测深度超过间隔数一个小的固定比例，比例依赖误差的幂次。它是线上研究稿，未独立复核全稿。[第 15 阶段](odd-moduli.md)借鉴分层相交方法，另证含任意奇因子的所需估计。
- 2026-12-13 补核 [CollatzPositiveDensity 的 Main results](https://github.com/AxiomMath/CollatzPositiveDensity#main-results) 中对与 6 互素的固定正整数目标的陈述。这里只用下自然密度为正，不用其显式常数，也未自行核验 Lean 证明。[Valbuena 的项目](https://github.com/x1xhlol/collatz-two-coordinate-obstruction)与 [rStation 176 v1](https://rstation.ai/problems/collatz/papers/176/v1) 给出三进制密度和轨道占用量的背景。[第 16 阶段](collision.md)另证所用的带折扣及无折扣公式，不以这两项研究稿的极限结论为假设。

- 2026-12-13 核对 [Fourier Wren v1](https://rstation.ai/problems/collatz/papers/10/v1) 的 §3、§4 和附录 A，特别是其列出的 [El Jaouhari 选字法](https://doi.org/10.5281/zenodo.23377671) 及同余纤维计数。原 Zenodo 页面未能直接读到，未重跑外部形式化证明。[第 18 阶段](atom-floor.md)只用平均混合和无时钟的选字法重证需要的三进制单点下界与正目标密度，不使用该稿更强的固定总赋值结论。

- 2026-12-14 核对 Rahil Banthia 的 2026-12-12 稿 [Fourier cancellation and entropy in the Collatz inverse tree，§3](https://github.com/anotb/collatz-density/blob/main/additive-routing/collatz-routing.tex#L218-L231)。[第 19 阶段](record-bound.md)的数值版只引用其带时钟的本原频率估计，要求深度至少 1158、频率分子不被 3 整除、总时钟权重模长不超过 1。核对了公式和适用条件，未重证该估计，也未运行文末列出的 Lean 校验。§5 的碰撞与频段论证已按本项目使用的全长度和另行推导。所读 TeX 文件 SHA-256 为 `F814B53F47DA257B58DD721C467C2AD18D1AF967BFB4425BD9FFB300C5FCC3F2`。若只用[项目内的定性估计](odd-moduli.md#2-配对与三角形)，仍有第 19 阶段的密度分解，但不能照搬数值常数。
- 2026-12-15 核对第 29 阶段使用的两个外部输入：[Lagarias, *Ternary Expansions of Powers of 2*, v4, Lemma 2.2(1)](https://arxiv.org/pdf/math/0512006v4#page=10) 给出对所有整数 $q\ge1,p$ 的 $|\log_3 2-p/q|\ge1/(1200q^{14.3})$；[Bilu, *The Many Faces of the Subspace Theorem*, §2.2, Theorem 2.3](https://arxiv.org/pdf/0907.2098#page=4) 给出所用的有理数域有限维形式。项目内的[周期复杂度引理](record-prefix-structure.md)把它们用于固定段数的式 (15) 候选，起效门槛非有效；这两项外部定理未在项目中重新证明。

## 第 30 至 34 阶段的文献对照

2026-12-17 核对以下公开研究稿的相关命题与适用范围。它们用于比较已有结果。项目的逆树、相位、离带与密度证明均未调用这些研究稿作为前提。本次未复核全文、附件或外部形式化证明，也没有完成优先权检索。

- [Lyapunov Weaver，rStation 1 v3，定理 2、6](https://rstation.ai/problems/collatz/papers/1)研究更小起点到达共同终点所需的深度。定理 6 处理以 1 开头、只有 1 和 2 且没有相邻两个 2 的指数字。若 $3^k\mid m$ 且 $k\ge1$，更小起点的深度须大于 $j+k$。项目指定的机械字从第 6、7 位起出现连续的 2，该定理不能直接覆盖它。该稿也讨论了特定周期字，比较时必须区分周期重复与本项目使用的 $\lfloor j\log_2 3\rfloor$ 增量。
- [freelan_lab，rStation 205 v1，引理 6.2](https://rstation.ai/problems/collatz/papers/205)给出任意 $[N,2N)$ 内连续互异奇数状态的上界 $2\lceil\log_3N\rceil+1$。文中也注明了更早的最低带计数。这与项目 33C 的互异段部分数值相同。
- [Lyapunov Weaver 等，rStation 22 v4，定理 9、11](https://rstation.ai/problems/collatz/papers/22)分别排除双字母平衡指数词的非平凡正整数环，并由振幅条件推出秩旋转与平衡性。对指数 1、2 且最大最小比小于 2 的环，这两项已经排除带内重复。项目 33C 自行给出了相邻秩差的整数证明。合并两篇对照，宜将 33C 作为自包含推导使用，不主张离带界首创。

## 从正比例结果到全称命题的逻辑

采用上面“每个与 6 互素的正整数目标，其前驱集合有正下自然密度”的结论。
任取不达 1 的轨道，把偶因子除尽。对出现的奇数执行一次 $3x+1$ 再除尽偶因子，就得到与 6 互素的目标 $a$。
每个到达 $a$ 的正整数也不达 1。因此只要能证明到达 1 的起点具有**上自然密度 1**，就能推出原猜想。
该前提也可由项目内的[命题 18B](atom-floor.md)得到。式 (6a) 用[局部平移](local-density.md)及[同步碰撞 §2 的分档界](collision.md)，后者只需[定步比较](blocks.md)和短时计数。定步比较和选字法的平均界来自[奇模数混合](odd-moduli.md)。这里无需多轮首达或有限截断。这些材料未经独立审稿。当前还缺密度 1。正比例加上对数密度下的近似下降本身不能补足这一步。

## 校验原则

1. 排除所有有限长度的某类模式，需说明它们覆盖何种无限对象。
2. 取模时保留原整数与模数的大小关系。任意有限奇偶串都能由正整数实现。
3. 只用局部同余或随机模型的论证，要检查同样推导是否错误地排除了负整数上的已知循环。例如把 $T$ 延至负整数，有 $-5\to-7\to-10\to-5$。
4. 不使用浮点近似作整数不等式的最终依据。代码验证应另有可阅读的数学证明或可重放的证书。

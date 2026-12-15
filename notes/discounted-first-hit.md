# 折扣首达流与高处边界（第 21 阶段）

本页把第 16 阶段的折扣算子和首达层放在同一个 $\ell^1$ 向量中。它给出一个严格的首达分解，并指出一个不能省略的无穷高度边界项。该边界项正是当前把折扣流量误认成 $c$ 的缺口。

## 1. 算子和可和支配

在正奇数集 $\mathcal O$ 上记

$$
u(x)=\frac1x,
\qquad
(Pf)(y)=\sum_{Ux=y}f(x),
$$

并令

$$
s(x)=\frac{3x}{3x+1},
\qquad r(x)=1-s(x)=\frac1{3x+1},
\qquad Lf=P(sf).
$$

设

$$
A_j=P^j u,
\qquad V_j=L^ju=\frac{h_j(y)}y,
\qquad
\xi_j(x)=r(x)V_j(x)=\frac{h_j(x)}{x(3x+1)}.
$$

由 $P-L=PM_r$ 得有限 Duhamel 恒等式

$$
A_j=V_j+\sum_{i=0}^{j-1}P^{j-i}\xi_i. \tag{21.1}
$$

[collision.md 式 (12)](collision.md#6-带折扣时相邻深度的总变化) 正好给出

$$
\sum_{i\ge0}\|\xi_{i+1}-\xi_i\|_1<\infty. \tag{21.2}
$$

因此 $\xi_j$ 在 $\ell^1$ 中收敛到某个非负 $\xi_\infty$，并且

$$
 g=\xi_0+\sum_{i\ge0}|\xi_{i+1}-\xi_i|\in\ell^1,
\qquad 0\le\xi_j\le g. \tag{21.3}
$$

这里的支配函数是 $g$，不能把 $\sum_j\xi_j$ 当成有限量。

## 2. 首达层的精确分解

令

$$
\tau_1(x)=\inf\{t\ge0:U^tx=1\},
\qquad
B_1=\{x:\tau_1(x)<\infty\},
$$

并对 $n\ge1$ 定义

$$
D_n=V_n(1)-\frac34V_{n-1}(1).
$$

因为 $s(1)=3/4$，$D_n$ 是在最后一步从 $x>1$ 进入 1 的折扣质量。沿一条首达路径使用

$$
1-\prod_{i=0}^{t-1}s(U^ix)
 =\sum_{i=0}^{t-1}r(U^ix)\prod_{\nu<i}s(U^\nu x)
$$

并按首次到达时间分组，得到逐项非负恒等式

$$
\boxed{
H_n=D_n+\sum_{1\le\tau_1(x)\le n}\xi_{n-\tau_1(x)}(x).
} \tag{21.4}
$$

这里 $H_n=\sum_{\tau_1(x)=n}1/x$，而 $x=1$ 的层数为 0，已由 $D_n$ 的定义处理。另有

$$
D_n=4\xi_n(1)-3\xi_{n-1}(1), \tag{21.5}
$$

所以 $D_n\to\xi_\infty(1)$。

定义向量

$$
\eta_n(1)=D_n,
\qquad
\eta_n(x)=\mathbf1_{1\le\tau_1(x)\le n}\xi_{n-\tau_1(x)}(x)
\quad(x>1).
$$

则 (21.4) 是 $H_n=\|\eta_n\|_1$。由 (21.3) 和支配收敛，

$$
\boxed{
\eta_n\longrightarrow\mathbf1_{B_1}\xi_\infty
\quad\text{in }\ell^1,
\qquad
\lim_{n\to\infty}H_n=\sum_{x\in B_1}\xi_\infty(x).
} \tag{21.6}
$$

这独立重得了 $H_n\to c d_1$ 的折扣形式，并且把每个不达 1 的点保留下来。还可逐项求变差：$x>1$ 的坐标只有一次从 0 跳到 $\xi_0(x)$，以后是 $\xi_j(x)$ 的平移；$x=1$ 用 (21.5)。例如有粗界

$$
\sum_{n\ge1}\|\eta_{n+1}-\eta_n\|_1
\le7\left(\|\xi_0\|_1+\sum_{j\ge0}\|\xi_{j+1}-\xi_j\|_1\right)<\infty. \tag{21.7}
$$

## 3. 总折扣流量和边界项

记

$$
Q_j=\sum_{x\in\mathcal O}\xi_j(x),
\qquad
Q=\sum_{x\in\mathcal O}\xi_\infty(x).
$$

由 (21.3) 可用支配收敛得到 $Q_j\to Q$，且

$$
Q-\lim H_n=\sum_{x\notin B_1}\xi_\infty(x)\ge0. \tag{21.8}
$$

到这里不能把 $Q$ 换成 $c$。固定深度 $J$，对[flux.md 式 (8) 的有限通量恒等式](flux.md#8-一个不含极限的复核式)先令高度上限趋于无穷，再对 $j=1,\ldots,J$ 求和。令

$$
K_J=\lim_{X\to\infty}
\sum_{\substack{x\in\mathcal O\\Tx\le X}}
\frac{h_J(x)-1}{x}. \tag{21.9}
$$

固定 $J$ 时 $h_J-1$ 是模 $3^J$ 的零均值周期函数，故这个按自然顺序的条件收敛极限存在。有限通量给出

$$
\boxed{
Jc=K_J+\sum_{j=0}^{J-1}Q_j.
} \tag{21.10}
$$

由于 $Q_j\to Q$，Cesàro 平均后得到

$$
\boxed{
\lim_{J\to\infty}\frac{K_J}{J}=c-Q.
} \tag{21.11}
$$

式 (21.11) 说明 $K_J/J$ 是一个真实的高处边界量。现有的[碰撞式 (12)](collision.md#6-带折扣时相邻深度的总变化)只控制固定坐标的加权深度变差，并没有给出 $K_J/J\to0$；固定高度上限后再令 $J\to\infty$ 也不能交换这两个极限。

因此当前输入下安全的关系是

$$
 c-\lim_nH_n=(c-Q)+(Q-\lim_nH_n), \tag{21.12}
$$

其中第二项由 (21.8) 非负，而第一项需要额外的 discounted-flux 引理或无穷高度边界估计。不能仅凭普通穿越通量 $c$ 宣称 $Q=c$，也不能据此把 (21.12) 两项都写成非负量。

## 4. 对照和下一步

对负整数延拓，$-5\to-7\to-10\to-5$ 使折扣因子在环上可能大于 1；正整数上的 (21.2) 使用了 $0<s(x)<1$ 和逐步质量相减，不能照搬到负循环。

要完成目标 P，仍需下列两条之一：

1. 直接证明 $Q=c$，即 $K_J/J\to0$；或
2. 不经过 $Q$，给出 $\sum_{x\in B_1}\xi_\infty(x)\ge c$ 的绝对下界。

第 20 阶段的有限逆向下界只能证明该和趋向 $c d_1$，不能替代其中任何一条。

# 首达层的有限逆向下界（第 20 阶段）

本页给出[首次到达 1 的目标 P](first-hit-target.md)的一项严格单侧近似。它解决了逆向选字在不同深度之间传播时可能丢失质量的一个技术缺口，但极限仍是 $c d_1$，没有假定 $d_1=1$，所以原猜想仍未解决。

## 1. 有限量与依赖

仍使用奇数步 $U$、$u(x)=1/x$、$P$ 为推前算子，且

$$
c=\frac12\ln\frac43,
\qquad
H_j=\sum_{\tau_1(x)=j}\frac1x.
$$

只用两项项目内输入：

1. [atom-floor.md 命题 18A](atom-floor.md#1-结论和用到的输入) 的三进制地址平均混合
   $\langle|h_q-h_k|\rangle_q\ll_A k^{-A}$；
2. [atom-floor.md 式 (6a)](atom-floor.md#5-用奇数步层数求和) 的固定目标首达层极限。

不使用原猜想、$d_1=1$、第 19 阶段的外部带时钟估计或有限验证范围。

对 $d\ge400$，置

$$
k_d=\lfloor\sqrt d\rfloor,
\qquad n_d=d+k_d,
\qquad v_r=\frac{4^r-1}{3},
\qquad V_R=\{v_r:2\le r\le R\}.
$$

长 $d$ 的间隔字 $w=(e_1,\ldots,e_d)$ 记

$$
E_i=\sum_{a\le i}e_a,
\quad
g(w)=3^d2^{-E_d},
\quad
Y(w)=\sum_{i=1}^d3^{i-1}2^{-E_i}.
$$

从 $y\in V_R$ 反推 $x_i=(2^{e_i}x_{i-1}-1)/3$。若每步为正奇整数，称 $w$ 合法；此时

$$
x_w=\frac{y-Y(w)}{g(w)},
\qquad U^d x_w=y.
$$

定义有限集合

$$
X_d^R=\{x_w:y\in V_R,\ |w|=d,\ w\text{ 合法},\ E_d\le10d,\ x_w\ge2^{5k_d}\},
$$

以及有限有理数

$$
J_d^R=\sum_{x\in X_d^R}\frac{h_{k_d}(x)}x.
$$

不同合法字给出不同的 $(y,x_w)$，因为从 $x_w$ 正向运行 $d$ 步可恢复 $y$ 和全部间隔。对尾字 $u$，

$$
\frac1{x_{wu}}=\frac{g(u)}{x_w-Y(u)}\ge\frac{g(u)}{x_w},
$$

所以

$$
0\le J_d^R\le\sum_{y\in V_R}A_{n_d}(y)\le H_{n_d+1}.
$$

最后一个不等式利用 $y>1$ 的下一步直接到达 1，且每个起点只在一个首达层中计数。

## 2. 单轮传播

令 $k=\lfloor\sqrt t\rfloor$，取 $k\le l\le2k$，并置

$$
t'=t+l,
\qquad k'=\lfloor\sqrt{t'}\rfloor,
\qquad q=l+k'\le3k+1.
$$

在长度 $q$ 的地址密度中，只保留前 $l$ 个间隔满足

$$
1.9l\le E_l\le3l.
$$

记所得次密度为 $H_{l,q}$。几何间隔的母函数给出

$$
\left\langle|H_{l,q}-h_q|\right\rangle_q
\ll r_-^k+r_+^k,
\quad
r_-={19\over21}(20/19)^{19/10}<1,
\quad
r_+={3\over2}(5/6)^3<1.
$$

再和 $\langle|h_q-h_k|\rangle_q$ 合并，令

$$
\varepsilon(k)=
\max_{k\le q\le3k+1}\langle|h_q-h_k|\rangle_q+r_-^k+r_+^k.
$$

于是对任意模 $3^q$ 函数 $f$，在 $X_t^R$ 上按同余类分组有

$$
\left|\sum_{x\in X_t^R}\frac{f(x)}x\right|
\le(1+14t)\langle|f|\rangle_q.
$$

理由是 $R\le2t$ 时 $X_t^R\subset[2^{5k},2^{14t})$，而 $3^q\le2^{5k}$；同一模类的倒数和由等距积分比较至多为 $(1+14t)/3^q$。

对每个 $x\in X_t^R$ 续上一个满足上面赋值限制的合法长度 $l$ 字。因为

$$
Y(u)\le(3/2)^l-1\le x/2,
$$

有

$$
x_u\ge x2^{0.3l-1}\ge2^{5k'},
\qquad E(wu)\le10t+3l\le10t'.
$$

正向运行可从 $x_u$ 唯一恢复 $x$ 和 $u$，故这些续点全部属于 $X_{t'}^R$，且没有重复。于是

$$
J_{t'}^R\ge J_t^R-(1+14t)\varepsilon(\lfloor\sqrt t\rfloor).
$$

令

$$
\eta(d)=\sum_{t\ge d}(1+14t)\varepsilon(\lfloor\sqrt t\rfloor).
$$

平均混合式使对任意 $A>0$ 有 $\eta(d)\ll_A d^{-A}$：取混合幂次 $B>2A+4$ 后，指数尾和多项式项均可和。由 $d$ 能一步到达 $[d+k_d,d+2k_d]$ 的每个整数。从首个可达点 $d+k_d$ 再走一步，最小终点至多为 $d+2k_d+1$，因为 $k_{d+k_d}\le k_d+1$。此后相邻起点的可达区间也没有空隙，由 $k_{t+1}\le k_t+1$ 即知。归纳可达所有 $d'\ge d+k_d$。沿一条路径始终保留 $R$，最后再扩大分支集合，得到

$$
\boxed{J_{d'}^{R'}\ge J_d^R-\eta(d)}
$$

对所有 $d'\ge d+k_d$、$R'\ge R$、$2\le R\le2d$。

## 3. 极限与选字漏失

固定 $R$ 时，令 $B_d^R=\sum_{y\in V_R} A_{n_d}(y)$。每个 $y$ 下一步到 1 且 $y\ne1$，故不在周期上。逐个分支应用 (6a) 得到 $B_d^R$ 的极限。下面证明选字漏失消失后，才有

$$
\lim_{d\to\infty}J_d^R
=\sum_{r=2}^R c\,d(B_{v_r}).
$$

对 $R=2d$，还需处理分支尾部、头部 $E_d>10d$、以及 $x_w<2^{5k_d}$ 的尾地址。令

$$
B_d=H_{n_d+1},\qquad k=k_d.
$$

逐项使用

$$
\frac1{x_w}\le {4^d2^{-E_d}\over y},
\quad
\Pr(E_d>10d)\ll 3^d(2/3)^{10d},
\quad
Y(u)\le(3/2)^{k_d}-1,
$$

和同余类倒数和界，可得到一个可直接检查方向的上界

$$
\begin{aligned}
0\le B_d-J_d^{2d}\le{}&
\frac43\,4^{k-d}+4^k\bigl(12(2/3)^{10}\bigr)^d\\
&+(1+5k)\bigl(12(2/3)^{19}\bigr)^k
 +2^{1-4k}(1+14d)\\
&+\sum_{z\le2^{24k}\atop\tau_1(z)=n_d+1}\frac1z .
\end{aligned}
\tag{20.1}
$$

具体地，任一合法逆步从 $y$ 到 $x$ 满足 $1/x\le4\cdot 2^{-e}/y$，因为 $2^e y=3x+1\ge4$。由此逐项核对 (20.1)。

1. 对 $r>2d$ 使用 $1/v_r\le4^{1-r}$，再乘 $4^{d+k}$，得第一项。
2. 对 $E_d>10d$ 使用 $\mathbb E(3/2)^{E_d}=3^d$ 及 $\sum_{r\ge2}1/v_r<1$，得第二项。
3. 对 $x_w<2^{5k}$ 且尾字 $E(u)>19k$，使用相同的矩估计和 $\sum_{x<2^{5k}}1/x\le1+5k$，得第三项。若 $E(u)\le19k$，则 $z=x_{wu}\le2^{24k}$，计入最后一项。
4. 对保留的 $x_w$，有 $Y(u)/x_w\le 2^{-4k}$。用 $g(u)/x_w$ 代替 $1/x_{wu}$ 的损失至多为前者的 $2^{1-4k}$ 倍。用 §2 的同余类界取 $f=h_k$，其平均为 1，得第四项。

固定 $R$ 且 $d$ 足够大时，$B_d^R-J_d^R$ 满足删掉第一项后的同一上界。对两种情形，把最后一项在一段深度上相加得到

$$
\sum_{D\le d<2D}\sum_{z\le2^{24k_d}\atop\tau_1(z)=n_d+1}{1\over z}.
$$

同一个正整数不可能在两个不同的 $d$ 中同时出现在最后一项，因为 $n_d+1$ 严格递增且按首次到达计数。故这一项在一个二进制块内总和为 $O(\sqrt D)$，平均漏失为 $O(D^{-1/2})$。对任一充分大的目标深度 $d'$，取 $D=\lfloor d'/4\rfloor$，在 $[D,2D)$ 选一个漏失不超过平均值的 $d$。此时 $d+k_d\le d'$，可用 §2 将下界传至 $d'$，额外损失至多 $\eta(d)=o(1)$。上界由 $J_{d'}^R\le B_{d'}^R$ 或 $J_{d'}^{2d'}\le B_{d'}$ 给出。这证明了固定 $R$ 的公式，同时得到

$$
\boxed{\lim_{d\to\infty}J_d^{2d}=\lim_{j\to\infty}H_j=c\,d_1.}
$$

这说明逆向选字在联合深度上没有留下持久的额外损失；它没有给出 $d_1=1$。固定分支的版本是绝对的有限下界：

$$
\sum_{r=2}^R c\,d(B_{v_r})
\ge J_d^R-\eta(d),
$$

并且右端对所有更大深度只会有 $\eta(d)$ 量级的回落。

## 4. 小规模核验与缺口

取 $R=2d$，只检查有限定义，不套用 $d\ge400$ 的估计。用独立 Python 整数逆推检查 $d=1,2,3,4$，在 $E_d\le10d$ 下合法头的数量为 $5,60,669,8399$。加入 $x_w\ge2^{5\lfloor\sqrt d\rfloor}$ 后为 $3,59,667,8382$。

对 $d=1,2,3$，尾长 $k_d=1$。先从完整起点 $z$ 走一次 $U$ 到 $x_w$，再走 $d$ 步到 $v_r$。截断 $z\le2^{7d}$ 时合格起点数为 $1,31,341$，对每个 $z$ 还原的 $(x_w,w)$ 与逆向枚举逐项相同。若只数 $X_d^{2d}$ 里 $x_w\le2^{7d}$ 的中间点，计数为 $1,20,182$。[对照测试](../tests/test_finite_first_hit.py)可用 `python -O -m unittest tests.test_finite_first_hit -v` 重放。

这些是有限核验，且混合式与 (6a) 仍是研究推导。最关键的剩余问题没有改变：

$$
\text{如何在不预设 }d_1=1\text{ 的情况下，证明 }\limsup_d J_d^{2d}\ge c.
$$

因为目前只能得到 $\lim J_d^{2d}=c d_1$，把所有合法逆字按最终到达 1 归一化会循环使用同一个未知量，不能作为绝对下界。

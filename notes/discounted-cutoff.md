# 首达层的有限低点折扣截断（第 23 阶段）

本页给出一个只含有限低点的首达层双侧界。它把 $H_n$ 的计算误差压到一条真实首达路径在高处的倒数和，但仍没有给出 $H_n$ 的绝对下界。

## 1. 有限量

沿用奇数步 $U$、

$$
H_n=\sum_{\tau_1(a)=n}\frac1a,
\qquad
s(x)=\frac{3x}{3x+1},
\qquad
r(x)=\frac1{3x+1}.
$$

令

$$
D_n=V_n(1)-\frac34V_{n-1}(1),
\qquad
\xi_j(x)=\frac{h_j(x)}{x(3x+1)}.
$$

对 $K\ge0$ 定义有限截断

$$
S_{n,K}=D_n+
\sum_{\substack{1\le\tau_1(x)\le n\\x<2^K}}
 \xi_{n-\tau_1(x)}(x). \tag{23.1}
$$

这里 $D_n$ 是一个单个三进制周期值，第二项只有 $x<2^K$ 的有限集合，且每个 $\tau_1(x)$ 只需正向检查 $n$ 步。因此对固定 $n,K$，$S_{n,K}$ 是可计算的有理数。

## 2. 逐路径证明

对 $\tau_1(a)=n$ 的起点写

$$
 x_i=U^ia\quad(0\le i<n),
 \qquad
 p_i=\prod_{0\le\ell<i}s(x_\ell),
 \qquad p_0=1.
$$

在首次到达 1 前，$x_0,\ldots,x_{n-1}$ 互异：若有重复，就在到达 1 前形成一个不能离开的周期。逐路径有

$$
1=p_n+\sum_{i=0}^{n-1}p_i r(x_i). \tag{23.2}
$$

只保留 $x_i<2^K$ 的损失，记

$$
 b_{n,K}(a)=p_n+\sum_{\substack{0\le i<n\\x_i<2^K}}p_i r(x_i).
$$

把 (23.2) 乘 $1/a$ 后对所有 $\tau_1(a)=n$ 求和。末项给出 $D_n$；对固定低点 $x=x_i$，所有到达它的前缀的折扣权之和是 $V_i(x)$，故低点项是

$$
\sum_{\substack{1\le\tau_1(x)\le n\\x<2^K}}
 r(x)V_{n-\tau_1(x)}(x),
$$

正好等于 (23.1)。因此

$$
S_{n,K}=\sum_{\tau_1(a)=n}\frac{b_{n,K}(a)}a,
\qquad
0\le S_{n,K}\le H_n. \tag{23.3}
$$

## 3. 高处尾的统一界

设

$$
R_K=\sup\left\{
\sum_{x_i\ge2^K}\frac1{x_i}:
(x_i)\text{ 是一段互异的正奇数 }U\text{ 轨道}
\right\}. \tag{23.4}
$$

[primitive.md 命题 E](primitive.md#1-要证的结论) 的轨道访问数推论给出：对某个固定 $\lambda<1$ 和常数 $C$，任意互异轨道段中 $[1,Y]$ 内的点数至多 $CY^\lambda$。按二进制档分部求和，得到

$$
R_K\ll C\,2^{-(1-\lambda)K},
\qquad R_K\longrightarrow0. \tag{23.5}
$$

该常数沿用命题 E 的非有效常数；本页不把它当作有限数值证书。

令 $H(a)$ 为路径中满足 $x_i\ge2^K$ 的索引。因

$$
 s(x)=\frac1{1+1/(3x)},
\qquad
-\log s(x)=\log\left(1+\frac1{3x}\right)\le\frac1{3x},
$$

有

$$
\prod_{i\in H(a)}s(x_i)
\ge\exp\left(-\frac13\sum_{i\in H(a)}\frac1{x_i}\right)
\ge e^{-R_K/3}. \tag{23.6}
$$

把低点损失暂时删去时，高点损失至多为

$$
\sum_{i\in H(a)}p_i r(x_i)
\le1-\prod_{i\in H(a)}s(x_i).
$$

结合 (23.2)，得 $b_{n,K}(a)\ge e^{-R_K/3}$。对所有首达起点求和，得到

$$
\boxed{
 S_{n,K}\le H_n\le e^{R_K/3}S_{n,K}
} \tag{23.7}
$$

对所有 $n\ge1$、$K\ge0$ 一致成立。

## 4. 用途、边界和复核

(23.7) 说明若能在同一深度先证明 $S_{n,K}\ge c-\varepsilon$，再取 $K$ 使 $R_K$ 足够小，就能得到目标 P。当前已有的逆向选字只证明这些有限量在 $n\to\infty$ 时趋向 $c d_1$，没有给出 $c$ 的绝对下界。

这条界只对首次到达 1 使用。对非平凡周期，必须把 $\Gamma$ 的整个周期环作为吸收集合；对负整数环 $-5\to-7\to-10\to-5$，轨道状态会重复且折扣乘积可能失去正性，(23.6) 不适用。

有限核验可直接用第 21 阶段的 $\xi_j$ 逐步推前和首达列表；已有 Fraction 小例在多个起点截断、$n\le6$ 上核对了 (21.4) 的逐路径损失分解。命题 E 的非有效常数未被重新计算，所以 (23.5) 只是一条渐近界，不是 $K=73$ 或其他固定门槛的数值证书。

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

这独立重得了首达层的折扣表示；结合第 17 阶段的密度公式，才可把其极限写成 $c d_1$，并且把每个不达 1 的点保留下来。还可逐项求变差：$x>1$ 的坐标只有一次从 0 跳到 $\xi_0(x)$，以后是 $\xi_j(x)$ 的平移；$x=1$ 用 (21.5)。例如有粗界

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

固定 $J$ 时 $h_J-1$ 是模 $3^J$ 的零均值周期函数，故这个按自然顺序的条件收敛极限存在。若另行证明固定深度通量引理

$$
\Phi_j(X):=
\sum_{\substack{x\in\mathcal O\\Tx\le X}}
\left(\frac{h_j(x)}x-\frac{3h_{j-1}(x)}{3x+1}\right)
\longrightarrow c
\quad(j\text{ 固定}), \tag{21.10a}
$$

则先固定 $J$、令 $X\to\infty$，再对 $j=1,\ldots,J$ 求和，才得到

$$
\boxed{
Jc=K_J+\sum_{j=0}^{J-1}Q_j.
} \tag{21.10}
$$

固定 $j$ 的引理可以由周期性直接证明。置 $q=3^j$、$A=(2X-1)/3$。把递推

$$
2h_j(y)=h_j(2y)+3\mathbf1_{y\equiv2\ (3)}h_{j-1}((2y-1)/3)
$$

除以 $2y$，对 $1\le y\le X$ 求和，并把偶原像和奇原像换元，得到精确恒等式

$$
\Phi_j(X)=
\sum_{\substack{X<z\le2X\\z\ \mathrm{even}}}\frac{h_j(z)}z
-
\sum_{\substack{A<z\le X\\z\ \mathrm{odd}}}\frac{h_j(z)}z. \tag{21.10b}
$$

在模 $2q$ 上，$h_j(z)$ 在偶数类和奇数类中的总质量都为 $q$。因此任一同奇偶区间 $(a,b]$ 的加权计数与 $(b-a)/2$ 的差至多 $q$。Abel 分部求和给出

$$
\left|\sum_{\substack{a<z\le b\\z\equiv\varepsilon\ (2)}}\frac{h_j(z)}z-
\frac12\ln\frac ba\right|
\le\frac q a. \tag{21.10c}
$$

把 (21.10c) 用于 (21.10b)，并注意

$$
\frac12\ln\frac XA
=\frac12\ln\frac32-\frac12\ln\left(1-\frac1{2X}\right),
$$

得到对 $X\ge2$

$$
\left|\Phi_j(X)-c-\frac12\ln\left(1-\frac1{2X}\right)\right|
\le q\left(\frac1X+\frac3{2X-1}\right). \tag{21.10d}
$$

故

$$
|\Phi_j(X)-c|\le\frac{3q}{X}+\frac1{2(2X-1)}.
$$

这证明了 (21.10a)，且还给出只要 $q=o(X)$ 就一致趋于 $c$ 的显式范围。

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

## 4. 用折扣命中函数识别逃逸边界

这里给出一个项目内推导，尚未经独立审稿。对任意集合 $E\subseteq\mathcal O$，沿同一条真实轨道定义

$$
 f_j(x)=\prod_{0\le i<j}s(U^ix),\qquad f_0(x)=1,
$$

$$
 F_E(x)=\sum_{j\ge0}f_j(x)r(U^jx)\mathbf1_E(U^jx).
$$

逐项有 $f_jr(U^jx)=f_j-f_{j+1}$，所以

$$
0\le F_E\le1,
\qquad
F_E=r\mathbf1_E+s\,F_E\circ U,
\qquad
|F_E-F_E\circ U|\le r=O(1/x). \tag{21.13}
$$

把 [local-density.md §2--4](local-density.md#2-先得到一个与子列无关的数) 的局部平移证明逐项扩展到满足 $0\le F\le1$、$|F-F\circ U|\le C/x$ 的函数，可得

$$
\Phi_F(X)=\sum_x\frac{F(x)}x
  (\mathbf1_{Ux\le X}-\mathbf1_{x\le X})
\longrightarrow c\,d(F). \tag{21.14}
$$

第 $k$ 档除去调和质量指数小的例外后，前 $s_k$ 个奇数步只用至多 $\lfloor k/2\rfloor$ 个合并步，各状态至少 $2^{k/2}$。因此 $|F(x)-F(U^{s_k}x)|\le Cs_k2^{-k/2}$。局部平移式 (2) 中的修正项改为对全部奇数求和，绝对值由 $\sum_x C/x^2$ 控制，漏掉的 $Ux>X$ 要求 $x>X/2$，故尾部为 $O(C/X)$。固定赋值换元时 $x$ 与 $X$ 可比，替换 $F(x)$ 的误差也趋零。其余模 3 比较、两个无理周期和自然平均的子列论证与原证明相同。

对 $F_E$ 的首步递推直接换元，得到

$$
\Phi_{F_E}(X)=
\sum_{y\le X}(Lu-u)(y)F_E(y)
 +\sum_{\substack{x\in E\\Ux\le X}}u(x)r(x). \tag{21.15}
$$

记 $b'_k$ 为 $Lu-u$ 在第 $k$ 档的限制。由 $F_E$ 的定义及单条路径的总折扣损失至多为 1，
$$
\sum_x b'_k(x)F_E(x)=\sum_{j\ge0}\sum_{y\in E}r(y)(L^jb'_k)(y).
$$
固定一档时可先按有限个起点展开。[碰撞 §6](collision.md#6-带折扣时相邻深度的总变化) 的短时估计和长时质量相减给出
$$
\sum_{j\ge0}\|r L^j b'_k\|_1
\ll s_ke^{-\delta k}+\|L^{s_k}b'_k\|_1.
$$
右边对 $k$ 可和。沿完整档让 (21.15) 的 $X$ 趋于无穷，再交换档与深度的求和。每个深度上的和由 $rL^j(Lu-u)=\xi_{j+1}-\xi_j$ 得到，第二项趋于 $\xi_0(E)$。望远镜求和得到

$$
\boxed{
Q(E):=\sum_{y\in E}\xi_\infty(y)=c\,d(F_E).
} \tag{21.16}
$$

一般集合 $E$ 可以被同一条轨道反复访问。这里用的是总折扣损失界和分档后的可和估计，未假设 $\sum_j\xi_j$ 可和。

对全体 $E=\mathcal O$，$F_E=1-f_\infty$，其中

$$
 f_\infty(x)=\prod_{j\ge0}s(U^jx).
$$

因而

$$
\boxed{c-Q=c\,d(f_\infty)\ge0.} \tag{21.17}
$$

在一个周期类上 $f_\infty=0$，即使周期是非平凡的。若 $C$ 是非空逃逸类，则其轨道互异；结合 [atom-floor.md 式 (8)](atom-floor.md#6-一个合流类能容纳的倒数和) 和固定目标正密度，可得该类上 $f_\infty$ 有严格正的自然平均。因此在这个推导的适用条件下，

$$
Q=c\quad\Longleftrightarrow\quad\text{没有逃逸类}. \tag{21.18}
$$

对 $E=B_1$，$F_E=\mathbf1_{B_1}$，所以 (21.16) 与 (21.6) 一致：$Q(B_1)=c d_1=\lim H_n$。这也说明 $Q=c$ 仍不能排除非平凡周期；周期类可以贡献 $Q(C)=c d_C$，但不贡献 $H_n$。

## 5. 对照和下一步

对负整数延拓，$-5\to-7\to-10\to-5$ 使折扣因子在环上可能大于 1；正整数上的 (21.2) 使用了 $0<s(x)<1$ 和逐步质量相减，不能照搬到负循环。

要完成目标 P，仍需下列之一：

1. 直接证明 $\sum_{x\in B_1}\xi_\infty(x)\ge c$；或
2. 同时证明 $Q=c$（排除逃逸边界）和 $Q-H_\infty=0$（排除非首达质量）。

仅有 $Q=c$ 仍允许非平凡周期，因此不能单独推出原猜想。第 20 阶段的有限逆向下界只能证明首达和趋向 $c d_1$，不能替代上述绝对下界。

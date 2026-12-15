# 合流类的折扣流分解（第 22 阶段）

本页把第 21 阶段的折扣边界按真实合流类分开。它修正了把非平凡周期的单点访问窗误当成首入层的做法。结论依赖 [collision.md §2--3](collision.md#2-把无穷调和权换成一个可求和的有符号权) 的分档展开、式 (8)、式 (11) 和 [collision.md §6](collision.md#6-带折扣时相邻深度的总变化)；仍是项目研究推导。

## 1. 记号和分档输入

在正奇数上令

$$
A_n=P^nu,
\qquad V_n=L^nu,
\qquad \xi_n=rV_n,
\qquad \xi=\xi_\infty.
$$

记 $b_k$ 为 $Pu-u$ 在 $[2^k,2^{k+1})$ 的限制，$s_k=\lfloor k/16\rfloor$，并置

$$
\beta=\sum_{k\ge0}P^{s_k}b_k,
\qquad
 g_0=u+\sum_{k\ge0}\sum_{0\le i<s_k}P^i b_k.
$$

已有分档界给出

$$
\beta\in\ell^1,
\qquad g_0\in\ell^2,
\qquad \beta(C)=m_C=c\,d_C \tag{22.1}
$$

对每个合流类 $C$。这里 $d_C$ 是奇数中的自然密度，类按真实 $U$ 轨道分割；各类可数不交，且

$$
\sum_Cm_C=\sum_x\beta(x)=c. \tag{22.2}
$$

命题 16B 给出 $\xi_n\to\xi$ 和

$$
 g_\xi(x)=\xi_0(x)+\sum_{j\ge0}|\xi_{j+1}(x)-\xi_j(x)|\in\ell^1,
\qquad \xi_n\le g_\xi. \tag{22.3}
$$

## 2. 非周期目标的两个极限

设 $y$ 不在周期上，令

$$
B_y=\{x:\exists t\ge0,\ U^tx=y\}.
$$

非周期目标沿一条正轨道至多被访问一次。把 $A_n=P^nu$ 的分档望远镜在 $y$ 处取极限，短时部分由 $O(s_ke^{-\delta k})$ 控制，长时部分由 $\|P^{s_k}b_k\|_1$ 控制，得到

$$
A_\infty(y):=\lim_{n\to\infty}A_n(y)
=g_0(y)+\beta(B_y). \tag{22.4}
$$

另一方面，(21.1) 在坐标 $y$ 上和 (22.3) 允许支配收敛。若 $\tau_y(x)$ 是首次到达 $y$ 的时间，则

$$
A_\infty(y)-V_\infty(y)
=\sum_{x\in B_y\setminus\{y\}}\xi(x). \tag{22.5}
$$

因此

$$
V_\infty(y)=g_0(y)+\beta(B_y)-\xi(B_y)+\xi(y). \tag{22.6}
$$

这里 $-\xi(B_y)+\xi(y)=-\xi(B_y\setminus\{y\})$。式 (22.5) 已经排除了时间零，不能再补一次 $\xi(y)$。

## 3. 逃逸类的边界残量

设 $C$ 是逃逸类，取一条射线

$$
y_0,\ y_1=Uy_0,\ y_2=Uy_1,\ldots
$$

其中各点互异。令 $B_i=B_{y_i}$。因为到达 $y_i$ 后必到达 $y_{i+1}$，有

$$
B_0\subseteq B_1\subseteq\cdots,
\qquad \bigcup_iB_i=C. \tag{22.7}
$$

注意这里不需要声称自然密度 $d(B_i)$ 对 $i\to\infty$ 连续；只使用 $\ell^1$ 函数对递增集合的连续性。由 (22.6)，$g_0(y_i)\to0$（$g_0\in\ell^2$ 且点列互异）、$\xi(y_i)\to0$，以及

$$
\beta(B_i)\to\beta(C)=m_C,
\qquad
\xi(B_i)\to\xi(C),
$$

得到

$$
\boxed{
R_C:=\lim_{i\to\infty}V_\infty(y_i)=m_C-\xi(C)\ge0.
} \tag{22.8}
$$

这就是逃逸类在无穷高度留下的折扣边界残量。(22.8) 本身只给非负性。

**用后续尾界复核正性。** 令 $R_0$ 为[互异奇数轨道段的倒数和上界](discounted-cutoff.md#31-一个完全显式但较粗的尾界)，这里下标 0 表示高度截断 $2^0$。到达 $y_i$ 的任一有限奇数步路径均在逃逸类内，故各状态互异。由 (23.6) 和 (23.12)，沿该路径的折扣乘积至少为 $e^{-R_0/3}\ge e^{-1938/31}$。逐条路径相加得
$$
e^{-1938/31}A_n(y_i)\le V_n(y_i)\le A_n(y_i).
$$
先固定 $i$ 令 $n\to\infty$，再由 (22.4)、(22.7)、(22.8) 令 $i\to\infty$，得到
$$
e^{-1938/31}m_C\le R_C\le m_C .
$$
结合固定目标正密度就有 $R_C>0$。这个比较仍允许 $R_C$ 和 $m_C$ 同时很小。

## 4. 周期类必须聚合整个环

设 $C$ 是周期类，周期环为

$$
\Gamma=\{g_0,\ldots,g_{p-1}\},
\qquad Ug_i=g_{i+1\pmod p},
$$

并令 $\tau_\Gamma(x)$ 为首次进入 $\Gamma$ 的时间。定义

$$
A_n(\Gamma)=\sum_{g\in\Gamma}A_n(g),
\qquad
V_n(\Gamma)=\sum_{g\in\Gamma}V_n(g),
$$

$$
E_n=A_n(\Gamma)-A_{n-1}(\Gamma)
=\sum_{\tau_\Gamma(x)=n}\frac1x. \tag{22.9}
$$

由于 $\Gamma$ 前向不变，$E_n$ 是首次入环层；一个入环后的起点不再在 $E_m$ 中重复出现。令

$$
D_n=A_n(\Gamma)-V_n(\Gamma).
$$

Duhamel 给出

$$
D_{n+1}-D_n
=\sum_{g\in\Gamma}\xi_n(g)
 +\sum_{1\le\tau_\Gamma(x)\le n+1}
       \xi_{n+1-\tau_\Gamma(x)}(x). \tag{22.10}
$$

(22.3) 对环上每个坐标给出 $V_n(g)\to V_\infty(g)$，所以 $V_{n+1}(\Gamma)-V_n(\Gamma)\to0$。对 (22.10) 用 $g_\xi$ 支配收敛，得到 $E_{n+1}\to\xi(C)$，从而 $E_n\to\xi(C)$。

对 $n\ge p$，$A_n(g_i)-A_{n-p}(g_i)$ 恰是首次到达**指定点** $g_i$ 的第 $n$ 层，因为先前已到过该点的起点在差中抵消。这与首次进入**整个环**的时刻可相差 $0,\ldots,p-1$ 步。式 (22.9) 需要后者。

另一方面，collision.md 式 (11) 的占用展开和 $\beta\in\ell^1$ 给出

$$
\frac{A_n(\Gamma)}n\longrightarrow\beta(C)=m_C. \tag{22.12}
$$

因为类内起点入环后每一步都在 $\Gamma$，类外起点永不进入 $\Gamma$。又

$$
A_n(\Gamma)=A_0(\Gamma)+\sum_{t=1}^nE_t,
$$

将 $E_n\to\xi(C)$ 作 Cesàro 平均并与 (22.12) 比较，得到

$$
\boxed{\xi(C)=m_C\qquad(C\text{ 为周期类}).} \tag{22.13}
$$

## 5. 全局分解和原猜想缺口

由 (22.2)、(22.8)、(22.13)，

$$
Q=\sum_C\xi(C),
\qquad
\boxed{
 c-Q=\sum_{C\text{ 逃逸}}R_C\ge0.
} \tag{22.14}
$$

对 $C_1$（包含 1 的类），式 (22.9) 就是 $H_n$，所以

$$
\lim H_n=\xi(C_1)=c\,d_1. \tag{22.15}
$$

从而

$$
\boxed{
 c-\lim H_n=\sum_{C\ne C_1}m_C
=(c-Q)+\sum_{C\ne C_1}\xi(C).
} \tag{22.16}
$$

前一个表达把每个逃逸类拆成折扣边界 $R_C$ 和类内折扣质量 $\xi(C)$；周期类的全部质量为 $m_C$。若采用 [atom-floor.md 命题 18B](atom-floor.md#1-结论和用到的输入)，每个非空类包含某个与 6 互素的目标，其前驱密度为正，从而 $m_C>0$。但这仍只说明任何反例类会留下正密度质量；要证明原猜想，仍需证明右端没有非 $C_1$ 类，或直接证明 $\limsup H_n\ge c$。

## 6. 负整数对照和依赖边界

负整数有环 $-5\to-7\to-10\to-5$。环上奇数会重复出现，且 $s(-5)=15/14$、$s(-7)=21/20$，使损失 $1-s$ 为负。正整数上的折扣比较不能照搬到这里。

本页没有证明逃逸类不存在、没有排除非平凡周期，也没有给出目标 P 的绝对下界。它的作用是把第 21 阶段的 $K_J/J$ 边界精确定位为逃逸类残量，并把周期类的重复访问从首入层计算中剥离。

# 记录前缀的周期复杂度下界（第 29 阶段）

本阶段研究固定段数的周期结构。结论约束满足记录前缀条件的候选字，但不能排除一般候选，也不能证明 Collatz 猜想。证明调用两项外部定理：Lagarias 的有理逼近下界，以及 Schlickewei 子空间定理。精确常数核验见 [`verify_record_prefix_structure.py`](../collatz/verify_record_prefix_structure.py)。

## 1. 定理

令
$$
\rho=\log_2 3,\qquad n_k=100(k-14).
$$
对正整数 $y\in[2^k,2^{k+1})$，写 $x_t=T^t y$，并令
$$
A_t=\#\{0\le i<t:x_i\text{ 为奇数}\}.
$$
称长度 $n_k$ 的奇偶字为合格字，如果
$$
8A_t\ge5t\qquad(1\le t\le n_k). \tag{29.1}
$$

固定整数 $m\ge1$。把该字切成 $r\le m$ 个非空连续段
$$
0=t_0<t_1<\cdots<t_r=n_k.
$$
若第 $h$ 段是某个长度 $p_h$ 的字重复后截取的前缀，其中
$$
1\le p_h\le t_h-t_{h-1},
$$
记总周期预算 $P=\sum_{h=1}^r p_h$。周期不要求最短，末轮允许截断。

**定理 29.1。** 对每个固定 $m\ge1$ 和 $\varepsilon>0$，存在非有效的 $K(m,\varepsilon)$，使得当 $k\ge K(m,\varepsilon)$ 时，每个满足 (29.1) 的正整数 $y$ 及其每种上述切分均有
$$
P\ge\left(\frac{99}{m\log_2 3}-\varepsilon\right)k. \tag{29.2}
$$
等价地，沿任意 $k\to\infty$ 的候选序列及任意至多 $m$ 段周期切分，
$$
\liminf_{k\to\infty}\frac Pk\ge\frac{99}{m\log_2 3}.
$$

特别地，合格候选的奇偶字不可能由有界个常值段组成；其游程数沿任何无界候选序列都趋于无穷。定理没有限制段数随 $k$ 增长时的总复杂度，也未排除一般的合格候选字。

## 2. 外部输入和指数小误差

写 $e_t=x_t\bmod2$，并令 $s_t=2^t3^{-A_t}$。由 (29.1)，对 $0\le t\le n:=n_k$ 有
$$
s_t=2^{t-\rho A_t}\le2^{\delta t}\le2^{\delta n},\qquad
\delta=1-\frac{5\rho}{8}.
$$
精确比较脚本核对
$$
\frac{1054}{665}<\rho<\frac{317}{200},\qquad
\frac{3}{320}<\delta<\frac5{532}.
$$
所以
$$
k-\delta n>k-\frac5{532}\,100(k-14)=\frac{8k+1750}{133}\longrightarrow\infty.
\tag{29.3}
$$

对每个周期长度 $p\ge1$ 和整数 $b$，Lagarias 的引理给出
$$
\left|\log_3 2-\frac bp\right|\ge\frac1{1200p^{14.3}}.
\tag{29.4}
$$
参见 [Lagarias, *Ternary Expansions of Powers of 2*, v4, Lemma 2.2(1), (2.4)](https://arxiv.org/pdf/math/0512006v4#page=10)。取 $b$ 为周期字中 1 的个数，令 $u=p\ln2-b\ln3$。由 $\ln3>1$、$p\ge1$，(29.4) 蕴含
$$
|u|\ge\frac1{1200p^{14}}.
$$
而 $u\ne0$。利用 $e^v-1\ge v$ ($v>0$)，两种符号分别给出统一界
$$
\frac1{|2^p/3^b-1|}\le1+1200p^{14}. \tag{29.5}
$$

由 (29.3) 和 (29.5)，定义
$$
B_k=\frac{n(2+1200n^{14})}{3}\,2^{\delta n};
$$
则
$$
\frac{B_k}{2^k}\longrightarrow0. \tag{29.6}
$$
例如其指数衰减至少为 $2^{-(8k+1750)/133}$，前面的因子只是 $n$ 的多项式。

## 3. 周期块的不动点和端点界

每个二进制位 $e\in\{0,1\}$ 对应仿射映射
$$
f_e(z)=\frac{3^e z+e}{2}.
$$
对长度 $p$ 的周期字 $v=(v_0,\ldots,v_{p-1})$，记 $b=\sum_i v_i$、$B_i=\sum_{j<i}v_j$。复合映射为
$$
F_v=f_{v_{p-1}}\circ\cdots\circ f_{v_0},\qquad
F_v(z)=\frac{3^b z+C_v}{2^p},
\quad C_v=\sum_{i:v_i=1}2^i3^{b-B_{i+1}}.
$$
其有理不动点是
$$
z_v=\frac{C_v}{D_v},\qquad D_v=2^p-3^b\ne0.
$$
这里 $b=0$、$b=p$ 分别允许不动点 $0$、$-1$；论证只使用仿射映射，不要求虚拟轨道为正。

沿每个真实段重复其周期块，得到虚拟状态 $z_i$。第 $h$ 段开始时的虚拟状态记 $z_h$，结束时记 $z'_h$。即使段长不被 $p_h$ 整除，$z'_h$ 也是相位旋转后周期字的有理不动点，分母仍为 $D_h=2^{p_h}-3^{b_h}$。

对真实轨道或沿指定字演化的虚拟轨道，直接由 $f_e$ 得到归一化递推
$$
s_{t+1}z_{t+1}-s_tz_t=\frac{e_t s_t}{3}. \tag{29.7}
$$
在第 $h$ 段起点的周期上走一整圈，(29.7) 给出
$$
s_{t_{h-1}}z_h\left(\frac{2^{p_h}}{3^{b_h}}-1\right)
=\frac13\sum_{i=t_{h-1}}^{t_{h-1}+p_h-1}e_i s_i.
$$
该首圈确实位于真实候选前缀中；(29.5) 因而推出 $|s_{t_{h-1}}z_h|\le n(1+1200n^{14})2^{\delta n}/3$。再沿整段使用 (29.7)，有
$$
|s_{t_{h-1}}z_h|\le B_k,\qquad |s_{t_h}z'_h|\le B_k. \tag{29.8}
$$
这里第二个界只多出至多 $n$ 个增量，每个不超过 $2^{\delta n}/3$。

真实状态与同字虚拟状态之差只乘以线性系数。因此
$$
s_{t_h}(x_{t_h}-z'_h)=s_{t_{h-1}}(x_{t_{h-1}}-z_h).
$$
对 $h$ 求和，端点项的符号为
$$
s_n(x_n-z'_r)=y-z_1+\sum_{h=1}^{r-1}s_{t_h}(z'_h-z_{h+1}).
\tag{29.9}
$$
由 (29.6)、(29.8)，$|z_1|\le B_k$，且每个内端差满足
$$
\frac{|s_{t_h}(z'_h-z_{h+1})|}{|y-z_1|}
\le\frac{2B_k}{2^k-B_k}\longrightarrow0.
\tag{29.10}
$$

## 4. 整数向量及子空间定理

对切分取 $Q=\prod_{h=1}^r|D_h|$。有 $Q\le3^P$；所有 $Qz_h,Qz'_h$ 均为整数，绝对值不超过 $3^P$。令 $a=A_n$，并定义整数
$$
X_0=3^aQ(y-z_1),\qquad
X_h=2^{t_h}3^{a-A_{t_h}}Q(z'_h-z_{h+1})\quad(1\le h<r).
$$
式 (29.9) 等价于
$$
X_0+\sum_{h=1}^{r-1}X_h=2^nQ(x_n-z'_r)\in2^n\mathbb Z. \tag{29.11}
$$
由 (29.6)，$X_0\ne0$；并且
$$
\max_{1\le h<r}\left|\frac{X_h}{X_0}\right|
\le\frac{2B_k}{2^k-B_k}\longrightarrow0. \tag{29.12}
$$

向量 $X=(X_0,\ldots,X_{r-1})$ 的高度满足
$$
\|X\|_\infty\le2^{500k}
\tag{29.13}
$$
对充分大的 $k$。确实，$|X_0|\le2^{k+2}3^{a+P}$，$|X_h|\le2^{n+1}3^{a+P}$，且 $a,P\le n<100k$、$Q\le3^P$；常数 500 大于所得指数上界。

使用 [Bilu, *The Many Faces of the Subspace Theorem*, §2.2, Theorem 2.3](https://arxiv.org/pdf/0907.2098#page=4) 的形式：对 $S=\{\infty,2,3\}$，若各处各有 $d$ 个线性无关线性形式，则任意满足
$$
\prod_{v\in S}\prod_{i=1}^d|L_{i,v}(X)|_v<\|X\|_\infty^{-\gamma}
\tag{29.14}
$$
的非零整数向量落在有限个 $\mathbb Q^d$ 真线性子空间中。这里 $|q|_q=q^{-1}$。该定理不要求先把整数向量约成原始向量。

反设定理结论不成立。可取 $\varepsilon>0$ 和趋于无穷的 $k$ 序列，使 $P\le(99/(\rho m)-\varepsilon)k$。取子列令段数 $r$ 固定。考虑维数 $d$ 的当前坐标集 $I\subseteq\{0,\ldots,r-1\}$，其中 $0\in I$，并保持一个固定有理系数向量 $(c_i)_{i\in I}$ 满足 $c_0=1$ 及
$$
\sum_{i\in I}c_iX_i=X_0+\sum_{h=1}^{r-1}X_h\in2^n\mathbb Z. \tag{29.15}
$$
初始取 $I=\{0,\ldots,r-1\}$、$c_i=1$。

在无穷处取坐标形式，在 3 处也取坐标形式；在 2 处取形式 $\sum_{i\in I}c_i Z_i$ 以及 $Z_i$ ($i\ne0$)。这些形式各自线性无关，因为 $c_0=1$。由 (29.11)、(29.15)，2 处首形式绝对值不超过 $2^{-n}$。对首坐标，
$$
|X_0|_\infty|X_0|_3\le2^{k+2}3^P;
$$
对任一 $h>0$，由 $X_h$ 的显式因子，
$$
|X_h|_\infty|X_h|_2|X_h|_3\le2\cdot3^P.
$$
因此每轮子向量都满足
$$
\prod_{v\in S}\prod_{i\in I}|L_{i,v}(X)|_v
\le2^{-n+k+2}3^P(2\cdot3^P)^{d-1}
\le2^{1401+m-\rho\varepsilon k}. \tag{29.16}
$$
最后一步用 $n=100k-1400$、$d\le r\le m$ 和
$$
\rho dP\le\frac{99d}{m}k-\rho d\varepsilon k.
$$
统一负项是 $-\rho\varepsilon k$；不能在降维后把它写成 $-\rho m\varepsilon k$。

令 $\gamma=\rho\varepsilon/1000$。由 (29.13)，$\|X\|_\infty^{-\gamma}\ge2^{-\rho\varepsilon k/2}$。故 (29.16) 对充分大的 $k$ 严格蕴含 (29.14)。子空间定理给出有限多个真有理子空间；沿子列，向量落在一个固定子空间中，故满足某个固定非零有理关系
$$
\sum_{i\in I}b_iX_i=0.
$$
除以 $X_0$ 并用 (29.12)，得 $b_0=0$。于是存在 $j>0$ 使 $b_j\ne0$。用该关系消去坐标 $j$，并置
$$
c'_i=c_i-c_j\frac{b_i}{b_j}\quad(i\in I\setminus\{j\}),
$$
则 $c'_0=1$，且 (29.15) 的和完全不变。新坐标集仍包含 0，维数下降至少 1。若某内部坐标在无穷子列上恒为零，也可直接删除该坐标而保持同一性质。有限次重复后维数为 1。

一维时唯一坐标是非零整数 $X_0$，三处的形式均为 $X_0$。写 $|X_0|=2^u3^v w$，其中 $w$ 是与 6 互素的正整数，则
$$
|X_0|_\infty|X_0|_2|X_0|_3=w\ge1.
$$
乘积公式对全部赋值给出等号，限于上述三处时只需这个下界。它与 (29.16) 对充分大 $k$ 给出的严格小于 1 矛盾。反设不成立，定理得证。

## 5. 边界、依赖和下一步

- 不要求候选轨道互异，不要求轨道到达 1，也不使用 $2^{73}$ 以下的外部有限核验、密度估计或傅里叶估计。
- 正起点的位长通过 $y\ge2^k$ 进入 $X_0$；这阻止负循环的虚拟仿射轨道占据主项。虚拟周期不动点本身可以为负。
- 生效门槛非有效，来自子空间定理的定性有限性。
- 对每个固定段数上界 $m$，总周期长度至少线性增长；但分段数可随 $k$ 增长，周期预算下界随 $m$ 增大而趋弱。因此尚不能排除满足 (15) 的一般候选，更未证明 $d_1=1$ 或目标 $\limsup H_j\ge\tfrac12\ln(4/3)$。

下一步可研究当段数 $m=m(k)$ 增长时如何优化降维和周期预算，或能否用更强的同一正整数格点信息控制非周期字。不能把固定 $m$ 的非有效结论直接外推到 $m\to\infty$。

# 复核方法与记录

[项目首页](../README.md) · [常规检查](#常规检查) · [专项检查](#专项检查) · [原生四阶矩重算](#原生四阶矩重算) · [复核记录](#复核记录)

## 常规检查

在仓库根目录使用 **Python 3.11 或更高版本**。常规检查只依赖标准库。可直接逐条运行下列 10 条命令。

运行 [跨平台脚本](../run_tests.py) `python run_tests.py` 可以一次执行这 10 项检查。它为各命令加上 `-B` 以免写字节码，自动比对最后两份表，任一项失败都会在结束时返回非零退出码。[PowerShell 入口](../run_tests.ps1) `./run_tests.ps1` 调用同一脚本，默认用 `python`，可用 `-Python` 指定解释器。

```powershell
python -O -m unittest discover -v
python -m collatz.replay
python -m collatz.primitive
python -O -m collatz.narrow
python -O -m collatz.defects
python -O -m tests.audit_grid
python -O -m tests.audit_lattice
python -O -m tests.audit_differences
python -O -m collatz.collision --max-bits 20
python -O -m collatz.increments --max-bits 20
```

- `replay` 包含 $3^{14}$ 以内的下降验证及若干整数证书。
- `primitive` 默认读取[四阶矩存档](../results/primitive.txt)，核对已存余数与不等式。[从头重算](#原生四阶矩重算)需要另行编译。
- [窄循环程序](../collatz/narrow.py)从头计算，无需预存数据。
- 最后两条命令输出各 20 行数据，可分别与[碰撞表](../results/collision.txt)和[单步表](../results/increments.txt)逐行比对。单步表的最后两列给出首次到达的上下界。

## 专项检查

以下命令独立于常规检查，依次核对第 19 阶段的[记录点数值表](record-bound.md#1-结论)、第 28 阶段的[截断尾界](../collatz/verify_cutoff_tail.py)和第 29 阶段的[周期复杂度常数](../collatz/verify_record_prefix_structure.py)。

```powershell
python -O -m collatz.record_bound
python -O -m collatz.verify_cutoff_tail
python -O -m collatz.verify_record_prefix_structure
```

第 20 阶段的记录点枚举需单独重放，见[原生程序编译与独立核验](prefix-finite.md#4-重放与独立核验)。

第 30–32 阶段先用[只读核验器](../tests/audit_confluence_witness.py)核对[逐层证书](../results/confluence_witnesses.json)，再用[差值程序](../collatz/confluence_crossing.py)核验命题 32 所需的有限分支，并用[独立整数重放器](../tests/audit_confluence_crossing.py)对照单个大整数。如需重新生成存档，另用 [逆树生成器](../collatz/confluence_witness.py) 运行 `python -O -m collatz.confluence_witness`，该命令会写入证书。

```powershell
python -B -O tests/audit_confluence_witness.py
python -O -m collatz.confluence_crossing
python -O tests/audit_confluence_crossing.py
```

第 33 阶段用[相位校验器](../collatz/confluence_phases.py)覆盖有限入口树，再用[独立重放器](../tests/audit_confluence_phases.py)直接比较实际整数轨道。[边界测试](../tests/test_confluence_phases.py)覆盖相位分界、$Q\le0$ 与超深时报错、双侧机械字小例，以及整数窄带和实有理循环的适用范围。三条命令均可在优化模式下运行。

```powershell
python -B -O -m collatz.confluence_phases
python -B -O tests/audit_confluence_phases.py
python -B -O -m unittest tests.test_confluence_phases -v
```

第 34 阶段的[时间证书](../collatz/confluence_horizon.py)重放非负时间入口树，并用精确有理数验证全部入口的有限时间覆盖。[6 项时间界测试](../tests/test_confluence_horizon.py)含删除机械条件后的零点回归、两步停止族及扩大窗口的精确余量。[5 项密度筛测试](../tests/test_confluence_density_sieve.py)枚举 $n\le8$ 的全部断点、开单元代表和小入口模类，并与独立逐字区间交对照。对 $n\le6$，另逐个指数元组直接扫描分子同余，核对完整剩余类并集。新增的长前缀例核对到 $n=100$。证明与完整范围见[阶段笔记](confluence-horizon.md)及[复核报告](review-34.md)。

```powershell
python -B -O -m collatz.confluence_horizon
python -B -O -m unittest tests.test_confluence_horizon -v
python -B -O -m unittest tests.test_confluence_density_sieve -v
```

**两个上限如何对应。** 相位程序按命题 33A 的原参数输出 1,048,576，时间程序按命题 34B 输出 1,074,880。将前一个合流窗口界加强至后一个数值，还用到了[复核第 2 节](review-34.md#2-现有证书可以直接扩大窗口范围)对正负时间两支的论证。[时间界测试](../tests/test_confluence_horizon.py)中的 `test_full_certificate_arithmetic` 核对该论证所需的精确余量。

以下两项补充核验分别检查第 10 阶段中段的重数，以及第 19、20 阶段的界与前缀表。后者读取已存表格，不能代替原生程序的大档枚举。

```powershell
python -O -m tests.audit_binary
python -O -m tests.audit_records
```

## 原生四阶矩重算

在已配置 MSVC 的开发者 PowerShell 中执行下列命令。三进制变换的内存峰值约为 610 MiB。其他编译器的用法见[四阶矩笔记第 6 节](primitive.md#6-四阶矩的整数证书)。

```powershell
New-Item -ItemType Directory -Path build -Force | Out-Null
cl.exe /nologo /O2 /EHsc /std:c++17 /utf-8 native\primitive.cpp /Fo:build\primitive.obj /Fe:build\primitive.exe
python -m collatz.primitive --native build\primitive.exe
```

## 复核记录

**第 29 阶段后综合复核（2026-12-17）。** [复核报告](review-34.md)逐项检查第 30 至 34 阶段的依赖与量词。临时目录重建的逆树证书与存档逐字节相同。独立只读核验 26 个案例的 7,246 层和 301,296 条末端路径，差值、相位、独立轨道重放、时间证书均通过。新增回归用例后全库 96 项单元测试通过。报告另给出窗口界与密度指数的加强，及密度筛不能逐项排除入口的原因。[文献补核](baseline.md)记录了较小合流源与二倍带退出界的已有工作。未重跑早期大型枚举或外部形式化证明。

**第 34 阶段复核（2026-12-17）。** 使用 Python 3.13.13，时间证书重新验证 65,536 个完整入口相位树，并精确得到首个未覆盖差值 $393220$、块数 $16795$ 和覆盖时间 $1{,}074{,}880$。第 33 阶段独立整数重放再次通过，计数与原记录一致。命题 34D 的推导经两次独立只读复核。持久测试对 $n\le8$ 的相位词作独立区间交对照，穷举成功前缀与必要剩余类，并对 $n\le6$ 逐元组直接扫描同余。组合恒等式与尾界覆盖 $1\le n\le80$、$n\le L\le2n$，早期事件计数检查到 $n=1000$，渐近参数取整检查到 $m=2000$。4 项密度筛测试、6 项阶段专项测试和全套 95 项单元测试均在 `python -B -O` 下通过。以上是项目内证明与有限核验，未经外部审稿或形式化证明。未重跑常规检查中的其余九条命令、外部 Lean 项目或外部大型枚举。

**第 33 阶段复核。** 使用 Python 3.13.13，主相位证书、独立整数重放、6 项专项测试及包含它们的全套 85 项单元测试均在 `python -B -O` 下通过。非负时间入口树有 65,536 个根、166,117 次分裂和 1,402,078 条边，全部分支在额外除二处结束，最大深度 184。独立程序重放 109 个相位单元、7,143,424 个案例和 29,016,176 步。负时间证书覆盖 131,072 个正奇数 $p<2^{18}$，$\sum L(p)=455,920$、$\max L(p)=85$，其中 131,014 个候选在时间零额外除二，其余重放共 2,032,908 步，最大深度 151。详细计数与有限覆盖论证见[第 6 节](confluence-prefix.md#6-第-33-阶段的相位覆盖和双向步数界)。本轮未重跑常规检查中的其余九条命令、外部 Lean 项目或外部大型枚举。

**合流专项复核（2026-12-16）。** 全套 Python 单元测试 79 项通过。逆树证书经独立递归逐层复算和末端正向重放。差值检查覆盖 589,416 个非负时间入口和 1,297 个负时间转入状态，另有 473 个候选在时间零多除 2。独立程序对二进制长 6,575 位的代表核对全部 4,096 个指数和高度，重放 2,019,328 个非负入口、4,448,980 步和 1,770 个负时间入口、11,456 步，均无对齐；并模 $2^{6493}$ 逐位核验出 $3^n$ 的一个指数类，周期为 $2^{6491}$。单例对照与指数类核验命令见[覆盖论证](confluence-prefix.md#5-首次越界与任意给定的逆向深度)。

**常规复核（2026-12-15）** 从 `c78f6fd` 开始，用 Python 3.13.13 逐条运行 10 条常规命令和 3 条专项命令，均通过。碰撞表和单步表各 20 行数据与存档逐行一致。新增[有限首达的两项正反向对照](../tests/test_finite_first_hit.py)后重跑完整单元测试，79 项通过。两项补充核验通过。

用 MSVC 2022 从源码重编译两个 C++17 程序。前缀程序参数为 `40 8`，跳跃块长分别取 9 和 6，第 15 至 39 档均与存档逐行一致。四阶矩程序经 `--native` 对照第 1 至 7 层并重算第 16 层七组余数，通过。未重跑外部 Lean 项目或外部大规模验证。有限检查不能验证外部定理、渐近误差率或目标 P。下表按阶段保留历次复核结果。

| 阶段 | 通过的单元测试 | 复核内容 |
| --- | ---: | --- |
| 20 | 27 项（专项） | 记录点、碰撞、增量和原子密度测试及 `collatz.record_bound` 通过。当时的接管环境没有 C++ 编译器，未重新编译原生程序。 |
| 19 | 77 项 | 常规检查与记录点数值表通过。[10 项新测试](../tests/test_record_bound.py)含对第 0 至 2600 层前缀数的独立卷积核验和小规模实际轨道对照。 |
| 18（复核） | 67 项 | 重放常规检查，含[扩大截断反例及低档有符号推前](../tests/test_increments.py)。两份有限表各 20 行与存档一致。 |
| 18（初次） | 65 项 | 常规检查通过，两份有限表与存档一致。[新增 5 项小例](../tests/test_atom_floor.py)以整数逆推和有理概率检查选字传递、分子重数、同余路由、平移变差和阈值边界。 |
| 17 | 60 项 | 常规证书、交叉核验及两份有限表通过。[单步测试](../tests/test_increments.py)以精确分数对照同像分支和首次到达。 |
| 16 | 56 项 | 重放至碰撞表，全部通过。[新增 6 项检查](../tests/test_collision.py)含正反方向的有理数对照以及第 20 个奇数步固定截断平方和上升的独立检查。 |
| 15 | 50 项 | 重放至三项交叉核验，全部通过。[区间程序](../collatz/blocks.py)和[新增 5 项测试](../tests/test_blocks.py)核对了含其他奇素因子的三角形、不同公差的原像、端点损失、均匀延拓及三次实首达分割。 |
| 10 | 37 项 | `replay`、`primitive` 已存结果和 `narrow` 的 19 段分箱及 260 段四阶矩证书通过。[窄循环测试](../tests/test_narrow.py)含小尺度直接枚举和回绕对照。 |

### 记录点与首达层

- **第 19 阶段**于 2026-12-14 用 Python 3.13.13 再次运行 `./run_tests.ps1`，77 项测试、常规证书、三项交叉核验和两份有限表均通过。未验证外部带时钟估计，未枚举式 (11) 理论误差范围中的巨型树。
- **第 18 阶段**修正了[扩大起点截断时遗漏的增量](increments.md#1-两个有限量)和[奇模数反例的量词](odd-moduli.md#1-命题与范围)。前一项在原门槛范围内可和，保留原极限和总变差结论。
- **首达下界专项复核**用 `python -O -m unittest tests.test_increments tests.test_collision tests.test_atom_floor -v` 重放了 15 项测试，均通过。另核对了 $T_4=22/105$，并重建前 20 行单步表，与存档逐行一致。
- **第 16 阶段**将第 15 阶段一次首达公式中的参数下限明确为 $m\ge 2$，使 $\lfloor m/2\rfloor$ 为正。
- **第 14 阶段**的[两段首达测试](../tests/test_entrance.py)以精确有理权重对照同一轨道的两次首达与逆向枚举，核对第一落点同余类传到第二落点时产生的额外三进制位。
- **第 13 阶段**的[窗口测试](../tests/test_residue_windows.py)核对权重换元、分箱边界和分支编码。
- **第 12 阶段**的首达测试对照了 10 个阈值内所有不超过 9 步的直接首达与逆向同余枚举。

### 循环证书与交叉核验

第 10 阶段完成三项交叉核验，第 18 阶段复核时再次通过。前两项共用主程序的分段参数。

1. [普通数组重算](../tests/audit_grid.py)与 19 段全部箱计数逐项一致。
2. [取整求和核验](../tests/audit_lattice.py)覆盖中段 96 个矩形及其中的 5301 个格点。
3. [四重差正向核验](../tests/audit_differences.py)以独立的正向稀疏卷积，对 33 个块组的 449213 个支持差核对精确重数，并检查截断上界。它仍只覆盖小组，不能代表证书长组的完整重算。

第 29 阶段后的[二进制核验](../tests/audit_binary.py)进一步覆盖 24 个中段、96 组的全部 5301 个格点，2768 处重数非零。按实际三角权重重算，四次方比值最大处的上端是 $2^{59}$，比值不超过 $27204/10^6$。两种重数算法共用分段和格点输入，详见[复核范围](review-29.md#2-哪些结果确实缩小了范围)。

第 11 阶段复核了 510 段偏差窗口证书，以及[偏差窗口测试](../tests/test_defects.py)中的相位、平移和四阶矩对照。

### 原生重算与文献核对

第 9 阶段曾从头复算四阶矩的三进制变换。第 18 阶段用 MSVC 2022 编译[原生程序](../native/primitive.cpp)，通过 `--native` 核对第 1 至 7 层独立卷积，从头重算第 16 层七组余数，与存档一致。第 15 至 18 阶段初次检查及第 19 阶段复核均未从头重算该变换。

第 18 阶段的审查覆盖首达与密度归约、混合误差的累加、区间下降估计及循环和逃逸支线的关键步骤。对照了 [Lagarias 第 11 页转引的实对数界](https://arxiv.org/pdf/math/0512006#page=11)、[Bennett–Bugeaud 定理 2.1](https://personal.math.ubc.ca/~bennett/BeBu.pdf#page=4) 的 3 进参数、[Evertse 讲义定理 1.1](https://pub.math.leidenuniv.nl/~evertsejh/dio2011-padicsubspace.pdf#page=1) 的二维适用条件。没有重跑外部 Lean 项目或大型枚举，也未独立证明外部定理。

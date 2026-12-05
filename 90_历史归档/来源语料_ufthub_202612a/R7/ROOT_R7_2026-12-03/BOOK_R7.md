---
title: "ROOT R7：谱几何与物理大统一研究"
subtitle: "谱矩限制、基本常数可辨识性、真空能与规范群"
author: "ROOT / openuft 研究记录"
date: "2026-12-03"
lang: zh-CN
---

# 研究摘要与边界

本卷接续 R1–R6，目的不是宣告四力已经统一，而是从同一微观作用量导出可复核的条件性关系，证明不可能成立的简化模型，建立下一步可独立检验的理论。新增结果：正有界谱函数的真空能下界；完全单调谱函数的更强下界；相同三个谱矩但不同谱函数的明确反例；谱截止尺度的精确重参数化退化；一圈 Pati–Salam 跑动及手征荷的独立复算。代码使用 80 位工作精度和精确有理数运算。工作精度不是物理测量精度。未获得新的实验数据。

证据等级：**E** 已确立数学或物理关系；**M** 指定模型内的条件推论；**H** ROOT 待验证假设；**X** 由反例排除的特定组合；**O** 尚未解决。所用谱作用量、热核、Spin(10) 表示和重整化群属于既有方法；本文的谱矩约束是对选定 ROOT 模型的直接数学推论，不主张文献中首次发现。

# 第一章　统一单位与光速螺旋

全程只采用 $c=1$，保留 $\hbar,h,G$ 的独立量纲，$h=2\pi\hbar$。取时间长度量纲相同，$[\hbar]=ML$，$[G]=L/M$，$[\kappa]=[\tau]=L^{-1}$。SI 数据换算时显式恢复 $c$。

对于 $\mathbf r(t)=(r\cos\omega t,r\sin\omega t,ut)$，且 $r>0,\omega>0$：

$$v^2=r^2\omega^2+u^2=1,\quad \kappa=r\omega^2,\quad\tau=u\omega.$$

$$\omega^2=\kappa^2+\tau^2,\quad r=\frac{\kappa}{\kappa^2+\tau^2},\quad H=\frac{2\pi\tau}{\kappa^2+\tau^2}.$$

曲率与挠率决定恒定曲率、恒定挠率螺旋的内在几何（排除直线退化）。普通三维螺旋在沿轴速度 $\beta=u$ 的洛伦兹变换下变为圆周，挠率变为零。因此不能把三维轨迹的 $\kappa/(2\pi\tau)$ 当作洛伦兹不变量。平直时空自由无质量粒子沿零测地线，不是有非零曲率的自由螺旋。内部几何参数 $\kappa_I,\tau_I$ 被当作四维标量，这是待证明的扩展，不是上述几何定理的直接物理结论。

$$K_s=\sqrt{\kappa_I^2+\tau_I^2},\quad \kappa_I=K_s\sin\chi,\quad\tau_I=K_s\cos\chi.$$

$\alpha\overset{?}=\tan\chi/(2\pi)$ 仅为低能形状映射假设，不能从速度约束独立求出角度。物理能标和几何尺度的映射 $E=\hbar K_s$ 亦需定义动力学。

# 第二章　旧常数、有限谱与真空稳定性审计

原经验关系 $G=\alpha^2\mu_0$ 在 SI 量纲不相同；仅数字的相对差约 0.2616%。正确关系：$\alpha=e^2/(4\pi\varepsilon_0\hbar)$，$\varepsilon_0\mu_0=1$；引力无量纲耦合 $\alpha_G(m)=Gm^2/\hbar$。不能以质量电荷等同强行补齐量纲。

R2/R3 中实标量曲率权重 $w_i=1-6\xi_i$，或平衡玻色—费米组的权重 $w_i=6-24\xi_i$（自由场、一圈、指定算符）。当 $q_i^2=K_s^2(1,2,3)$、$w=(1,-2,1)$ 时，曲率线性项发散抵消：

$$C_s=\int_0^\infty\frac{e^{-x}(1-e^{-x})^2}{x^2}\,dx=\ln(27/16),\quad G_{ind}=\frac{12\pi}{\hbar K_s^2 C_s}.$$

这是没有额外裸 Einstein 项时的匹配值，不是独立测得的 G。普通带电物质的规范一圈发散系数为正；曲率项有限不蕴含规范项有限。R3 的 12 个实标量与 3 个 Dirac 场还具有 $c_W=12/120+3/20=1/4$ 的 Weyl 平方对数系数。R4 的四组平坦背景有限真空谱 $w=(4,-12,12,-4)$，质量平方为 $K_s^2(1,2,3,4)$，其真空剩余 $(108\ln3-176\ln2)/(64\pi^2)<0$，不是小正宇宙学常数。该谱未证明与诱导 G 谱兼容。

对标量张量作用量 $S=\hbar\int\sqrt{-g}(F\mathcal R/2-W-\cdots)$，常量真空由 $\mathcal R=4W/F$ 与 $\partial_A(W/F^2)=0$ 确定。令 $F=K_s^2 C/(8\pi)$，$W=K_s^4 U$。固定 C 时，一圈线性对数 U 不存在有限孤立尺度极小值；精确尺度不变时尺度方向平坦。R5 的双变量二次势只有在 $D>0,DE-L^2>0$ 时稳定（还要求动能正定及 F>0）。它是示例，不是微观势的预测。

# 第三章　Spin(10) 手征表示与电荷

五个内部旋转平面给出五个 Clifford 占据数 $n_i\in\{0,1\}$。偶数占据子空间维数 $1+10+5=16$。取 $Y=-(n_1+n_2+n_3)/3+(n_4+n_5)/2$，$T_3=(n_4-n_5)/2$，则电荷为 $q/e=n_4-(n_1+n_2+n_3)/3$。

| 左手表示 | 多重度 | 超荷 |
|---|---:|---:|
| Q | 6 | 1/6 |
| $u^c$ | 3 | -2/3 |
| $d^c$ | 3 | 1/3 |
| L | 2 | -1/2 |
| $e^c$ | 1 | 1 |
| $\nu^c$ | 1 | 0 |

精确枚举给出 $\operatorname{Tr}Y=\operatorname{Tr}Y^3=0$；混合异常 $SU(3)^2U(1)$、$SU(2)^2U(1)$ 和 $SU(3)^3$ 的上述粒子谱系数为零，四个弱双重态满足 Witten 偶数条件。这里未审查任意扩展群或全局拓扑背景的全部异常。$\operatorname{Tr}Y^2=10/3$，$\operatorname{Tr}T_3^2=\operatorname{Tr}T_C^2=2$，故 GUT 归一化 $g_1^2=5g_Y^2/3$，同一简单群规范动能给出 $\sin^2\theta_W(M_U)=3/8$、$\alpha_{EM}(M_U)=3\alpha_U/8$。这不是低能 Thomson 极限的 alpha。内部群、手征选择和三代数目仍是输入。

# 第四章　共同谱作用量：热核归一化

参照文献 [1,2]，在紧致无边界四维欧氏自旋流形、完整四分量自旋束与 d 维内部表示上，取 $\mathcal D$ 为仅含 Levi-Civita 与规范连接的 Dirac 算符，无内部质量或 Higgs 算符。采用 $P=\mathcal D^2=-(\nabla^2+\mathcal E)$，$\mathcal E_R=-\mathcal R/4$。规范连接反厄米、物理生成元厄米，$\operatorname{tr}T_a T_b=T(R)\delta_{ab}$。

$$S_E=\hbar\operatorname{Tr} f(\mathcal D^2/K_s^2),\quad f_0=f(0),\quad f_2=\int_0^\infty f(z)dz,\quad f_4=\int_0^\infty z f(z)dz.$$

注意 f 为截断函数，不是螺旋频率；变量为 Dirac 平方，避免把其他文献对 Dirac 本身的矩定义直接混用。热核系数的密度：

$$a_0=\frac d{4\pi^2},\qquad a_{2,R}=-\frac{d\mathcal R}{48\pi^2},\qquad a_{4,F}=\frac{T(R)}{24\pi^2}\mathcal F^2.$$

推导：$a_2=(4\pi)^{-2}\operatorname{tr}(\mathcal E+\mathcal R/6)$；规范部分 $a_4=(4\pi)^{-2}\operatorname{tr}(\mathcal E_F^2/2+\Omega_F^2/12)$。用 $F_{12}=1$ 测试：$\operatorname{tr}_{spin}\mathcal E_F^2=4$、$\operatorname{tr}_{spin}\Omega_F^2=-8$、$F^2=2$，所以规范系数为 $2/3$ 乘 $T(R)/(16\pi^2)$。程序直接验证欧氏 gamma 矩阵和迹。

低阶欧氏作用量密度为 $C_0-C_R\mathcal R+C_F\mathcal F^2$，其中

$$C_0=\frac{\hbar dK_s^4 f_4}{4\pi^2},\quad C_R=\frac{\hbar dK_s^2 f_2}{48\pi^2},\quad C_F=\frac{\hbar T(R)f_0}{24\pi^2}.$$

匹配 $C_R=1/(16\pi G)$，$C_F=\hbar/(16\pi\alpha_U)$，$C_0=\Lambda_{spec}/(8\pi G)$：

$$G=\frac{3\pi}{d\hbar K_s^2f_2},\quad \alpha_U=\frac{3\pi}{2T(R)f_0},\quad \Lambda_{spec}=6K_s^2\frac{f_4}{f_2}.$$

对于 d=16,T=2，复现 R6 的 G 和规范系数，并新增真空项。完整手征谱三元组、现实结构、镜像消除、三代和 Higgs 会改变系数，不能将此简化迹当成已经建成的 Spin(10) 量子理论。若仅复制相同内部表示三次，d 和 T 同时乘三，下文由 T/d 决定的下界不变。

# 第五章　谱矩下界定理

**定理（指定简化谱作用量）**：若 $0\le f(z)\le f_0$，$f_0>0$ 且 $f_2,f_4$ 有限，则

$$ f_4\geq\frac{f_2^2}{2f_0}.$$

证明：设 $a=f_2/f_0$，$f_*(z)=f_0\mathbf1_{[0,a]}(z)$。在 $z<a$ 时，两因子 $z-a$、$f-f_*$ 非正；在 $z>a$ 时，两因子非负。因此 $\int(z-a)(f-f_*)dz\geq0$。又 $\int(f-f_*)dz=0$，故 $f_4\geq\int z f_*dz=f_0a^2/2$。等号仅在阶梯函数几乎处处相同时成立。平滑截断可以逼近下界，但不能精确取得阶梯等号。

代入第四章：

$$\Lambda_{spec}G\hbar=\frac{18\pi}{d}\frac{f_4}{f_2^2}\geq\frac{6T(R)}d\alpha_U.$$

对于 d=16,T=2，得到 $\Lambda_{spec}G\hbar\geq3\alpha_U/4$。这适用于任意非负且不高于 f(0) 的函数，不要求一定单调。对完全单调的正谱 $f(z)=\int_0^\infty e^{-sz}d\nu(s)$，Tonelli 定理给出 $f_0=\int d\nu$、$f_2=\int s^{-1}d\nu$、$f_4=\int s^{-2}d\nu$；由 Cauchy–Schwarz 得更强界 $f_0f_4\geq f_2^2$，等号对应单指数。

$$\Lambda_{spec}G\hbar\geq\frac{12T(R)}d\alpha_U=\frac32\alpha_U.$$

该证明不假设任何曲率数值；不是对自然界所有真空机制的限制。仅当树级谱项未经其他抵消、且跨能标匹配修正可以忽略时，才能与今日观测直接比较。

# 第六章　反例：去掉有界假设会发生什么

只要求正值不够。给定 $f_0=f_2=1$，$0<\delta<1$：

$$f_\delta(z)=e^{-z/\delta}\left[1+(\delta^{-1}-1)z/\delta\right].$$

它平滑、非负且快速衰减，但不是一般意义下的单调截断。直接积分：$f_4=2\delta-\delta^2\to0$。当 $\delta<1-1/\sqrt2$ 时违反上一章有界谱下界。窄峰高度随 $\delta^{-1}$ 增长；选择极小宽度只是引入新调节尺度，不是解释小真空能。谱展开在该窄宽度下也需重新检验，不能据低阶矩推断完整有效动力学。

# 第七章　三谱矩不能唯一确定谱函数

即使 G、规范耦合和真空项都已知，仍不能反推出唯一 f。构造完全单调函数 $f(z)=\sum_{i=1}^4 p_i e^{-z/i}$。选取两组正权重：

$$p^{(0)}=(1/4,1/4,1/4,1/4),\quad p^{(1)}=(5,9,3,7)/24.$$

二者相差 $(-1,3,-3,1)/24$。该差向量与 $(1,i,i^2)$ 正交，因此两个不同函数有完全相同的 $f_0=1,f_2=5/2,f_4=15/2$。但 $\sum p_i i^3$ 不同，故高阶谱矩不同。此反例甚至处于正、光滑、完全单调函数类。三个低阶响应不足以选择唯一微观谱；还须有动力学选择原则或额外独立谱观测。

# 第八章　尺度冗余与可辨识性

对任意 $\lambda>0$，做变换

$$K_s'=\lambda K_s,\qquad f'(z)=f(\lambda^2 z).$$

则逐个算符本征值都有 $f'(\mathcal D^2/K_s'^2)=f(\mathcal D^2/K_s^2)$。这不是近似，而是完整谱作用量的精确重参数化（固定 Dirac 算符）。由变量代换，$f_0'=f_0,f_2'=f_2/\lambda^2,f_4'=f_4/\lambda^4$；G、alpha 与 Lambda 均不变。故没有独立谱形状规范时，K_s 不能被视为唯一可观测的物理截止尺度。

定义 $K_{eff}=K_s\sqrt{f_2/f_0}$，则不随该重参数化改变。对于 d=16,T=2，

$$\alpha_U=4G\hbar K_{eff}^2.$$

若 $f(z)=f_0e^{-z/a}$，$K_{eff}=K_s\sqrt a$，大谱矩比例完全可以被吸收到尺度参数中。R6 的比例约6416不能单独证明存在两个真实物理尺度；只有另有独立可测几何频率、谱拐点或微观动力学固定了 f 的归一化，才能讨论两个物理能标的分离。

# 第九章　Pati–Salam 规范跑动复算

采用 R6 输入 $M_Z=91.1876$ GeV，$\alpha_i^{-1}(M_Z)=(59.02,29.585,8.4746)$。这些是近似参考输入，未重新进行精密电弱方案转换。低能 $b=(41/10,-19/6,-7)$；中间群 $SU(4)\times SU(2)_L\times SU(2)_R$，三代物质与复标量 $(1,2,2),(10,1,3)$。用 $b=-11C_A/3+2\sum T_{Weyl}/3+\sum T_{complex}/3$，得到 $b_{4,L,R}=(-23/3,-3,11/3)$。匹配 $\alpha_1^{-1}=3\alpha_R^{-1}/5+2\alpha_4^{-1}/5$，故中间超荷组合 b 为 -13/15。

令 $x=\ln(M_I/M_Z), y=\ln(M_U/M_I), a=\alpha_U^{-1}$，有线性方程

$$\alpha_i^{-1}(M_Z)=a+b_i x/(2\pi)+b'_i y/(2\pi).$$

求解给出 $M_I\simeq5.62784\times10^{11}$ GeV，$M_U\simeq1.12762\times10^{16}$ GeV，$\alpha_U\simeq0.0218933252$。这是三实验输入确定三个参数的反演，不是独立预测。需要完整 Higgs 势、质量阈值、高圈修正、质子衰变及中微子约束。Pati–Salam 路线与近期文献 [3,4] 相联系，但本模型的具体数值由程序按上述输入复算。

# 第十章　数值约束与物理解释

以 CODATA 2022 G 和 h 计算普朗克能量约 $1.22089\times10^{19}$ GeV。若额外假设 $\hbar K_s=M_U$，谱匹配反演 $f_0\simeq107.622$、$f_2/f_0\simeq6416.18$，$\hbar K_{eff}\simeq9.03239\times10^{17}$ GeV。恢复 SI 时使用 $E=\hbar cK$。这些是参考数据反演，不是几何模型的预测。额外假设不能由谱作用量自身确定。

有界谱下界 $\Lambda_{spec}G\hbar\geq0.01641999$；完全单调下界约 0.03283999。Planck 2018 基础 Lambda-CDM 参考值 $2.846\times10^{-122}$ [5]，前者约大 $5.7695\times10^{119}$ 倍。若引入独立真空贡献进行相消，净残差相对最小树级量不超过约 $1.7333\times10^{-120}$。这只是所需残差的数量级，不是所有理论中精细调节度的证明，更不能在高能树级与低能参数之间忽略重整化而直接排除完整模型。

# 第十一章　统一作用量下一步与实验协议

候选框架：$S=\hbar\operatorname{Tr} f(\mathcal D^2/K_s^2)+S_{fermion}+S_{vacuum}+S_{higher}$。需要先构造内部 Dirac 算符、手征谱三元组和标量动力学，确定规范群、现实结构、质量矩阵与三代起源，再独立确定谱函数或物理可辨识的谱不变量。四维规范和时空对称性允许独立局部 Einstein 项、规范动能项和真空项；若这些系数未被额外原理固定，则 G、alpha、Lambda 仍是独立自由参数。

研究执行顺序：

1. 固定微观模型、规范荷、动能正定性及无鬼条件；明确欧氏到洛伦兹理论的条件。
2. 从同一算符计算全部热核系数及质量矩阵贡献；检验曲率平方项和高阶项是否为有效展开，不能把截断理论的高阶极点直接认定为物理粒子。
3. 计算标量有效势和 Einstein 系 Hessian；包括标量混合、质量矩阵与量子修正。R5 的尺度标量解耦只在普遍质量比例假设下成立。
4. 固定 RG 边界条件并保留盲测数据。不要同时用 G、alpha、Lambda 拟合谱矩又宣称独立预测；应明确训练输入与留出检验量。
5. 高能检查粒子谱、异常、质子衰变、阈值和耦合跑动；低能检查等效原理、光速传播、第五力、原子光谱与引力耦合。若引入轻标量，测得的 G 可能不同于作用量系数。
6. 若提出新实验参数，必须给出实验坐标、误差模型、预测残差和排除条件。当前 R7 不提供新的实测数据或新的独立可测数值。

# 第十二章　全链路状态与参考资料

| 模块 | 当前状态 |
|---|---|
| 圆柱光速螺旋运动学 | E：严格几何恒等式 |
| 三维曲率挠率直接定义 alpha | X：洛伦兹反例 |
| 量子诱导 G | M：指定一圈谱与匹配 |
| 真实粒子荷质比由简单 KK 模型产生 | X：单位荷质量下限 |
| 真空有效势与稳定性 | M：协变条件与示例 |
| 规范-Yukawa 不动点 | M：指定截断，仍有自由方向 |
| Spin(10) 电荷与指定异常 | E/M：已知表示论及候选嵌入 |
| Pati–Salam 一圈统一 | M：反演匹配 |
| 有界谱真空下界、非唯一性 | E：数学证明；M：物理匹配 |
| 谱尺度重参数化 | E：固定算符下的精确恒等式 |
| G、alpha、Lambda 独立预测 | O |
| 完整量子引力与四力大统一 | O |

本卷自主选取 d=16 的简化谱迹、正谱函数类、R6 的近似一圈谱与 Planck 2018 参考数据。未构造完整洛伦兹手征量子谱三元组，未做两圈精密匹配、实验原始数据分析或量子引力非微扰证明。此前 R5 ZIP 作为历史原样归档；其中包含 R2 及第一卷，R3–R5 已有研究稿。R6 核心结果在本卷重新推导与复算，非完整聊天逐字记录。历史包保留原版本的可能错误，遇到矛盾以本卷明确的审计结论为准。

\newpage

## 参考资料

以下为数学方法与物理参考值，不是 ROOT 理论得到公认的证据。

[1] A. H. Chamseddine, A. Connes, The Spectral Action Principle (1996/1997). <https://arxiv.org/abs/hep-th/9606001>

[2] D. V. Vassilevich, Heat kernel expansion: user's manual (2003). <https://arxiv.org/abs/hep-th/0306138>

[3] Non-supersymmetric SO(10) models with Gauge and Yukawa coupling unification (2023). <https://doi.org/10.1140/epjc/s10052-023-11696-4>

[4] Asymptotic grand unification in SO(10) with one extra dimension (2025). <https://doi.org/10.1007/JHEP08(2025)042>

[5] Planck Collaboration, Planck 2018 results VI: Cosmological parameters (2020). <https://doi.org/10.1051/0004-6361/201833910>

[6] NIST, CODATA 2022 recommended values. <https://physics.nist.gov/cuu/Constants/>

[7] D. F. Litim, F. Sannino, Asymptotic safety guaranteed (2014). <https://arxiv.org/abs/1406.2337>

[8] M. Visser, Sakharov's induced gravity: a modern perspective (2002). <https://arxiv.org/abs/gr-qc/0204062>

[9] M. A. Montenegro, Predictions for the Fine-Structure Constant and Electron Mass from Asymptotically Safe SO(10) Unification (2026), ResearchGate preprint, DOI 10.13140/RG.2.2.26799.19364. 作者报告约 137.28 的一圈逆电磁耦合；非独立确认的精确预测。本卷不采用其拟合数值或不动点假设，留待完整审计。

附录：执行 `python code/verify.py`，读取 `results/verification.txt`、JSON 及 CSV；ZIP 中提供依赖与运行脚本。数值断言通过表示计算与模型方程一致，不表示实验物理验证通过。

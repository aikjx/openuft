# ROOT R5：从几何到量子不动点与真空生成

2026-12-03 · openuft 研究稿 · 非公认大统一证明

## 阅读说明

本卷在 R1/R2 及随后对话的 R3/R4 基础上继续研究。旧版完整 ZIP 原样保存于 archive/，其中有两卷 PDF、源码及历史验证。R3/R4 的主要公式与新一轮审计整理于本卷。以下区分三类结果：**定理**（明确前提下的数学结论）、**模型**（选定物理假设后的推导）、**开放问题**（尚无独立物理证明）。本书不声称发现新粒子、证明四力统一或独立算出实测常数。

## 1. 单位、基本变量和光速螺旋

只令 $c=1$，保留 $[\hbar]=ML$、$[G]=L/M$，$h=2\pi\hbar$；时间与长度同量纲。所有逆长度能标乘 $\hbar$ 才是能量。恢复 SI 数字时明确使用 $c$，不改变理论约定。

圆柱螺旋 $\mathbf R=(r\cos\omega t,r\sin\omega t,ut)$，速度平方 $r^2\omega^2+u^2=1$；加速度 $-r\omega^2(\cos\omega t,\sin\omega t,0)$。按 Frenet–Serret 定义，曲率 $\kappa=r\omega^2$、挠率 $\tau=u\omega$，从而 $\omega^2=\kappa^2+\tau^2$。正角速度分支下 $f=\omega/(2\pi)$，$r=\kappa/\omega^2$，螺距 $H=2\pi\tau/\omega^2$，非零挠率时 $r/H=\kappa/(2\pi\tau)$。

三维轨迹不是洛伦兹不变量。沿轴 boost $\beta=u$ 将螺旋变成圆，挠率变零。平直时空中有非零曲率的光速轨迹也不是自由零测地线。因此 ROOT 只能把内部变量 $K_s,\chi$ 当作**新假设的协变标量**，而非证明它们是物理空间中的实际光子轨迹。定义 $\kappa_I=K_s\sin\chi$、$\tau_I=K_s\cos\chi$；$\omega_I=K_s$ 为候选内部时钟映射。$\alpha=\tan\chi/(2\pi)$ 仍须独立导出，不能以实测值设定后称为预测。

## 2. 基本常数的作用量匹配

采用度规号差 (-+++)，规范连接 $a_\mu$ 的量纲为 $L^{-1}$，$D=\partial+iQa$，基本规范荷 $Q=1$。作用量 $S=\int\sqrt{-g}(C_R\mathcal R-C_F\mathcal F^2+\cdots)d^4x$；由度规变分及规范归一化得到

$$G=\frac{1}{16\pi C_R},\qquad \alpha=\frac{\hbar}{16\pi C_F}.$$

这是匹配而非本源预测。允许独立局部项 $A\mathcal R-B\mathcal F^2$ 时，$G,\alpha$ 分别依赖 $A,B$，映射 Jacobian 的行列式为 $\hbar/[256\pi^2(C_R+A)^2(C_F+B)^2]$，非零。因此仅靠普通规范对称性和微分同胚不变性不能唯一确定这两个系数。必须增加可检验的 UV 完成或边界条件。

已确立关系 $\alpha=e^2/(4\pi\varepsilon_0\hbar)$、$\varepsilon_0\mu_0=1$、$\alpha_G(m)=Gm^2/\hbar$。原文 $G=\alpha^2\mu_0$ 在 SI 量纲不相等，且数值偏差约 0.262%。在新单位制仍不能令质量与电荷相等来证明物理定律。

## 3. 有限引力谱与 R3 审计

对实标量算符 $-\nabla^2+q_i^2+\xi_i\mathcal R$ 的一圈热核，曲率系数权重 $w_i=1-6\xi_i$。忽略裸项并匹配欧氏 Einstein–Hilbert 系数，

$$\frac1{G_{ind}}=\frac{\hbar}{12\pi}\int_0^\infty ds\,s^{-2}\sum_i w_i e^{-sq_i^2}.$$

令 $q_i^2=K_s^2(a,a+d,a+2d)$、$w=(1,-2,1)$，$a,d>0$。矩条件 $\sum w_i=\sum w_iq_i^2=0$；积分化为正函数 $e^{-ax}(1-e^{-dx})^2/x^2$。由分部积分与 Frullani 公式得到 $C(a,d)=a\ln a-2(a+d)\ln(a+d)+(a+2d)\ln(a+2d)$。也可写成 $\int_0^d\int_0^d (a+s+t)^{-1}dsdt$，因此 $d^2/(a+2d)<C<d^2/a$。

$$G_{ind}=\frac{12\pi}{\hbar K_s^2 C(a,d)}.$$

$a=d=1$ 时 $C=\ln(27/16)=0.5232481437645478\ldots$。有限引力项不排除有限裸项，不能独立确定 $K_s$ 或证明全理论有限。

R3 每组两个复标量与一个 Dirac 场，平坦真空能自由度为 $4-4=0$，同质量下逐组抵消。引力权重为 $6-24\xi_i$，取 $\xi=(5/24,1/3,5/24)$ 恢复 $(1,-2,1)$。带单位电荷时三组一圈 Abelian beta 系数 $b=6$，仍有筛蔽；Weyl 平方系数 $12/120+3/20=1/4$ 也不为零。质量平衡并未由完整相互作用对称性保证，高阶稳定性未知。

## 4. 电磁、圆周几何与质量反例

复标量热核诱导电磁系数为 $Z_{ind}=\sum Q_i^2 E_1(q_i^2/K_{UV}^2)/(48\pi^2)$，$\alpha^{-1}=4\pi(Z_{bare}+Z_{ind})$。普通非零电荷的 $Q_i^2$ 均正，不能靠正负电荷消除对数发散。

圆周紧致化度规 $ds_5^2=g_{\mu\nu}dx^\mu dx^\nu+R_I^2(d\theta+a)^2$，$\theta\sim\theta+2\pi$。局部角度变化产生 U(1) 规范变换。波函数 $e^{in\theta}$ 要求整数 $n$，得到规范荷量子化。固定半径树级匹配 $\alpha=4G\hbar/R_I^2$。如果同一圆周动量也产生粒子质量，则 $m_n^2=m_5^2+n^2\hbar^2/R_I^2$，非负 $m_5^2$ 下 $Gm_n^2/\hbar\ge n^2\alpha/4$，与普通电子相比相差约 42 个数量级的引力耦合。故不能用简单 KK 第一激发态解释电子。

联合 R2 候选公式得 $\alpha=48\pi/[C( R_I K_s)^2]$。CODATA 参考反演 $R_I K_s=198.7279910368$，$L_s=1.9041369330\times10^{-36}$ m，$R_I=3.7840530736\times10^{-34}$ m。若 $R_I$ 直接等于光速螺旋半径，则 $R_IK_s\le1$，无法给出弱电磁耦合。以上反演不是测量或独立预测；两个模型也尚未统一为同一个 UV 作用量。

## 5. R4 真空稳定性：必须同时变分度规

$S/\hbar=\int\sqrt{-g}[F\mathcal R/2-H_{AB}\partial\varphi^A\partial\varphi^B/2-W]$，$F=K_s^2\mathcal C_R/(8\pi)$，$W=K_s^4 U$。恒定场真空，度规方程取迹给 $\mathcal R=4W/F$；标量变分给 $W_{,A}=F_{,A}\mathcal R/2$，故 $\partial_A(W/F^2)=0$。这是 Einstein frame 的势极值，$F>0$ 且正定动能时 Hessian 正定给出局部标量极小值；并不自动证明全球或量子稳定性。负真空能仍须考虑 AdS 的完整扰动条件。

固定 $\mathcal C_R$、一圈 $U=A+B\ln(K_s^2/\mu^2)$ 时，引力归一化势是对数的线性函数；$B\ne0$ 无有限尺度极值，$B=0$ 平坦。精确 RG 不动点也不能单独选出尺度。必须有尺度破缺或维数嬗变。

R4 四组谱 $q^2/K_s^2=(1,2,3,4)$、统计权重 $(4,-12,12,-4)$，前三矩为零。有限剩余 $U=(108\ln3-176\ln2)/(64\pi^2)=-0.005293678174846378\ldots$。这组谱并未与上述引力谱整合。若用 R2 引力系数为比较基准，$\Lambda G\hbar=8\pi U/\mathcal C_R^2$；给定旧版宇宙学参考 $2.846\times10^{-122}$，所需 $U=2.18146\times10^{-127}$。有限真空能不等于自然得到很小且为正的真空能。该宇宙学参考未在 R5 重新拟合。

## 6. R5：实际可计算的规范—Yukawa 不动点

采用文献 [1–3] 的 Veneziano 极限示例：SU(Nc) 规范场，Nf 个基本表示 Dirac 费米子，规范中性 Nf×Nf 复矩阵标量 H；Yukawa $\bar Q_L H Q_R+h.c.$，标量势 $u\operatorname{tr}(H^\dagger H)^2+v[\operatorname{tr}(H^\dagger H)]^2$。定义 $a_g=g^2N_c/(4\pi)^2$、$a_y=y^2N_c/(4\pi)^2$、$a_h=uN_f/(4\pi)^2$、$a_v=vN_f^2/(4\pi)^2$（均为无量纲规范化耦合，并非低能 alpha）。$\epsilon=N_f/N_c-11/2$。两圈规范、一圈其余截断：

$$\beta_g=a_g^2[B+Ca_g-Da_y],\quad B=4\epsilon/3,\ C=25+26\epsilon/3,\ D=2(11/2+\epsilon)^2,$$
$$\beta_y=a_y[(13+2\epsilon)a_y-6a_g],$$
$$\beta_h=-(11+2\epsilon)a_y^2+4a_h(a_y+2a_h),$$
$$\beta_v=12a_h^2+4a_v(a_v+4a_h+a_y).$$

令 $E=13+2\epsilon$，$\Delta=6D-CE$。非零解：

$$a_g^*=BE/\Delta,\quad a_y^*=6B/\Delta,$$
$$a_h^*=\frac{a_y^*}{4}(\sqrt{23+4\epsilon}-1),$$
$$a_v^*=\frac{-(4a_h^*+a_y^*)+\sqrt{(4a_h^*+a_y^*)^2-12(a_h^*)^2}}{2}.$$

选取满足 $a_h>0$ 且 $a_h+a_v>0$ 的分支（经典大 N 标量势有下界）；该判据不是完整耦合引力的真空稳定性证明。

### 临界方向定理

规范—Yukawa 子矩阵 $J=[[Ca_g^2,-Da_g^2],[-6a_y,Ea_y]]$，其行列式 $a_g^2a_y(CE-6D)<0$，所以一正一负实特征值。其余两个特征值为 $4a_y+16a_h$、$4(2a_v+4a_h+a_y)$，在稳定分支均正。以 $\ell=\ln\mu$ 为 RG 时间，负特征值方向趋向 UV 不动点，对应一个相关自由参数；正特征值方向必须限制在 UV 临界面上。此处未包含引力耦合或相关质量项，不能把这个计数当成完整 ROOT 理论的计数。

在 epsilon=0.01 的截断下，实际数值：$a_g=0.00460565413023$，$a_y=0.00212242125817$，$a_h=0.00201630019526$，$a_v=-0.00138564283690$；四个 J 特征值约 -0.00006012020472、0.02822618461、0.02966534546、0.04075048816。使用 70 位工作精度检查六组 epsilon；这是截断数值精度，不是完整物理精度。四圈论文 [3] 是高阶检验参考，本卷没有复现四圈计算。

## 7. 不动点与维数嬗变的独立性障碍

RG 轨迹满足 $d g_i/d\ln\mu=\beta_i$。如果归一化势 $P=U/\mathcal C_R^2$ 只通过跑动耦合依赖 $K_s$（取 $\mu\propto K_s$ 并妥善 RG 改善），则 $dP/d\ln K_s=\sum_i\beta_i\partial_iP$。在不动点 beta=0 只是驻定，且严格尺度不变时尺度平坦。离开不动点，稳定性必须检查二阶导数以及形状混合项，不能把 beta=0 直接当成质量生成定律。

以渐近自由示例 $\beta(g)=-b g^2$（g 是选定的无量纲耦合变量）为例，积分 $1/g(\mu)=b\ln(\mu/\Lambda)$，所以 $\Lambda=\mu\exp[-1/(bg(\mu))]$ 为 RG 不变量。它包含轨迹积分常数。即使 beta 函数完全已知，仍需边界值或更深层机制确定 $\Lambda$；有量纲 G 的绝对数值还需要单位标准，真正的物理预测应优先是质量比及 $Gm^2/\hbar$。

## 8. 双变量稳定真空：显式解与混合反例

取 $t=\ln(K_s^2/\mu^2)$、$x=\chi-\chi_{ref}$，固定 $\mathcal C_R>0$，在局部区域使用示例 $U=A+bt+dx+Dt^2+2Ltx+Ex^2$。非退化极值：

$$\binom{t_0}{x_0}=-\frac12\begin{pmatrix}D&L\\L&E\end{pmatrix}^{-1}\binom b d.$$

Hessian=$2[[D,L],[L,E]]$，正定充要条件 $D>0$、$DE-L^2>0$。单独两个正二阶导数不足；例如 D=E=1、L=2 是鞍点。最低值 $U_0=A-\frac14(b,d)M^{-1}(b,d)^T$。采用任意示例 A=1/50,b=-1/50,d=1/100,D=1/200,E=1/50,L=1/500，精确解 $t_0=35/16$、$x_0=-15/32$、$K_0/\mu=2.98544853936536$、$U_0=-27/6400$，Hessian 正定。但这是局部玩具模型，参考形状与系数均非独立微观预测，且真空能为负；不能称为观测匹配。

## 9. 新的尺度标量解耦定理与第五力判据

采用 Weyl 变换 $g^E_{\mu\nu}=(F/F_0)g^J_{\mu\nu}$，Einstein frame 标量动能度量

$$\mathcal H^E_{AB}=\frac{F_0}{F}H_{AB}+\frac{3F_0}{2}\partial_A\ln F\partial_B\ln F.$$

如果 F>0、H 正定，变换后也正定。有效势 $W_E=F_0^2W/F^2$；局部规范化标量质量平方矩阵的特征值由 $(\mathcal H^E)^{-1}\operatorname{Hess}W_E$ 得到（乘 $\hbar^2$ 转为质量平方）。

假设 Jordan frame 粒子质量全部为 $m_i^J=\hbar K_s y_i(\chi)$，引力 $F=K_s^2\mathcal C_R(\chi)/(8\pi)$，则点粒子作用量 $-\int m_i^J ds_J$ 给出

$$m_i^E=m_i^J\sqrt{F_0/F}=\hbar K_0 y_i(\chi)\sqrt{\mathcal C_R(\chi_0)/\mathcal C_R(\chi)}.$$

因此 $\partial_{K_s}m_i^E=0$。这是严格条件性的树级径向解耦；形状标量荷为 $\partial_\chi\ln m_i^E=y_i'/y_i-\mathcal C_R'/(2\mathcal C_R)$。不同物体的形状荷差为 $\partial_\chi\ln(m_i^E/m_j^E)$，可以导致成分依赖的标量交换。要计算实验第五力，必须纳入动能归一化、质量本征态混合、源与测试体的复合物质质量、量子跑动和实际实验数据；若 y 或 C_R 有 K_s 跑动，径向抵消不再必然成立。规范作用量 $Z(\chi)$ 的变化也可产生物质质量的间接依赖。没有用此定理宣称所有第五力都被消除。

## 10. 四力低能匹配及独立预测清单

候选低能母作用量含 Einstein–Hilbert、两个内部标量、三个规范 kinetic 项、标准模型手征物质和高阶算符。在真空背景有 $G=1/(\hbar K_0^2\mathcal C_R)$（作用量定义的 G，不一定等于 Cavendish）、$\alpha_a=1/(4\pi Z_a)$、$m_i=\hbar K_0y_i$、$\Lambda=8\pi K_0^2 U/\mathcal C_R$。统一规范群必须产生正确的手征表示、异常抵消、Higgs 破缺、CKM/PMNS、QCD 及阈值匹配，不能以 3D Frenet 标架直接代替 SU(3)×SU(2)×U(1)。

R3 矢量型 Dirac 三重态 (1,3,0) 与八重态 (8,1,0)，一圈 $\Delta b=(0,8/3,0)$ 和 $(0,0,4)$，给定 $M_U=10^{16}$ GeV、$M_Z=91.1876$ GeV、逆耦合 (59.02,29.585,8.4746)，可反解 $M_T=7.2633755036\times10^7$ GeV、$M_O=3.3135694881\times10^{11}$ GeV，逆统一耦合 37.9245511096。这是两阈值匹配拟合，不是独立质量预测或大统一证明。

### 研究放行条件

1. 从定义明确的共同微观作用量推导 C_R、Z_a、U、y_i；不得把目标常数作为隐藏输入。
2. 给出 RG 临界面维数及其物理参数；标注哪几个观测量用来校准。
3. 实际计算低能 alpha、质量比及引力耦合，传播阈值与截断不确定性；至少预测一个未参与拟合的独立量。
4. 检验标量动能、真空稳定性、异常抵消、幺正性、因果结构及 GR/Maxwell 极限。
5. 使用可追溯实验数据检验第五力、等效原理、常数变化及粒子物理；区分数值断言与实验支持。

目前 1–5 均未全面完成，不能声称四力大统一已攻破。

## 11. 复现与参考文献

执行 `python code/verify.py`。程序将重算六组不动点、独立数值 Jacobian 与解析特征值、符号真空变分相关恒等式、尺度解耦、R3/R4 关键常数及阈值数据。输出 results/verification.json、verification.txt、fixed_points.csv。70 位工作精度仅用于数学核验，不是观测精度。历史 ZIP 原样保留；历史文件中的断言计数不计入 R5 新增计数。R5 没有取得新实验数据，也没有完成所有历史声明的复核。

[1] Litim & Sannino, Asymptotic safety guaranteed, JHEP 12 (2014) 178. https://doi.org/10.1007/JHEP12(2014)178 ; https://arxiv.org/abs/1406.2337

[2] Litim, Mojaza & Sannino, Vacuum stability of asymptotically safe gauge-Yukawa theories, JHEP 01 (2016) 081. https://doi.org/10.1007/JHEP01(2016)081 ; https://arxiv.org/abs/1501.03061

[3] Bednyakov & Mukhaeva, Asymptotic safety in the Litim-Sannino model at four loops, Phys. Rev. D 109, 065030 (2024). https://doi.org/10.1103/PhysRevD.109.065030 ; https://arxiv.org/html/2312.12128

[4] NIST CODATA 2022 fundamental constants. https://physics.nist.gov/cuu/Constants/

[5] Coleman & Weinberg, Radiative Corrections as the Origin of Spontaneous Symmetry Breaking, Phys. Rev. D 7, 1888 (1973). https://doi.org/10.1103/PhysRevD.7.1888

[6] Vassilevich, Heat kernel expansion: user's manual, Phys. Rept. 388 (2003) 279–360. https://arxiv.org/abs/hep-th/0306138

[7] Visser, Sakharov's induced gravity: a modern perspective, Mod. Phys. Lett. A 17 (2002) 977–992. https://arxiv.org/abs/gr-qc/0204062

文献 [1–4] 本轮检索；[5–7] 为相关理论背景。所有方程的应用范围以本稿说明为准。

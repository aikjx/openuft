---
title: "ROOT 物理大统一研究书 · 第二卷"
subtitle: "G 与 α 的联合本源、有限谱、规范几何及可证伪性"
author: "openuft · ROOT 研究项目"
date: "2026-12-03 · R2 研究稿"
lang: zh-CN
---

# 阅读说明与摘要

本卷承接第一卷《光速螺旋、协变场动力学与可证伪性》，以及后续关于 G 和 α 的推导。第一卷原始 PDF、Markdown、代码和报告完整保留在 archive 目录。本卷是独立可复核的理论研究稿，不是已经实现或经过同行评议的大统一理论。本文的条件推导不主张学术首创。所有数学、模型和物理证据分开记录。

**单位约定：**只令 $c=1$；$G,\hbar$ 保留独立量纲，$h=2\pi\hbar$ 并非另一个独立常数。度规符号 $(-,+,+,+)$。用 $\mathcal R$ 表示四维 Ricci 标量，用 $\mathcal F=da$ 表示无量纲规范荷对应的规范连接曲率；$[a]=L^{-1}$。内部螺旋曲率、挠率记为 $\kappa_I,\tau_I$，尺度 $K_s$。恢复 SI 时另写光速 $c$。

**本卷结论：**推广了有限诱导引力谱积分，证明正标量自由度不能同时消除电磁、真空能及 Weyl 曲率项的发散；推导圆周紧致化的质量下限及半径动力学；构造协变低能有效作用量和标量力判据；用标准模型一圈跑动检验三规范耦合会合。两类模型的联合匹配不是一个共同紫外理论。尚未独立预测 G、α、粒子质量谱或完成四力统一。

# 第一章　第一性原理及最小公理

A 类：可独立检验的数学定义、已经建立的相对论与量子场论框架。B 类：在给定假设下得到的数学定理或反例。C 类：ROOT 新增物理映射假设。D 类：尚无解的研究任务。每个公式都必须说明所属层级。

采用局部洛伦兹协变、微分同胚不变、规范对称性、作用量变分及量子振幅 $\exp(iS/\hbar)$ 作为候选理论设计约束。它们不是由三维螺旋独立导出的唯一公理。动力学必须指定场、对称性、作用量、量子测度、边界条件和观测量。任何使用实测 G 或 α 反演的参数不允许被再次作为独立预测的证据。

量纲基底为 $M,L,Q$；时间和长度同量纲。$[G]=L/M$，$[\hbar]=ML$，$[\mathcal R]=L^{-2}$，$[\mathcal F]=L^{-2}$。作用量密度为 $M/L^3$。因此曲率系数 $C_R$ 的量纲是 $M/L$，规范场系数 $C_F$ 的量纲是 $ML$。量纲一致不自动意味着真实物理成立。

# 第二章　光速螺旋与相对论反例

设 $\mathbf X=(r\cos\omega t,r\sin\omega t,ut)$，$\omega>0$，$r>0$，$u\geq0$。总速度约束为 $r^2\omega^2+u^2=1$。直接求导：

$$\mathbf v=(-r\omega\sin\omega t,r\omega\cos\omega t,u),\qquad \mathbf v\cdot\mathbf a=0.$$

$$\kappa=r\omega^2,\qquad \tau=u\omega,\qquad \omega^2=\kappa^2+\tau^2.$$

$$r=\frac{\kappa}{\kappa^2+\tau^2},\qquad H=\frac{2\pi\tau}{\kappa^2+\tau^2},\qquad f=\frac{\omega}{2\pi}.$$

对非零挠率，$r/H=\kappa/(2\pi\tau)$ 是几何恒等式，而不是电磁常数定义的证明。若 $\alpha=\kappa/(2\pi\tau)$，则轴向速度约为 $0.998950515c$，不能直接作为真空中实测的光传播速度。

沿轴作洛伦兹变换，$D=\gamma(1-\beta u)$，得到 $\omega'=\omega/D$、$\kappa'=\kappa/D^2$、$u'=(u-\beta)/(1-\beta u)$、$\tau'=u'\omega/D$。取 $\beta=u$ 时 $\tau'=0$，所以普通三维几何比不是洛伦兹标量。真实四维零轨迹的非零横向加速度在平坦真空中也不是自由零测地线。禁止把这种轨迹直接认作自由光子路径。

C 类修复：引入独立内部状态，$\kappa_I=K_s\sin\chi,\tau_I=K_s\cos\chi$。内禀 $\chi$ 是四维标量，而非外部空间轨迹倾角。若约定 $\omega_I=K_s$，则 $f_I=K_s/(2\pi)$；再识别 $E=\hbar K_s$ 是候选量子频率映射。此映射不是独立推导普朗克常数。

# 第三章　从统一响应到 G 与 α

设低能作用量包含 $C_R\mathcal R-C_F\mathcal F^2$，取物质作用量通常的应力张量归一化，则度规变分给出 $C_R G_{\mu\nu}=T_{\mu\nu}/2$。规范连接以整数荷 $Q$ 进入 $D_\mu=\partial_\mu+iQa_\mu$。于是

$$G=\frac1{16\pi C_R},\qquad \alpha=\frac{\hbar}{16\pi C_F},\qquad \frac{\alpha}{G\hbar}=\frac{C_R}{C_F}.$$

当 $C_R,C_F$ 为正常数，上式为匹配恒等式。一般时空依赖系数必须重新变分；实验 Cavendish 常数也可能包含标量交换。

在 $c=1$ 下，$\alpha=e^2/(4\pi\varepsilon_0\hbar)$，$\varepsilon_0\mu_0=1$，故 $\mu_0=2h\alpha/e^2$。恢复 SI 有 $\mu_0=2h\alpha/(e^2c)$。原始猜想 $G=\alpha^2\mu_0$ 不具正确量纲，且 SI 数值偏差约 0.26164%。SI 单位变更可改变这类无意义数值巧合。实测 G 的相对标准不确定度约 22 ppm，但此处不能把异量纲差异作为物理统计检验。

# 第四章　有限诱导引力谱的一般定理

参考热核展开 [2,3]。对实标量高斯场，$\Delta_i=-\nabla^2+q_i^2+\xi_i\mathcal R$，$q_i=m_i/\hbar$。欧氏有效作用量 $\Gamma_E=(\hbar/2)\sum\mathrm{Tr}\ln\Delta_i$，曲率热核系数为 $(1/6-\xi_i)\mathcal R$。令 $w_i=1-6\xi_i$，提取 Einstein-Hilbert 项得到

$$\frac1{G_{\rm ind}}=\frac{\hbar}{12\pi}\sum_i w_i\int_{1/\Lambda^2}^\infty\frac{e^{-sq_i^2}}{s^2}ds.$$

若 $\sum w_i=\sum w_iq_i^2=0$，且各 $q_i^2>0$，线性曲率项的二次及对数发散抵消。令 $q_i^2=K_s^2(a,a+d,a+2d)$，$w=(1,-2,1)$，其中 $a,d>0$。此处 $a$ 是无量纲谱参数，不是规范连接。对应 $\xi=(0,1/2,0)$。

$$C(a,d)=\int_0^\infty e^{-ax}\frac{(1-e^{-dx})^2}{x^2}dx.$$

证明一：被积函数在 $x\to0$ 时趋向 $d^2$，在无穷远指数衰减；分部积分边界项消失，应用 Frullani 恒等式，得到

$$C(a,d)=a\ln a-2(a+d)\ln(a+d)+(a+2d)\ln(a+2d).$$

证明二：利用 $(1-e^{-dx})/x=\int_0^d e^{-tx}dt$，非负被积函数允许交换积分次序，得到另一种正积分表达式：

$$C(a,d)=\int_0^d\int_0^d\frac{dt\,du}{a+t+u}.$$

因此严格有

$$\frac{d^2}{a+2d}<C(a,d)<\frac{d^2}{a},\qquad G_{\rm ind}=\frac{12\pi}{\hbar K_s^2 C(a,d)}>0.$$

当 $a=d=1$ 时 $C=\ln(27/16)=0.5232481437645478\ldots$。该谱家族连续可调，不能从有限性独立推出 $a=d=1$。正的引力系数只是低能自旋 2 动能符号的必要条件之一，不能证明整个理论稳定或量子一致。

# 第五章　同时诱导电磁作用量的限制定理

带电场使用复标量；单个实标量不能携带通常的连续非零 U(1) 荷。其规范连接曲率为 $iQ_i\mathcal F$，热核场强项为 $-s^2 Q_i^2\mathcal F^2/12$。复标量行列式没有实标量的 1/2，故

$$Z_{\rm ind}=\frac1{48\pi^2}\sum_i Q_i^2 E_1(q_i^2/\Lambda^2),\qquad C_F=\frac{\hbar}4(Z_{\rm bare}+Z_{\rm ind}).$$

其中 $E_1(x)=\int_x^\infty e^{-t}dt/t$。当 $x\to0$，$E_1(x)=-\gamma_E-\ln x+O(x)$，因此

$$\frac{dZ_{\rm ind}}{d\ln\Lambda}\longrightarrow\frac{\sum Q_i^2}{24\pi^2}>0.$$

非零荷的普通正定自由复标量场无法通过改变荷的正负或 $\xi_i$ 抵消对数发散。这一结论不覆盖一般相互作用紫外完成、非阿贝尔规范贡献或完整重整化理论。若将原三个实场全部复化，其引力贡献也加倍。

进一步审计：实标量热核 $a_0=1$，所以普通正定标量的真空能四次发散不能由 $w_i$ 抵消；四维局域热核系数中 Weyl 张量平方的系数为每实标量 $1/120$，不依赖 $\xi_i$，忽略边界和全导数。三场仍有非零 Weyl 平方对数发散。完整量子引力还需要处理宇宙学常数、高阶曲率、反项和高圈贡献，不能宣称无截断的完整理论。带负范数的非物理自由度不是自动可接受的消除方式。

# 第六章　圆周几何、电荷量子化与 G—α 匹配

参考经典 Kaluza-Klein 约化 [4]。五维度规取 $ds_5^2=g_{\mu\nu}dx^\mu dx^\nu+R_I^2(d\theta+a_\mu dx^\mu)^2$，$\theta\sim\theta+2\pi$。局部变换 $\theta\mapsto\theta+\lambda(x)$ 要求 $a\mapsto a-d\lambda$。波函数 $e^{in\theta}$ 的周期性给出 $n\in\mathbb Z$，内部动量 $p_\theta=n\hbar$。这是整数规范荷的来源之一，而非标准模型全部电荷谱的证明。

在固定半径背景对五维 Einstein-Hilbert 作用量积分：

$$G=\frac{G_5}{2\pi R_I},\qquad S_4=\frac1{16\pi G}\int\sqrt{-g}\left(\mathcal R-\frac{R_I^2}4\mathcal F^2\right)d^4x.$$

因此树级匹配给出

$$\alpha=\frac{4G\hbar}{R_I^2}.$$

必须注意：上一章的四维标量诱导引力作用量和这里的五维几何作用量是两个不同模型。直接联立两式只是一种候选匹配，不能证明四维诱导引力会自动诱导同一五维度规内的电磁项。需要共同微观测度、场谱及约化后的完整有效作用量。

联立所得 $\alpha=48\pi/[C(a,d)(R_IK_s)^2]$。取原谱，若强行将 $R_I$ 识别为螺旋半径 $r$，则 $rK_s=\sin\chi\le1$，树级候选 $\alpha\ge288.193$；与弱电磁耦合不符，且已经超出弱耦合展开的可靠区域。此反例排除直接匹配，不是排除所有多尺度理论。

# 第七章　质量—电荷下限与真实粒子反例

五维自由标量在固定圆周背景中分解为 Fourier 模式。对于非负五维质量平方，

$$m_n^2=m_5^2+\frac{n^2\hbar^2}{R_I^2}\ge\frac{n^2\hbar^2}{R_I^2}.$$

结合树级圆周匹配得到

$$\alpha_G(m_n)=\frac{Gm_n^2}{\hbar}\ge\frac{n^2\alpha}{4}.$$

条件：同一固定背景、同一规范荷单位、非负五维质量平方、普通无扭曲圆周以及树级作用量。此处以 G 表示张量引力匹配常数；要与实测 G 比较还假定半径稳定且标量交换可忽略。

使用 CODATA 2022 反演 $R_I=3.78405\times10^{-34}$ m，单位荷 KK 模式最低质量约 $5.21470\times10^{17}$ GeV/$c^2$，约为电子质量的 $1.02049\times10^{21}$ 倍。电子 $\alpha_G=1.75181\times10^{-45}$；质子 $\alpha_G=5.90615\times10^{-39}$。单位荷模式的下限 $\alpha/4=0.00182434$，与电子耦合相差约 $10^{42}$ 倍。由此不能把电子直接识别为简单圆周的首个有荷模式。

这一反例不能排除全部高维理论。可进一步研究来自内部规范丛的荷、零模手征费米子、对称性保护的轻质量和不同的紧致空间，但每项必须给出明确的场和粒子谱，不能只换名称。五维纯度规的一个圆周平移仅给出 U(1)，不自动给出 SU(2)、SU(3) 和手征物质。

# 第八章　恢复半径动力学：稳定性与任意尺度

不能只在变分前把半径固定。令 $x=\ln(R_I/R_0)$，Einstein 标架 ansatz 为

$$ds_5^2=e^{-x}g_{\mu\nu}dx^\mu dx^\nu+R_0^2e^{2x}(d\theta+a)^2.$$

忽略边界项，四维作用量（$G_*=G_5/(2\pi R_0)$）为

$$S=\int\sqrt{-g}\left[\frac{\mathcal R-\frac32(\nabla x)^2}{16\pi G_*}-\frac{R_0^2e^{3x}}{64\pi G_*}\mathcal F^2-V(x)\right]d^4x.$$

导数变分：

$$\frac{3}{16\pi G_*}\Box x-\frac{3R_0^2e^{3x}}{64\pi G_*}\mathcal F^2-V'(x)=0.$$

若 $V=0$ 且 $\mathcal F^2=0$，所有常数 $x$ 都满足标量方程，半径没有选定值；若 $\mathcal F^2\ne0$，一般不能保持固定半径。树级耦合为 $\alpha(x)=4G_*\hbar/(R_0^2e^{3x})$。在 Jordan 标架，$G_J=G_*e^{-x}$ 为曲率项匹配值，$R_I=R_0e^x$，故 $\alpha=4G_J\hbar/R_I^2$。这里不将 $G_J$ 自动等同于含标量交换的测量值。

举一个稳定化反例而非预测：$V(x)=A(e^{-y}-e^{-2y})^2$，$y=x-x_0$，$A>0$ 具有作用量密度量纲。$V(x_0)=V'(x_0)=0$，$V''(x_0)=2A>0$。线性小振荡逆长度平方 $\mu_x^2=32\pi G_* A/3$。这在局部构成稳定真空，但 $x_0$ 是任意输入，远端还有趋零方向，不能宣称全局唯一真空或独立预测 α。需要从微观量子有效势独立计算 $V$。

# 第九章　协变低能理论和守恒检验

更一般地，在 Einstein 标架中选取无量纲内部标量 $\varphi^A$，正定内空间度规 $H_{AB}$：

$$\begin{aligned}S=\int d^4x\sqrt{-g}\bigg[&\frac{\mathcal R-2\Lambda_0-H_{AB}\nabla\varphi^A\nabla\varphi^B}{16\pi G_*}\\&-V(\varphi)-\frac{\hbar}4\sum_a Z_a(\varphi)\,\mathrm{tr}(\mathcal F_a^2)\bigg]+S_m[A^2(\varphi)g,\Psi,a].\end{aligned}$$

其中 $a$ 表示规范因子，$Z_a>0$、$A>0$，$\mathrm{tr}$ 的归一化必须明确；U(1) 情况无需迹。标量动能与规范动能正号条件只是必要条件；该有效理论不是微观螺旋的唯一结果。

对于单一标量 $\varphi$、$H=1$、单一 U(1) 且无显式物质源，变分给出

$$\Box\varphi=8\pi G_*\left[V'(\varphi)+\frac{\hbar}4 Z'(\varphi)\mathcal F^2\right],\qquad \nabla_\mu(Z\mathcal F^{\mu\nu})=0.$$

张量变分恢复 $G_{\mu\nu}+\Lambda_0 g_{\mu\nu}=8\pi G_* T_{\mu\nu}$。无荷源时电磁应力散度为 $-\hbar\mathcal F^2\nabla^\nu Z/4$；标量散度为其相反数，总和为零。加入物质时还要包含洛伦兹力及标量物质交换项；对全部场在壳，微分同胚不变性保证总协变守恒。不能把随位置变化的 G 直接代入固定 G 的 Einstein 方程而忽略新项。

若标量在平坦背景附近质量为 $\hbar\mu_\varphi$、$\beta_i=\partial_\varphi\ln A_i$，忽略非线性筛选，弱静态势有

$$U_{ij}(r)=-\frac{G_*m_im_j}{r}(1+2\beta_i\beta_j e^{-\mu_\varphi r}).$$

这里质量与长度用背景物理单位，取 $A(\varphi_0)=1$，标量归一化如上。故 $G_{\rm Cav}$ 一般不同于曲率项系数。实际力的修正还含 $(1+\mu_\varphi r)$。若不同组成的 $\beta_i$ 不同，会导致等效原理破坏。MICROSCOPE 对 Ti/Pt 的 Eötvös 参数测得 $[-1.5\pm2.3(\mathrm{stat})\pm1.5(\mathrm{syst})]\times10^{-15}$ [5]。模型需计算真实材料的标量荷，不能简单把实验限值直接套到任何未知耦合上。

# 第十章　四力统一：规范群、荷谱和能标跑动

标准模型的局部李代数为 $su(3)\oplus su(2)\oplus u(1)$，全局群可能有中心离散商。只用两个实标量 $K_s,\chi$ 不能直接生成全部 12 个规范场的独立内部结构。内部对称群、手征费米子表示、异常消除、Higgs 机制、CKM/PMNS 及强作用禁闭都需要独立动力学。

一个已知结构路线是 SU(5) 等大统一群 [6]，但引力和量子紫外完成仍不自动包含。对三代标准模型和一个 Higgs 双重态，采用 GUT 归一化 $g_1^2=(5/3)g_Y^2$。一圈系数 $b=(41/10,-19/6,-7)$。令 $\alpha_i=g_i^2/(4\pi)$：

$$\alpha_i^{-1}(\mu)=\alpha_i^{-1}(M_Z)-\frac{b_i}{2\pi}\ln\frac{\mu}{M_Z}.$$

$$\alpha_1^{-1}=\frac35\cos^2\theta_W\,\alpha_{em}^{-1},\quad \alpha_2^{-1}=\sin^2\theta_W\,\alpha_{em}^{-1}.$$

采用示例圆整输入 $M_Z=91.1876$ GeV，$\alpha_{em}^{-1}=127.95$，$\sin^2\theta_W=0.23122$，$\alpha_3=0.118$。忽略阈值、高圈修正与新粒子，计算得到：

| 会合耦合 | 能标 / GeV | 第三耦合倒数差 |
|:--|--:|--:|
| 1 和 2 | $1.031\times10^{13}$ | $-5.583$ |
| 1 和 3 | $2.429\times10^{14}$ | $+3.655$ |
| 2 和 3 | $9.707\times10^{16}$ | $-10.583$ |

在这组近似下三条直线并不在同一点相交。它不是对所有大统一模型的反证，而是指出必须给出新谱及阈值匹配。完整标准模型预测需要精确重整化方案及多圈计算。代码输出 181 行跑动样本 CSV，便于复核和绘图。

低能 QED 单个 Dirac 单位荷场的一圈方程 $d\alpha/d\ln\mu=2\alpha^2/(3\pi)$。若定义 $\chi(\mu)=\arctan(2\pi\alpha(\mu))$，链式法则给出 $d\chi/d\ln\mu=\sin^2\chi/(3\pi^2)$。这只是重参数化，不是几何独立预测。实际能标依赖需要粒子阈值及强弱作用的匹配。

# 第十一章　不可辨识性与独立预测协议

给定低能对称性，有限反项 $\delta C_R\mathcal R-\delta C_F\mathcal F^2$ 都允许。二者不受低能对称性约束而彼此固定。对正的匹配系数取对数，$\partial(\ln G,\ln\alpha)/\partial(\ln C_R,\ln C_F)=-I_2$，秩为2。说明两种响应是独立参数方向，不是证明自然界不存在更深层关系。若紫外动力学提供额外对称性或边界条件，才可能消除自由参数。

本轮选择一组模型谱和另一套几何约化，仅能计算条件关系。取实测 G、α 反演 $K_s,R_I$，恰好使用两个观测约束两个未知数。把反演结果代回原式不是新的预测。更不能用实测 G 定义普朗克长度后再宣称从该长度独立求出了 G。

独立预测协议：先固定微观场、作用量、谱和无量纲参数；再独立获得至少一个可测有量纲尺度，或预测 G 与独立质量尺度的无量纲组合；规定重整化方案、低能匹配和不确定度；在未使用 G、α 作为拟合输入的条件下生成预测；最后盲比对 CODATA。SI 的 h、e、c 是定义值，真正有物理内容的是无量纲比例及可操作测量结果。

# 第十二章　70 位精算、结果和验收

运行 `python code/verify.py`，依赖 mpmath 1.3.0（见 requirements.txt）。使用 70 位十进制工作精度，但实验输入只有其给定有效数字，不能宣称实测精度达到 70 位。106 项断言全部通过，旧卷 68 项断言也重新运行通过。数值断言不是 174 次独立实验，也不是同行评议。初次运行一个谱矩断言因要求浮点严格等于零而失败；改为相对谱尺度的 $10^{-65}$ 容差后全部通过。这是测试修复，不改变解析定理。原始报告和新报告分别保存。

| 量（依赖实测值的反演除外） | 数值 |
|:--|:--|
| $C_s=\ln(27/16)$ | 0.5232481437645478 |
| $L_s$ / m | $1.90414\times10^{-36}$ |
| $K_s$ / m$^{-1}$ | $5.25172\times10^{35}$ |
| $f$ / Hz | $2.50578\times10^{43}$ |
| $\hbar cK_s$ / GeV | $1.03631\times10^{20}$ |
| $R_I$ / m | $3.78405\times10^{-34}$ |
| $R_I/L_s$ | 198.727991 |
| $\alpha_G(e)$ | $1.75181\times10^{-45}$ |
| 简单 KK 单位荷质量下限 / GeV/$c^2$ | $5.21470\times10^{17}$ |

恢复 SI 关系：$\ell_P^2=\hbar G/c^3$；$G=12\pi c^3 L_s^2/(\hbar C_s)$；$G=6c^5/(hf^2C_s)$；$\alpha=4G\hbar/(c^3R_I^2)$。这里的 $f$ 是内部候选频率而非已观测频率。所有反演数值均依赖模型假设，数位仅作可复核计算参考。

# 第十三章　实验与研究门槛

P0：先排除与已知物理冲突的自由光螺旋、普适荷质比、三物理场永远正交和无动力学的可变 G。恢复标准 Maxwell 方程和低能 GR 并检验局部因果、正能量和初值问题。

P1：完成微观模型。若采用诱导引力，应同时处理真空能、线性曲率、高阶曲率、规范动能、量子测度和有限反项；若采用紧致化，应计算半径有效势、实际带电轻零模和手征异常。两种路线合并前须建立共同微观作用量，不允许把不相关匹配公式相乘后当作证明。

P2：完成规范群与粒子谱。给出费米子表示、异常多项式、Higgs/Yukawa 动力学、强弱耦合跑动与粒子质量。要求至少一个新观测量可在已有参数确定之后独立预测。禁止事后选择数据使其看起来接近实测值。

P3：实验验证。用材料荷和标量质量预测等效原理信号，用钟比较及散射检验可变 α 或内部结构，用轨道与引力测量检验第五力、用电磁应力能量检验 GR 极限。既往 ROOT 的 Yukawa 候选参数必须重新拟合真实数据及其协方差，不得沿用为已发现第五力。没有下载 GOCE/GRACE、原子钟或散射原始数据，本卷仅完成数值与理论审计。

验收规则：维度、对称性和解析证明审计通过；独立代码复现通过；预注册预测与实验统计检验通过；同行独立复核。只有四层证据全部完成才可主张理论突破。当前前两层仅对指定子问题完成。

# 第十四章　公式总表与最终结论

几何（常曲率螺旋）：$K_s^2=\kappa_I^2+\tau_I^2$，$\omega_I=K_s$，$f_I=K_s/(2\pi)$。物理映射 $\alpha\overset{?}{=}\kappa_I/(2\pi\tau_I)$、$E\overset{?}{=}\hbar K_s$ 仍待独立建立。

有限标量模型：$G_{\rm ind}=12\pi/[\hbar K_s^2C(a,d)]$。圆周树级：$\alpha=4G\hbar/R_I^2$。候选联合：$\alpha=48\pi/[C(a,d)(K_sR_I)^2]$，不能认作已推导的共同微观理论。

真正的本源任务是计算同一微观有效作用量的 $C_R,C_F$ 和其他规范响应及物质动力学。所有额外假设、未完成事项、实验缺口均应持续保留。本轮不宣布物理大统一已经解决。

# 参考文献与数据来源

[1] NIST CODATA 2022 推荐物理常数数据库。<https://physics.nist.gov/cuu/Constants/>；公开评述 <https://arxiv.org/abs/2409.03787>。用于参考输入，不是本项目实验数据。

[2] D. V. Vassilevich, Heat kernel expansion: user's manual, Phys. Rept. 388 (2003), 279–360. <https://arxiv.org/abs/hep-th/0306138>。

[3] M. Visser, Sakharov's induced gravity: a modern perspective. <https://arxiv.org/abs/gr-qc/0204062>。

[4] J. M. Overduin and P. S. Wesson, Kaluza-Klein Gravity. <https://arxiv.org/abs/gr-qc/9805018>。

[5] MICROSCOPE Collaboration, Final Results of the Test of the Equivalence Principle, Phys. Rev. Lett. 129, 121102 (2022). <https://doi.org/10.1103/PhysRevLett.129.121102>。

[6] Particle Data Group, Grand Unified Theories, 2024 review. <https://pdg.lbl.gov/2024/reviews/rpp2024-rev-guts.pdf>。本卷跑动数值为示例圆整输入，非最新全球拟合。

[7] ROOT 第一卷及本项目此前对话中的 G、α 候选模型。第一卷随包归档；本卷重新推导并标注适用条件。

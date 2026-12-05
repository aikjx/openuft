---
title: "引力与规范相互作用的协变方程、统一障碍及联合观测判据"
subtitle: "openuft · ROOT 综合研究论文"
author: "openuft 项目"
date: "2026-12-04"
lang: zh-CN
---

## 摘要

本文以保留 $\hbar$ 和 $G$ 的 $c=1$ 单位制连接 openuft 的 UFE-1、ROOT 的螺旋运动学、引力候选及带电约化模型。我们给出爱因斯坦–杨–米尔斯–手征物质作用量的变分、标准模型电弱质量矩阵和单代反常消去条件，并证明在指定直和规范代数内各简单因子的动力学归一可独立选取。对“变化电磁场是否产生引力”给出精确的 Einstein–Maxwell 平面波解，直接计算其横向潮汐。对 V119 的地球短程增强基准导出两种作用程反演及正权重多指数判据。对 R19 的约化能量证明固定其余参数时，临界半径随质量参数严格下降而临界电荷严格上升，达到已知上界的渐近极限。数值检验为符号代数与 70 位工作精度下的模型计算。附录给出检验该地球候选所需的联合拟合。已知理论有共同低能作用量，四力是否由单一微观动力学推出仍是开放问题。

**关键词**　Einstein–Maxwell；Yang–Mills；手征反常；Yukawa 势；谱矩；带电约化模型

## 1. 定义、单位与主方程

取度规符号 $(-,+,+,+)$，取 $R^\rho{}_{\sigma\mu\nu}=\partial_\mu\Gamma^\rho_{\nu\sigma}-\partial_\nu\Gamma^\rho_{\mu\sigma}+\cdots$。在 $c=1$ 下，$[x]=L$、$[\hbar]=ML$、$[G]=L/M$、$[\Lambda]=L^{-2}$。便于复算，把规范联络 $\mathcal A$ 写为逆长度，$\mathcal F=d\mathcal A+\mathcal A\wedge\mathcal A$ 写为 $L^{-2}$。规范生成元用紧致代数上的正内积，且用实分量 $\mathcal F^a$，费米子与 Higgs 的长度维数分别为 $L^{-3/2}$ 和 $L^{-1}$。带衰减长度的质量 $m=\hbar/\ell$。

无挠基准的作用量为

$$
S[e,\mathcal A,H,\psi]=\int d^4x\sqrt{-g}\left[
\frac{R-2\Lambda}{16\pi G}
-\hbar\sum_i\frac{\mathcal F^a_{i,\mu\nu}\mathcal F_i^{a,\mu\nu}}{4g_i^2}
+\hbar\mathcal L_\mathrm{m}(e,\mathcal A,H,\psi)\right]+S_{\partial}.
$$

这里 $i=3,2,Y$，$\mathcal L_\mathrm{m}$ 是以长度计量的手征标准模型物质拉氏量。它包含 $-(D_\mu H)^\dagger D^\mu H-V(H)$、各 Weyl 场的实对称化动能和允许的 Yukawa 项。Dirichlet 度规边界可用 Gibbons–Hawking–York 项，其余变分取紧支撑。共同方程是 $\delta S=0$，给出度规、三个规范场、Higgs 和手征物质的各自方程。扩展到一阶 UFE-1 时额外变分 $\omega$，默认 Einstein–Cartan 挠率由自旋流代数决定。曲线在三维中的 Frenet 挠率与此处联络挠率是不同数学对象。

### 1.1 变分与守恒

度规变分使用 $\delta\sqrt{-g}=-\sqrt{-g}\,g_{\mu\nu}\delta g^{\mu\nu}/2$ 与 $\delta R=R_{\mu\nu}\delta g^{\mu\nu}+\nabla_\mu v^\mu$。由此得到

$$
G_{\mu\nu}+\Lambda g_{\mu\nu}=8\pi G\,T_{\mu\nu},\qquad
T_{\mu\nu}=-\frac{2}{\sqrt{-g}}\frac{\delta S_{\text{非引力}}}{\delta g^{\mu\nu}}.
$$

$\delta\mathcal F_{\mu\nu}=D_\mu\delta\mathcal A_\nu-D_\nu\delta\mathcal A_\mu$。反对称性给出变分系数 $-\hbar g_i^{-2}\langle\mathcal F^{\mu\nu},D_\mu\delta\mathcal A_\nu\rangle$。分部积分后，定义物质作用量对 $\mathcal A_{i,\nu}$ 的变分为 $\hbar\sqrt{-g}\,j_i^\nu$，得到

$$
D_\mu(g_i^{-2}\mathcal F_i^{\mu\nu})=-j_i^\nu,\qquad D_{[\rho}\mathcal F_{i,\mu\nu]}=0.
$$

Higgs 变分给出 $D_\mu D^\mu H-\partial_{H^\dagger}V+\partial_{H^\dagger}\mathcal L_\mathrm{Yuk}=0$。独立变分各手征反旋量，得到 $i\bar\sigma^\mu D_\mu\psi+\delta\mathcal L_\mathrm{Yuk}/\delta\bar\psi=0$，其中各手征场采用相应的局域自旋表示。量纲为 $[T]=M/L^3$，所以 $[GT]=L^{-2}$。Bianchi 恒等式及微分同胚不变性给出壳上 $\nabla_\mu T^{\mu\nu}=0$。在 Abelian 扇区，$\nabla_\mu T_\mathrm{EM}^{\mu}{}_\nu=-\hbar \mathcal F_{\nu\alpha}j^\alpha$（$g_Y$ 已纳入定义的电磁归一），与荷电物质的力密度相抵。一般背景上的守恒首先是局域协变守恒；全局守恒荷另需 Killing 对称或适当无穷远结构。

### 1.2 四种相互作用的可复算极限

在弱静场与非相对论源下，取 $g_{00}=-(1+2\Phi)$、$g_{ij}=(1-2\Phi)\delta_{ij}$。忽略背景与更高阶后 $G_{00}\simeq 2\nabla^2\Phi$，所以 $\nabla^2\Phi=4\pi G\rho$、$\mathbf a=-\nabla\Phi$。一般电磁测试体的受力来自 $S_p=-m\int ds+\hbar q\int a$，即 $m u^\nu\nabla_\nu u^\mu=\hbar q f^\mu{}_\nu u^\nu$。局域惯性系的空间部分给出电、磁两项。电场与磁场是同一 $f$ 的观察者分解。静止带电球体的外部可同时有径向电场和径向引力，构成普适三场垂直的直接反例。热能、核结合能和场能都通过总应力张量进入引力。在静止、弱引力的孤立样品比较中，若系统保留新增能量 $\Delta E$，其惯性质量改变量为 $\Delta E$，恢复 SI 为 $\Delta E/c^2$。比较真实设备时，约束物和辐射也计入系统账。

将规范场改写为正则动能归一并令 $H=(0,v/\sqrt 2)^T$，来自 $|D H|^2$ 的中性质量矩阵为

$$
M^2_\mathrm{inverse\ length}=\frac{v^2}{4}
\begin{pmatrix}g_2^2&-g_2g_Y\\-g_2g_Y&g_Y^2\end{pmatrix}.
$$

其零模方向为 $(g_Y,g_2)$，即光子。正模方向为 $(g_2,-g_Y)$，即 $Z$，质量为 $\hbar v\sqrt{g_2^2+g_Y^2}/2$。带电 $W$ 的质量为 $\hbar g_2v/2$，对应静态传播子的指数力程 $\hbar/m_W$。有色规范玻色子来自 $SU(3)$ 曲率项，色电荷与胶子自相互作用由同一协变导数决定。重夸克短距单重态势的领先项为 $-C_F\hbar\alpha_s(1/r)/r$，$C_F=4/3$。长距禁闭与复合核力必须通过 QCD 非微扰计算及低能有效理论处理，不能由短距势延拓得到。

对全左手单代 $(Q,u^c,d^c,L,e^c)$，超荷为 $(1/6,-2/3,1/3,-1/2,1)$，多重度为 $(6,3,3,2,1)$。色三次反常是 $2-1-1=0$；混合色与弱反常分别含 $2Y_Q+Y_{u^c}+Y_{d^c}=0$ 与 $3Y_Q+Y_L=0$；Abelian 三次及混合引力反常分别是 $\sum n_iY_i^3=0$ 和 $\sum n_iY_i=0$。四个左手弱双态满足通常自旋流形上的 $SU(2)$ Witten 偶数判据。此计算只检验指定表示的常用四维反常条件。复制任何完整单代仍通过这些测试，故它们无法选择三代。

## 2. 统一方程的有限结论

**命题 1（直和相互作用的独立归一）。** 在 $\mathfrak g=\mathfrak{su}(3)\oplus\mathfrak{su}(2)\oplus\mathfrak u(1)$ 上，对称不变双线性形式在因子间无交叉项。任取 $X,Y$ 于同一简单因子、$Z$ 于另一因子，$B([X,Y],Z)=B(X,[Y,Z])=0$。简单因子由其交换子张成，且各自的不变形式是 Killing 形式的标量倍数。单一 $\mathfrak u(1)$ 仍有独立系数。故在采用该直和并固定观测电荷约定后，三个规范动力学系数由对称性分别允许。引力 Einstein–Hilbert 项及其系数 $G^{-1}$ 也独立地满足同一组对称性。将四个自由系数写入一个积分号，无法从方程推出它们的数值关系。该证明仅针对所述代数、作用量阶数和对称性，真实的较大群、额外维度或选谱动力学有各自待证条件。

只用 $c$ 与 $\hbar$ 时，$c=1$ 后 $[\hbar^p]=M^pL^p$，无法等于 $[G]=M^{-1}L$。若独立构造长度 $\ell_*$，量纲允许 $G=\gamma\ell_*^2/\hbar$，但还必须给出 $\gamma$ 与 $\ell_*$ 的动力学，并证明两者未通过 $G$ 回代。$\alpha$ 是无量纲量，但量纲分析本身也无法确定它；低能 $\alpha$ 还需给出定义、尺度和阈值匹配。

螺旋 $\mathbf r(t)=(R\cos\omega t,R\sin\omega t,pt)$ 在 $R^2\omega^2+p^2=1$ 时有 $\kappa=R\omega^2$、$\tau=p\omega$。推导来自速度、加速度和三重积，得到 $\kappa^2+\tau^2=\omega^2$。沿轴 boost 取 $\beta=p$ 会令轴速归零，并让非退化螺旋成为圆，所以三维 $\kappa/\tau$ 不能直接等于观察者无关常数。四维曲线 $X^\mu=(t,\mathbf r(t))$ 的切向量是零矢，但其导数的平方为 $R^2\omega^4>0$，不能通过重参数化变成平直真空中的零测地线。本征角动量的量子单位或联络的全纯性需要独立动力学及观测对应。

### 2.1 从投影几何到可检验的规范动力学

R11–R18 提供了一组递进的构造和反例。全标架 $U$ 的联络 $A=U^{-1}dU$ 满足 $dA+A\wedge A=0$。投影到子丛之后，Berry 曲率可以非零。但若 $F$ 是从单一 $\mathbb{CP}^1$ 拉回的二形式，则 $F\wedge F=0$，因为二维目标空间上四形式恒零。一般 Maxwell 场允许 $F\wedge F\ne0$。双球面 $\mathbb{CP}^1\times\mathbb{CP}^1$ 有 $F=F_1+F_2$，此时 $F\wedge F=2F_1\wedge F_2$，在非退化二形式的局部获得更多表达自由度，仍须另证全局动力学。

静态拓扑能的另一道限制来自抵消。若四阶项只依赖 $|F_1+F_2|^2$，取两个球面映射互为反向，则 $F_2=-F_1$，两个 Hopf 荷可以同时非零。固定拓扑地缩放 $n_a(\mathbf x)\mapsto n_a(\mathbf x/R)$，剩余二阶能量与 $R$ 成正比，令 $R\to0^+$ 便给出零能量下确界。这排除了该扇区的普适正下界。若另含独立 Maxwell 曲率 $f$ 和常系数混合 $Zf^2+2f\,b^T F+F^T C F$，完成平方得到

$$
Z(f+b^T F/Z)^2+F^T(C-bb^T/Z)F .
$$

在 $Z>0$ 时，独立场消去后的二次型由 Schur 补控制。最小特征值严格正才给出相对于全部内部曲率分量的统一强制下界。光滑、单端 $\mathbb R^3$、全局 lift、无源且无内边界时，移位后 Maxwell 位移闭合，Gauss 定律给无穷远总源荷为零。该结论允许在后续引入独立的荷电动态相位，正是 R18–R19 球形电容所用的假设。

另外，在平直真空中，无源自由 Maxwell 场若有有限能量、有限二阶能量矩且积分分部的边界项消失，守恒与无迹性给
$$
\frac{d^2}{dt^2}\int_{\mathbb R^3}|\mathbf x|^2T^{00}\,d^3x
=2\int_{\mathbb R^3}\sum_i T^{ii}\,d^3x=2E .
$$
故非零能量的此类自由场不可能永久保持有限且有界的二阶矩。这个 R15 条件结论给出采用非线性、自洽引力或额外物质自由度的动机。R12–R14 的诱导光子、紧致化及通量约化提供具体模型入口，仍需决定电荷、手征谱、稳定真空和独立耦合。逐卷来源见[历史链索引](../../90_历史归档/来源语料_ROOT_R11-R18_20261204/README.md)。

## 3. 变化电磁场的精确引力解

对 Einstein–Maxwell、$\Lambda=0$，采用 Brinkmann 度规以及在 $u$ 上任意光滑的两个电磁分量

$$
ds^2=-2\,du\,dv+dx^2+dy^2+H(u,x,y)du^2,\qquad
f=du\wedge\big(E_1(u)dx+E_2(u)dy\big).
$$

逆度规满足 $g^{uu}=0$、$g^{uv}=-1$、$g^{vv}=-H$、$\sqrt{-g}=1$。$df=0$。升指标后仅有 $vi$ 分量及其反对称项，散度为零。尽管 $f_{\mu\nu}f^{\mu\nu}=0$，$\hbar f_{u\alpha}f_u{}^\alpha=\hbar(E_1^2+E_2^2)$。直接计算 Christoffel 得 $R_{uiuj}=-\partial_i\partial_j H/2$、$R_{uu}=-\Delta_\perp H/2$、$R=0$。因此

$$
\Delta_\perp H=-16\pi G\hbar(E_1^2+E_2^2),\qquad
H=-4\pi G\hbar(E_1^2+E_2^2)(x^2+y^2)+H_\mathrm{hom},\quad \Delta_\perp H_\mathrm{hom}=0 .
$$

即使 $E_i$ 不是常数，电磁能流也可产生真实曲率。测地偏离读出 $R_{uiuj}$，比单看 Ricci 标量更有判别力。这里的无限横向平面波是精确示例。有限实验装置需换用有限源、边界与探测器的响应模型。Einstein–Maxwell 作用量没有用某个额外的 $\partial_t\mathbf E$ 项替代标准应力源。V162–V163 的非线性电动力学将 $L(X,Y)$ 的斜率、传播特征锥和稳定性作为额外条件，不能把这些模型的有效传播性质直接赋给真空 Maxwell 理论。

V163 的单不变量纯磁分支用拉氏量 $-\hbar h(F)$，其中 $F=f^2/4=Q_m^2/(2r^4)$。度规变分给出 $\rho=\hbar h$、$p_r=-\rho$、$p_t=\hbar(2Fh_F-h)$，纯磁应力守恒可由 $p_r'+2(p_r-p_t)/r=0$ 直接验证。横向小波一个偏振为 $v^2=1$，另一个为 $v^2=1+2Fh_{FF}/h_F$。对高场区若 $h_F>0$ 且第二个速度平方非负，则 $(\sqrt F h_F)'\ge0$，积分得
$$
h(F)\ge h(F_0)+2\sqrt{F_0}h_F(F_0)(\sqrt F-\sqrt{F_0}) .
$$
因此该纯磁分支不能同时实现有限中心能量密度及上述高场传播条件。若 $h\propto F^p$ 且导数具有对应幂律渐近，质量中心积分收敛需要 $p<3/4$，非负的速度平方极限需要 $p\ge1/2$。$p=1/2$ 的边界强度需由次领先项判断。这些约束只涉及当前纯磁、单不变量及指定扰动方向。

### 3.1 同一度规容许不同电磁偏振

**命题（无源零型平面波的偏振不可辨识性）。** 固定同一 Brinkmann 坐标、$H_\mathrm{hom}$ 和光滑强度 $I(u)>0$。在式中的横向均匀波族内，所有产生该强度的场可局部写成
$$
f_\theta=\sqrt{I(u)}\,du\wedge
   [\cos\theta(u)\,dx+\sin\theta(u)\,dy],
$$
其中 $\theta$ 是任意光滑函数。每个 $f_\theta$ 满足 $df_\theta=0$，因为系数只依赖 $u$。升指标后 $f_\theta^{vi}=-f_{\theta,ui}$，散度中的非零候选只沿 $v,x,y$ 求导，因此 $\nabla_\mu f_\theta^{\mu\nu}=0$。任意光滑非零二维场幅向量局部都有极坐标表示，反过来给出此波族内的全部解。在强度为零的点，应直接使用光滑的分量函数 $E_1,E_2$。

选定横向平行传播标架，令 $\theta=0$ 或 $\theta=\omega u$，其中 $\omega\ne0$。两者分别给出固定和旋转偏振，均具有 $T_{uu}=\hbar I$。它们共享同一个 $H$，故全部曲率及由此度规得到的中性试探粒子测地偏离相同。两场的场强二形式不同，$A\mapsto A+d\lambda$ 保持场强，无法联系这两个场。一个瞬时横向速度为零、$U^u\ne0$ 的理想带电探针可由横向 Lorentz 四力 $q_\mathrm{p} f^i{}_u U^u$ 区分它们，其中 $q_\mathrm{p}$ 按本节规范场归一化定义。在相同 $I$ 的对照中，调整 $\omega$ 不会出现在引力源中。$[\omega]=L^{-1}$，$[I]=L^{-4}$，$[G\hbar I]=L^{-2}$。

这一结论约束仅用度规或其曲率重建电磁场的 ROOT 路线。至少在该无源零型波族内，恢复偏振需要额外的数据或自由度。证明适用于经典 Einstein–Maxwell 的精确理想波，实验室有限波束和修改后的电磁作用量需要独立建模。参见 [H. S. Reall 的广义相对论讲义 §5.3](https://www.damtp.cam.ac.uk/user/hsr1000/part3_gr_lectures_2017.pdf)。

### 3.2 同一度规下的电磁对偶分类

采用 $c=1$、号差 $(-+++)$，保留独立的 $\hbar,G$。在定向的四维 Lorentz 时空中，比较同一度规、相同 $G,\hbar,\Lambda$ 下的光滑、处处非零的经典无源 Maxwell 场。假定 Maxwell 场是唯一的应力源，结论适用于场型与扭转性质固定的局部区域。

**同一应力只允许对偶旋转。** 在同一个正交标架中，取 $E_i=f_{i0}$、$B_i=\epsilon_{ijk}f_{jk}/2$，令 $z=\mathbf E+i\mathbf B$、$U=T_{00}/\hbar$、$S_i=-T_{0i}/\hbar$。Maxwell 应力及能流重建 Hermitian 矩阵
$$
(zz^\dagger)_{ij}=U\delta_{ij}-T_{ij}/\hbar-i\epsilon_{ijk}S_k .
$$
该矩阵的像空间是 $z$ 张成的复直线，迹固定其范数，故同一应力的两个场局部只差一个模为 1 的相位。写作 $\mathcal F'=e^{i\theta}\mathcal F$，其中 $\mathcal F=f+i\star f$，$\star^2=-1$。同一度规通过爱因斯坦方程固定 $T$。反过来，保持该应力且满足无源 Maxwell 方程的候选仍与原度规构成解。

**Maxwell 方程限制相位变化。** 从 $d\mathcal F=0$ 得
$$
d\mathcal F'=i e^{i\theta}d\theta\wedge\mathcal F,\qquad
d\mathcal F'=0 \iff d\theta\wedge f=d\theta\wedge\star f=0.
$$
若 $a=d\theta\ne0$，以 $a$ 为首元素选取余标架，两条楔积条件分别给出 $f=a\wedge b$、$\star f=a\wedge c$。于是 $f\wedge f=f\wedge\star f=0$，两个 Lorentz 不变量均为零。因此非零型场只允许常数角。零型场可写成 $f=k\wedge e$、$\star f=k\wedge b$，$k$ 是共同的零余向量，$e,b$ 是独立横向余向量。两条楔积条件的公共核为 $\operatorname{span}(k)$，故 $d\theta=\lambda k$。取外导数并与 $k$ 楔积，得到 $\lambda k\wedge dk=0$。

| 区域 | 允许的局部对偶角 |
|---|---|
| 非零型连通区域 | 常数 $\theta_0$ |
| 零型且处处 $k\wedge dk\ne0$ 的连通区域 | 常数 $\theta_0$ |
| 零型且 $k\wedge dk=0$ 的局部区域 | 任意光滑 $\theta=\Theta(u)$，其中 $k=N\,du$ |

最后一行由 Frobenius 定理给出，$d\Theta(u)\wedge\mathcal F=0$ 验证充分性。跨场型、扭转过渡区及全局拓扑需要另行处理。扭转的零或非零在 $k$ 的非零重标度下保持。$\theta$ 无量纲，长度坐标 $u$ 下 $[\Theta']=L^{-1}$。无源 Maxwell 方程保证应力守恒，且候选场应力逐点相同。§3.1 对应 $k=du$。

这个分类从已知一个解出发。任意度规是否支持零型电真空还需要几何可积条件。零型分类与 [Torre，§§3–4](https://arxiv.org/abs/1308.2323) 一致。对 ROOT，仅用度规恢复电磁场的方案必须处理这项自由度。已知参考解时，常数角可用一次相位标定固定。无扭转区的单次标定只固定一个 $u$ 叶面，需覆盖不同叶面的数据才能局部选定一个场。四力共同微观动力学和耦合常数的独立推导仍开放。

## 4. V119 近地候选与两种作用程估计

选择地球外的球对称弱场有效势。固定 $r_s$ 为地球参考半径，$GM$ 为基准引力参数，$\epsilon_0>0$ 为表面额外加速度比。假设同一势进入慢体轨道与静钟频移，

$$
\delta\Phi(r)=-\frac{C e^{-(r-r_s)/\ell}}r,\quad C=\frac{GM\,\epsilon_0}{1+r_s/\ell},\qquad
A(r)=\delta\Phi'(r)=\frac{C e^{-(r-r_s)/\ell}}{r^2}(1+r/\ell)>0 .
$$

由 $V_\mathrm{eff}=\Phi+j^2/(2r^2)$，其中 $j$ 是单位质量的角动量，可得 $\Omega_\phi^2=\Phi'/r$ 和 $\Omega_r^2=\Phi''+3\Phi'/r$。每径向周期的近圆异常进动为 $2\pi(\Omega_\phi/\Omega_r-1)$。静钟分数频移的附加部分是 $\delta\Phi(r_2)-\delta\Phi(r_1)$，在 SI 下除以 $c^2$。轨道钟需扣除运动学频移并使用对应时标。

**命题 2（单作用程交叉关系）。** 对上述势，去除同一基线后的加速度、其径向导数及势满足

$$
\frac{A}{-\delta\Phi}-\frac1r=\frac1\ell,\qquad
-\frac{A'+2A/r}{A}=\frac{r}{\ell(\ell+r)},\qquad
\delta\Omega_r^2-\delta\Omega_\phi^2=-\frac{A r}{\ell(\ell+r)} .
$$

第一式由求导得到，第二式由 $\log A$ 求导，第三式代入近圆轨道表达式。第二式令左边为 $K>0$，由 $\ell^2+r\ell-r/K=0$ 得唯一正根。它只用相同半径的异常力与梯度，消除共同振幅。第一式需在 $\delta\Phi(\infty)=0$ 前提下绝对定势，观测若只提供钟差则直接拟合势差或联立多个半径，避免把任意常数当成信号。

**命题 3（正幅混合的作用程识别）。** 设归一势 $P(r)=-r\delta\Phi(r)$ 是有限个不同正逆程 $\lambda_i$ 和正权重 $w_i$ 的和 $\sum_i w_i e^{-\lambda_i(r-r_s)}$。则

$$
(\log P)''=\langle\lambda^2\rangle_r-\langle\lambda\rangle_r^2\ge0.
$$

其等号等价于单一作用程。若 $r_n=r_0+n\Delta r$，令 $p_i=w_i e^{-\lambda_i(r_0-r_s)}$、$z_i=e^{-\lambda_i\Delta r}$，展开得

$$
P_nP_{n+2}-P_{n+1}^2
=\sum_{i<j}p_i p_j(z_i-z_j)^2(z_i z_j)^n .
$$

若同一读数量中还混有常数 $GM$ 偏移，可在**绝对势零点已固定**时先对 $P_n$ 作一阶前向差 $D_n=P_n-P_{n+1}$。此操作可去掉常数并保留正性，权重替换为 $p_i(1-z_i)$，四个高度即可构造同类子式。若原量是力的耦合系数，它含额外的 $1+r/\ell$ 因子；其原始 $H_n$ 的符号和比值与此处势形状子式不同。负幅混合、系统误差和有限噪声均可破坏正性判据，必须用相应的替代模型及完整协方差校验。

使用 $r_s=6371\,\mathrm{km}$、$\ell=124.6\,\mathrm{km}$、$\epsilon_0=0.0059544049$、$GM=3.986004418\times10^{14}\,\mathrm{m^3\,s^{-2}}$，400 km 的附加加速度为约 $2.21727\times10^{-3}\,\mathrm{m/s^2}$，近圆附加进动约 $4.31819\times10^{-2}\,\mathrm{rad}$ 每径向周期，地表至该高度静钟附加频移约 $7.64924\times10^{-14}$。这些量同时继承同一组输入，表述为待检验模型信号。$m_\phi=\hbar/\ell$ 是同一作用程的质量重述。

地球外的三维势 Hessian 还提供不依赖球对称牛顿多极项的检验。在理想 Newton 真空中，所有经典质量多极项的 Laplace 算子都为零。单 Yukawa 项满足 $\nabla^2\delta\Phi=\delta\Phi/\ell^2$，其值等于 $A'+2A/r$。在三个方向的梯度都独立可测时，可直接形成迹读数。真实数据要扣除非引力、在轨姿态和可计算的相对论项，且不得预先把张量迹强制为零。本文也用 Binet 方程以双精度独立积分近圆轨道，验证径向小振动公式的进动符号和量级。

## 5. R19 带电约化模型的阈值单调性

R19 在 $a,b,Z,\rho,\mu>0$ 的参数域构造球形约化能量。令 $k=\sqrt{\rho/Z}$、$x=kR$、$C(R)=4\pi Z(R-\tanh(kR)/k)$，$d=2\pi\rho\mu^2/3$，有

$$
W_N(R)=aR+b/R+dR^3+\frac{N^2}{2C(R)},\qquad \omega=N/C(R).
$$

采用该模型自己的缩放，若 $[W]$ 取能量维数且 $\omega$ 以 $L^{-1}$ 计，则 $[N]=[W]L$，$[C]=[W]L^2$，$[Z]=[W]L$，$[\rho]=[W]/L$。若使用 $W/\hbar$ 作数值能量，则 $N$ 对应无量纲的约化荷。物理粒子电荷需要另给正规化与微观场内容。

$C'=4\pi Z\tanh^2x$。$2(C')^2-CC''$ 的符号与 $2\tanh x(\tanh x-x\,\mathrm{sech}^2 x)$ 相同。括号在原点为零，导数为 $2x\,\mathrm{sech}^2x\,\tanh x>0$。故 $W_N''>0$ 且两端 $W_N$ 发散，驻点唯一。若 $R=R(N)$，则

$$
\frac{d\omega}{dN}=\frac{1}{C}
\left(1-\frac{N^2(C')^2}{C^3 W_N''}\right).
$$

此式本身不保证正号，后续证明只使用阈值条件。对频率阈值，只需在给定 $R$ 每次代入 $\omega=\mu$。得到

$$
F_\mu(R)=a-b/R^2+2\pi Z\mu^2(x^2-\tanh^2x)=0.
$$

$F_\mu$ 对 $R$ 严格增加，从负无穷到正值，所以只有一个 $R_c$。沿唯一驻点，$R(N)$ 对 $N>0$ 严格增加并趋向无穷，因为 $dR/dN=NC'/(C^2W_N'')>0$，且在有界 $R$ 上无法平衡无界 $N^2C'/(2C^2)$。$\omega<\mu$ 等价于 $F_\mu(R)<0$，再等价于 $R<R_c$ 与 $N<N_c=\mu C(R_c)$，其中 $N\ge0$。这个推导无需假定 $\omega$ 全局单调。

**命题 4（质量参数对临界电荷的严格单调和极限）。** 固定 $a,b,Z,\rho$ 后，增大 $\mu$ 会增大同一 $R>0$ 的 $F_\mu$，所以 $R_c$ 严格下降，从 $\sqrt{b/a}$ 趋于零。消去 $\mu^2$，令 $x=kR_c$，得到

$$
N_c^2=8\pi Z(b-a x^2/k^2)\,h(x),\qquad
h(x)=\frac{x\cosh x-\sinh x}{x^2(x\cosh x+\sinh x)} .
$$

分子与分母除以 $x^3$ 后都是 $t=x^2$ 的正系数幂级数，系数分别为 $A_n=(2n+2)/(2n+3)!$ 与 $B_n=(2n+2)/(2n+1)!$。$A_n/B_n=[(2n+2)(2n+3)]^{-1}$ 严格下降。取商的导数后分组，$A'B-AB'=\sum_{i>j}(i-j)(A_iB_j-A_jB_i)t^{i+j-1}<0$。$h(0)=1/6$，故当 $\mu$ 增加、$x$ 减小时，$h(x)$ 与 $b-a x^2/k^2$ 都严格增加，给出 $0<N_c<\sqrt{4\pi Z b/3}$。上界在 $\mu\to\infty$ 时趋近，而 $N_c$ 在 $\mu\to0^+$ 时趋零。70 位计算对四组系数、八个质量尺度作数值对照。单个半径变分和频率条件只适用于约化假设，未证明任何三维场解的存在、对一般扰动或裂变的稳定性，也没有导出标准模型谱。

## 6. 可证伪性与统一的剩余条件

对地球候选，应冻结 $(\ell,\epsilon_0)$，用同一前向模型分别生成轨道跟踪、梯度、钟频时间序列。GOCE 发布重力梯度，GRACE-FO 发布包含测距和加速度计等观测的 Level-1B 产品。拟合时共同估计或边缘化 $GM$、多极矩、潮汐、海气质量重分布、仪器姿态、阻力及加速度计偏差。只拿在牛顿或 GR 基线下拟合出来的重力系数替代原始观测，可能吸收信号。应发布干扰参数、时间窗、协方差和固定参数下的保留集似然，再用注入回收检验判别力。本论文报告的是前向计算，未执行任务数据重处理。对太阳系或短程实验的比较需要先指定源体响应、组分依赖和屏蔽机制，确保是同一模型。

更强的统一需要给出在充分指定背景、对称性和量子定义下的同一个理论，导出低能粒子表示与手征谱，处理反常、稳定性与量子极限，将 $G$ 与规范耦合对应到独立已定输入，并推出有明确误差和比较基线的新观测。电弱混合达到了实验支持的共同规范结构。GR 与标准模型可在低能有效场论中共同建模。以上精确结果约束候选路线，但未达到含引力的四力大统一。

## 参考文献与复现

1. Particle Data Group, *Electroweak Model and Constraints on New Physics*, [2024 Review of Particle Physics](https://pdg.lbl.gov/2024/reviews/rpp2024-rev-standard-model.pdf)。
2. David Tong, [The Standard Model](https://davidtong.org/teaching/standard-model/)；[Gauge Theory](https://davidtong.org/teaching/gauge-theory/)。
3. J. F. Donoghue, [General Relativity as an Effective Field Theory](https://doi.org/10.1103/PhysRevD.50.3874), Phys. Rev. D 50, 3874 (1994)。
4. D. Harland 等，[Isospinning Hopfions](https://arxiv.org/abs/1301.2923)。J. Heeck 等，[Mapping Gauged Q-balls](https://doi.org/10.1103/PhysRevD.103.116004)。
5. L. Bernus 等，[Constraining the Mass of the Graviton with the Planetary Ephemeris INPOP](https://doi.org/10.1103/PhysRevLett.123.161103)。
6. ESA，[GOCE Level 2](https://goce-ds.eo.esa.int/oads/access/collection/GOCE_Level_2)。NASA/JPL，[GRACE-FO Level 1B RL04](https://podaac.jpl.nasa.gov/dataset/GRACEFO_L1B_ASCII_GRAV_JPL_RL04)。
7. 项目来源、参数版本和代码见[研究入口](README.md)、[来源清单](SOURCES.md)、[核验程序](verify.py)与[结果](计算结果/verification.json)。

# ROOT-R R003：有限邻域幺正动力学的光锥障碍

2026-12-15 | 研究札记，未同行评议。本文是独立有限任务，非物理大统一证明。R001/R002 的历史数据只作为背景，未重新执行历史代码。实测光速 c=299792458 m/s；hbar=6.62607015e-34/(2π) J s。

## 1. 模型与定理
令 U(k)=Σ_{r∈S} A_r exp(-ik·r)，S 为三维固定 Bravais 格点中的有限支持，Δt>0，U(k) 为有限维幺正矩阵，对所有实 k 成立。定义 Hermitian 方向速度 V_n(k)=i U†∂_n U/Δt。证明

min_{r∈S} n·r/Δt ≤ V_n ≤ max_{r∈S} n·r/Δt（算符序）。

证明：首先选择 n 使 n·r=δ m_r（m_r 整数，δ>0），这样的方向稠密。令 f(z)=⟨v,U(k)†Σ A_r exp(-ik·r) z^{m_r}v⟩，||v||=1。单位圆上 |f|≤1，f(1)=1。设 m_min, m_max 为指数范围，g(z)=z^{-m_min}f(z)，h(z)=z^{m_max}f(1/z)。两者是多项式，单位圆上模≤1，故闭单位圆盘内亦如此。g(1)=h(1)=1。由 |g(e^{it})|² 在 t=0 达到极大知 g'(1) 为实数；由 |g(1-ε)|²≤1 得 g'(1)≥0。同理 h'(1)≥0。于是 m_min≤f'(1)≤m_max。沿 n 的导数给出 ⟨v,V_n v⟩=δ f'(1)/Δt。对任意 v 成立，再由连续性推广到所有方向。证毕。

对可微本征相位 U v=e^{-iθ}v，有 v_g·n=∂_n θ/Δt=⟨v,V_n v⟩。简并点使用沿方向的解析分支及单侧极限。由支撑函数刻画凸集，群速度属于 K=conv(S)/Δt。该结论是既有量子行走传播理论的直接数学版本，不主张文献首创。

推论：若支持的每一跳满足 |r|≤c Δt，且空间维数≥2，有限凸多边体 K 不可能等于欧氏球。若无质量低能锥在所有方向均有 θ(k0+ε n)=θ0+ε c Δt+o(ε)，则上述算符界要求 h_K(n)≥c 对所有 n，即 K 包含半径 c 的球；又 K⊆该球，矛盾。更一般，低能各向同性速度 v0≤min_{|n|=1} h_K(n)。这不否定连续极限、物理光速非微观因果速度的模型、无限邻域、非平移不变网络、量子多体相互作用或非欧氏微观距离。也不声称观测已经限制所有微观自由度。结论中的严格光锥是额外候选公设。

## 2. 显式四分量演化模型
取 α_i=σ_x⊗σ_i，β=σ_z⊗I；四者平方为 I，彼此反对易。q=a k，μ=m c² Δt/hbar。E_i=exp(-i q_i α_i/2)，M=exp(-i μ β)。U=E_x E_y E_z M E_z E_y E_x。半步是动量空间因子分解；合成 U 具有整数格点有限支持，未宣称每个中间因子是原格点局部操作。

利用反对易性，U=A0 I-iΣ b_i Γ_i，其中 A0=cosμ cos qx cos qy cos qz；b=(cosμ cos qy cos qz sin qx, cosμ cos qz sin qy, cosμ sin qz, sinμ)。A0²+|b|²=1，两个各二重简并本征相位 ±θ，cosθ=A0。主值 θ∈[0,π]。共同小参数 q,μ→0 时 θ²=|q|²+μ²+O((|q|+|μ|)^4)。能量 E=hbar θ/Δt，p=hbar k；E²=(a/Δt)²p²+m²c⁴+高阶修正。若 a/Δt=c，则恢复自由相对论色散的领先阶，但实际最长跳是 sqrt(3)a，违反每步严格光锥。若把最长跳标定为 cΔt，则 a/Δt=c/sqrt(3)，不能恢复相同低能光速。

沿非简并分支，∂θ/∂q_i=cosμ sin q_i Π_{j≠i}cos q_j /sinθ。令 t_i=cos²q_i，则 Σ(1-t_i)Π_{j≠i}t_j≤1-Π t_i（独立 Bernoulli 事件概率：恰好一次失败≤至少一次失败）。故 |∇_q θ|≤1。群速度不超 a/Δt 与严格单步信号支持不是同一概念。3D Fourier 支持在 μ=.31 的测试中有15个非零矩阵系数，包括八个角点。盒子有限支持检验见源码。

μ=0 时，8个 q_i∈{0,π} 角点发生简并，四个 θ=0，四个 θ=π。它们是此模型的额外准能隙闭合，不直接等于8种真实粒子。准能谱有 ± 支，幺正性不等于物理能量谱下界。若直接只保留 θ 正分支，则投影 P+=(I+b·Γ/|b|)/2，一维切片 qy=qz=0 上 β 分量 sinμ/sqrt(sin²μ+cos²μ sin²qx)。当 0<μ<π/2 时，它不是有限 Laurent 多项式：若为 Laurent 多项式 f，则 f²(sin²μ+cos²μ sin²q)=sin²μ；Laurent 环的可逆元只有非零常数乘单项式，而括号不是可逆元。于是正分支投影非有限邻域。二次量子化、反粒子和真空是不同路线，尚未研究。

## 3. 计算与裁决
verify.py 实际运行27项断言、3000组随机波数和质量参数、17³格点6步演化、9种几何凸包。results.json 和 geometry.csv 是输出；run.log 为执行结果。采样群速度最大 0.9961191925(a/Δt)，并非严格上界的证明；证明在第2节。最大幺正残差 8.933e-16（Frobenius），实空间总概率误差 3.109e-15，指定有限支持之外零泄漏。正分支投影第20 Fourier 系数数值约1.7684e-4。几何内切球比只是一切可能模型的必要上界，非实现该上界的构造；其值不必随邻域增加单调。没有用天文数据拟合尺度；没有发现新的自然规律。

裁决：排除同时要求固定有限邻域、线性平移不变幺正更新、欧氏单步严格光锥、同一个 c 的严格各向同性低能无质量锥的模型族。保留允许微观与低能速度不同的模型作为研究对象但不接受其为现实理论。排除本例单靠正分支局部投影解决正能量的尝试。未证明全部离散模型不可能。

## 4. 下一项任务 R004：守恒和正能量
与本轮的线性单体量子行走不同，比较连续局域 Hamiltonian、多体二次量子化和动态邻接网络。首先在简单两场系统检查能量下界、局部连续方程与相互作用守恒；拒绝把范数守恒直接解释为能量守恒。检验候选结构的局域规范冗余是否可以成为动态场；没有推导前不声称得到四力。

## 5. 参考（2026-12-15 定向检索，非穷尽）
- D'Ariano et al., Path-sum solution of the Weyl quantum walk in 3+1 dimensions (2017), https://doi.org/10.1098/rsta.2016.0394
- Discrete Time Dirac Quantum Walk in 3+1 Dimensions (2016), https://arxiv.org/abs/1603.06442
- Exponential Tail Estimates for Quantum Lattice Dynamics (2025), https://doi.org/10.1007/s00023-025-01598-4
- Bounds on Quantum Cellular Automaton Lattice Spacing from Data on Lorentz Violation (2025), https://arxiv.org/abs/2506.20136
- Quantum Electrodynamics from Quantum Cellular Automata, and the Tension Between Symmetry, Locality, and Positive Energy (2025), https://pmc.ncbi.nlm.nih.gov/articles/PMC12111358/
- Fermion doubling in Dirac quantum walks, Phys. Rev. A 114, 012208 (2026-07-15), https://doi.org/10.1103/kkz3-fthm

## 6. 复算
Python 3，依赖 numpy、scipy。当前 Linux 环境 numpy 2.3.5、scipy 1.17.0。运行 python verify.py 即可生成结果。Windows 未实测。理论只检验本轮有限模型；未完成真实宇宙、全四力、量子引力或论文原创性独立审查。

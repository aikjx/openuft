# ROOT / openuft — Hopf 封装攻坚记录
日期：2026-12-05。单位 c=1，保留 hbar、G。研究候选而非四力统一证明。

## 显式构型与能量
令 r²=x²+y²+z², Z=(2R(x+iy),2Rz+i(r²-R²))/(r²+R²)，n=Z†σZ。|n|=1，|Hopf index|=1。
H_{μν}=n·(∂μn×∂νn)。作用量 S=-hbar ∫√(-g)[a/2 (∂n)²+b/4 H²]，a>0 [L^-2]，b>0 无量纲。
由逆立体投影共形因子 Ω=2R/(r²+R²)，Hopf 映射在两个水平切向方向的伸缩率为 2，得 |∇n|²=8Ω²，H_ij H_ij=32Ω⁴（含全部有序指标）。
E2=16π² hbar a R，E4=16π² hbar b/R。R*=√(b/a)，M*=32π² hbar √(ab)，M*R*=32π² hbar b。尺度极小值只针对该试探族，不能等同真实 PDE 基态。

## 方程和引力
切向变分给出 (I-nnᵀ)∇μ[a∂^μ n+b H^{μν}(∂νn×n)]=0。
Tμν=hbar[a ∂μn·∂νn+b Hμα Hν{}^α-gμν(a/2 (∂n)²+b/4 H²)]。
T^μ_μ=-hbar a (∂n)²；四次项无迹。静态试探族的尺度驻点 E2=E4，因此 ∫T^μ_μ d³x=-2E2=-M*，与静态守恒系统的迹积分约束相容，但未证明完整应力守恒。
加入 Einstein-Hilbert 作用量，变分产生 Gμν=8πG Tμν。弱场静态局域真解远场质量源给出 Φ≈-GM/r。试探尺度紧致度 2GM*/R*=64π² G hbar a。G 仍为输入；平直空间试探值仅在弱自引力时适用。

## 电磁反例
H=n*ω_S²，dH=0，H∧H=0（目标空间只有二维）。若 F=kH，则 E·B=0 恒成立，与一般 Maxwell 场的 E·B≠0 矛盾；且均匀真空附近 H=O(π²)，不能充当一般线性光子场。Hopf 指数不是电荷。须扩展独立自由度，不能声称自然导出 SU(2)、SU(3)。

## 复核
python verify.py （Python 3，仅标准库）。test_results.txt 是实际运行输出。覆盖随机空间点的有限差分、径向积分、尺度维里关系；不覆盖 PDE 求解、量子稳定性、真实粒子或实验验证。未写入远程仓库；仅本轮可合并资料。

## 参考文献
- Auckly & Kapitanski, Analysis of S2-Valued Maps and Faddeev’s Model, https://arxiv.org/abs/math-ph/0403025
- Battye & Sutcliffe, Skyrmions and Faddeev-Hopf solitons, https://doi.org/10.1103/PhysRevD.70.061701
- Magnetic Hopfions in the Faddeev-Skyrme-Maxwell model, https://doi.org/10.1103/PhysRevD.97.125014

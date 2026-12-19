# 正能量曲速约束研究

## 1. 定义
签名 -+++，c=1，G 与 ħ 保留。ds²=-N²dt²+h_ij(dx^i-X^i dt)(dx^j-X^j dt)，ADM shift β=-X，K_ij=(-∂t h_ij+L_β h_ij)/(2N)。j_i=-h_i^μ n^ν T_μν，ρ=T_nn，S=h^ij T_ij。无宇宙学常数。

Hamiltonian: R3+K²-K_ij K^ij=16πGρ；momentum: D_j(K^ij-h^ij K)=8πG j^i。

## 2. 共形 ADM 能量恒等式
h=ψ⁴δ，K=0，K^ij=ψ⁻¹⁰ Abar^ij，Abar 无迹。R3=-8ψ⁻⁵ Δψ，K²_tensor=ψ⁻¹² Abar²。
Δψ=-Abar² ψ⁻⁷/8-2πG ψ⁵ρ。
在完整 R³、光滑、无内边界、ψ>0、足够衰减且 ψ=1+GM/(2r)+O(r⁻²) 下，积分得 M=∫ψ⁵ρ d³x+∫ψ⁻⁷ Abar² d³x/(16πG)。ρ≥0 且 M=0 则 ρ=Abar=0，ψ=1。非平凡初始数据可有正 ADM 能量，不保证演化可控。

## 3. 平稳切片动量积分
当 ∂t h=0 且 K=0，K_ij=-(D_iX_j+D_jX_i)/(2N)。乘动量约束以 X_i，分部积分（边界通量为零）得 ∫N K_ij K^ij dV=8πG∫X_i j^i dV。由 |j|≤ρ 得右边上界 8πG∫|X|ρ dV。j=0 ⇒ K_ij=0。X 是坐标 shift，不等于不变的运动速度。

## 4. lapse 与 Maxwell 限制
持续 K=0 ⇒ Δ_h N=N(K_ijK^ij+4πG(ρ+S))。纯经典 Maxwell 满足 S=ρ≥0，所以 N=1 ⇒ K_ij=ρ=0，不论空间内禀曲率。完整无内边界渐近平坦空间，N>0，N→1 时最大值原理给 N≤1；若 N-1 紧支撑，积分给 ∫N(K_ijK^ij+8πGρ)dV=0，故非平凡源必须有非紧支撑 lapse 尾。该限制仅适用于持续极大切片和纯 Maxwell 或其他满足 ρ+S≥0 的总源。

纯 Maxwell 的必要代数条件：T^μ_μ=0，T^μ_α T^α_ν=(T_αβ T^αβ/4)δ^μ_ν；还必须满足 Maxwell 微分方程与能量条件。仅指定正能量密度不足以构造真实电磁源。

## 5. 数值初始数据
x=r/L，q 无量纲；Abar^ij=(a/L)(n^i n^j-δ^ij/3)，a=q x² exp(-x²)。Abar² L²=2a²/3。
定义 jbar^i=ψ¹⁰ j^i，rhobar=ψ⁸ρ；jhat=8πG L² jbar 的径向分量，rhohat=8πG L² rhobar。动量约束给 jhat=2a'/3+2a/x=q exp(-x²)(10x-4x³)/3。选择 rhohat=q exp(-x²)(10+4x²)(1+x²)/6 ≥ |jhat|，利用 x≤(1+x²)/2。物理 |j|/ρ=|jhat|/rhohat，故满足初始数据的能量动量不等式。可解释为初始无压尘埃：v=j/ρ，静止系能量密度=ρ(1-|v|²)，但未演化。球对称无总线动量，不是曲速气泡。
径向方程 Δ_x ψ=-f，f=(2a²/3)ψ⁻⁷/8+rhohat ψ⁻³/4。Green 表达 ψ(x)=1+x⁻¹∫₀ˣ t²f(t)dt+∫ₓ^∞ t f(t)dt。数值以 x=12 截断源，采用梯形积分、固定点迭代。GM/L=2∫x² f dx；核对远场系数，步长减半检验差分残差。未验证全演化、因果捷径或无视界。

## 6. 量纲与后续
[G]=L/M，[ħ]=ML，[K]=L⁻¹，[ρ]=M/L³，[GM]=L。所有约束维度 L⁻²。量子作用量尚未引入，不能推导 ħ 或 α。下一步：非球对称初始数据、Maxwell 代数筛选和 Gauss 约束、求解 lapse 与全 Einstein–Maxwell 演化，再比较信号抵达时间与远端钟（不以 shift 判断超光速）。

## 参考
- Gourgoulhon, 3+1 Formalism and Bases of Numerical Relativity, https://arxiv.org/abs/gr-qc/0703035
- Cook, Initial Data for Numerical Relativity, https://doi.org/10.12942/lrr-2000-5
- ADM mass in warp drive spacetimes, https://doi.org/10.1007/s10714-022-03061-9
- Natário, Warp drive with zero expansion, https://arxiv.org/abs/gr-qc/0110086

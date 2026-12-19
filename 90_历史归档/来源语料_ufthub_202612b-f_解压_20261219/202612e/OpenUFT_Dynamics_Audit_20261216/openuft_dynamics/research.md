# OpenUFT：从量纲到局域质量动力学
## 1. 旧公式分类复核
上一轮46条：定义10、恒等式9、条件式9、定律5、模型3、排除8、候选1、原图缺失1。登记表全部读取并按组复核，不是46条新的独立物理定律。注意总T守恒需完整孤立系统；迹积分仅静态/周期平均且在平直质心系、边界项消失时成立；无迹电磁场仍有能量并产生引力，不能用迹作为局域普适质量密度。hbar和G独立保留。NA新方程原图仍缺失。事后G候选没有预测资格。
## 2. 几何与传播
lambda=hbar/m, rG=Gm, rE=alpha_q hbar/m, lP=sqrt(G hbar), mP=sqrt(hbar/G), x=m/mP。因此 lambda=lP/x,rG=lP x,rE=alpha_q lP/x, alphaG=x²。q非零时 rE/alpha_q=lambda。F_G/F_E=alphaG/alpha_q 仅牛顿库仑极限。RN静态球对称电真空的 f(r)=1-2rG/r+rG*rE/r²；视界根 r±=rG±sqrt(rG²-rG*rE)，存在条件 alphaG>=alpha_q。电子、质子不满足该条件；这不是一般物质荷质比上界。不能作为经典带电黑洞描述。电子电磁长度2.818e-15 m，康普顿3.862e-13 m，引力长度6.765e-58 m；这些不是实际粒子半径。
圆柱螺旋 (R cos θ,R sin θ,b θ)，R,b>0，曲率 κ=R/(R²+b²)，挠率 τ=b/(R²+b²)。单位总速率下 v_perp=κ/sqrt(κ²+τ²)，v_parallel=τ/sqrt(κ²+τ²)。若κ/τ=alpha，则v_perp=alpha/sqrt(1+alpha²)，相对差-26.6246 ppm。几何比值无法预测alpha；无相互作用的平直时空零测地线不螺旋。静电带电球外部径向E与引力平行或反平行，排除普适三力正交。
## 3. 作用量与局域结构
在+---、c=1中，用任意正质量尺度 m_s，y=m_s x/hbar，dimensionless phi。S=hbar ∫d⁴y (∂phi*∂phi-U)，U=|phi|²-|phi|⁴+|phi|⁶。S仍有作用量维度；物理能量=m_s E。m_s和势系数是输入。phi=f(r)e^{-iωt_y}，Q=2ω∫f²d³y（全局U(1)无量纲Noether荷，不是电荷）。方程 f''+2f'/r=(1-ω²)f-2f³+3f⁵；f'(0)=0、f(∞)=0。I=∫f²、K=∫|∇f|²、V=∫U、T=Q²/(4I)，E=T+K+V。固定Q变分推导上述方程。对 f(y/L) 有 E(L)=T/L³+KL+VL³，驻点 -3T+K+3V=0，二阶导12T+6V>0。不是完整谱稳定。U/f²=(f²-1/2)²+3/4，因此 E>=sqrt(3/4)|Q|（AMGM），非零局域解频率条件 sqrt(3/4)<ω<1。高斯试探 f=A exp(-r²/(2R²)), I=π^(3/2)A²R³，K=3I/(2R²)，V=I(1-A²/2^(3/2)+A⁴/3^(3/2))。Q=1000,A=.8,R=5 时 E/Q=.9677214824<1；Q=10000,A=.8,R=11 时 E/Q=.9373303886<1。明确解析能量上界，无需依赖离散优化即可表明固定荷下存在低于自由粒子阈值的试探态。不能证明全局极小值或抗裂变。
径向有限体积按壳体体积积分，中心自然零通量，外界Dirichlet，梯度面通量，固定Q用L-BFGS-B 最小化。实际8次计算见CSV；最细 h=.05,Rmax=60；Q=1000 E/Q=.9441197351597991, ω=.9158839078, virial/E=-3.1948e-6；Q=10000 E/Q=.8999225428812256, ω=.8877597381, virial/E=-1.2816e-6。径向网格差接近二阶，扩大边界差小；梯度无穷范数仍非零，完整扰动谱、规范耦合、引力回馈未算。Q球是标量模型，不推出费米统计、自旋1/2、真实电荷或真实质量谱。
## 4. 母作用量的物理条件
已知低能参考 S=∫sqrt(-g)[R/(16πG)+L_SM+L_extra] d⁴x（采用匹配的曲率及应力符号）；规范连接归一为1/length时，Yang-Mills系数 hbar/g_i²，保留量纲，g_i无量纲。度规、规范场和物质场独立变分；SM规范群 SU(3)×SU(2)×U(1)，引力与规范自由度不同。量子权重 exp(iS/hbar)。在总T协变守恒外，规范流非阿贝尔用协变守恒。没有推导g_i、G、hbar、Yukawa或群结构；不能声称统一完成。后续做带规范场的局域解与非径向扰动谱、量子化、真实数据盲预测。
## 5. 参考
- NIST CODATA 2022 https://physics.nist.gov/cuu/Constants/
- Coleman Q-balls https://doi.org/10.1016/0550-3213(85)90286-X
- Derrick、Skyrme、Q-ball https://doi.org/10.1093/oso/9780192872616.003.0012
- Einstein-Maxwell RN https://doi.org/10.1093/oso/9780198503705.003.0006
- Gravity EFT https://doi.org/10.1103/PhysRevD.50.3874
- Gravity + SM EFT https://doi.org/10.1103/PhysRevD.103.024059

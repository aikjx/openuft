# OpenUFT 无量纲几何—作用量—守恒结构

## 1. 完备性（限定语法）
在 (M,L,T,Q,N) 中，按 (c,hbar,G,e,eps0,mu0,me,mp,alpha,NA,h) 排列维度矩阵见源码。精确分数消元秩为5。设自由整数坐标 (g,r,a,s,d,h) 为 G、mp、alpha、eps0、mu0、h 的指数，b=d-s。所有解且仅有解：

(-g-b+2d,-g-b-h,g,2b,s,d,2g-r,r,a,0,h)。

因此整数基底可取 G me²/(hbar c), mp/me, alpha, e²/(eps0 hbar c), eps0 mu0 c², h/hbar。基底可用整数坐标互相转换，不存在漏掉的整数子格；有理指数同理。NA 的指数必为零。已知三条定义/恒等关系后，只剩 alpha、rho=mp/me、aG=Gme²/(hbar c) 作为无量纲坐标，不能从量纲决定其数值。更一般的单位不变函数可写为这些基底的函数，不能枚举所有函数。

在没有 G 和质量/长度等额外尺度时，c、hbar、电荷、eps0、mu0、alpha、NA 无法拼出 G 的量纲。原因：eps0、mu0 的量纲可用 c,hbar,e 表示；NA 独占 N 维；电荷指数必须为零。hbar 指数须为 -1 才匹配 G 的 M 维，c 指数须为5 才匹配 L 维，但 T 指数为 -4 而非 -2，矛盾。量纲上的无解并不排除有新动力学产生质量尺度。

## 2. 几何桥梁（已知关系的推论）
SI 定义：lambda=hbar/(mc), rG=Gm/c², rE=q²/(4pi eps0 m c²), lP²=G hbar/c³, mP²=hbar c/G, aq=q²/(4pi eps0 hbar c)。则 rG lambda=lP²，rE/lambda=aq，rG/lambda=aG(m)，rE rG=aq lP²，aG=(m/mP)²。对于两个相同带电粒子，在牛顿和库仑极限，FG/FE=rG/rE=aG/aq。形式上的引力-电斥力平衡质量 m*=sqrt(aq)mP（不能从此推断存在该粒子）。rE 为经典电磁长度而非粒子测量半径。

c=1: lambda=hbar/m, rG=Gm, rE=aq hbar/m, lP²=G hbar, mP²=hbar/G。还可写 m=hbar/lambda=rG/G；hbar=m lambda；G=rG/m。这些式子是定义变形，不是独立预测。

对 G 的维度修复：G=(mu0 c²/(4pi))*(q/m)²*(aG/aq)。因 aG 本身含 G，这只是恒等式。原 G=alpha² mu0 不正确。

## 3. 数值候选、范围与控制
候选 F=(p/q) pi^a exp(b) X^u Y^v，X,Y 为非目标的无量纲量。p,q 为互素正整数。模型0: p,q<=6; |a|,|b|<=3; |u|,|v|<=2。模型1: p,q<=12; |a|,|b|<=6; |u|,|v|<=4。模型2仅针对aG: p,q<=6; |a|,|b|<=6; |u|<=24 (alpha), |v|<=12 (rho)。按绝对相对误差排序，复杂度为p+q+各指数绝对值之和。共8,583,197次数值计算（跨阶段有重复）。以65位 Decimal 复算各阶段前10个；输入数据有效数字未被提高。

最好的引力候选 aG=4 pi^5 exp(3) alpha^23；Gpred=6.674430960721215e-11 SI，偏差+19.6216414 ppm，约0.873倍G推荐标准不确定度。此为同一数据上的事后选择，不是独立预测。控制：对目标对数偏移 -0.5 到 +0.5 的1000个均匀中点，用同一候选库寻找最近点；387/1000的最近对数偏差不大于约19.62ppm阈值。不是 p 值；未校正模型选择、对照范围及相关性。原 NA 公式缺失，不能比较。6pi^5 的相对误差约 -18.8245 ppm，远超质量比测量不确定度。alpha最佳误差约 -630.15 ppm。

## 4. 从质量、电荷、传播到共同动力学
平直时空+---、c=1、局域孤立系统：P^mu=integral T^{0mu} d³x，M²=P²；Q=integral j^0 d³x。守恒 partial_mu T^{mu nu}=0, partial_mu j^mu=0；有外场时须纳入完整系统。对静态或周期平均稳定系统（质心静止、边界项消失），I=integral x^i T^{0i}，dI/dt=integral T^{ii}；因此 M=integral trace(T) d³x（周期时取平均）。对经典无源 Maxwell 场 trace=0，非零能量局域静态/周期解不可能满足上述条件。两个自由光子系统 M²=2E1 E2(1-cos theta)，但非零不变质量不等于束缚态。

可用统一变分结构 S[g,A,Psi] 表达已知低能引力+规范场+物质。T 为度规变分，规范流为相应规范场变分/Noether 流，场方程 delta S=0；曲率 F=dA+A wedge A（连接归一化中包含耦合）。这不是四力真正统一；SM 规范群 SU(3)×SU(2)×U(1) 与引力仍为独立结构。

## 5. 可求解的新研究模型（不是新物理定律）
考虑固定形状的三维拓扑场 n(x)（单位向量，空间无穷远固定），二阶和四阶导数能量均为正，比例缩放 n(x/L) 后 E(L)=A L+B/L，A,B>0。于是 L*=sqrt(B/A)，E*=2sqrt(AB)，E''(L*)=2B/L*³>0。只能证明尺度方向存在最小值，不能保证所有扰动稳定。Faddeev–Skyrme/Hopf 模型是已知示例，可用于研究几何稳定封装；拓扑荷不等同电荷，自旋1/2、统计、规范群和质量谱均未推导。若加入势项 C L³，则驻点条件 A L-B/L+3 C L³=0。须先求全三维场方程和稳定谱，再开展粒子物理预测。

## 6. 参考
- NIST CODATA 2022: https://physics.nist.gov/cuu/Constants/
- 电子质量: https://physics.nist.gov/cgi-bin/cuu/Value?me
- 质子电子质量比: https://physics.nist.gov/cgi-bin/cuu/Value?mpsme
- Buckingham π 定理: https://engineering.purdue.edu/~wassgren/teaching/buckingham_pi.html
- QCD 质子质量分解: https://doi.org/10.1103/PhysRevLett.121.212001
- 2026 格点 QCD 强子质量求和规则验证（具体示例为粲偶素，并非直接重新计算质子质量）：https://doi.org/10.1103/5n46-717z
- Skyrme 模型和 Derrick 约束: https://doi.org/10.1093/oso/9780192872616.003.0012

结论：维度引擎可用于可复核理论排错、公式归一化和候选发现。没有新实验、没有独立推导 G/alpha、没有完成四力统一。

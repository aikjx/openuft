# Goldbach V5：正谱投影、素数幂显式控制及边际分布障碍

## 1. 文献与研究定位（2026-12-02）
Li–Liu 2026-11-13 预印本 (1.3), (1.4), (1.5), (1.6), (2.18), Theorem 7.1 给出 GRH 条件下的加权相关恒等式与算子框架。Fu 的公开 Lean 项目报告 R 被反驳、S 仍开放；其 ActualLimits.lean 声明存在某种可行 S 等价于归一化算子范数趋零。Zeng 2026-11-29 预印本提出方向谱非集中假设 D，仍有未解决的反集中问题。上述为外部研究报告，不是本包复跑 Lean 的结果。Alpöge–Claude 的 RH/Dirichlet GRH 形式化研究进展详见 Rubinstein 页面。本包即使接受 GRH 也不宣称强 Goldbach 已证明。

来源（访问日期 2026-12-02）：
- Jiamin Li, Jianya Liu, A Conditional Proof of the Goldbach Conjecture: https://mrc.sdu.edu.cn/english/info/1018/1514.htm
- 原文 PDF：https://mrc.sdu.edu.cn/__local/6/14/8E/28753731EE31D7635BAF60732C2_0C644604_2CE958.pdf
- Leiming Fu, spectral hypotheses R and S: https://github.com/RaymondVoldemortFu/li-liu-spectral-hypotheses-lean
- S 的形式声明：https://github.com/RaymondVoldemortFu/li-liu-spectral-hypotheses-lean/blob/main/Analytic435/ActualLimits.lean
- Zeng Chunping, Conditional Approaches ...: https://hexagonmath.org/2611.00803v1
- Michael Rubinstein, GRH proof status: https://math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/
- T. Oliveira e Silva, S. Herzog, S. Pardi, Empirical verification of the even Goldbach conjecture and computation of prime gaps up to 4×10^18, Math. Comp. 83 (2014), 2033–2060.

## 2. 谱论引理（无条件抽象数学；应用依赖原文框架）
对于紧自伴算子 T、向量 v，令 Q=||v||²，P_j 为不同非零特征值 λ_j 对应的正交谱投影。正谱部分 T_+ 满足 <Tv,v>≤<T_+v,v>≤||T||Q。任意 a≥0，

<Tv,v> ≤ aQ + Σ_{λ_j>a}(λ_j-a)||P_jv||².

证明：谱定理，以及逐特征值 λ≤a+max(λ-a,0)，零空间也满足该式。若 a>0 则紧性保证尾和有限。令 w_j=||P_jv||²，Cauchy–Schwarz 进一步给出尾和 ≤ (Σ_{λ_j>a}(λ_j-a)²)^(1/2)(Σ_{λ_j>a}w_j²)^(1/2)。若使用重数计入的 Hilbert–Schmidt 范数，第一因子只会更大。使用整个特征空间的投影避免重根内换基导致的歧义。

原谱函数依赖 λ_j²，因此无法区分 T 与 -T；但二者的有向误差相反。例如 T=diag(-100,1/100)、v=(0,1)，||T||=100，<T_+v,v>=1/100；-T 在同一向量上正谱贡献为零。抽象例子不是实际 Li–Liu 算子的谱证据。正谱判据是标准谱定理的直接应用，本包不声称首创。

## 3. 素数幂扣除与显式阈值（独立推导）
原文 G(N)=N^(-1) Σ_{n+m=N,gcd(nm,N)=1} Λ(n)Λ(m)φ(n/N)φ(m/N)，φ 非负不超过 1，光滑对称，支撑在 [1/3,2/3]。GRH 框架给 G(N)=cφ S(N)-<T_N v_N,v_N>，cφ=∫φ²。
令 G_p 仅保留 n,m 都为素数的项。每个正项最大为 log²N/N。任何被去掉的项至少有一个 proper prime power p^k, k≥2。此类整数数目 ≤ floor(sqrt N)+(floor(log_2 N)-2) floor(N^(1/3))（N≥4），因为 k=2 单独计数，其余 k≥3 的底数不超过 N^(1/3)。对两个位置做并集上界，得到
0≤G-G_p≤ B(N)=2 log²N (N^(-1/2)+log_2 N·N^(-2/3))。
对 N≥10^12 两项均递减：令 t=ln N, t² exp(-t/2) 在 t>4 递减，t³ exp(-2t/3) 在 t>4.5 递减。端点 ln N<28, log_2 N<42（ln 10<7/3, ln2>2/3）；故 B≤2*28²*(10^6+42*10^4)/10^12=3479/1562500=0.00222656<1/12。这里上界是严格有理数计算，不依赖浮点误差。

取满足原文要求的平滑权 φ，在 [5/12,7/12] 恒为 1（可由标准 C∞ 阶跃构造），因此 cφ≥1/6。原文 S(N)=2C₂∏_{p|N,p>2}(p-1)/(p-2)。C₂≥∏_{m≥2}(1-1/m²)=1/2；后一个乘积的有限部分为 (M+1)/(2M)，因此 S(N)≥1。

条件定理：在原文 GRH 框架下，如果对于每个偶数 N≥10^12 都有 <(T_N)_+v_N,v_N>≤1/12，则 G_p≥1/12-B>0。结合已有发表有限验证覆盖 4×10^18，即得到完整 Goldbach。更弱的直接条件是 <T_Nv_N,v_N><cφS(N)-B(N)，或证明统一相对裕度 <T_Nv_N,v_N>≤(1-ε)cφS(N)，再确定阈值。注意固定 1/12 正谱界本身可能过强，尚未证明或在真实算子上数值估计。有限验证无法建立该无限条件。

## 4. 边际分布不足：有限反射模型（独立推导，不是素数反例）
固定偶数 N≥8。取 U 为 {1,...,N-1} 内与 N 互素的元素，删除反射 n↦N-n 的固定点（如果有）。其余分成 K≤N/2 个互不相交的反射对。每对独立：以概率 δ 选左元素，δ 选右元素，1-2δ 都不选，其中 0<δ≤1/2。得到集合 A，严格 A∩(N-A)=∅。对任意算术级数前缀 B={1≤n≤x:n≡a mod q}∩U，计数 |A∩B| 是 K 个独立 [0,1] 随机变量之和，期望 δ|B|。Hoeffding 给偏差超过 t 的概率≤2exp(-2t²/K)≤2exp(-4t²/N)。对整数 x≤N, q≤N, 0≤a<q，测试数≤N³。取 t=sqrt(N log(4N³)/4)，并集失败概率≤1/2。因此存在有限集合 A，同时所有这些前缀的绝对计数偏差≤t，却完全没有反射配对。δ 可取 1/log N。这仅说明此类边际误差量级本身无法保证配对，不能视作真实素数满足 GRH 的反例，亦不能排除 GRH 经更深结构推出 Goldbach。

## 5. 精确整数实验
C++17 埃氏筛得到 p(n)∈{0,1} 与包含真素数的 prime-power indicator b(n)。线性卷积 P*P, B*B 使用模 998244353 的 radix-2 NTT，补零长度至少 2L+1，至多 2^23。该模数原根 3，每项真实非负卷积计数≤L+1<模数，因此无模回绕，输出精确整数。遍历每个偶数另用有序素数列表寻找实际分解和中心分解，检查对角奇偶性与两类计数单调性。Python 独立试除全部输出证人，直接复算抽样卷积（素数及素数幂），用 Fraction 精确测试 10,000 组抽象对角谱模型。详见结果 JSON。
中心区间允许端点 [N/3,2N/3]，没有额外 gcd 条件；对于中心真实素数分解，gcd(pq,N)>1 当且仅当 p=q=N/2。这些实验不是光滑权算子数值模拟。中心区间 16 与 44 没有真素数对，但分别有 7+9 与 19+25（互素的素数幂对）。因此不能把素数幂相关的正值等同于素数对存在。

## 6. 后续真正需要证明的分析任务
(1) 从 Mellin 核直接建立正谱投影尾界，而不是再尝试已报告反驳的 R；(2) 尝试用符号保留的正负谱抵消或多个权函数选取降低充分条件；(3) 研究归一化的实际方向谱测度并提供截断尾部的严格误差，不把有限矩阵仿真当作无限维证明；(4) 圆法和筛法需提供逐偶数二元关联，而不是总体平均；(5) 若找到统一正下界和阈值，再形式化复核与接续已有验证。

结论：已证明抽象谱引理、素数幂界、条件桥梁及有限边际模型；没有证明真实 T_N 的统一谱投影界，也没有攻破 Goldbach。未完成原文所有定理的独立复核，未建立真实算子离散化，未运行 Lean。选择 N=10^12 及上述固定权函数是为了得到简单显式常数，不宣称最优。

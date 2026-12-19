# OpenUFT / ROOT — 2026-12-10 固定点与统一耦合审计

## 约定与结论
c=1，保留 hbar、G；[G]=L/M，[hbar]=ML。本文是条件性模型审计，不是四力统一证明。

1. 共同引力修正限制。设 t=ln(E/MZ), alpha_i'=b_i alpha_i²/(2pi)-2f(t)alpha_i；固定 b_i，且无额外阈值。x_i=1/alpha_i，F=integral_0^t f(s)ds，J=integral_0^t exp(-2F(s))ds。精确解 x_i=exp(2F)(x_i(0)-b_i J/(2pi))。三线交汇需要三个 pairwise J 相同。使用上一轮近似输入得到 J12=25.450913893103、J13=28.610945249396、J23=34.601265559586。任意连续共同 f 均无法让三值相同。只适用于指定截断，不能排除一般引力修正或阈值。
2. 引力玩具流 u=G(E)E²/hbar, beta_u=2u-Bu²，B>0。正固定点 u*=2/B；0<u<u* 的轨迹 u(E)=u*/(1+(ET/E)^2)，G_IR=hbar*u*/ET²。固定点不决定自由交叉尺度 ET。
3. 规范固定点 beta_alpha=b alpha²/(2pi)-C u alpha，C>0。非零解 alpha*=2pi*C*u*/b 只有 b>0 时为正。雅可比矩阵三角形，对正非零解的两个特征值为 -2、C*u*；以 theta=-eig 定义临界指数时为 2、-C*u*。非阿贝尔 b<0 的正非零固定点在该最简模型中不存在。高阶和物质耦合可改变结论。
4. 诱导引力候选 S=hbar integral sqrt(-g)[xi chi² R/2 -(partial chi)²/2 -lambda chi⁴/4 - F²/(4g²)]，chi 量纲 L^-1，xi,lambda 无量纲。常数 chi0 非零时 G=1/(8pi xi hbar chi0²)。若 m=y hbar chi0，则 Gm²/hbar=y²/(8pi xi)。仅说明共同尺度可消去，不预测 xi 或 y。若无其他真空能，Lambda=lambda chi0²/(4xi)。chi0 的产生、稳定性和量子一致性尚未证明。
5. 量纲常数：独立可检验目标应为无量纲量，如 Gm_e²/hbar、alpha、质量比。SI h=6.62607015e-34 J s 为定义精确值，不是待拟合的测量参数。解释作用量量子化与预测独立无量纲组合是物理目标。
6. 纠错：Spin(3,11) 的向量度规可取 3 正 11 负，选 3 正 1 负的时空子空间时，时空签名应为 (-+++)，其余 10 维为负定。先前 (+---) 与该明确分解不一致。普通迹动能符号审计并不等价于约束理论完整物理自由度分析。

## 复现
`python verify.py`，Python 3 标准库；六个测试覆盖交点、共同修正解析解、微分方程、固定点、过渡尺度、量纲。validation.txt 为实际运行结果。没有求解全泛函重整化群或完成粒子谱、实验拟合。

## 参考资料
- Eichhorn, An asymptotically safe guide to quantum gravity and matter, https://arxiv.org/abs/1810.07615
- Christiansen et al., One force to rule them all, https://arxiv.org/abs/1710.04669
- Effective asymptotic safety and its predictive power, https://doi.org/10.3389/fphy.2020.00341
- Regulator and gauge dependence of the Abelian gauge coupling in asymptotically safe quantum gravity, https://doi.org/10.1103/gxm2-trn6
- NIST CODATA 2022, https://physics.nist.gov/cuu/Constants/index.html

## 归档范围
history/ 中保留当前运行环境可读取的三份历史 ZIP 原样副本，并以 SHA256SUMS.txt 记录文件校验值。未访问或修改远端 OpenUFT 仓库。不可取得的更早历史未包含。

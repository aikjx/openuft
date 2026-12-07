# 判定：完整双不变量 Born–Infeld dyonic 球对称空间几何审计（r464 · 2026-12-06）

**对象**：补 V163 明确排除的“完整双不变量 Born–Infeld”分支，检验静态球对称 dyonic Coulomb 场能否给出中心正则粒子。  
**来源一**：[V163 原始 README](../../90_历史归档/来源语料_ufthub_ROOT_V163-V163_202611j/V163/README.md)，SHA256 `9ead9c353dd667e43f021e1b61bbb562144fdd7ceeb4630105e791b91780ab96`。  
**来源二**：[V163 融合核读](../本项目_全维自洽与归一化/整理_ROOT_V163_非线性电动力学与引力联合审计_核心理论公式_2026-11-26.md)，SHA256 `b0bff210c11d08ae87eeec416720a6659d1cf10f491259b8b3f47476a0ec8cfc`。  
**来源三**：[r463 判定册](判定_TUFT-r463-双不变量dyonic球对称封装_空间几何推广三难_全维审计_2026-12-06.md)，SHA256 `08194294b6404329aa72e9113a53666c77cc954b2e378191e1504d3383ad090f`。  
**来源四**：[空间几何攻破路线总账](整理_算法联盟_空间几何攻破路线总账_2026-12-06.md)，SHA256 `606bff8589d089345c522e83aee60a98a71fed769986c9cb043f5cad01933e78`。  
**引擎**：[TUFT-r464 完整 BI dyonic 空间几何审计](源码/TUFT-r464_完整双不变量BornInfeld球对称dyonic_空间几何审计_2026-12-06.py)。  
**数据**：[json](数据/TUFT-r464_完整双不变量BornInfeld球对称dyonic_空间几何审计_2026-12-06.json) · [md](数据/TUFT-r464_完整双不变量BornInfeld球对称dyonic_空间几何审计_2026-12-06.md) · [报告](数据/TUFT-r464_完整双不变量BornInfeld球对称dyonic_空间几何审计_2026-12-06_report.txt)。

## 一、记分板与总裁定

条目 **10**：PASS 5 / FAIL 1 / BOUNDARY 2 / INFO 2。守卫 **12/12**，退出码 0；二次连跑三份数据产物 SHA256 逐字节一致：

```text
a4c3d2c76ca5118619123d6c95314828ed6d2ff550a49e20828a29a6430a6fb8
21984e413edea0af69dd69019a59f975aff0f61643505f72e74eadba0f5ae1f1
22e9162c896bc8c5b2a28dc225bf218c0fdde9e787f98a4436437576472f0a14
```

总裁定：

```text
FULL-BI-DYONIC-GEOMETRY-AUDIT--ELECTRIC-BRANCH-DOMAIN-ENDS-BEFORE-CENTER--PURE-MAGNETIC-BRANCH-CENTER-CURVATURE-DIVERGES--0OF6-UNCHANGED
```

一句话：**完整双不变量 BI 的电 dyonic 分支在到达中心前实根定义域终止；纯磁分支虽有有限质量与正检验速度，但中心曲率发散。完整 BI 仍不给出中心正则 dyonic 粒子。**

## 二、定义域与公式

采用完整双不变量 Born–Infeld：

\[
L_{\rm BI}=b^2\left(1-\sqrt{1-\frac{2X}{b^2}-\frac{Y^2}{b^4}}\right),
\]

\[
X=\frac{E^2-B^2}{2},\quad Y=E\cdot B,
\]

静态球对称 dyonic Coulomb 场：

\[
E=\frac{Q_e}{r^2},\quad B=\frac{Q_m}{r^2},\quad r>0.
\]

令 \(x=Q_e^2\)、\(y=Q_m^2\)，根号内判别式为：

\[
S=1-\frac{2X}{b^2}-\frac{Y^2}{b^4}
 =\left(1-\frac{Q_e^2}{b^2r^4}\right)
  \left(1+\frac{Q_m^2}{b^2r^4}\right).
\]

Fraction 网格逐项核对 192 组，分解精确成立。

## 三、dyonic 域截断

若 \(Q_e\neq0\)，则：

\[
S=0 \quad\Longleftrightarrow\quad r^4=\frac{Q_e^2}{b^2}.
\]

更小的 \(r\) 使第一因子为负、第二因子为正，故 \(S<0\)，BI 平方根不再实。于是电 dyonic 分支在有限临界半径处终止，不能延伸到 \(r=0\)。

若 \(Q_e=0\)，判别式退化为 \(1+Q_m^2/(b^2r^4)>0\)，可延伸到中心；但此时就是 V163 的单不变量纯磁 BI 分支。

## 四、纯磁 BI 分支复核

V163 的纯磁分支取：

\[
h(f)=\sqrt{1+2f}-1,\quad f=x^{-4},
\]

\[
v^2=\frac{1}{1+2f}>0,
\]

\[
R_{\rm scalar}L_0^2\propto h-fh'.
\]

机器取 \(x=10^{-2},10^{-3},10^{-4},10^{-5}\)，\(h-fh'\) 每降一个十倍程约增 10 倍，中心曲率发散；检验速度在有限 \(f>0\) 恒正。这与 V163 原文“总质量有限、中心曲率发散、所检验速度为正”一致。

## 五、条目表

| ID | 状态 | 标题 | 摘要 |
|---|---|---|---|
| A-01 | PASS | BI 单不变量边界与 r463 未处理项锁定 | V163 明确说其 BI 不是完整双不变量；r463 把完整 BI 列为下一步。 |
| A-02 | INFO | 定义域限定为完整双不变量 BI 与 dyonic Coulomb ansatz | 不构造真实粒子，不做动态 PDE。 |
| B-01 | PASS | BI 判别式可精确分解 | 192 组 Fraction 参数核对 \(S=(1−Qe²/(b²r⁴))(1+Qm²/(b²r⁴))\)。 |
| B-02 | PASS | Qe≠0 分支在有限半径失去实根定义域 | \(r⁴=Qe²/b²\) 向内 \(S<0\)。 |
| B-03 | FAIL | 完整双不变量 BI 不给出中心正则 dyonic 粒子 | 电分支域终止；纯磁分支曲率发散。 |
| C-01 | PASS | V163 纯磁 BI 分支读数复算 | v²>0，h−fh' 中心发散。 |
| C-02 | BOUNDARY | 一般 dyonic 特征速度未给出 | 本册不代造完整速度矩阵，也不外推全局 Cauchy 稳定。 |
| C-03 | BOUNDARY | BI 标度 b 是外部 UV 常数 | b 不是本库第一性导出，不得当统一预测。 |
| D-01 | PASS | 红线七项保持 | 0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。 |
| D-02 | INFO | 不重跑来料程序、不改治理工具 | 不改 verify.py，不跑 refresh_catalog，不做 git。 |

## 六、边界

- 本册只审完整双不变量 BI 的静态球对称 dyonic Coulomb ansatz，不写“所有 BI/所有 NLED”的普遍 no-go。
- 局部检验速度非负不等于全局 Cauchy 稳定。
- BI 标度 \(b\) 是外部 UV 常数，不是本库第一性产出。
- 非零磁通量不能穿过光滑无源可收缩球面保持非零；中心正则度规不等于完整规范场正则或真实粒子构造。

## 七、交接

下一步若继续空间几何攻破，须换更强定义域：

1. 其它 UV 完化（非 BI）；
2. 动态非球对称 PDE；
3. 无磁荷拓扑/壳层构造；
4. 非最小耦合 NLED–Ricci；
5. 明确可证伪读数与独立实验对照。

> 红线：本册是“完整双不变量 BI 是否解除空间几何中心障碍”的机器审计，不是完成声明。电分支域终止与纯磁分支曲率发散只否定该静态 dyonic 球对称封装，不否定寻找统一动力学的方向。

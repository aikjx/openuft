# TUFT-r464 完整双不变量BornInfeld球对称dyonic 空间几何审计 2026-12-06

- `README.md` SHA256：`9ead9c353dd667e43f021e1b61bbb562144fdd7ceeb4630105e791b91780ab96`
- `判定_TUFT-r463-双不变量dyonic球对称封装_空间几何推广三难_全维审计_2026-12-06.md` SHA256：`08194294b6404329aa72e9113a53666c77cc954b2e378191e1504d3383ad090f`
- `整理_ROOT_V163_非线性电动力学与引力联合审计_核心理论公式_2026-11-26.md` SHA256：`b0bff210c11d08ae87eeec416720a6659d1cf10f491259b8b3f47476a0ec8cfc`
- `整理_算法联盟_空间几何攻破路线总账_2026-12-06.md` SHA256：`606bff8589d089345c522e83aee60a98a71fed769986c9cb043f5cad01933e78`
- 裁定：`FULL-BI-DYONIC-GEOMETRY-AUDIT--ELECTRIC-BRANCH-DOMAIN-ENDS-BEFORE-CENTER--PURE-MAGNETIC-BRANCH-CENTER-CURVATURE-DIVERGES--0OF6-UNCHANGED`
- 条目：10；守卫：12/12

| ID | 状态 | 标题 | 摘要 |
|---|---|---|---|
| A-01 | PASS | BI 单不变量边界与 r463 未处理项锁定 | V163 原文明确 BI 一栏只指 H(F)=√(1+2F)−1 的单不变量纯磁分支，不是完整双不变量 BI；r463 把完整双不变量 BI/UV 完化列为下一步开放项。 |
| A-02 | INFO | 定义域限定为完整双不变量 BI 与静态 dyonic Coulomb ansatz | 采用 L_BI=b²(1−√(1−2X/b²−Y²/b⁴))，X=(E²−B²)/2，Y=E·B，E=Q_e/r²，B=Q_m/r²；只判静态球对称中心正则性，不构造真实粒子。 |
| B-01 | PASS | 完整双不变量 BI 判别式可精确分解 | 对 dyonic Coulomb 场，BI 根号内 S=(1−Q_e²/(b²r⁴))(1+Q_m²/(b²r⁴))。192 组 Fraction 参数逐项核对与 1−2X/b²−Y²/b⁴ 精确相等。 |
| B-02 | PASS | Qe≠0 dyonic BI 在到达中心前失去实根定义域 | S=(1−Q_e²/(b²r⁴))(1+Q_m²/(b²r⁴))。若 Q_e≠0，r⁴=Q_e²/b² 处 S=0，更小的 r 使 S<0，BI 平方根不再实；静态 dyonic Coulomb 解不能延伸到 r=0。 |
| B-03 | FAIL | 完整双不变量 BI 不给出中心正则的 dyonic 粒子 | Q_e≠0 分支在有限临界半径终止；Q_e=0 退化为 V163 单不变量纯磁分支，其中心曲率发散。两者均无中心完整规范场正则解。 |
| C-01 | PASS | V163 纯磁 BI 分支读数被独立复算 | h=√(1+2f)−1 给 v²=1/(1+2f)>0；x=10^-2…10^-5 时 h−fh' 逐档约增 10 倍，中心曲率发散。该分支与 V163 原文一致。 |
| C-02 | BOUNDARY | 一般 dyonic 特征速度仍未由本册给出 | 本册用定义域终止与纯磁子流形曲率足够判中心正则性；一般 dyonic BI 的完整特征速度矩阵不在 V162/V163 给定公式内，本册不代造。 |
| C-03 | BOUNDARY | BI 标度 b 是外部 UV 常数 | b 不是 TUFT 或本库第一性导出；把它作为外部 UV 完化输入，不得写成统一理论的新预测。局部特征速度非负也不等于全局 Cauchy 稳定。 |
| D-01 | PASS | 红线七项逐项保持 | 本册只审完整双不变量 BI 的静态球对称 dyonic 定义域问题，不产生四力统一方程、实验验证或可证伪读数；0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。 |
| D-02 | INFO | 不重跑来料程序、不改治理工具 | 本册只读四份来源，不执行 V163 run_all/verify，不改 verify.py，不跑 refresh_catalog，不做 git。 |

## 关键读数
- `bi_discriminant`: `{"L_BI": "b^2(1 - sqrt(1 - 2X/b^2 - Y^2/b^4))", "S": "1 - 2X/b^2 - Y^2/b^4", "checked_cases": 192, "factorization": "(1 - Qe^2/(b^2 r^4))(1 + Qm^2/(b^2 r^4))"}`
- `dyonic_domain`: `{"critical_r4": "Qe^2/b^2", "rows": [{"Qe2": "0/1", "Qm2": "0/1", "S_above_critical_positive": true, "S_below_critical_negative_or_na": true, "b2": "4/1", "critical_r4": "0/1", "reaches_r_zero": true}, {"Qe2": "0/1", "Qm2": "1/1", "S_above_critical_positive": true, "S_below_critical_negative_or_na": true, "b2": "4/1", "critical_r4": "0/1", "reaches_r_zero": true}, {"Qe2": "0/1", "Qm2": "3/1", "S_above_critical_positive": true, "S_below_critical_negative_or_na": true, "b2": "4/1", "critical_r4": "0/1", "reaches_r_zero": true}, {"Qe2": "1/1", "Qm2": "0/1", "S_above_critical_positive": true, "S_below_critical_negative_or_na": true, "b2": "4/1", "critical_r4": "1/4", "reaches_r_zero": false}, {"Qe2": "1/1", "Qm2": "1/1", "S_above_critical_positive": true, "S_below_critical_negative_or_na": true, "b2": "4/1", "critical_r4": "1/4", "reaches_r_zero": false}, {"Qe2": "1/1", "Qm2": "3/1", "S_above_critical_positive": true, "S_below_critical_negative_or_na": true, "b2": "4/1", "critical_r4": "1/4", "reaches_r_zero": false}, {"Qe2": "2/1", "Qm2": "0/1", "S_above_critical_positive": true, "S_below_critical_negative_or_na": true, "b2": "4/1", "critical_r4": "1/2", "reaches_r_zero": false}, {"Qe2": "2/1", "Qm2": "1/1", "S_above_critical_positive": true, "S_below_critical_negative_or_na": true, "b2": "4/1", "critical_r4": "1/2", "reaches_r_zero": false}, {"Qe2": "2/1", "Qm2": "3/1", "S_above_critical_positive": true, "S_below_critical_negative_or_na": true, "b2": "4/1", "critical_r4": "1/2", "reaches_r_zero": false}, {"Qe2": "5/1", "Qm2": "0/1", "S_above_critical_positive": true, "S_below_critical_negative_or_na": true, "b2": "4/1", "critical_r4": "5/4", "reaches_r_zero": false}, {"Qe2": "5/1", "Qm2": "1/1", "S_above_critical_positive": true, "S_below_critical_negative_or_na": true, "b2": "4/1", "critical_r4": "5/4", "reaches_r_zero": false}, {"Qe2": "5/1", "Qm2": "3/1", "S_above_critical_positive": true, "S_below_critical_negative_or_na": true, "b2": "4/1", "critical_r4": "5/4", "reaches_r_zero": false}]}`
- `entry_counts`: `{"BOUNDARY": 2, "FAIL": 1, "INFO": 2, "PASS": 5}`
- `guard_pass`: `12`
- `guard_total`: `12`
- `pure_magnetic_bi`: `{"h": "sqrt(1+2f)-1", "rows": [{"f": "1.000000E+8", "h_minus_fhprime": "7.070067864898E+3", "v2": "4.999999975000E-9", "x": "1.000000E-2"}, {"f": "1.000000E+12", "h_minus_fhprime": "7.071057811871E+5", "v2": "4.999999999998E-13", "x": "1.000000E-3"}, {"f": "1.000000E+16", "h_minus_fhprime": "7.071067711865E+7", "v2": "5.000000000000E-17", "x": "1.000000E-4"}, {"f": "1.000000E+20", "h_minus_fhprime": "7.071067810865E+9", "v2": "5.000000000000E-21", "x": "1.000000E-5"}], "source_claim": "finite total mass, divergent center curvature, positive checked v²", "successive_growth_ratios": ["1.000140019444E+2", "1.000001400073E+2", "1.000000014001E+2"], "v2": "1/(1+2f)"}`
- `redline`: `{"L3_not_implies_L4": true, "L3_zero": true, "UFT3_zero": true, "completion_0_of_6": true, "coverage_0_of_22": true, "gravity_four_force_correct_equations_zero": true, "validated_zero": true}`
- `source_anchors`: `{"README.md": {"all": true, "hits": 3, "total": 3}, "判定_TUFT-r463-双不变量dyonic球对称封装_空间几何推广三难_全维审计_2026-12-06.md": {"all": true, "hits": 2, "total": 2}, "整理_ROOT_V163_非线性电动力学与引力联合审计_核心理论公式_2026-11-26.md": {"all": true, "hits": 2, "total": 2}, "整理_算法联盟_空间几何攻破路线总账_2026-12-06.md": {"all": true, "hits": 2, "total": 2}}`
- `source_sha256`: `{"README.md": "9ead9c353dd667e43f021e1b61bbb562144fdd7ceeb4630105e791b91780ab96", "判定_TUFT-r463-双不变量dyonic球对称封装_空间几何推广三难_全维审计_2026-12-06.md": "08194294b6404329aa72e9113a53666c77cc954b2e378191e1504d3383ad090f", "整理_ROOT_V163_非线性电动力学与引力联合审计_核心理论公式_2026-11-26.md": "b0bff210c11d08ae87eeec416720a6659d1cf10f491259b8b3f47476a0ec8cfc", "整理_算法联盟_空间几何攻破路线总账_2026-12-06.md": "606bff8589d089345c522e83aee60a98a71fed769986c9cb043f5cad01933e78"}`
- `verdict`: `"FULL-BI-DYONIC-GEOMETRY-AUDIT--ELECTRIC-BRANCH-DOMAIN-ENDS-BEFORE-CENTER--PURE-MAGNETIC-BRANCH-CENTER-CURVATURE-DIVERGES--0OF6-UNCHANGED"`

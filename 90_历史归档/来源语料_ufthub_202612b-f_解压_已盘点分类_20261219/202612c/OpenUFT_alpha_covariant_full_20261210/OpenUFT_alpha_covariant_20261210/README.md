# OpenUFT / ROOT — 协变螺旋、精细结构常数与电荷动力学
日期：2026-12-10。研究增量，不是已证实统一场论。

仅 c=1；[ħ]=ML，[G]=L/M。使用 (-+++) 度规；规范联络为单位电荷归一化，F=dA。

## 复现
Python 3.9+，仅标准库。运行 `python tests/verify.py`。实际测试输出见 validation.txt。历史 ZIP 仅 CRC 检查，不声称重新运行其代码。history/ 包含本环境六份历史归档（内部可能有重复嵌套归档）。

## 文件
- research/01_covariant.md：协变几何、质量、宇称和拓扑审计。
- research/02_qed.md：电子真空极化、有效耦合与几何重参数化。
- research/03_dynamics.md：规范动能、候选动力学与可检验预测。
- research/04_status.md：修复记录、研究门禁和限制。
- research/references.md：公开参考资料。
- tests/verify.py：可重复的随机协变性检查、积分和弱场展开。
- SHA256SUMS.txt：除自身外的所有归档文件 SHA-256。

结论：可将几何比值构造为洛伦兹标量，并与 QED 耦合作数学映射；尚无独立动力学预测该比值，也未证明它是实际粒子的内部形状。无完整四力统一、无 G/ħ/α 独立预测。未修改远端仓库。

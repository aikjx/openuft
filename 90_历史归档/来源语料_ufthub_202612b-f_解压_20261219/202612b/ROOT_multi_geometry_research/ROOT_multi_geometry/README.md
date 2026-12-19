# ROOT / openuft 多重空间几何封装研究（2026-12-05）

本轮目标：延续空间本源、光速激发、物质拓扑封装假说，解决单 CP1 电磁场的秩限制；审计动力学、拓扑、引力、规范群。**未完成四力统一，未得到独立物理常数预测。**

- `research/derivation.md`：完整推导、反例、候选作用量、后续验收门槛。
- `tests/verify.py`：SymPy 符号与 NumPy 数值检查（19 项断言；其中 2 项各 200 个随机样本）。
- `tests/results.txt`：本次实际执行记录。
- `history/ROOT_Hopf_research.zip`：上一轮原始研究包，CRC 检查通过，保留原件；本轮未重跑旧包测试。
- `requirements.txt`：实测依赖版本。

运行：解压，进入目录，执行 `python -m pip install -r requirements.txt`，随后执行 `python tests/verify.py`。Windows/Linux/macOS 均可采用 Python 3.10+；本轮仅在当前 Linux 环境测试。没有直接修改 openuft 远程仓库。本文是研究草稿，不宣称新定理首创性或实验发现。

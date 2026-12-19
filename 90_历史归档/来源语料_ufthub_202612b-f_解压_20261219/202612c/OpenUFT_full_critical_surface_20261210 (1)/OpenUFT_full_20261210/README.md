# OpenUFT / ROOT — 全维固定点与尺度场审计（2026-12-10）

研究增量，不是已完成四力统一的证明。只采用 c=1；G 与 ħ 保持独立量纲。以当前可取得的四份历史压缩包为基线，原样归档（其中上一轮总包内含前三份，属于有意重复）。没有修改远端仓库。

## 阅读顺序
1. research/01_fixedpoint.md：完整四变量截断、稳定性矩阵、紫外临界轨迹和精算反例。
2. research/02_scale_field.md：Jordan/Einstein 参考系、真空退化、质量生成和第五力实验门禁。
3. research/03_audit_roadmap.md：前期结论、边界、后续研究与验收。
4. research/references.md：公开文献。
5. tests/verify.py、validation.txt、history_validation.txt：实际测试和历史回归。

## 一键复核
Python 3.10+（本次使用本机 Python 及 NumPy/SciPy/SymPy）。在隔离虚拟环境中安装 `pip install -r requirements.txt` 后，执行 `python tests/verify.py`，或执行 `python verify_all.py` 验证文件哈希、历史包并重新运行全部脚本。安装依赖需要可访问的软件源。Windows/Linux 使用相同 Python 命令。

当前结论：四变量候选截断仅有一个无关方向；确定该方向的完整临界轨迹仍依赖 B,C 和交叉尺度；B=C=1 基准不符合低能输入；共同尺度场在精确经典尺度对称且所有物质质量同尺度时无直接非导数标量耦合，但真空尺度仍未决定。没有独立预测 G、α、ħ、真实粒子谱或完成量子引力。

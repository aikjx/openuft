# ROOT-GEO II / 2026-12-14

从几何纹理与反馈作用量搜索静态主动荷—能量一致性，并构造全局坍缩反例。候选研究，不是四力统一证明。

## 复算
Python 3.11+；`python -m pip install -r requirements.txt`，然后 `python src/solve.py`、`python src/verify.py`。Linux/macOS `bash run.sh`，Windows `run.bat`。本机 Linux 实测；Windows 未实测。

- docs/derivation.md：完整推导、单位、稳定性反例及下一步。
- src/solve.py：球对称非线性耦合边值问题、连续参数分支扫描和收敛检查。
- src/verify.py：独立符号代数、缩放极限、SI 量纲及弱场偏折。
- results/：原始 CSV、JSON、求解日志（包括失败分支）。
- history/：前一版原始 ZIP。

参数 A=B=1, C=0.2 是数值实验选取，不是自然常数。L0 和 E0 保留独立、尚未确定；真实 c=299792458 m/s。代码中的无量纲变量是显式单位换算。总计 269/269 检查通过（118+145+6）；其中重复分支检查不应当作独立物理验证。三种 gamma 共 28 个成功比较解，另有 2 个较强耦合求解失败，不能据此宣称临界点。模型存在严格的全局坍缩反例。没有运行全三维时间演化、实际观测拟合、量子化或 GitHub 提交。

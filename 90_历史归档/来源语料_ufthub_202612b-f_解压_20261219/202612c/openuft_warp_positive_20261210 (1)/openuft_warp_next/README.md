# OpenUFT / ROOT — 正能量时空运输研究增量
2026-12-10。仅设 c=1，保留 G、ℏ；计算使用长度尺度 L 与对应无量纲变量，不假定 G=1。

## 运行
Python 3.10+；`python -m pip install -r requirements.txt`；`python tests/verify.py`。输出 `results/verification.json`。

## 内容
- research/derivation.md：约束、ADM 能量、动量积分、lapse、Maxwell 筛选与后续工作。
- tests/verify.py：径向共形初始数据的九组数值检查。
- results/verification.json：实际运行结果。
- history/openuft_warp_20261210.zip：上一轮原始归档，未修改；历史结果未全部重新审计。

本包不宣称发现超光速解、四力统一、真实电磁源或稳定可控气泡。未合并远程仓库。径向初始数据不是运输过程；仅求解约束，未求解全部演化方程。首次残差收敛检查因同一离散格式的残差已接近机器精度而失败，改用宽步长差分检验后通过。截断半径 x=12，未做严格误差上界证明。

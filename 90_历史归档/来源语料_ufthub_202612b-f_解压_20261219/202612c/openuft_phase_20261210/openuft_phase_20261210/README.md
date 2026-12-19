# OpenUFT / ROOT — 相位封装微观动力学审计

2026-12-10 · 研究增量（不是已证实的统一场论）

- `research/derivation.md`: 推导、限制、文献和下一步。
- `tests/verify.py`: SymPy 符号校验、量纲校验、12,012 个色散采样、1000 个正定 Hessian 样本。
- `results/verification.json`: 实际运行输出。
- `history/`: 三轮历史 ZIP，仅检查归档完整性，没有重新验证所有历史实验。

执行：`python -m pip install -r requirements.txt`，再运行 `python tests/verify.py`。
采用 c=1；保留 ħ 与 G。数值采样使用无量纲频率和波数，不设置 ħ=G=1。
未进行远程仓库写入或真实实验，未解决四力统一、G 与 α 的独立预测或超光速运输。

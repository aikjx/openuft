# ROOT / openuft — 常数、质量与电荷审计（2026-12-16）

本轮增量研究包。仅理论推导采用 c=1，保留 ħ 与 G 的独立量纲；数值核对使用 SI。不是已完成的统一场论，不是历史成果全集，也未推送 GitHub。

运行（Windows/Linux，Python 3.8+，无第三方依赖）：

```sh
python audit.py
python -m unittest -v
```

- `research.md`：推导、反例和新研究路径
- `audit.py`、`test_audit.py`：数值复现及回归检查
- `formula_results.csv`、`results.json`：CODATA 2022 输入与计算输出
- `validation.txt`：本次实际执行的测试记录
- `sources.md`：来源及未获取资料

阻塞：原文 G–N_A 方程仅以“图片”占位，无法复核。任何该公式的具体形式均未猜测。数值检查不等同于独立物理实验或形式化证明。

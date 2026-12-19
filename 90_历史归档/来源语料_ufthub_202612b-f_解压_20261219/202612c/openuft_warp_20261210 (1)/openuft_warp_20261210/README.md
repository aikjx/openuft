# OpenUFT / ROOT — 空间运输专项 2026-12-10
本包为独立研究增量，不是已验证统一场论，也未修改远程 openuft 仓库。仅归档本轮及上一轮有关假设摘要，未获取完整历史源码。

- research/derivation.md：数学推导、量纲、可证伪边界与下一步。
- tests/verify.py：符号积分、独立三维剪切积分、质量关系与尺度检查。
- results/verification.json：实际执行输出。
- requirements.txt：运行依赖。Python 3.10+，`python -m pip install -r requirements.txt`，`python tests/verify.py`。

c=1；G、ℏ 独立。SI 能量报告单独恢复 c。负能量积分是指定切片上欧拉观测者的能量密度体积分，不是 ADM 质量、燃料成本或可实现引擎。测试只检验数学模型，不构成实验。

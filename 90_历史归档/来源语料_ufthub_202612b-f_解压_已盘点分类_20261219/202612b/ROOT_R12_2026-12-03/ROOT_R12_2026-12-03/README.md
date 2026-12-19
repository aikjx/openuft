# ROOT R12 全维研究归档

- BOOK_R12.md：11章中文原创性审计、光子动力学与联合零检验研究稿。
- AUDIT.csv：核心公式族审计（A已知、B特定推导、C假设、X错误、O未完成）。
- SOURCES.md：文献对照及范围。
- code/verify.py：115项实际检查，mpmath 70位工作精度，NumPy 双精度。
- results/：实际运行结果和有限源 CSV。
- archive/：原样嵌套 R11 及以前归档。

Python 3.10+：`python -m pip install -r requirements.txt`，`python code/verify.py`。本轮 Linux 实测通过；Windows/macOS 未实测。运行脚本会更新 results/ 中报告，原发行哈希只用于初次解压核验。只设 c=1，保留 G、h、ħ。未完成大统一，没有新的实验数据，没有全球首创认证。详见书稿。

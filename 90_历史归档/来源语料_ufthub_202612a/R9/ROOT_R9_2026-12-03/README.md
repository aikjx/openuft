# ROOT R9 研究全集

只设 c=1，保留 h、ℏ、G。此包为候选理论研究及数学验证，未证明四力大统一。

- BOOK_R9.md：11章中文书稿，含 R1–R8 核心公式、R9 新推导及引用。
- code/verify.py：实际运行的符号及数值检查；80 位 mpmath，NumPy 波函数积分为双精度。
- results/verification.txt / .json / run.log：216/216 检查通过（含递归历史 ZIP CRC），0 失败。
- results/yukawa_tensor.csv：54 个三重重叠分量；18 允许，36 禁戒。
- archive/ROOT_R7_2026-12-03.zip：历史归档原样保留，含 R5/R2/R1。R8 核心推导并入书稿，不是逐字聊天档案。
- SHA256SUMS.txt：交付时文件哈希。重新运行验证会更新结果文件，请勿将更新后的哈希与初始交付哈希混为一谈。

运行（Python 3.10+）：

```
python -m pip install -r requirements.txt
python code/verify.py
```

Windows：双击 run_verify.bat（依赖需先安装）；Linux/macOS：`sh run_verify.sh`。当前仅 Linux 实际运行，其他系统脚本未实机验证。未执行新实验、未完成高维异常或 G/α 独立预测。R9 提供可编辑 Markdown/LaTeX 书稿，未另生成 PDF。

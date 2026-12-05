# ROOT R7 研究全集

- BOOK_R7.md：中文研究书稿（12章，数学公式可编辑）
- ROOT_R7_研究书.pdf：同一书稿的排版 PDF
- code/verify.py：R7 独立数学验证
- results/：实际测试报告、谱矩数据、历史测试复跑记录
- archive/ROOT_R5_2026-12-03.zip：历史包原样保留，内部继续包含 R2 及第一卷
- SHA256SUMS.txt：除自身外的文件哈希

## 运行
Python 3，安装 `python -m pip install -r requirements.txt` 后运行 `python code/verify.py`。Linux/macOS 可用 `sh run_verify.sh`，Windows 可用 `run_verify.bat`。本轮在 Linux 实际验证；Windows/macOS 启动脚本未实机验证。

研究不是已证明的四力统一。所有拟合反演、候选假设与严格数学结果分开标注。c=1，h、ħ、G 保留独立量纲。历史文档按原样保存，不代表历史假设获得实验证明。

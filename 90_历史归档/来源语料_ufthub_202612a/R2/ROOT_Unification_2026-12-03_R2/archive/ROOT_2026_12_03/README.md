# ROOT 2026.12.03 研究包

- `ROOT_研究书.pdf`：中文阅读版，含公式、章节目录和参考资料。
- `BOOK.md`：可编辑 Markdown + LaTeX 全文。
- `code/verify.py`：Python 3.8+ 标准库精算与断言；不依赖网络或 pip。
- `results/verification.json`：机器可读精算数据及全部测试。
- `results/verification.txt`：实际运行报告。
- `SHA256SUMS.txt`：文件完整性校验。

## 运行

在解压目录执行 `python code/verify.py`，Windows 也可运行 `py -3 code/verify.py`。输出将覆盖 results 下两份报告。PDF 可用 XeLaTeX 和 Pandoc 从 BOOK.md 重建，需安装 Noto Serif CJK SC 和 Noto Sans CJK SC。

## 研究边界

只设置 c=1，G 与 ħ 保留独立量纲。测试 PASS 不代表统一场论成立。微观动力学、规范群、质量谱、独立预测 G 与 α、量子引力与实验数据仍未闭合。文献核对依据公开网页和摘要；未获取原始实验数据。选择标量—电磁—引力有效作用量是本轮自主建模决策，不是用户原文已经证实的理论。未宣称数学结果为学术首创。

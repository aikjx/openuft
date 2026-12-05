# ROOT 大统一研究 · R2 全链路包

建议先读 `ROOT_R2_研究书.pdf`（新增研究卷），再读 `archive/ROOT_2026_12_03/ROOT_研究书.pdf`（完整保留的第一卷）。两个 Markdown 文件是可编辑数学原稿。此研究尚未证明四力大统一，也没有独立预测 G 或 α。

## 文件
- BOOK_R2.md：14章新研究，数学推导、反例、实验门槛、来源。
- ROOT_R2_研究书.pdf：新卷排版。
- code/verify.py：70位工作精度验证、CSV/JSON 报告生成。
- results/：实跑结果、新旧测试、跑动数据。
- archive/ROOT_2026_12_03/：完整旧卷、源码及校验。
- SHA256SUMS.txt：全包文件校验（不含自身）。

## 运行
Python 3.9+，Windows / Linux / macOS。在解压目录执行：

```sh
python -m pip install -r requirements.txt
python code/verify.py
python archive/ROOT_2026_12_03/code/verify.py
```

程序遇失败退出非零并记录报告。新旧测试分别 106/106、68/68；这些是数值检查，不是实验。重新运行可能更新报告；外层校验针对发布时文件快照。

Linux/macOS 校验：`sha256sum -c SHA256SUMS.txt`（macOS 可用 `shasum -a 256 -c SHA256SUMS.txt`）。Windows PowerShell 可用 `Get-FileHash -Algorithm SHA256 <文件>` 比对。

## 重要限制
仅 c=1；h=2πħ，两者不独立。G、ħ 均保留量纲。G、α 反演参数不是独立预测。未接入原始实验数据、未完成共同紫外作用量、手征粒子谱、全量子一致性和完整四力统一。

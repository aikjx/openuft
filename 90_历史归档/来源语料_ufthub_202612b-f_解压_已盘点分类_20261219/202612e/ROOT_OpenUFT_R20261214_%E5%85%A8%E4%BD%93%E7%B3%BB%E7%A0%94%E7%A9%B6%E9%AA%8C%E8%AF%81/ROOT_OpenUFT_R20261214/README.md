# ROOT / OpenUFT — R2026.12.14 全体系研究与可复现审计

本次交付目标：把可获得的历史 ROOT 主要公式、当前 ROOT-G 候选模型、现有物理约束及新的可证伪路线合并为研究工程。只取 c=1；G、ħ 始终独立，不把电磁单位偷偷归一化。**没有宣称解决四力统一或量子引力。**

## 阅读顺序
- `docs/01_理论总纲与推导.md`：几何、质量、场方程、常数、量子和宇宙学。
- `docs/02_新突破路线与反例.md`：CP¹ 不可能性、局部双相位表示、光状场反例、标量匹配、V119 非唯一性。
- `docs/03_实验与攻坚路线.md`：观测协议、判决标准、后续工作。
- `docs/formula_ledger.csv`：核心公式审计账本，按状态分类。
- `docs/core_equations.tex`：LaTeX 数学摘要源文件（未编译 PDF）。
- `docs/references.md`：文献及历史材料范围。
- `src/verify.py`：实际执行的符号、有理数和数值验证；`results/` 包含运行结果与精算表。
- `tests/test_verify.py`：自动测试；`run.sh` / `run.bat`：复算入口；`MANIFEST.sha256`：内容指纹。

## 运行
Python 3.10+。建议虚拟环境，安装 `python -m pip install -r requirements.txt`，执行 `python src/verify.py`，再执行 `python -m unittest discover -s tests -v`。脚本无需联网，运行时重写 results 内的验证结果与数值表。Linux/macOS 可 `bash run.sh`，Windows 可双击 run.bat（需 PATH 中已有 Python）。

## 判决标签
ESTABLISHED 已知数学/物理结构；CONDITIONAL 候选模型中可推导；REJECTED 按所述强命题存在反例或量纲错误；OPEN 未解决；UNSPECIFIED 定义不足。程序通过仅代表本次所列检查通过，非形式化定理证明、非实验通过、非全仓库审计。

## 范围
基于当前对话、历史研究摘要及检索到的《全链路审计与新增推导》《ROOT V134》等材料，不代表已获取所有历史 ZIP 或 GitHub 完整代码。此 ZIP 为独立研究交付，未自动提交远程仓库。未进行原始卫星/实验数据拟合、全非线性数值相对论、格点 QCD 或 UV 量子化。

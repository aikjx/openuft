# ROOT 与 openuft 综合研究

本册从 [UFE-1](../../07_统一场方程/README.md) 和[归一正本](../../统一场论理论体系与方程_归一正本_2026-11-09.md)出发，接续 ROOT 的几何、规范谱、近地引力、非线性电动力学和带电约化模型。

| 入口 | 内容 |
|---|---|
| [研究论文](paper.md) | 共同作用量变分、标准模型极限、精确电磁引力解、近地联合探针、R19 阈值定理 |
| [四编十二章书稿](../../书籍/07_ROOT统一场论_方程与证据/book.md) | 从基础定义到量子一致性、实验与可复算方法 |
| [全体系目录](CATALOG.md) | 22 个本地模块、9 条外部路线、历史 ROOT 批次及原有证据台账 |
| [来源版本](SOURCES.md) | 原卷入口、ROOT 两套编号、原始文献、R19 来源记录 |
| [观测方案](OBSERVATIONS.md) | 地球轨道、重力梯度与钟差的联合检验 |
| [复算结果](计算结果/verification.json) | 符号验算、精确反常和 70 位高精度数值检查 |
| [地球模型](计算结果/earth_yukawa.csv) · [R19 阈值扫描](计算结果/r19_monotonicity.csv) | 逐点数据，列名标明定义和单位 |
| [论文阅读版](出版稿/openuft-research-paper.html) · [书籍阅读版](出版稿/openuft-research-book.html) | 可离线浏览和打印的 HTML，公式使用原生 MathML |

[论文 §3.1](paper.md) 给出无源平面波的偏振不可辨识性定理。固定强度与度规时，任意偏振演化都满足 Maxwell 方程并产生相同曲率，带电探针仍能区分场强。

[论文 §3.2](paper.md) 给出同一度规下的局部对偶分类。非零型场与有扭转零型场只剩常数对偶角，无扭转零型场允许沿零超曲面标签变化的对偶角。

在 openuft 根目录运行。旧分支的专用复算入口可在来源目录中找到。

~~~sh
python -m pip install -r 04_公共成果/ROOT_综合研究/requirements.txt
python -B 04_公共成果/ROOT_综合研究/verify.py
python -B 04_公共成果/ROOT_综合研究/catalog.py --check
python -B verify.py
~~~

在已有 Pandoc 的环境可运行 `python -B 04_公共成果/ROOT_综合研究/publish.py` 更新两份阅读版。

本册采用 $c=1$，保留 $\hbar$ 与 $G$。精算数据中的地球输出恢复了 SI。共用低能作用量可复核，R19 阈值和地球 Yukawa 关系限定在各自模型的假设内。含引力的四力统一仍开放，真实任务数据的联合拟合尚待执行。

# ROOT-GEO VI.1 | 2026-12-15

论文级研究草稿与可复算工程。**未完成物理大统一证明，未同行评议。**

## 交付
- `paper/ROOT_GEO_VI.pdf`：中文论文，含英文标题、摘要、推导、图、表、13 条参考文献及限制。
- `paper/ROOT_GEO_VI.tex`：完整 LaTeX 源码，需 XeLaTeX + ctex；图引用 `results/running.png`。
- `src/audit.py`：精确符号与单圈阈值逆向求解，随机种子 20261215。
- `results/audit.json`：32/32 程序检查，250 组适配标架矩阵，4 组精确 boost，1000 个群速度样本；11011 个阈值组合点，446 个条件匹配点（14 种表示对）。
- `results/threshold_scan.csv`、`representations.csv`、`sensitivity.csv`：原始计算表。
- `results/run.log`、`initial_failure.txt`、`latex_build.log`：运行及编译记录。
- `history/`：V 版历史 ZIP 原样保留，其内部含 IV 及更早版本的嵌套归档；不是全历史重新验算。

## 复算
Python 3.13.5 环境验证。Windows 使用 `run.bat`，Linux/macOS 使用 `bash run.sh`；或者在项目根目录执行 `python -m pip install -r requirements.txt` 和 `python src/audit.py`。依赖需联网安装。论文构建：进入 `paper`，执行 `xelatex ROOT_GEO_VI.tex` 两次。Windows 实机、GPU 和其他依赖版本未测试。

## 核心结论
混合联络可按标架分解为对称与反对称张量，在平直零背景的特定二次动力学中分别有 5 与 3 个健康传播极化；完整相互作用约束尚未证明。三种规范耦合可通过双阈值单圈拟合相交，但阈值没有从几何独立计算；引力不在这个匹配中。完整质量简并 SU(5) 多重态不能修复单圈相对差。所有结论采用真实 SI 光速，G 与 ħ 独立。无真实观测拟合，无完整量子引力，无最终粒子谱或基本常数独立预测。

## 完整性
在项目根目录 `sha256sum -c MANIFEST.sha256` 可检查交付文件（运行复算会重写结果与图）。

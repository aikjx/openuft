# 来源、版本与覆盖边界

## openuft 内的研究链

| 来源 | 核读内容与定位 |
|---|---|
| [归一正本](../../统一场论理论体系与方程_归一正本_2026-11-09.md) · [UFE-1](../../07_统一场方程/README.md) | 共同作用量、标架方程、判定标准。本册改用仅 $c=1$ 的量纲表达 |
| [四力的概念与公式层](../../07_统一场方程/00_统一场方程.md) · [UFE-2 独立候选](../../07_统一场方程/空间螺旋几何化统一场论/README.md) | 方程的适用范围、光速螺旋和曲率挠率的闭合边界 |
| [r429 的 V119 五高度重算](../算法联盟_全维自洽与归一化/判定_TUFT-r429-ROOT_V119五高度离散谱判据与1_3耦合映射_全维审计_2026-11-21.md) | 本册地球数值的参数锚点。此处的新正混合判据施加在归一化**势**，r429 的多项式乘指数子式施加在**力** |
| [V162–V163 联合审计](../本项目_全维自洽与归一化/整理_ROOT_V163_非线性电动力学与引力联合审计_核心理论公式_2026-11-26.md) · [V163 原件](../../90_历史归档/来源语料_ufthub_ROOT_V163-V163_202611j/V163/README.md) | 脉冲、应力、纯磁模型传播、奇异性和质量积分。包内 V162 作为历史原件 |
| [R 链公式集](../本项目_全维自洽与归一化/整理_ROOT_R1-R10_核心公式理论全集_2026-12-03.md) · [R 链证据表](../本项目_全维自洽与归一化/整理_ROOT_R1-R10_理论体系总结与证据分级_2026-12-03.md) | R1、R2、R5、R7、R9、R10 六个可见独立原卷。按原资料，R3/R4 已并入 R5，R6 并入 R7，R8 并入 R9 |
| [R11–R18 续卷](../../90_历史归档/来源语料_ROOT_R11-R18_20261204/README.md) | 以 R18 保存完整嵌套链，逐卷核验交付哈希。正文接入投影 Berry 曲率、辅助光子、KK 通量、Maxwell 局域化、双拓扑和带电相位 |
| [R 链阈值独立性审计](../本项目_全维自洽与归一化/判定/判定_TUFT-r450_R链三力统一零自由度与阈值非预言_精算_2026-12-04.md) · [SO(10) 的 RG 与质子衰变审计](../算法联盟_全维自洽与归一化/判定_TUFT-r459-SO10二圈RG与联合质子衰变_全维审计_2026-11-26.md) | 标定自由度、相对阈值、重谱、干涉及跨扇区预测 |
| [书籍索引](../../书籍/README.md) · [正式独立体系](../../01_独立体系/README.md) · [归档总入口](../../90_历史归档/README.md) | 供逐卷深入和补录，目录登记表示可定位 |

V 系列批次标签按对应目录原名读取。R 系列使用另一套版本编号。文件或包同名时，用内容与 SHA-256 判断来源。仓储中的 V119 黎曼螺旋包 README 讨论周期算子，而近地数据所用的 V119 地球候选已由 r429 单独审计和复算。

## ROOT R19 带电约化来源

从现有 verify.py 的第 1–91 行抽取能量、球形电容、临界方程、约化条件和参考参数。其版本为 29，关联校验清单版本为 5，清单记录 code/verify.py 的 SHA-256 为 2c76cd80c507587bd1d1797234c2a2ae88738cc0dee2143b266a89dd4dab64b6。该值是上游记录，原文件字节未在本机取得和校验。独立重算使用本项目的 [verify.py](verify.py)。

| 可读取的来源文件 | 版本 | 用途 |
|---|---:|---|
| [verify.py](https://chatgpt.com/library?file_id=libfile_e20e07f861c4819187a7f18c61d1f659&account_id=personal) | 29 | 约化方程、五组参数、70 位参考实现 |
| [verification.txt](https://chatgpt.com/library?file_id=libfile_4864ae51e9bc8191a6dad7f0fe104944&account_id=personal) | 29 | 上游记录 PASS 277/277，本轮单独报告本项目断言 |
| [thresholds.csv](https://chatgpt.com/library?file_id=libfile_96d8ecf95c7c819199a3dafbdbaf8ccc&account_id=personal) | 1 | 临界半径与电荷锚点 |
| [mass_threshold_scan.csv](https://chatgpt.com/library?file_id=libfile_d650cc06a824819194884d2adceb37fa&account_id=personal) | 1 | 质量扫描和渐近上限锚点 |
| [charge_scan.csv](https://chatgpt.com/library?file_id=libfile_36b0b77d53a08191a69c69e9ddfeb5f6&account_id=personal) | 1 | 定电荷的半径、能量与频率 |
| [SOURCES.md](https://chatgpt.com/library?file_id=libfile_738f84391fc48191807fb2912f8ea084&account_id=personal) · [SHA256SUMS.txt](https://chatgpt.com/library?file_id=libfile_1258ff7ff804819181337f7ac57abe61&account_id=personal) | 14、5 | 文献与完整包的上游清单 |

R19 的可读公式、运行证据和样本已接入本册。其清单登记的 R18 哈希与已归档的 R18 一致。当前工作区尚未取得 R19 的完整原包。V 系列的覆盖范围为仓库可见的归档和登记。

## 原始外部来源

- Particle Data Group，标准模型电弱精密约束。[Review of Particle Physics](https://pdg.lbl.gov/2024/reviews/rpp2024-rev-standard-model.pdf)
- John F. Donoghue，广义相对论低能有效理论。[Phys. Rev. D 50, 3874](https://doi.org/10.1103/PhysRevD.50.3874)
- David Tong，手征表示、规范场与反常背景。[The Standard Model](https://davidtong.org/teaching/standard-model/)
- Derek Harland 等，指定模型下的等旋态。[Isospinning Hopfions](https://arxiv.org/abs/1301.2923)
- L. Bernus 等，行星历表与 Yukawa 型引力检验。[Phys. Rev. Lett. 123, 161103](https://doi.org/10.1103/PhysRevLett.123.161103)
- ESA / NASA-JPL，任务数据产品。[GOCE Level 2](https://goce-ds.eo.esa.int/oads/access/collection/GOCE_Level_2) · [GRACE-FO Level 1B RL04](https://podaac.jpl.nasa.gov/dataset/GRACEFO_L1B_ASCII_GRAV_JPL_RL04)

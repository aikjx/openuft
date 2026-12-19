# OpenUFT — 量纲代数与常数枚举研究 2026-12-16

本包覆盖当前文章及可访问上一轮研究，不是整个历史仓库。仅 c=1；ħ、G 独立有量纲。SI 数值使用 CODATA 2022。

## 一键复现
- Rust 1.65+（建议当前稳定版），零依赖：`cargo test`，`cargo run --release`，输出 `rust_results/`。
- Python 3.9+，零依赖：`python reference.py`，`python verify.py`，输出 `results/`。
- Rust 编译器不在本环境中，且安装地址 DNS 解析失败；Rust 未编译、未运行。实际计算和测试由独立 Python 实现执行。Rust 输出需与 `results/` 比对；Python 含 Decimal 复核及近似不确定度列，Rust 只做 f64 搜索。

## 文件
- `src/main.rs`：Rust 有限枚举、量纲向量及单元测试
- `reference.py`：独立参考实现、精确矩阵秩、全枚举交叉核验、65位 Decimal 复算
- `verify.py`：几何恒等式、单位变换、数据计数检查
- `results/kernel.csv`：全部 10450 个合法非零整数向量（含倒数）
- `results/search.csv`：每阶段最佳10个数值候选（非全候选输出）
- `results/summary.json`、`results.log`、`validation.txt`：实际运行记录
- `research.md`：理论、完整基底及候选评估
- `formula_registry.tsv`：当前研究范围内已知定义、条件公式及被拒绝的公式
- `prior_constants_audit.zip`：实际可访问上一轮成果

## 限制
搜索是有限乘幂有理系数语法，不包含任意函数、多项式、超越函数、任意分数指数的全数值搜索。不是物理证明。对照网格不是正式 p 值，搜索范围为研究者选择，非预注册。无完整 CODATA 协方差矩阵，组合不确定度只作近似诊断。缺失原文章 G–NA 图，不能复核；未推送 GitHub。没有声称发现独立物理定律。

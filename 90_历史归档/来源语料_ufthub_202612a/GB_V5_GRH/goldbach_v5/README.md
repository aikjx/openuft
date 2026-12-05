# Goldbach V5 — GRH 后的正谱攻坚与整数复核
日期：2026-12-02。研究包，不是哥德巴赫猜想完整证明。

## 一键复现
需要 C++17 编译器（g++，Windows 可用 MinGW-w64）和 Python 3.10+；不需要第三方 Python 包或联网。
- Linux/macOS：`sh run.sh`；Windows：`run.bat`（需 PATH 中有 g++、python）。
- 默认上限 1,000,000。可通过 `sh run.sh 2000000` 或 `run.bat 2000000` 改为偶数 100..4,000,000。运行会覆盖 results 下结果；另存原始包以便对比。
- 结果说明：`RESEARCH.md`；原始结果 `results/counts.csv`（所有偶数的有序素数及素数幂计数、最小素数证人、中心区间证人；0 表示无中心证人）、`results/summary.txt`、`results/audit.json`。
- `SHA256SUMS` 用于验证原始归档内容（复现后输出可能变化）。Linux: `sha256sum -c SHA256SUMS`。

实际测试：Linux g++ C++17 和 Python；Windows/macOS 脚本未实机测试。没有运行 Lean，没有计算 Li–Liu 实际无限维算子的谱；有理数实验仅测试抽象不等式。论文与外部 Lean 源码仅引用，没有重新编译或全量形式化审计。

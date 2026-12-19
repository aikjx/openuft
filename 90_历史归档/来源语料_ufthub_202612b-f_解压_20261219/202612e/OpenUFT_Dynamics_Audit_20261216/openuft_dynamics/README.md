# OpenUFT 动力学攻坚增量 2026-12-16
仅 c=1；保留 hbar、G。模型归一化坐标并非设 hbar=1。
- research.md：理论、反证、条件、数值结果及参考资料。
- prior_research.zip：上一轮研究包（包含更早一轮）；prior_formula_registry.tsv：原46项分类。
- solve.py：SciPy 径向有限体积能量极小化；运行 `python solve.py`（依赖 numpy scipy）。
- verify.py：独立重算 CSV、量纲几何、解析试探上界、网格收敛；运行 `python verify.py`。
- Cargo.toml / src/main.rs：零依赖 Rust 径向结果校验器，运行 `cargo test && cargo run --release`。当前环境无 Rust，未编译执行；Rust 不是本轮数值求解器。
- radial_results.csv：8 次实际计算；profile_Q1000.csv、profile_Q10000.csv：细网格径向场。
- validation.txt：实际 Python 测试。
研究范围：此次模型为已知 Q-ball 类理论的独立复算，无新实验，不是四力统一或真实粒子预测。

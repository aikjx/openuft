# Goldbach Research / 哥德巴赫猜想攻坚

**状态：有限精算、恒等式和反例审计完成；强猜想尚未证明。**

Python 3.8+（建议 3.11+），不需要第三方库。解压后在目录下运行：

```sh
python src/verify.py --limit 10000000 --conv 200000
python src/audit_preprint.py
python src/test_verify.py
```

Windows 双击 `run.bat`；Linux/macOS 执行 `sh run.sh`。实际测试环境 Linux/Python 3.13；其他平台未实测。自定义 `--limit`、`--conv` 为偶数且 4≤conv≤limit；卷积使用大整数平方，范围扩大可能明显增加 CPU 和内存用量。运行会覆盖 results 中相应输出，SHA256SUMS 是交付时的快照，不是运行后的自动校验清单。没有网络依赖。

- `docs/research.md`：完整数学推导、审计结论、来源及尚未解决的问题。
- `src/verify.py`：穷举分解、独立整数卷积、奇偶校正、CRT 证书。
- `src/audit_preprint.py`：最新预印本的四种计数模式反例。
- `src/test_verify.py`：边界与独立方法的单元测试。
- `results/summary.json`：本次实测数据及见证流摘要。
- `results/exact_counts.csv`：至 200000 每个偶数的有序和无序表示数。
- `results/minimal_prime_records.csv`：最大最小素数的递增记录，不是全部分解列表。
- `results/preprint_pattern_audit.csv`：原文等式的反例。
- `results/crt_obstruction.json`：固定窗口同时失效的整数证书。

结果可复核，不将有限验证当作无限证明。

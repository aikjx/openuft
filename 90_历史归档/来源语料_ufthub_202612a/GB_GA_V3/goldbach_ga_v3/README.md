# GA V3：哥德巴赫猜想论文与确定性素数生成实验室

> **研究状态：未证明强哥德巴赫猜想。** 随包附带的定理和算法证明均为有限数学事实。运行 20 万以内的全部偶数验证，不等于证明无穷多个偶数的命题。

## 一、交付内容

- `paper/Goldbach_GA_V3.pdf`：可阅读的中文数学论文（公式、证明、实验、局限和文献）。
- `paper/Goldbach_GA_V3.tex`：可修改、可编译的 LaTeX 源文件（XeLaTeX + ctex + Noto Serif CJK SC）。
- `src/goldbach_lab/primes.py`：直接逐个生成素数、分段筛、普通筛、64 位确定性 Miller–Rabin、无范围限制的精确试除。
- `src/goldbach_lab/goldbach.py`：哥德巴赫无序配对、中心差平方筛、**小素数边界补偿**、CRT 局部密度、范围验证。
- `tests/test_goldbach.py`：标准库 `unittest` 测试，包括边界、伪素数、大整数、CRT 同余类和两种独立配对法。
- `scripts/run_all.py`：一键运行测试、有限验证、输出 JSON 记录。
- `results/`：本机实际测试结果、计数表和环境元数据。
- `docs/数学审计清单.md`：已证明、已测试、未证明内容的审计清单。

## 二、运行环境

需要 Python 3.9 或以上。**运行代码不需要 pip 安装第三方库**。源码运行示例（项目根目录）：

### Linux / macOS

```bash
PYTHONPATH=src python3 -m goldbach_lab primes --method incremental --count 30
PYTHONPATH=src python3 -m goldbach_lab primes --method segmented --limit 100000 --sample 15
PYTHONPATH=src python3 -m goldbach_lab check-prime --number 18446744073709551557
PYTHONPATH=src python3 -m goldbach_lab next-prime --after 1000000
PYTHONPATH=src python3 -m goldbach_lab goldbach --even 1000 --method sieve
PYTHONPATH=src python3 -m goldbach_lab goldbach --even 1000 --method centered
PYTHONPATH=src python3 -m goldbach_lab density --even 1000 --z 7 --show-survivors
PYTHONPATH=src python3 -m goldbach_lab verify --max-even 200000 --json results/manual_verify.json
PYTHONPATH=src python3 scripts/run_all.py
```

### Windows PowerShell

```powershell
$env:PYTHONPATH="src"
python -m goldbach_lab primes --method incremental --count 30
python -m goldbach_lab goldbach --even 1000 --method centered
python scripts/run_all.py
```

也可以双击 `run.bat` 在 Windows 命令行运行默认验证；Linux 可执行 `bash run.sh`。

## 三、直接生成素数的方法及正确性

**方法 A：增量生成器** `incremental_primes(count)`，只根据此前得到的素数，试除新候选到其平方根为止。它不需要素性黑盒、概率抽样或预置素数数据库，按从小到大的顺序输出前 `count` 个素数。论文中的定理给出了递推严格证明。

**方法 B：分段埃拉托斯特尼筛** `segmented_primes(limit, segment_size)`，使用 `sqrt(limit)` 以内的基础素数逐段排除合数，在 `O(segment_size + sqrt(limit))` 附加空间量级中枚举 `limit` 以下的全部素数；适合大量素数枚举。

**方法 C：确定性 64 位检查** `is_prime64(n)` 只接受 `0 <= n < 2**64`；使用经过有限范围验证的七个固定 Miller–Rabin 底数。**它不是证明任意位数整数素性的算法**，超出范围会拒绝输入。`is_prime_trial` 对 Python 任意大的非负整数逻辑正确，但很慢。

## 四、哥德巴赫的两个计算方法

`goldbach_pairs(n)`：生成小于等于 n 的全部素数，按 `p <= q` 查找精确素数对，处理 `2+2` 和 `p=q`。

`centered_exact_pairs(n)`：对 `n=2m`，先用 `m²-d²` 的小素数双侧筛，再**补回被误删的小素数边界**，得到与直接筛完全相同的精确结果。

为何需要边界补偿？因为 `14=3+11` 是合法解，却因积可被筛素数 `3` 整除而从普通粗筛中被删除。对于 `z=floor(sqrt(n-3))`，有严格恒等式：

```
真正无序素数对数 = 粗筛存活数 + 小素数边界补偿数
```

但 **`z=5` 时 `1000=473+527` 两端是合数**，所以小筛后的粗筛存活不代表双素数对。只有上面的足够大 `z` 与边界补偿合起来，才是有限精确算法。

## 五、已验证范围 / 可复现记录

- 12 项标准库单元测试：通过。
- 每个偶数 4、6、8、……、200000：共 **99999** 个，均找到一个合法素数对，未在该范围发现反例。
- 各种不同段大小的分段筛与普通筛交叉比对。
- 100000 以内素数计数：**9592**，两种筛法一致。
- 指定样本上的中心双侧筛与直接筛、CRT 计数完全一致。
- 这些只是本包的有限实验，不能替代对所有偶数的数学证明。

## 六、性能和安全边界

- `goldbach_pairs(n)` 和 `verify` 按 `n` 分配筛数组，需注意输入规模及内存；数值特别大时改用 `goldbach_witness(n)`，但这仍然只能验证一个有限输入。
- `density` 会显式枚举模 `Q` 的同余类，默认拒绝 `Q>2,000,000`，避免极大 CRT 周期导致不受控运行。
- `check-prime --method mr64` 禁止 `n>=2**64`；试除可处理任意位数但效率很低。
- 不含任何外部服务、远程网络请求或需要注册的 API。

## 七、研究下一步

必须建立**逐个偶数**有效的素数对下界（或圆法主项/余项的严格不等式）。局部根数、CRT 和有限验证本身不足以穿越筛法奇偶障碍。任何理论性突破均须以新的数学证明为证据。

参见 `docs/数学审计清单.md` 和论文文献章节。论文为研究笔记，不属于已获同行评审的原创哥德巴赫证明。

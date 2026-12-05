# ROOT R17 复现说明
研究主稿 BOOK_R17.md（Markdown/LaTeX 式纯文本），SOURCES.md 为文献对照。只令 c=1，保留 G、h、ħ。不是已完成的统一场论。
Python 3.10+，安装 `python -m pip install -r requirements.txt`，执行 `python code/verify.py`。也可运行 run_verify.sh 或 run_verify.bat（先安装依赖）。结果位于 results/。报告含历史 ZIP CRC 检查；未重跑历史程序。当前环境 Linux 验证，Windows/macOS 未实机验证。
SHA256SUMS.txt 是交付快照清单，重新运行可能改变报告文件内容；用 `sha256sum -c SHA256SUMS.txt` 检查解压后的原始快照。

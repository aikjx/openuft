# ROOT-SI R20261214
研究增量包：真实光速 SI、传播转换、局域封装、空间反馈、可证伪检验。

先读 docs/01、02、03。上一版原始包位于 history/，不修改其历史记录。没有 GitHub 提交，没有实测数据验证，也未完成四力统一。数值常数使用明确参考值，不是新的测量。

Python 3.11+，安装 `python -m pip install -r requirements.txt`，执行 `python src/verify.py`，结果写入 results/verification.json 和 results/precision.csv。Windows 可执行 run.bat，Linux/macOS 可执行 bash run.sh。实际运行环境为 Linux，其他平台尚未实测。SHA256 清单用于检查交付时文件；重新运行后结果文件可能改变。

# ROOT R5 全链路研究归档

入口：BOOK_R5.md（中文研究书稿，Markdown + LaTeX）。历史 R2 ZIP 原样嵌套保存，其中含第一、二卷 PDF 和旧验证文件。R3/R4 的核心公式及审计并入新版书稿，不伪造未创建过的旧版完整文件。

## 一键复现

Windows: `run_verify.bat`（已安装 Python 3）。Linux/macOS: `sh run_verify.sh`。
或者：`python -m pip install -r requirements.txt` 后 `python code/verify.py`。

依赖需事先可用或联网安装；本轮实际运行环境为 Linux，未实机执行 Windows/macOS 启动脚本。验证输出位于 results/。历史 ZIP 内部另有 SHA256 校验清单；外层 SHA256SUMS.txt 覆盖本轮全部文件（自身除外）。重新运行测试可能改写结果文件，原始哈希用于核验交付版本。

本轮自主选取已发表的规范—Yukawa 模型和局部双变量势示例。未证明 ROOT 的 UV 完成、G/alpha 独立预测、完整粒子谱或实验一致性。

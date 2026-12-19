# ROOT-GEO VII | 2026-12-15

论文级研究草稿。未同行评议，未证明最终四力统一。

- `paper/ROOT_GEO_VII.pdf` 与 `.tex`：辅助约束、嵌入真空秩障碍、仿射真空二次作用量、耦合独立性。
- `src/audit.py`：20项符号/数值检查，300组法向基变换；精确算术及固定随机种子。
- `results/`：实际运行日志、JSON、原始矩阵及标度数据。
- `history/`：上一版 VI ZIP 原样保留，内含更早归档；未重新运行历史测试。

## 复算
Python + NumPy + SymPy。运行 `python -m pip install -r requirements.txt` 后 `python src/audit.py`。Linux/macOS `bash run.sh`；Windows `run.bat`（未在 Windows 实机测试）。PDF 源码使用 XeLaTeX、ctex，进入 paper 运行 `xelatex ROOT_GEO_VII.tex` 两次。SHA256 清单校验的是交付时文件，复算会更新日志数据。

## 结论范围
混合联络可在选定作用量中精确代数消去，未恢复独立传播；纯平直环境嵌入的满秩第二基本形式与全法向零曲率不相容，仿射真空的最小诱导曲率作用量无通常二次法向传播。引力与规范系数依然独立。没有实验验证、真实全宇宙模拟、完整量子化、粒子质量谱预测或 GitHub 提交。参考文献仅定向检索。

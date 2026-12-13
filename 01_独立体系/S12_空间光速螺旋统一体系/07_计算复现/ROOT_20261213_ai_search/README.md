# ROOT AI search reproducibility
Read 03_跨体系研究/ROOT_20261213_AI科学发现方法与保拓扑搜索.md from the repository root.
Python 3, numpy 2.3.5, scipy 1.17.0, torch 2.10.0 CPU.
Run: python make_profile.py; python verify.py; python audit.py; python refine.py.
Candidate A is a NEGATIVE RESULT despite its local objective PASS; audit reveals physical interpolation energy rises. Candidate B passes short guarded descent with independent quadrature, not continuum stationarity. Floating point degree is a diagnostic. No Lean or physical validation.

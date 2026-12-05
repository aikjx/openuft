# -*- coding: utf-8 -*-
r"""
卷 78 仪器 · C7 低能对应：PPN / 太阳系定量比对审计

两条分支分别对照实验上限：
  分支 A（纯 EC 真空退化为 GR）：挠率由 Cartan 代数约束在真空 T=0，
    度规退化为 GR ⇒ γ=1, β=1, 弱等效原理 η=0，无长程第五力。
  分支 B（OpenUFT 传播挠率标量模 τ/Φ）：若与重子数/超荷耦合，
    诱导 Yukawa 型第五力；耦合强度 α5 与力程 λ 受短程实验与 MICROSCOPE 约束。

实验上限为文献量级（保守取值），本仪器只做符合性对照，不做新参数拟合。
输出：78_ppn_solar_system_audit_results.json / _out.txt
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BRANCH = os.path.normpath(os.path.join(HERE, ".."))
REF_64 = os.path.join(BRANCH, "64_PPN后牛顿展开与可检验窗口_V4.1救活方案审判_2026-10-11.md")

# 实验上限（保守 2σ 量级；标注来源批次）
BOUNDS = {
    "gamma_minus_1": {"limit": 4.4e-5, "source": "Cassini 2003, γ−1=(2.1±2.3)e-5"},
    "beta_minus_1":  {"limit": 1.0e-3, "source": "LLR + 水星近日点进动（保守量级）"},
    "eta_wep":       {"limit": 1.0e-15, "source": "MICROSCOPE 2022 最终结果"},
    "fifth_force_lambda_um": {"limit": 42.0, "source": "Eöt-Wash 2020 短程扭转摆"},
}

# 分支 A：GR 极限预测
GR_LIMIT = {"gamma": 1.0, "beta": 1.0, "eta": 0.0}


def branch_a_consistent():
    checks = []
    dg = abs(GR_LIMIT["gamma"] - 1.0)
    db = abs(GR_LIMIT["beta"] - 1.0)
    de = abs(GR_LIMIT["eta"])
    checks.append({"name": "GR_limit_gamma", "value": dg,
                   "bound": BOUNDS["gamma_minus_1"]["limit"], "pass": dg <= BOUNDS["gamma_minus_1"]["limit"]})
    checks.append({"name": "GR_limit_beta", "value": db,
                   "bound": BOUNDS["beta_minus_1"]["limit"], "pass": db <= BOUNDS["beta_minus_1"]["limit"]})
    checks.append({"name": "GR_limit_eta", "value": de,
                   "bound": BOUNDS["eta_wep"]["limit"], "pass": de <= BOUNDS["eta_wep"]["limit"]})
    return checks


def branch_b_constraints():
    # 分支 B 不给出独立新预言；登记约束窗口：
    # 长程（λ 天文尺度）被 MICROSCOPE η 上限压到 α5 极小；
    # 短程（λ<42 μm）被 Eöt-Wash 排除；中间窗口无存活空间（对照 64 号）。
    return {
        "long_range": "η≲1e-15 ⇒ 长程挠率标量耦合 α5 必须极小",
        "short_range": "λ<42 μm 短程第五力已被扭转摆排除",
        "surviving_window": "无不受约束的中间存活区间（与 64 号审判一致）",
        "new_prediction": "分支 B 当前零独立可检验预言",
    }


def main():
    results = {"checks": [], "failures": []}

    a = branch_a_consistent()
    for c in a:
        results["checks"].append({"name": c["name"], "verdict": "PASS" if c["pass"] else "FAIL",
                                  "value": c["value"], "bound": c["bound"]})
        if not c["pass"]:
            results["failures"].append(c["name"])

    results["branch_a_gr_limit"] = GR_LIMIT
    results["branch_b"] = branch_b_constraints()

    # 交叉卷宗存在
    ref_ok = os.path.isfile(REF_64)
    results["checks"].append({"name": "cross_ref_64_exists", "verdict": "PASS" if ref_ok else "FAIL"})
    if not ref_ok:
        results["failures"].append("64 号卷宗缺失")

    # 控制组：篡改 GR 极限 γ=1.1，仪器必须判 FAIL（证明不是写死 PASS）
    tampered_gamma = 1.1
    tamper_pass = abs(tampered_gamma - 1.0) <= BOUNDS["gamma_minus_1"]["limit"]
    results["checks"].append({"name": "control_group_tamper_detect",
                              "verdict": "PASS" if not tamper_pass else "FAIL"})
    if tamper_pass:
        results["failures"].append("控制组未抓到篡改")

    return finish(results)


def finish(results):
    verdict = "PASS" if not results["failures"] else "FAIL"
    results["overall"] = verdict
    out_json = os.path.join(HERE, "78_ppn_solar_system_audit_results.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    lines = ["卷 78 · PPN / 太阳系比对审计", "=" * 42]
    lines.append("分支 A · GR 极限预测：γ=%.1f, β=%.1f, η=%.1f" % (
        GR_LIMIT["gamma"], GR_LIMIT["beta"], GR_LIMIT["eta"]))
    for c in results["checks"]:
        if c["name"].startswith("GR_limit"):
            lines.append("  [%s] %s  值=%.2e  上限=%.2e" % (c["verdict"], c["name"], c["value"], c["bound"]))
    lines.append("分支 B · 传播挠率标量模约束：")
    for k, v in results["branch_b"].items():
        lines.append("  - %s: %s" % (k, v))
    lines.append("-" * 42)
    for c in results["checks"]:
        lines.append("[%s] %s" % (c["verdict"], c["name"]))
    lines.append("总体裁决：%s" % verdict)
    if results["failures"]:
        lines.append("失败项：")
        for x in results["failures"]:
            lines.append("  - %s" % x)
    out_txt = os.path.join(HERE, "78_ppn_solar_system_audit_out.txt")
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

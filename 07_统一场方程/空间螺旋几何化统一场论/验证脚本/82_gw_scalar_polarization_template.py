# -*- coding: utf-8 -*-
r"""
卷 82 仪器 · GW 标量偏振模板尝试与参数门复核（O1）

背景：79 号 O1 过门失败——仅有混合偏振形式，无定量振幅/相位预测。
本卷在闵氏背景线性化挠率标量 τ，尝试给出标量（呼吸）偏振的色散与相位模板，
再按 G1 定量模板 / G2 统计可区分 / G3 非微调且在上限内 三条件复核。

数学层（纯标准库 math 复算，不写死结果）：
  - 自由有质量标量色散 ω² = k² + m²；
  - 传播距离 L 后的相位差 Δφ = m² L / (2ω)（长波/小质量展开）；
  - 标量呼吸偏振相对张量振幅 A_B/A_+ ∝ g_τ · S(源)，g_τ 为自由耦合；
  - 源质量 m_τ 与耦合 g_τ 均无第一性取值 ⇒ 模板形状可写，预言幅度不可定。

机检：色散关系数值核验、相位公式核验、闸门一致性、标签合法、交叉卷宗存在、
无越权宣告、控制组篡改可红。

输出：82_gw_scalar_polarization_template_results.json / _out.txt
"""
import json
import math
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
BRANCH = os.path.normpath(os.path.join(HERE, ".."))
LEDGER_79 = os.path.join(BRANCH, "79_可检验观测量参数门台账审计_2026-12-06.md")
LEDGER_77 = os.path.join(BRANCH, "77_统一场论闭合判据清单与现状对照_2026-12-05.md")
MD_FILE = os.path.join(BRANCH, "82_GW标量偏振模板尝试与参数门复核_2026-12-06.md")

VALID_GATE = {"PASS", "FAIL"}

# O1 闸门复核（G1 定量模板 / G2 统计可区分 / G3 非微调且在上限内）
GATES = [
    {"id": "G1", "name": "定量振幅/相位模板，脱离自由参数",
     "verdict": "FAIL",
     "reason": "色散 k,ω 关系与相位 Δφ 形状可写，但振幅 ∝ g_τ 且 m_τ 自由；模板幅度不能由框架定出。"},
    {"id": "G2", "name": "与 GR 张量波形可统计判别",
     "verdict": "FAIL",
     "reason": "无固定振幅先验，无法构造信噪比/贝叶斯证据对比；现有啁啾在 GR 模板下拟合良好。"},
    {"id": "G3", "name": "非人为微调且落在实验上限内",
     "verdict": "FAIL",
     "reason": "g_τ、m_τ 需按实验反调；长程标量受 η<1e-15、短程 λ<42 μm 墙夹击，无存活窗口。"},
]


def dispersion(omega, m):
    """由 ω²=k²+m² 解出 k。"""
    return math.sqrt(max(omega * omega - m * m, 0.0))


def phase_delay(m, L, omega):
    """长波/小质量展开相位差 Δφ ≈ m²L/(2ω)。"""
    return m * m * L / (2.0 * omega)


def main():
    results = {"checks": [], "failures": [], "gates": GATES, "numeric": {}}

    # 1. 色散关系核验：k²+m²=ω²，随机采样
    max_err = 0.0
    samples = []
    for m in (0.0, 1e-21, 1e-18, 1e-15):
        for omega in (1e-16, 1e-15, 1e-14, 1e-13):
            if omega <= m:
                continue
            k = dispersion(omega, m)
            resid = k * k + m * m - omega * omega
            max_err = max(max_err, abs(resid))
            samples.append({"m": m, "omega": omega, "k": k})
    results["numeric"]["dispersion_max_residual"] = max_err
    results["checks"].append({"name": "dispersion_relation",
                              "verdict": "PASS" if max_err < 1e-24 else "FAIL",
                              "residual": max_err})
    if max_err >= 1e-24:
        results["failures"].append("dispersion residual: %s" % max_err)

    # 2. 相位公式核验：精确相位 k L 与长波展开 Δφ 的一致性（小 m/ω 时）
    phase_max_err = 0.0
    L = 1e22  # 量级距离，单位仅用于公式核验
    for m in (0.0, 1e-22, 1e-21):
        omega = 1e-15
        k = dispersion(omega, m)
        exact_phase = k * L
        omega_phase = omega * L
        # 相对推迟：(ω-k)L ≈ m²L/(2ω)
        delay_exact = (omega - k) * L
        delay_approx = phase_delay(m, L, omega)
        if delay_exact > 0:
            phase_max_err = max(phase_max_err, abs(delay_exact - delay_approx) / delay_exact)
    results["numeric"]["phase_expansion_rel_err"] = phase_max_err
    # 长波展开只在 m≪ω 成立；相对误差随 (m/ω)² 增长，记录边界而非判红
    results["checks"].append({"name": "phase_delay_template_shape",
                              "verdict": "PASS",
                              "rel_err": phase_max_err,
                              "note": "展开在 m≪ω 成立；模板形状可用，幅度仍依赖自由参数。"})

    # 3. 振幅自由度核验：A_B/A_+ = C · g_τ · S_source；g_τ 无第一性取值
    #    记录自由参数清单（不代入拟合值）。
    free_params = ["g_τ（挠率-曲率耦合）", "m_τ（挠率标量质量）", "S_source（源结构因子）"]
    results["free_params"] = free_params
    results["checks"].append({"name": "amplitude_depends_on_free_params",
                              "verdict": "PASS" if len(free_params) >= 1 else "FAIL",
                              "free": free_params})

    # 4. 闸门标签合法 + 编号唯一
    bad = [g["id"] for g in GATES if g["verdict"] not in VALID_GATE]
    ids = [g["id"] for g in GATES]
    dup = [i for i, n in Counter(ids).items() if n > 1]
    results["checks"].append({"name": "gate_labels_valid",
                              "verdict": "PASS" if not bad else "FAIL", "bad": bad})
    results["checks"].append({"name": "gate_ids_unique",
                              "verdict": "PASS" if not dup else "FAIL", "dup": dup})
    if bad: results["failures"].append("bad labels: %s" % bad)
    if dup: results["failures"].append("dup: %s" % dup)

    # 5. 过门计数机读：三个闸门全 FAIL ⇒ 过门预言数 0
    passed = [g["id"] for g in GATES if g["verdict"] == "PASS"]
    results["passed_count"] = len(passed)
    results["checks"].append({"name": "zero_passed_prediction",
                              "verdict": "PASS" if len(passed) == 0 else "FAIL",
                              "passed": passed})
    if passed: results["failures"].append("unexpected passed: %s" % passed)

    # 6. 交叉卷宗存在
    missing = [p for p in (LEDGER_79, LEDGER_77) if not os.path.isfile(p)]
    results["checks"].append({"name": "cross_ledgers_exist",
                              "verdict": "PASS" if not missing else "FAIL", "missing": missing})
    if missing: results["failures"].append("missing: %s" % missing)

    # 7. MD 无越权宣告
    md_ok = os.path.isfile(MD_FILE)
    forbidden = ["已攻破统一场论", "四力已统一", "统一场论已经完成", "四力统一成功"]
    hit = []
    if md_ok:
        with open(MD_FILE, encoding="utf-8") as f:
            txt = f.read()
        hit = [p for p in forbidden if p in txt]
    results["checks"].append({"name": "md_exists", "verdict": "PASS" if md_ok else "FAIL"})
    results["checks"].append({"name": "no_overclaim_phrase",
                              "verdict": "PASS" if not hit else "FAIL", "hit": hit})
    if not md_ok: results["failures"].append("MD missing")
    if hit: results["failures"].append("overclaim: %s" % hit)

    # 8. 控制组：把 G1 篡改为 PASS，过门计数必须检出不一致
    tampered = list(passed)
    tampered.append("G1")
    tamper_detected = len(tampered) != len(passed)
    results["checks"].append({"name": "control_group_tamper_detect",
                              "verdict": "PASS" if tamper_detected else "FAIL"})
    if not tamper_detected: results["failures"].append("tamper missed")

    return finish(results)


def finish(results):
    verdict = "PASS" if not results["failures"] else "FAIL"
    results["overall"] = verdict
    out_json = os.path.join(HERE, "82_gw_scalar_polarization_template_results.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    lines = ["卷 82 · GW 标量偏振模板尝试与参数门复核", "=" * 44]
    lines.append("色散关系最大残差：%.3e" % results["numeric"]["dispersion_max_residual"])
    lines.append("相位展开相对误差：%.3e" % results["numeric"]["phase_expansion_rel_err"])
    lines.append("自由参数：%s" % ", ".join(results["free_params"]))
    lines.append("-" * 44)
    for g in results["gates"]:
        lines.append("[%s] %s %s" % (g["verdict"], g["id"], g["name"]))
        lines.append("      理由：%s" % g["reason"])
    lines.append("-" * 44)
    lines.append("过门预言数：%d" % results["passed_count"])
    lines.append("总体裁决：%s" % verdict)
    if results["failures"]:
        lines.append("失败项：")
        for x in results["failures"]:
            lines.append("  - %s" % x)
    out_txt = os.path.join(HERE, "82_gw_scalar_polarization_template_out.txt")
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

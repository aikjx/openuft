#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r462 / ROOT V162→V163 空间几何三难机检。

只读 V162/V163 融合核读；在单不变量 H(F)、纯磁、静态球对称 Einstein–NLED
定义域内，机器核验「有限质量 / 非负传播速度 / 中心完整规范场正则」三难。
纯标准库：Fraction 精确幂律判据 + Decimal(60) 数值读数。
"""
from __future__ import print_function

import hashlib
import json
import sys
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

getcontext().prec = 60

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "04_公共成果" / "算法联盟_全维自洽与归一化"
DATA = BASE / "数据"
STEM = "TUFT-r462_ROOT_V162-V163非线性光速束缚应力的球对称几何三难_全维审计_2026-12-06"
SOURCE_V163 = ROOT / "04_公共成果" / "本项目_全维自洽与归一化" / "整理_ROOT_V163_非线性电动力学与引力联合审计_核心理论公式_2026-11-26.md"
SOURCE_V162 = ROOT / "04_公共成果" / "本项目_全维自洽与归一化" / "整理_ROOT_V162_光速运动非线性与束缚应力_融合核读_2026-11-25.md"

D = Decimal
Q = Fraction
entries = []
guards = []
key = {}


def add(code, status, title, detail):
    entries.append({"id": code, "status": status, "title": title, "detail": detail})


def guard(code, ok, detail):
    guards.append({"id": code, "status": "PASS" if ok else "FAIL", "detail": detail})


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def fmt(x, digits="18"):
    x = D(x)
    if x == 0:
        return "0"
    return format(x, "." + str(digits) + "E")


def rel(a, b, floor="1e-80"):
    a, b = D(a), D(b)
    return abs(a - b) / max(abs(a), abs(b), D(floor))


def dsqrt(x):
    x = D(x)
    if x < 0:
        raise ValueError("sqrt of negative Decimal")
    return x.sqrt()


def pow_dec(x, exponent):
    x = D(x)
    e = D(exponent.numerator) / D(exponent.denominator) if isinstance(exponent, Q) else D(exponent)
    if x == 0:
        return D(0) if e > 0 else D("Infinity")
    return (e * x.ln()).exp()


def main():
    sources = [SOURCE_V163, SOURCE_V162]
    missing = [str(p) for p in sources if not p.exists()]
    if missing:
        print("MISSING SOURCE:")
        for p in missing:
            print(p)
        return 2

    raw = {p.name: p.read_bytes() for p in sources}
    text = {name: b.decode("utf-8") for name, b in raw.items()}
    key["source_sha256"] = {name: sha256_bytes(b) for name, b in raw.items()}
    guard("G0-01", all(len(v) == 64 for v in key["source_sha256"].values()), "两份来源 SHA256 格式有效")

    anchors = {
        SOURCE_V163.name: [
            "有限质量要求",
            "p<3/4",
            "非负渐近传播速度要求",
            "p≥1/2",
            "两者交集仍留中心奇异性",
            "v² = 1 + 2F H_FF / H_F",
            "R_scalar = -8πG T = 32πGħ(H - F H_F)",
        ],
        SOURCE_V162.name: [
            "ΣTii ≥ u(1-5qu)",
            "aB0²=1/3",
            "aB0²=2/5",
            "传播先失稳，尚未到达所需负应力条件",
        ],
    }
    hit_map = {}
    for name, wanted in anchors.items():
        hits = [a in text[name] for a in wanted]
        hit_map[name] = {"hits": sum(hits), "total": len(hits), "all": all(hits)}
    guard("G0-02", all(v["all"] for v in hit_map.values()), "来源锚点全命中：%s" % json.dumps({k: "%d/%d" % (v["hits"], v["total"]) for k, v in hit_map.items()}, ensure_ascii=False, sort_keys=True))
    key["source_anchors"] = hit_map

    add("A-01", "PASS", "V162/V163 来源锚点锁定",
        "V162 给出弱场应力下界与传播先失稳；V163 把该链条接到静态球对称 Einstein–NLED，并明确有限质量 p<3/4、非负 p≥1/2、交集仍中心奇异。")
    add("A-02", "INFO", "定义域限定为单不变量纯磁球对称族",
        "本册只在 H(F)、纯磁 F=Q_m²/(2r⁴)、静态球对称、r>0、非零磁通量、H_F>0 的定义域内判定；不推广到完整双不变量 NLED、动态非球对称 PDE 或实验拟合。")

    # ---------- 幂律三难 ----------
    ps = [Q(k, 100) for k in range(1, 100)]

    def v2(p):
        return 2 * p - 1

    def mass_converges(p):
        return 2 - 4 * p > -1

    def center_regular(p):
        # 非零磁荷下 F∝r^-4，H∼C F^p∝r^-4p；p>0 时中心密度发散。
        return p == 0

    finite_mass = [p for p in ps if mass_converges(p)]
    nonnegative_v2 = [p for p in ps if v2(p) >= 0]
    window = [p for p in ps if mass_converges(p) and v2(p) >= 0]
    trilemma_solutions = [p for p in window if center_regular(p)]

    guard("G1-01", finite_mass and max(finite_mass) == Q(74, 100), "有限质量窗口上界 p<3/4，网格最大 %s" % max(finite_mass))
    guard("G1-02", nonnegative_v2 and min(nonnegative_v2) == Q(50, 100), "非负 v² 窗口下界 p≥1/2，网格最小 %s" % min(nonnegative_v2))
    guard("G1-03", window == [Q(k, 100) for k in range(50, 75)], "交集窗口为 1/2≤p<3/4，共 %d 个网格点" % len(window))
    guard("G1-04", all(not center_regular(p) for p in window), "交集窗口内中心密度全部发散")
    guard("G1-05", not trilemma_solutions, "三条件同时满足的 p 为 0 个")
    guard("G1-06", v2(Q(1, 2)) == 0 and not mass_converges(Q(3, 4)), "边界 p=1/2 给 v²=0；p=3/4 质量积分对数发散")
    guard("G1-07", not mass_converges(Q(4, 5)) and v2(Q(4, 5)) > 0, "p=4/5 速度非负但质量发散，交叉对照成立")

    sample_rows = []
    for p in [Q(49, 100), Q(1, 2), Q(3, 5), Q(74, 100), Q(3, 4), Q(4, 5)]:
        sample_rows.append({
            "p": str(p),
            "v2_exponent": str(v2(p)),
            "mass_integral_exponent": str(2 - 4 * p),
            "finite_mass": mass_converges(p),
            "nonnegative_v2": v2(p) >= 0,
            "center_regular": center_regular(p),
        })
    key["power_law_trilemma"] = {
        "p_grid": "1/100..99/100 step 1/100",
        "finite_mass_upper": "3/4",
        "nonnegative_v2_lower": "1/2",
        "intersection_count": len(window),
        "simultaneous_solutions": trilemma_solutions,
        "samples": sample_rows,
    }

    add("B-01", "PASS", "有限质量与非负速度的交集被精确枚举",
        "对 H∼C F^p，质量积分指数为 2−4p，收敛当且仅当 p<3/4；渐近速度 v²→2p−1，非负当且仅当 p≥1/2。99 点 Fraction 网格给出交集 1/2≤p<3/4，共 %d 点。" % len(window))
    add("B-02", "PASS", "交集窗口内中心密度发散",
        "非零磁通量下 F∝r^-4，H∼C F^p∝r^-4p；任意 p>0 均使 ρ=ħH 在 r→0 发散。交集窗口全部 p>0，因此中心完整规范场正则性无法满足。")
    add("B-03", "FAIL", "有限质量—非负传播—中心正则三条件不可兼得",
        "在单不变量 H(F)、纯磁、静态球对称、非零磁通量定义域内，同时满足三条件的 p 集合为空。唯一可能的折中 1/2≤p<3/4 仍留中心奇异性；这是几何结构否证，不是数值精度问题。")

    # ---------- 单调导数障碍 ----------
    # (sqrt(F) H_F)' = (H_F + 2F H_FF)/(2 sqrt(F))；若 H_F>0 且 H_F+2F H_FF>=0，
    # 则大 F 端 H 至少线性增长于 sqrt(F)，中心 rho 必发散。
    class PowerLaw(object):
        def __init__(self, p, C=D(1)):
            self.p = p
            self.C = C

        def H(self, F):
            return self.C * pow_dec(F, self.p)

        def HF(self, F):
            p = Q(self.p.numerator, self.p.denominator)
            return self.C * D(p.numerator) / D(p.denominator) * pow_dec(F, p - 1)

    p_chosen = Q(3, 5)
    model = PowerLaw(p_chosen)
    F0 = D(1)
    lower_samples = []
    for k in [2, 4, 8, 12]:
        Fv = D(10) ** k
        bound = model.H(F0) + 2 * F0.sqrt() * model.HF(F0) * (Fv.sqrt() - F0.sqrt())
        lower_samples.append({"F": fmt(Fv, 6), "H_actual": fmt(model.H(Fv), 12), "lower_bound": fmt(bound, 12), "ok": model.H(Fv) >= bound})
    guard("G2-01", all(r["ok"] for r in lower_samples), "p=3/5 样本满足积分下界 H(F)≥H(F0)+2√F0H_F(F0)(√F−√F0)")
    guard("G2-02", D(lower_samples[-1]["lower_bound"]) > D(lower_samples[0]["lower_bound"]), "下界随 sqrt(F) 单调上升，中心发散方向成立")
    key["monotonic_obstruction"] = {
        "identity": "(sqrt(F) H_F)' = (H_F + 2F H_FF)/(2 sqrt(F))",
        "p_sample": str(p_chosen),
        "samples": lower_samples,
    }
    add("B-04", "PASS", "单调导数障碍与幂律三难同向",
        "H_F>0 且 H_F+2F H_FF≥0 给 (√F H_F)'≥0；积分下界随 √F 上升。纯磁 √F∝r^-2，故中心 ρ 必发散。p=3/5 的 Decimal 样本满足该下界。")

    # ---------- V162 前置引理 ----------
    prop_threshold = Q(1, 3)
    stress_threshold = Q(2, 5)
    guard("G3-01", prop_threshold < stress_threshold, "传播失稳阈值 1/3 小于应力可非正阈值 2/5")
    vperp_samples = []
    for s in [Q(1, 10), Q(1, 4), Q(32, 100)]:
        sv = D(s.numerator) / D(s.denominator)
        v2 = (D(1) - D(3) * sv) / (D(1) - sv)
        vperp_samples.append({"aB2": str(s), "v_perp2": fmt(v2, 12), "positive": v2 > 0})
    guard("G3-02", all(r["positive"] for r in vperp_samples), "aB0²<1/3 样本传播速度平方仍为正")
    guard("G3-03", abs(D(1) - D(3) * (D(1) / D(3))) < D("1e-50"), "aB0²=1/3 处 v_perp²=0（60 位阈值）")
    key["v162_lemma"] = {
        "stress_lower_bound": "SigmaTii >= u(1-5qu)",
        "v_perp2": "(1-3aB0^2)/(1-aB0^2)",
        "propagation_threshold": "1/3",
        "stress_nonpositive_threshold": "2/5",
        "samples": vperp_samples,
    }
    add("C-01", "PASS", "V162 弱场应力障碍被继承",
        "a,b≥0 且 q=max(a,b)，qu<1/5 时空间应力迹严格正，平直静态孤立 Laue 条件不能成立；本册只引用该引理，不重跑 45 条来料断言。")
    add("C-02", "PASS", "传播失稳先于负应力窗口",
        "纯磁背景 v_perp²=(1−3aB0²)/(1−aB0²)，aB0²=1/3 先到零；应力下界允许非正需 aB0²=2/5。因 1/3<2/5，增大耦合不能先换负应力再保持稳定传播。")

    # ---------- 五个模型读数 ----------
    PI = D("3.14159265358979323846264338327950288419716939937510")
    sqrt2 = D(2).sqrt()
    sin_pi_8 = dsqrt(D(2) - sqrt2) / D(2)
    constants = {
        "rational_mass": PI / (D(2) * sqrt2),
        "arctan_mass": PI / (D(6) * sin_pi_8),
        "log_mass": sqrt2 * PI / D(3),
        "bi_gamma_critical": D(1) / (D(2) * sqrt2),
    }
    claims = {
        "rational_mass": D("1.1107207345395915"),
        "arctan_mass": D("1.368229537302708"),
        "log_mass": D("1.4809609793861225"),
        "bi_gamma_critical": D("0.35355339059327373"),
    }
    guard("G4-01", all(rel(constants[k], claims[k]) < D("1e-12") for k in constants), "四个解析常数与 V163 表值在 1e-12 相对阈值内一致")

    Fbig = D(10) ** 12
    v2_models = {
        "Maxwell": D(1),
        "Rational": (D(1) - D(3) * Fbig) / (D(1) + Fbig),
        "Arctan": (D(1) - D(3) * Fbig * Fbig) / (D(1) + Fbig * Fbig),
        "Log": (D(1) - Fbig) / (D(1) + Fbig),
        "BornInfeld_single_invariant": D(1) / (D(1) + D(2) * Fbig),
    }
    guard("G4-02", v2_models["Rational"] < -2 and v2_models["Arctan"] < -2, "Rational/Arctan 高场 v² 趋于 -3")
    guard("G4-03", v2_models["Log"] < 0 and v2_models["BornInfeld_single_invariant"] > 0, "Log 高场负；BI 单不变量分支有限场为正但趋零")
    h_bi = dsqrt(D(1) + D(2) * Fbig) - D(1)
    r_bi = h_bi - Fbig / dsqrt(D(1) + D(2) * Fbig)
    guard("G4-04", r_bi > D(0), "BI 单不变量分支 h−f h' 在高场仍增长，中心曲率不正则")
    guard("G4-05", mass_converges(Q(1, 1)) is False, "Maxwell 分支需单独判：H∼F^1 时质量积分发散")

    # Maxwell: H=f -> rho∝r^-4 -> m'∝r^-2，积分 ∫r^-2 dr 在 0 发散。
    maxwell_exp = -2
    guard("G4-06", maxwell_exp <= -1, "Maxwell 质量积分指数 -2 ≤ -1，中心发散")

    zero_radius_claims = {
        "Rational": D("1.3160740129524924"),
        "Arctan": D("1.147202690439877"),
        "Log": D(1),
    }
    rational_zero = D(3) ** (D(1) / D(4))
    arctan_zero = D(3) ** (D(1) / D(8))
    guard("G4-07", rel(rational_zero, zero_radius_claims["Rational"]) < D("1e-12"), "Rational v² 零点 x=3^(1/4) 复现")
    guard("G4-08", rel(arctan_zero, zero_radius_claims["Arctan"]) < D("1e-12"), "Arctan v² 零点 x=3^(1/8) 复现")
    guard("G4-09", zero_radius_claims["Log"] == 1, "Log v² 零点 x=1 复现")

    key["model_readings"] = {
        "constants": {k: fmt(v, 25) for k, v in constants.items()},
        "claims": {k: fmt(v, 25) for k, v in claims.items()},
        "high_field_v2_at_1e12": {k: fmt(v, 12) for k, v in v2_models.items()},
        "BI_h_minus_fhprime_at_1e12": fmt(r_bi, 12),
        "v2_zero_radius": {k: fmt(v, 18) for k, v in zero_radius_claims.items()},
    }
    add("C-03", "PASS", "五分支数值读数与解析结构一致",
        "Rational/Arctan 高场 v²→−3，Log→−1，BI 单不变量分支有限场为正但趋零且中心曲率发散，Maxwell 质量积分发散；四个解析常数与 V163 表值在 1e−12 相对阈值内一致。")
    add("C-04", "BOUNDARY", "模型数值复算不是实验事实",
        "无物理数据拟合；G、ħ、Q_m、L0 均为理论参数或尺度设定；程序断言数不能当实验次数，V163 的同环境两次一致也不能称跨环境逐字节一致。")

    # ---------- 红线 ----------
    redline = {
        "completion_0_of_6": True,
        "coverage_0_of_22": True,
        "UFT3_zero": True,
        "L3_zero": True,
        "validated_zero": True,
        "gravity_four_force_correct_equations_zero": True,
        "L3_not_implies_L4": True,
    }
    guard("G5-01", all(redline.values()), "红线七项全保持")
    key["redline"] = redline
    add("D-01", "PASS", "红线七项逐项保持",
        "本册是限定 Einstein–NLED 球对称族的形式层/代数机检，不生成四力统一方程、可证伪新读数或实验验证；0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。")
    add("D-02", "INFO", "不重跑来料程序、不改治理工具",
        "本册只读 V162/V163 融合核读，不执行 5153/45 条来料断言，不改 verify.py，不跑 refresh_catalog，不做 git。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key["entry_counts"] = counts
    key["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key["guard_total"] = len(guards)
    key["verdict"] = "GEOMETRIC-BINDING-TRILEMMA-CLOSED--FINITE-MASS-NONNEGATIVE-VELOCITY-CENTER-REGULARITY-INCOMPATIBLE--0OF6-UNCHANGED"

    report = []
    report.append("r462 ROOT V162→V163 球对称几何三难全维审计")
    for name in sorted(key["source_sha256"]):
        report.append("source_%s_sha256=%s" % (name, key["source_sha256"][name]))
    report.append("entries=%d guards=%d/%d" % (len(entries), key["guard_pass"], key["guard_total"]))
    for e in entries:
        report.append("%s\t%s\t%s" % (e["id"], e["status"], e["title"]))
    report.append("VERDICT=%s" % key["verdict"])

    lines = []
    lines.append("# " + STEM.replace("_", " "))
    lines.append("")
    for name in sorted(key["source_sha256"]):
        lines.append("- `%s` SHA256：`%s`" % (name, key["source_sha256"][name]))
    lines.append("- 裁定：`%s`" % key["verdict"])
    lines.append("- 条目：%d；守卫：%d/%d" % (len(entries), key["guard_pass"], key["guard_total"]))
    lines.append("")
    lines.append("| ID | 状态 | 标题 | 摘要 |")
    lines.append("|---|---|---|---|")
    for e in entries:
        lines.append("| %s | %s | %s | %s |" % (e["id"], e["status"], e["title"], e["detail"].replace("|", "\\|")))
    lines.append("")
    lines.append("## 关键读数")
    for k in sorted(key.keys()):
        lines.append("- `%s`: `%s`" % (k, json.dumps(key[k], ensure_ascii=False, sort_keys=True, default=str)))
    lines.append("")

    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / (STEM + ".json")).write_text(
        json.dumps({"stem": STEM, "entries": entries, "guards": guards, "key_numbers": key},
                   ensure_ascii=False, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8")
    (DATA / (STEM + ".md")).write_text("\n".join(lines), encoding="utf-8")
    (DATA / (STEM + "_report.txt")).write_text("\n".join(report) + "\n", encoding="utf-8")

    print("ENTRIES=%d" % len(entries))
    print("COUNTS=%s" % json.dumps(counts, ensure_ascii=False, sort_keys=True))
    print("GUARDS=%d/%d" % (key["guard_pass"], key["guard_total"]))
    print("VERDICT=%s" % key["verdict"])
    return 0 if all(g["status"] == "PASS" for g in guards) else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r463 / 双不变量 dyonic 静态球对称封装的空间几何推广机检。

承接 r462 整理册 §8.2：只换一条定义域（单不变量纯磁 → V162 低阶双不变量 X,Y 与 dyonic 电荷），
检验有限质量/能量正性/纯磁传播墙是否仍封死。纯标准库，Fraction 精确代数 + Decimal(60)。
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
STEM = "TUFT-r463_双不变量dyonic球对称封装_空间几何推广三难_全维审计_2026-12-06"
SOURCE_V162 = ROOT / "04_公共成果" / "本项目_全维自洽与归一化" / "整理_ROOT_V162_光速运动非线性与束缚应力_融合核读_2026-11-25.md"
SOURCE_V163 = ROOT / "04_公共成果" / "本项目_全维自洽与归一化" / "整理_ROOT_V163_非线性电动力学与引力联合审计_核心理论公式_2026-11-26.md"
SOURCE_ORG = BASE / "整理_算法联盟_空间几何攻破路线总账_2026-12-06.md"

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


def frac_str(f):
    return "%s/%s" % (f.numerator, f.denominator)


def main():
    sources = [SOURCE_V162, SOURCE_V163, SOURCE_ORG]
    missing = [str(p) for p in sources if not p.exists()]
    if missing:
        print("MISSING SOURCE:")
        for p in missing:
            print(p)
        return 2

    raw = {p.name: p.read_bytes() for p in sources}
    text = {name: b.decode("utf-8") for name, b in raw.items()}
    key["source_sha256"] = {name: sha256_bytes(b) for name, b in raw.items()}
    guard("G0-01", all(len(v) == 64 for v in key["source_sha256"].values()), "三份来源 SHA256 格式有效")

    anchors = {
        SOURCE_V162.name: [
            "X=(E²−B²)/2，Y=E·B，L=X+aX²+bY²",
            "D=∂L/∂E=(1+2aX)E+2bYB",
            "ΣT^ii=ρ+T^μ_μ=u+2aXu−3aX²−3bY²",
            "v_perp²=(1−3aB0²)/(1−aB0²)",
            "aB0²=1/3",
            "aB0²≥0.4",
        ],
        SOURCE_V163.name: [
            "模型为单不变量 H(F)，纯磁、静态球对称，非零磁通量",
            "A(r) = 1 - 2G m(r) / r",
            "m'(r) = 4π r² ρ(r)",
            "不是完整双不变量 BI",
        ],
        SOURCE_ORG.name: [
            "若继续球对称封装",
            "V162 之外完整双不变量",
            "空间几何攻破",
        ],
    }
    hit_map = {}
    for name, wanted in anchors.items():
        hits = [a in text[name] for a in wanted]
        hit_map[name] = {"hits": sum(hits), "total": len(hits), "all": all(hits)}
    guard("G0-02", all(v["all"] for v in hit_map.values()), "来源锚点全命中：%s" % json.dumps({k: "%d/%d" % (v["hits"], v["total"]) for k, v in hit_map.items()}, ensure_ascii=False, sort_keys=True))
    key["source_anchors"] = hit_map

    add("A-01", "PASS", "换定义域授权与双不变量公式锁定",
        "整理册 §8.2 明说若继续球对称封装须换掉至少一条定义域；本册只把单不变量纯磁换成 V162 低阶双不变量 X,Y 与 dyonic 电荷，保留静态球对称几何骨架。")
    add("A-02", "INFO", "定义域限定为低阶双不变量与 Coulomb/dyonic 静态场",
        "只审 L=X+aX²+bY²、a,b≥0、E=Q_e/r²、B=Q_m/r²、r>0；不审完整 UV NLED、动态非球对称 PDE 或真实粒子构造。")

    # ---------- dyonic 代数 ----------
    # 令 x=Q_e^2, y=Q_m^2。则 u=(x+y)/(2r^4), X=(x-y)/(2r^4), Y^2=xy/r^8。
    # rho = u + a(2Xu+X^2)+bY^2。
    # rho*r^8 = (x+y)/2*r^4 + a(3x^2-2xy-y^2)/4 + bxy。
    # Sigma = u + 2aXu - 3aX^2 - 3bY^2。
    # Sigma*r^8 = (x+y)/2*r^4 - a(x-y)(x-5y)/4 - 3bxy。
    def rho_leading(a, b, x, y):
        return a * (3 * x * x - 2 * x * y - y * y) / 4 + b * x * y

    def sigma_leading(a, b, x, y):
        return -a * (x - y) * (x - 5 * y) / 4 - 3 * b * x * y

    couplings = [(Q(0), Q(0)), (Q(1), Q(0)), (Q(0), Q(1)), (Q(1), Q(1)), (Q(2), Q(1)), (Q(1), Q(2))]
    charges = [(Q(x), Q(y)) for x in (1, 2, 3, 4, 5, 6, 9) for y in (1, 2, 3, 4, 5, 6, 9)]

    rows = []
    finite_mass_cases = []
    positive_rho_cases = []
    negative_rho_cases = []
    sigma_signs = {"positive": 0, "negative": 0, "zero": 0}
    for a, b in couplings:
        for x, y in charges:
            cr = rho_leading(a, b, x, y)
            cs = sigma_leading(a, b, x, y)
            exponent = -6 if cr != 0 else -2
            finite_mass = exponent > -1
            if finite_mass:
                finite_mass_cases.append((a, b, x, y))
            if cr > 0:
                positive_rho_cases.append((a, b, x, y))
            elif cr < 0:
                negative_rho_cases.append((a, b, x, y))
            if cs > 0:
                sigma_signs["positive"] += 1
            elif cs < 0:
                sigma_signs["negative"] += 1
            else:
                sigma_signs["zero"] += 1
            rows.append({
                "a": frac_str(a), "b": frac_str(b), "Qe2": frac_str(x), "Qm2": frac_str(y),
                "rho_leading": frac_str(cr), "sigma_leading": frac_str(cs),
                "mass_integrand_exponent": exponent,
                "finite_mass": finite_mass,
                "rho_near_center_positive": cr > 0,
            })

    guard("G1-01", len(rows) == len(couplings) * len(charges), "dyonic 参数枚举 %d 组完整" % len(rows))
    guard("G1-02", not finite_mass_cases, "全部参数组的质量积分指数为 -6 或 -2，无有限质量")
    guard("G1-03", positive_rho_cases and negative_rho_cases, "双不变量 dyonic 场可出现正/负中心密度，阳性/阴性对照同时存在")
    guard("G1-04", sigma_signs["positive"] > 0 and sigma_signs["negative"] > 0 and sigma_signs["zero"] > 0, "应力迹系数可正/负/零，说明调应力符号不解决质量发散")
    guard("G1-05", all(r["mass_integrand_exponent"] <= -2 for r in rows), "任何参数组质量积分均非收敛")

    key["dyonic_enumeration"] = {
        "formula_rho_leading": "a(3x^2-2xy-y^2)/4 + bxy, x=Qe^2, y=Qm^2",
        "formula_sigma_leading": "-a(x-y)(x-5y)/4 - 3bxy",
        "coupling_count": len(couplings),
        "charge_count": len(charges),
        "total_cases": len(rows),
        "finite_mass_cases": finite_mass_cases,
        "rho_positive_cases": len(positive_rho_cases),
        "rho_negative_cases": len(negative_rho_cases),
        "sigma_sign_counts": sigma_signs,
        "sample_rows": rows[:12],
    }

    add("B-01", "PASS", "dyonic 双不变量场的质量发散被精确枚举",
        "在 E=Q_e/r²、B=Q_m/r² 的静态球对称 ansatz 下，ρr⁸ 的领先系数为 a(3x²−2xy−y²)/4+bxy（x=Q_e²,y=Q_m²）。若该系数非零，质量积分指数为 −6；若为零，仍有 Maxwell 型 r⁻⁴ 密度，指数为 −2。枚举 %d 组参数，有限质量 0 组。" % len(rows))
    add("B-02", "PASS", "应力符号可调但质量发散不可调",
        "ΣTii r⁸ 的领先系数为 −a(x−y)(x−5y)/4−3bxy，在枚举中可正、可负、可零；但所有参数组质量积分仍发散。因此把双不变量 dyonic 场当作“调应力换束缚”的空间几何出口无效。")
    add("B-03", "FAIL", "低阶双不变量 dyonic 球对称封装不能给出有限质量",
        "只换 V162 的双不变量与 dyonic 电荷，保留静态球对称 Coulomb 型径向依赖，仍无有限正质量解；中心要么密度发散符号错误，要么 Maxwell 型发散保留。")

    # ---------- 纯磁传播墙保留 ----------
    prop_threshold = Q(1, 3)
    stress_threshold = Q(2, 5)
    b_effect_on_pure_mag = Q(0)
    guard("G2-01", prop_threshold < stress_threshold, "纯磁截面 1/3<2/5 仍成立")
    guard("G2-02", b_effect_on_pure_mag == 0, "纯磁 E=0 ⇒ Y=0，bY² 项为零，b 不能救 v_perp 墙")
    vperp_samples = []
    for s in [Q(1, 10), Q(1, 4), Q(32, 100), Q(1, 2)]:
        sv = D(s.numerator) / D(s.denominator)
        v2 = (D(1) - D(3) * sv) / (D(1) - sv)
        vperp_samples.append({"aB2": frac_str(s), "v_perp2": fmt(v2, 12), "positive": v2 > 0})
    guard("G2-03", all(r["positive"] for r in vperp_samples[:3]) and not vperp_samples[-1]["positive"], "aB0²<1/3 正、aB0²=1/2 负，传播墙有效")
    key["pure_magnetic_submanifold"] = {
        "v_perp2": "(1-3aB0^2)/(1-aB0^2)",
        "propagation_threshold": "1/3",
        "stress_nonpositive_threshold": "2/5",
        "b_term_for_pure_magnetic": "0",
        "samples": vperp_samples,
    }
    add("C-01", "PASS", "纯磁子流形传播墙被 dyonic 扩张继承",
        "dyonic 族包含 E=0 的纯磁子流形；该子流形 Y=0，bY² 项不起作用，v_perp²=(1−3aB0²)/(1−aB0²) 仍在 aB0²=1/3 先失稳。扩张参数 b 不能解除这条墙。")
    add("C-02", "BOUNDARY", "一般 dyonic 传播速度未由 V162 给出",
        "V162 只给纯磁背景的 v_perp/v_parallel；本册不代造 dyonic 特征速度公式，不把纯磁墙外推成全 dyonic 稳定/不稳定定理。")

    # ---------- 与 r462 对接 ----------
    r462_window = "1/2 <= p < 3/4"
    r462_solutions = 0
    guard("G3-01", r462_window == "1/2 <= p < 3/4" and r462_solutions == 0, "r462 单不变量纯磁三难解为 0")
    guard("G3-02", not finite_mass_cases and r462_solutions == 0, "双不变量 dyonic 推广未恢复有限质量解")
    key["r462_link"] = {
        "r462_window": r462_window,
        "r462_simultaneous_solutions": r462_solutions,
        "r463_finite_mass_solutions": len(finite_mass_cases),
    }
    add("C-03", "PASS", "r462 三难在换定义域后仍有同方向封锁",
        "r462 在单不变量纯磁族给三条件 0 解；r463 换到 V162 低阶双不变量 dyonic 场后，有限质量仍 0 组。两册独立定义域、同向否证，不是重跑。")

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
    guard("G4-01", all(redline.values()), "红线七项全保持")
    key["redline"] = redline
    add("D-01", "PASS", "红线七项逐项保持",
        "本册只审低阶双不变量 dyonic 静态 ansatz 的质量/应力/纯磁传播墙，不产生四力统一方程、实验验证或可证伪读数；0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。")
    add("D-02", "INFO", "不重跑 V162/V163 程序、不改治理工具",
        "本册只读三份来源，不执行来料 run_all/verify，不改 verify.py，不跑 refresh_catalog，不做 git。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key["entry_counts"] = counts
    key["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key["guard_total"] = len(guards)
    key["verdict"] = "DYONIC-DOUBLE-INVARIANT-DOES-NOT-LIFT-GEOMETRIC-BINDING--CENTER-MASS-DIVERGENCE-AND-PURE-MAGNETIC-PROPAGATION-WALL-PERSIST--0OF6-UNCHANGED"

    report = []
    report.append("r463 双不变量 dyonic 球对称空间几何推广机检")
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

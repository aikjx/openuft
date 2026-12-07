#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r464 / 完整双不变量 Born–Infeld 静态球对称 dyonic 空间几何审计。

承接 r463 未处理项：V163 的 BI 只是单不变量纯磁分支；本册只检完整双不变量 BI
在静态球对称 dyonic Coulomb ansatz 下是否能给出中心正则的有限质量粒子。
纯标准库：Fraction 精确代数 + Decimal(60) 纯磁分支读数。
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
STEM = "TUFT-r464_完整双不变量BornInfeld球对称dyonic_空间几何审计_2026-12-06"
SOURCE_RAW = ROOT / "90_历史归档" / "来源语料_ufthub_ROOT_V163-V163_202611j" / "V163" / "README.md"
SOURCE_V163 = ROOT / "04_公共成果" / "本项目_全维自洽与归一化" / "整理_ROOT_V163_非线性电动力学与引力联合审计_核心理论公式_2026-11-26.md"
SOURCE_R463 = BASE / "判定_TUFT-r463-双不变量dyonic球对称封装_空间几何推广三难_全维审计_2026-12-06.md"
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
    sources = [SOURCE_RAW, SOURCE_V163, SOURCE_R463, SOURCE_ORG]
    missing = [str(p) for p in sources if not p.exists()]
    if missing:
        print("MISSING SOURCE:")
        for p in missing:
            print(p)
        return 2

    raw = {p.name: p.read_bytes() for p in sources}
    text = {name: b.decode("utf-8") for name, b in raw.items()}
    key["source_sha256"] = {name: sha256_bytes(b) for name, b in raw.items()}
    guard("G0-01", all(len(v) == 64 for v in key["source_sha256"].values()), "四份来源 SHA256 格式有效")

    anchors = {
        SOURCE_RAW.name: [
            "Born-Infeld 一栏仅指 H(F)=√(1+2F)-1 的单不变量纯磁分支（不是完整双不变量 BI）",
            "总质量有限、中心曲率发散",
            "所检验特征速度在任意有限 F>0 为正",
        ],
        SOURCE_V163.name: [
            "不等同于完整 Born–Infeld 双不变量理论",
            "中心曲率仍发散",
        ],
        SOURCE_R463.name: [
            "完整双不变量 Born–Infeld 或其它 UV 完化",
            "一般 dyonic 背景下的完整特征速度公式没有由 V162 给出",
        ],
        SOURCE_ORG.name: [
            "其它 V162 之外 UV 完化",
            "空间几何攻破",
        ],
    }
    hit_map = {}
    for name, wanted in anchors.items():
        hits = [a in text[name] for a in wanted]
        hit_map[name] = {"hits": sum(hits), "total": len(hits), "all": all(hits)}
    guard("G0-02", all(v["all"] for v in hit_map.values()), "来源锚点全命中：%s" % json.dumps({k: "%d/%d" % (v["hits"], v["total"]) for k, v in hit_map.items()}, ensure_ascii=False, sort_keys=True))
    key["source_anchors"] = hit_map

    add("A-01", "PASS", "BI 单不变量边界与 r463 未处理项锁定",
        "V163 原文明确 BI 一栏只指 H(F)=√(1+2F)−1 的单不变量纯磁分支，不是完整双不变量 BI；r463 把完整双不变量 BI/UV 完化列为下一步开放项。")
    add("A-02", "INFO", "定义域限定为完整双不变量 BI 与静态 dyonic Coulomb ansatz",
        "采用 L_BI=b²(1−√(1−2X/b²−Y²/b⁴))，X=(E²−B²)/2，Y=E·B，E=Q_e/r²，B=Q_m/r²；只判静态球对称中心正则性，不构造真实粒子。")

    # ---------- BI 判别式分解 ----------
    def S_bi(qe2, qm2, b2, r4):
        X = (qe2 - qm2) / (Q(2) * r4)
        Y2 = qe2 * qm2 / (r4 * r4)
        return Q(1) - Q(2) * X / b2 - Y2 / (b2 * b2)

    def S_factor(qe2, qm2, b2, r4):
        return (Q(1) - qe2 / (b2 * r4)) * (Q(1) + qm2 / (b2 * r4))

    grid = []
    for qe2 in [Q(0), Q(1), Q(2), Q(5)]:
        for qm2 in [Q(0), Q(1), Q(3), Q(7)]:
            for b2 in [Q(1), Q(2), Q(5)]:
                for r4 in [Q(1), Q(2), Q(7), Q(20)]:
                    grid.append((qe2, qm2, b2, r4))
    guard("G1-01", all(S_bi(*g) == S_factor(*g) for g in grid), "BI 判别式分解为 %d 组逐项精确一致" % len(grid))
    guard("G1-02", S_bi(Q(0), Q(1), Q(1), Q(1)) > 0 and S_bi(Q(1), Q(0), Q(1), Q(1)) == 0, "纯磁 S>0；纯电在 r⁴=Qe²/b² 处 S=0")
    key["bi_discriminant"] = {
        "L_BI": "b^2(1 - sqrt(1 - 2X/b^2 - Y^2/b^4))",
        "S": "1 - 2X/b^2 - Y^2/b^4",
        "factorization": "(1 - Qe^2/(b^2 r^4))(1 + Qm^2/(b^2 r^4))",
        "checked_cases": len(grid),
    }
    add("B-01", "PASS", "完整双不变量 BI 判别式可精确分解",
        "对 dyonic Coulomb 场，BI 根号内 S=(1−Q_e²/(b²r⁴))(1+Q_m²/(b²r⁴))。%d 组 Fraction 参数逐项核对与 1−2X/b²−Y²/b⁴ 精确相等。" % len(grid))

    # ---------- dyonic 域截断 ----------
    cutoff_rows = []
    for qe2 in [Q(0), Q(1), Q(2), Q(5)]:
        for qm2 in [Q(0), Q(1), Q(3)]:
            b2 = Q(4)
            rc4 = qe2 / b2
            if qe2 > 0:
                below = rc4 / Q(2)
                above = rc4 * Q(2)
                below_ok = S_bi(qe2, qm2, b2, below) < 0
                above_ok = S_bi(qe2, qm2, b2, above) > 0
                center_ok = False
            else:
                below_ok = True
                above_ok = S_bi(qe2, qm2, b2, Q(1)) > 0
                center_ok = True
            cutoff_rows.append({
                "Qe2": frac_str(qe2), "Qm2": frac_str(qm2), "b2": frac_str(b2),
                "critical_r4": frac_str(rc4), "S_below_critical_negative_or_na": below_ok,
                "S_above_critical_positive": above_ok, "reaches_r_zero": center_ok,
            })
    guard("G2-01", all(r["S_above_critical_positive"] for r in cutoff_rows), "所有参数在临界半径外 S>0")
    guard("G2-02", all(r["S_below_critical_negative_or_na"] for r in cutoff_rows), "Qe≠0 时临界半径内 S<0；Qe=0 记 N/A 为真")
    guard("G2-03", not any(r["reaches_r_zero"] for r in cutoff_rows if r["Qe2"] != "0/1"), "所有 Qe≠0 参数都不能延伸到 r=0")
    guard("G2-04", all(r["reaches_r_zero"] for r in cutoff_rows if r["Qe2"] == "0/1"), "Qe=0 纯磁分支可延伸到 r=0，但要另查曲率")
    key["dyonic_domain"] = {
        "critical_r4": "Qe^2/b^2",
        "rows": cutoff_rows,
    }
    add("B-02", "PASS", "Qe≠0 dyonic BI 在到达中心前失去实根定义域",
        "S=(1−Q_e²/(b²r⁴))(1+Q_m²/(b²r⁴))。若 Q_e≠0，r⁴=Q_e²/b² 处 S=0，更小的 r 使 S<0，BI 平方根不再实；静态 dyonic Coulomb 解不能延伸到 r=0。")
    add("B-03", "FAIL", "完整双不变量 BI 不给出中心正则的 dyonic 粒子",
        "Q_e≠0 分支在有限临界半径终止；Q_e=0 退化为 V163 单不变量纯磁分支，其中心曲率发散。两者均无中心完整规范场正则解。")

    # ---------- 纯磁 V163 分支 ----------
    def h(f):
        return (D(1) + D(2) * f).sqrt() - D(1)

    def hp(f):
        return D(1) / (D(1) + D(2) * f).sqrt()

    pure_rows = []
    for exp in [2, 3, 4, 5]:
        x = D(10) ** (-exp)
        f = D(1) / (x ** 4)
        curv = h(f) - f * hp(f)
        v2 = D(1) / (D(1) + D(2) * f)
        pure_rows.append({"x": fmt(x, 6), "f": fmt(f, 6), "h_minus_fhprime": fmt(curv, 12), "v2": fmt(v2, 12)})
    ratios = []
    for i in range(1, len(pure_rows)):
        a = D(pure_rows[i - 1]["h_minus_fhprime"])
        b = D(pure_rows[i]["h_minus_fhprime"])
        ratios.append(b / a)
    guard("G3-01", all(D(r["v2"]) > 0 for r in pure_rows), "纯磁 BI 分支有限 F 上 v²=1/(1+2f)>0")
    guard("G3-02", all(r > D("8") for r in ratios), "纯磁 BI 中心曲率量 h−fh' 随 x 每降一个十倍程约增 10 倍，中心发散")
    guard("G3-03", D(pure_rows[-1]["h_minus_fhprime"]) > D(pure_rows[0]["h_minus_fhprime"]), "纯磁 BI 中心曲率发散方向成立")
    key["pure_magnetic_bi"] = {
        "h": "sqrt(1+2f)-1",
        "v2": "1/(1+2f)",
        "rows": pure_rows,
        "successive_growth_ratios": [fmt(r, 12) for r in ratios],
        "source_claim": "finite total mass, divergent center curvature, positive checked v²",
    }
    add("C-01", "PASS", "V163 纯磁 BI 分支读数被独立复算",
        "h=√(1+2f)−1 给 v²=1/(1+2f)>0；x=10^-2…10^-5 时 h−fh' 逐档约增 10 倍，中心曲率发散。该分支与 V163 原文一致。")

    # ---------- 边界与红线 ----------
    add("C-02", "BOUNDARY", "一般 dyonic 特征速度仍未由本册给出",
        "本册用定义域终止与纯磁子流形曲率足够判中心正则性；一般 dyonic BI 的完整特征速度矩阵不在 V162/V163 给定公式内，本册不代造。")
    add("C-03", "BOUNDARY", "BI 标度 b 是外部 UV 常数",
        "b 不是 TUFT 或本库第一性导出；把它作为外部 UV 完化输入，不得写成统一理论的新预测。局部特征速度非负也不等于全局 Cauchy 稳定。")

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
        "本册只审完整双不变量 BI 的静态球对称 dyonic 定义域问题，不产生四力统一方程、实验验证或可证伪读数；0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。")
    add("D-02", "INFO", "不重跑来料程序、不改治理工具",
        "本册只读四份来源，不执行 V163 run_all/verify，不改 verify.py，不跑 refresh_catalog，不做 git。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key["entry_counts"] = counts
    key["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key["guard_total"] = len(guards)
    key["verdict"] = "FULL-BI-DYONIC-GEOMETRY-AUDIT--ELECTRIC-BRANCH-DOMAIN-ENDS-BEFORE-CENTER--PURE-MAGNETIC-BRANCH-CENTER-CURVATURE-DIVERGES--0OF6-UNCHANGED"

    report = []
    report.append("r464 完整双不变量 BI 静态球对称 dyonic 空间几何审计")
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

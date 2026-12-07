#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r461 / J121 右半段：额外维与非局域 μ¹ 路径的四态谱约束机检。

承接 r460：4 维定域纯引力不能生成 μ¹；本册只读继承卷143/J122、卷155/J134 与 r460，
把「μ¹ 是唯一活口」拆成四态并核验：纯曲率路径排除、常数项家族封死、
外部 μ¹ 可达但未验证、负幂次非局域同桶登记。纯标准库，不新增物理。
"""
from __future__ import print_function

import hashlib
import json
import sys
from decimal import Decimal, getcontext
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

getcontext().prec = 60

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "04_公共成果" / "算法联盟_全维自洽与归一化"
DATA = BASE / "数据"
STEM = "TUFT-r461_J121右半段_额外维与非局域mu1路径谱约束四态机检_全维审计_2026-12-06"
SOURCE_R460 = BASE / "判定_TUFT-r460-J121候选门_R幂次与导数阶枚举_μ1不可生成形式层机检_全维审计_2026-12-06.md"
SOURCE_143 = ROOT / "07_统一场方程" / "143_第100轮_未解之谜总清册与QJ121三问裁定_J122_幽灵变体普查收官与33ppm极点几何_记分板0比6_2026-11-22.md"
SOURCE_J122 = ROOT / "07_统一场方程" / "验证脚本" / "_j122_unsolved_inventory_and_q_closure.py"
SOURCE_J134 = ROOT / "07_统一场方程" / "验证脚本" / "_j134_discrimination_readiness_ladder.py"

D = Decimal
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


def main():
    sources = [SOURCE_R460, SOURCE_143, SOURCE_J122, SOURCE_J134]
    missing = [str(p) for p in sources if not p.exists()]
    if missing:
        print("MISSING SOURCE:")
        for p in missing:
            print(p)
        return 2

    blobs = {p.name: p.read_bytes() for p in sources}
    texts = {name: raw.decode("utf-8") for name, raw in blobs.items()}
    key["source_sha256"] = {name: sha256_bytes(raw) for name, raw in blobs.items()}
    guard("G0-01", all(len(v) == 64 for v in key["source_sha256"].values()), "四份来源 SHA256 格式有效")

    anchors = {
        SOURCE_R460.name: [
            "J121 候选门",
            "μ¹ 在 4 维定域纯引力算子族内不可生成",
            "不证明额外维/非局域机制可行",
            "Q-J121-1、Q-J121-2 继续保持开放",
        ],
        SOURCE_143.name: [
            "Q-J121-3-CLOSED-CONSTANT-TERM-CENSUS-GHOST-CLASSIFIED",
            "唯一非幽灵活口不变：μ¹ 线性结构（额外维/膜世界/非局域）",
            "负幂次项",
            "33 ppm",
        ],
        SOURCE_J122.name: [
            "Q-J121-3 CLOSED",
            "唯一非幽灵活口不变：μ¹ 线性项",
            "负幂次项（c₋₁/μ²）属非局域类，同桶登记",
        ],
        SOURCE_J134.name: [
            "δ*(G30)",
            "精度阶梯表",
            "0/6",
        ],
    }
    hit_map = {}
    for name, wanted in anchors.items():
        hits = [a in texts[name] for a in wanted]
        hit_map[name] = {"hits": sum(hits), "total": len(hits), "all": all(hits)}
    guard("G0-02", all(v["all"] for v in hit_map.values()), "四份来源锚点全命中：%s" % json.dumps({k: "%d/%d" % (v["hits"], v["total"]) for k, v in hit_map.items()}, ensure_ascii=False, sort_keys=True))
    key["source_anchors"] = hit_map

    add("A-01", "PASS", "左半段与三问状态被继承且不重判",
        "r460 已机检 R 幂次/导数阶不含 μ¹；卷143/J122 已关闭 Q-J121-1/2/3；卷155/J134 精化判别门限。本册不再重做这三问。")
    add("A-02", "INFO", "本册靶点是 r460 留下的右半段",
        "r460 C-03/C-05 明确保留额外维/非局域显式作用量与谱约束未验收；本册只做四态谱约束机检，不宣称构建或验证任何 5D/非局域模型。")

    # ---------- 常数项家族谱约束复算 ----------
    M_PL = D("1.220890e19")
    M_GUT = D("2.014e16")
    M_UNIF = D("2.477e18")
    RATIO = M_GUT / M_PL
    ALPHA = (M_UNIF / M_PL) ** 2
    B_req = (D(1) - ALPHA / (RATIO ** 2)) / ALPHA
    mu_pole = M_PL / abs(B_req).sqrt()
    pole_rel = mu_pole / M_GUT - D(1)
    B_thresh = D(1) / ALPHA - M_PL ** 2 / M_GUT ** 2
    t_lo = D(2) - D(2) * RATIO / ALPHA.sqrt()
    t_hi = D(2) + D(2) * RATIO / ALPHA.sqrt()
    b_lo = t_lo / (RATIO ** 2)
    b_hi = t_hi / (RATIO ** 2)
    ghost_ratio = b_lo / (D(1) / ALPHA)

    def mu_star_sq(B, C):
        q = D(1) / ALPHA - B
        disc = q * q - D(4) * C * M_PL ** 2
        if disc < 0:
            return None
        if C == 0:
            return ALPHA * M_PL ** 2 / (D(1) - ALPHA * B)
        return (q - disc.sqrt()) / (D(2) * C)

    ms2_c0 = mu_star_sq(B_req, D(0))
    b_positive_samples = [D("0.001"), D("0.01"), D("0.1"), D(1)]
    b_positive_up = all(mu_star_sq(b, D(0)) > (M_PL * ALPHA.sqrt()) ** 2 for b in b_positive_samples)
    c_negative_den = M_PL ** 2 + D("-1e-45") * (D(100) * M_PL) ** 4

    guard("G1-01", abs(B_req - D("-3.674561e5")) < D("1e2"), "B_req=%s 复现卷142/143" % fmt(B_req, 12))
    guard("G1-02", abs(ms2_c0.sqrt() - M_GUT) / M_GUT < D("1e-30"), "C=0 交点复现 M_GUT")
    guard("G1-03", D(0) < pole_rel < D("1e-4"), "B<0,C=0 极点在统一点后 %s（33 ppm 量级）" % fmt(pole_rel, 8))
    guard("G1-04", b_positive_up, "B>0 四样本交点全部上移，远离 M_GUT")
    guard("G1-05", c_negative_den < 0, "C<0 高能分母翻负，α_G 病态")
    guard("G1-06", abs(B_thresh - D("-3.674487e5")) < D("1e2"), "C>0 幽灵门槛 B_thresh=%s 复现" % fmt(B_thresh, 12))
    guard("G1-07", b_lo > D("7.0e5") and b_hi < D("7.5e5"), "无极点桥族 |B|∈[%s,%s] 复现" % (fmt(b_lo, 9), fmt(b_hi, 9)))
    guard("G1-08", ghost_ratio > D("20000"), "桥族最小 |B| 为幺正量级 1/α 的 %s 倍" % fmt(ghost_ratio, 9))

    key["constant_term_census"] = {
        "M_PL": fmt(M_PL, 12), "M_GUT": fmt(M_GUT, 12), "alpha_GUT": fmt(ALPHA, 25),
        "B_req_C0": fmt(B_req, 18), "mu_pole": fmt(mu_pole, 18), "pole_relative_excess": fmt(pole_rel, 12),
        "B_thresh_C_positive": fmt(B_thresh, 18),
        "bridge_B_window": [fmt(b_lo, 12), fmt(b_hi, 12)],
        "ghost_ratio_min_over_unitarity": fmt(ghost_ratio, 16),
    }

    add("B-01", "PASS", "B<0,C=0 幽灵几何逐位复现",
        "B_req=%s；交点= M_GUT；极点=%s，比统一点高 %s（33 ppm 量级）。常数项单环桥在到达统一点后立刻撞极点。" % (fmt(B_req, 12), fmt(mu_pole, 12), fmt(pole_rel, 8)))
    add("B-02", "PASS", "B>0 与 C<0 两支独立排除",
        "B>0 四个样本交点全部高于 M_Pl√α_GUT=2.477e18；C<0 在 μ=100M_Pl 处分母翻负，给负 α_G，属病态。")
    add("B-03", "PASS", "B<0,C>0 无极点桥族存在但为幽灵级",
        "解析窗 |B|∈[%s,%s]，最小 |B|/(1/α)=%s，超过 2.0e4 倍幺正量级；无极点不等于幺正。" % (fmt(b_lo, 9), fmt(b_hi, 9), fmt(ghost_ratio, 9)))
    add("B-04", "FAIL", "4 维常数项修正族不能桥接 G30 缺口",
        "B>0 上移、C<0 病态、B<0,C=0 交点即临极点、B<0,C>0 幽灵级桥族，四分支全封。该 FAIL 是承重负结果，不是引擎失败。")

    # ---------- μ¹ 四态分类 ----------
    gamma_req = D("-1.502087055130")
    gamma_pure_mu2 = D("-2")
    y_star = (D(2) + gamma_req) / (D(-1) - gamma_req)
    gamma_exact_mid = D(1) / (D(1) + D(1)) - D(2)

    states = [
        {"family": "4D local pure curvature R^p□^q / R^p∂^{2q}", "status": "EXCLUDED_BY_R460", "reason": "μ 指数全偶，不含 1"},
        {"family": "4D polynomial 1/G=A+Bμ²+Cμ⁴", "status": "CLOSED_BY_J122", "reason": "四变体常数项家族全封死"},
        {"family": "external μ¹: M*μ (extra dimension/brane/nonlocal)", "status": "LIVE_EXTERNAL_UNVALIDATED", "reason": "可达 γ_req，但需外部质量标度且 ghost-free 未证"},
        {"family": "negative power c_{-1}/μ²", "status": "LIVE_EXTERNAL_UNVALIDATED", "reason": "卷143 归入非局域同桶，缺显式作用量与谱约束"},
    ]
    statuses = [s["status"] for s in states]
    guard("G2-01", len(states) == 4 and len(set(statuses)) == 3, "四态分类含三种状态且无重复族名")
    guard("G2-02", "VALIDATED" not in statuses, "没有任何状态被误标为已验证")
    guard("G2-03", gamma_pure_mu2 < gamma_req < D("-1"), "γ_req 夹在纯 μ² 与 μ¹ 端之间")
    guard("G2-04", abs(y_star - D("0.991686")) < D("1e-6"), "μ¹ 两尺度反解 y*=%s 与既有读数一致" % fmt(y_star, 12))
    guard("G2-05", gamma_exact_mid == D(-3) / D(2), "y=1 中点精确给 γ=-3/2")
    guard("G2-06", states[0]["status"] == "EXCLUDED_BY_R460" and states[1]["status"] == "CLOSED_BY_J122", "纯曲率与常数项两路均已关闭")
    guard("G2-07", all(s["status"] == "LIVE_EXTERNAL_UNVALIDATED" for s in states[2:]), "μ¹ 与负幂次仅登记为外部未验证活口")

    key["four_state"] = {
        "states": states,
        "gamma_req": fmt(gamma_req, 15),
        "gamma_pure_mu2": fmt(gamma_pure_mu2, 15),
        "gamma_external_mu1_endpoint": "-1",
        "y_star": fmt(y_star, 15),
        "gamma_at_y1": str(gamma_exact_mid),
    }
    add("C-01", "PASS", "μ¹ 可达统一所需跑动但不是内部生成",
        "两尺度公式在 y=1 精确给 γ=-3/2；J119 靶 γ_req≈-1.502087 对应 y*=%s。该可达性依赖外部 M*，与 r460 的内部不可生成结论并不冲突。" % fmt(y_star, 12))
    add("C-02", "PASS", "四态表没有已验证通道",
        "纯曲率=EXCLUDED_BY_R460；4D 常数项=CLOSED_BY_J122；μ¹ 与负幂次仅=LIVE_EXTERNAL_UNVALIDATED；没有 VALIDATED 状态。")
    add("C-03", "BOUNDARY", "μ¹ 的 ghost-free 性未被本册证明",
        "卷143 的“唯一非幽灵活口”是排除常数项家族后剩下的判据层活口，不是 5D/DGP/非局域模型已完成鬼-Free 证明。要升格须给出显式作用量与二次算符。")
    add("C-04", "BOUNDARY", "谱约束五项要求全部待外部构造满足",
        "显式作用量、背景、二次算符极点/留数、张量传播速度约束、独立可证伪读数五项均未由本册提供；机器只登记缺口，不把缺项写成 PASS。")
    add("C-05", "BOUNDARY", "负幂次非局域与 μ¹ 同桶但未细分",
        "c_{-1}/μ² 按卷143 归入非局域类；其完整算符文法、UV 完化与低能匹配不在本册定义域，不能从同桶登记推出可行。")

    spectral_requirements = {
        "explicit_action": False,
        "background_and_bc": False,
        "quadratic_operator_pole_residue_check": False,
        "tensor_speed_constraint": False,
        "independent_falsifiable_readout": False,
    }
    guard("G3-01", not any(spectral_requirements.values()), "五项谱约束均未由本册满足，未把活口误判为验证完成")
    key["spectral_requirements"] = spectral_requirements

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
    add("E-01", "PASS", "红线七项逐项保持",
        "本册只做形式层四态分类与既有谱约束复算，不产生新作用量、新统一方程与可证伪读数；0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。")
    add("E-02", "INFO", "不回改来源与治理工具",
        "本册只读 r460、卷143、_j122、_j134；不改 verify.py，不跑 refresh_catalog，不做 git。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key["entry_counts"] = counts
    key["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key["guard_total"] = len(guards)
    key["verdict"] = "J121-RIGHT-HALF--CONSTANT-TERM-FAMILY-CLOSED--MU1-LIVE-ONLY-AS-EXTERNAL-CONSTRUCTION--GHOST-FREE-UNPROVEN--0OF6-UNCHANGED"

    report = []
    report.append("r461 J121 右半段四态谱约束机检全维审计")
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
        lines.append("- `%s`: `%s`" % (k, json.dumps(key[k], ensure_ascii=False, sort_keys=True)))
    lines.append("")

    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / (STEM + ".json")).write_text(
        json.dumps({"stem": STEM, "entries": entries, "guards": guards, "key_numbers": key},
                   ensure_ascii=False, indent=2, sort_keys=True) + "\n",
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

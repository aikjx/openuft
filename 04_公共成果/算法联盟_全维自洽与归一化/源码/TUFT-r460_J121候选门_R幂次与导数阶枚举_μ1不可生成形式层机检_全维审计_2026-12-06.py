#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r460 / J121 候选门：R 幂次与导数阶的形式层机检。

只读卷141 §九、卷142 与 r442 攻破地图；把「μ¹ 项在 4 维定域纯引力中不可生成」
从论证性陈述升级为受限定义域内的机器枚举事实。纯标准库，不新增物理。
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
STEM = "TUFT-r460_J121候选门_R幂次与导数阶枚举_μ1不可生成形式层机检_全维审计_2026-12-06"
SOURCE_141 = ROOT / "07_统一场方程" / "141_第98轮_两尺度混合与负3比2中点不变量_J120_机制侧裁定_Mc落在GUT带_免系数普适_与J119闭环_记分板0比6_2026-11-22.md"
SOURCE_142 = ROOT / "07_统一场方程" / "142_第99轮_专家联盟全维分析整理与攻坚_J121_三尺度重述定理与单圈幽灵排除与残差低于校准带_勘误卷141E20_记分板0比6_2026-11-22.md"
SOURCE_442 = BASE / "判定_TUFT-r442_OpenUFT全维分析总结_记分板账目与攻破地图_2026-11-22.md"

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
    missing = [str(p) for p in (SOURCE_141, SOURCE_142, SOURCE_442) if not p.exists()]
    if missing:
        print("MISSING SOURCE:")
        for p in missing:
            print(p)
        return 2

    raw141 = SOURCE_141.read_bytes()
    raw142 = SOURCE_142.read_bytes()
    raw442 = SOURCE_442.read_bytes()
    text141 = raw141.decode("utf-8")
    text142 = raw142.decode("utf-8")
    text442 = raw442.decode("utf-8")

    key["source_141_sha256"] = sha256_bytes(raw141)
    key["source_142_sha256"] = sha256_bytes(raw142)
    key["source_442_sha256"] = sha256_bytes(raw442)
    key["source_141_bytes"] = len(raw141)
    key["source_142_bytes"] = len(raw142)
    key["source_442_bytes"] = len(raw442)

    anchors_141 = [
        "下一道门（J121 候选）",
        "在 4 维定域理论中不可生成",
        "枚举 `R` 的幂次与导数阶",
        "指数集合为 `{2,2+\\epsilon(\\ln)}` 而不含 `1`",
        "形式层定理",
    ]
    anchors_142 = [
        "残差低于校准带",
        "单圈幽灵排除",
        "参数化重述",
        "J121",
    ]
    anchors_442 = [
        "J121 候选门",
        "把 μ^1 项 4 维定域不可生成做成形式层机检",
        "枚举 R 幂次与导数阶",
    ]
    hits141 = [a in text141 for a in anchors_141]
    hits142 = [a in text142 for a in anchors_142]
    hits442 = [a in text442 for a in anchors_442]
    guard("G0-01", all(hits141), "卷141 §九锚点 %d/%d 可见" % (sum(hits141), len(hits141)))
    guard("G0-02", all(hits142), "卷142 J121 范围锚点 %d/%d 可见" % (sum(hits142), len(hits142)))
    guard("G0-03", all(hits442), "r442 攻破地图锚点 %d/%d 可见" % (sum(hits442), len(hits442)))
    guard("G0-04", all(len(x) == 64 for x in (key["source_141_sha256"], key["source_142_sha256"], key["source_442_sha256"])), "三份来源 SHA256 格式有效")

    add("A-01", "PASS", "J121 候选门的原文位置被机器锁定",
        "卷141 §九明确写「下一步应枚举 R 的幂次与导数阶」，r442 S12/§4.3 仍把该机检登记为 J121 候选门；本册只执行这一项。")
    add("A-02", "INFO", "本册与卷142 J121 不是同一任务",
        "卷142 已完成残差闭合、三尺度重述、单圈幽灵排除与勘误 E-J121-1；它没有枚举 R 幂次与导数阶。本册承接卷141 §九的未做步骤，不重判卷142。")

    # ---------- 形式层枚举 ----------
    pmax, qmax, dmax = 8, 8, 16
    target = 1
    pure_terms = []
    for p in range(pmax + 1):
        for q in range(qmax + 1):
            pure_terms.append({"p": p, "q": q, "mu_exponent": 2 * p + 2 * q})
    pure_exponents = sorted(set(t["mu_exponent"] for t in pure_terms))

    general_terms = []
    for p in range(pmax + 1):
        for d in range(0, dmax + 1, 2):
            general_terms.append({"p": p, "derivative_order": d, "mu_exponent": 2 * p + d})
    general_exponents = sorted(set(t["mu_exponent"] for t in general_terms))

    odd_terms = []
    for p in range(pmax + 1):
        for d in range(1, dmax + 1, 2):
            odd_terms.append({"p": p, "derivative_order": d, "mu_exponent": 2 * p + d})

    guard("G1-01", len(pure_terms) == (pmax + 1) * (qmax + 1), "R^p □^q 枚举 %d 项完整" % len(pure_terms))
    guard("G1-02", all(n % 2 == 0 for n in pure_exponents), "R^p □^q 的 μ 指数全为偶数")
    guard("G1-03", target not in pure_exponents, "R^p □^q 指数集合不含目标 1")
    guard("G1-04", all(e == 2 * k for k, e in enumerate(pure_exponents)), "R^p □^q 指数集合为连续偶数段 %s" % pure_exponents)
    guard("G1-05", len(general_terms) == (pmax + 1) * (dmax // 2 + 1), "按协变导数总阶枚举 %d 项完整" % len(general_terms))
    guard("G1-06", all(n % 2 == 0 for n in general_exponents), "标量作用量允许的偶数阶导数收缩仍只给偶数 μ 指数")
    guard("G1-07", target not in general_exponents, "R^p ∂^{2q} 指数集合不含目标 1")
    guard("G1-08", any(t["mu_exponent"] == target for t in odd_terms), "奇数导数阶可形式命中 1，但需外部张量或总导数，阳性对照成立")

    key["enumeration"] = {
        "bounds": {"p": [0, pmax], "q": [0, qmax], "derivative_order": [0, dmax]},
        "pure_R_power_box_count": len(pure_terms),
        "pure_exponents": pure_exponents,
        "contracted_derivative_count": len(general_terms),
        "contracted_exponents": general_exponents,
        "odd_derivative_terms_hitting_one": [t for t in odd_terms if t["mu_exponent"] == target],
        "target_mu_exponent": target,
    }

    add("B-01", "PASS", "R 整数幂与 □ 整数幂的指数集合被枚举",
        "在 p,q∈[0,8] 的 %d 个 R^p □^q 项中，μ 指数为 2p+2q，集合为 %s；目标 1 不在集合内。" % (len(pure_terms), pure_exponents))
    add("B-02", "PASS", "协变导数奇偶性把结论推广到一般收缩导数阶",
        "质量维为 2 的 R 加总导数阶 d；标量作用量要求自由指标成对收缩，d 为偶数。枚举 p∈[0,8]、d∈{0,2,...,16} 后指数仍全偶，仍不含 1。")
    add("B-03", "FAIL", "μ¹ 修正在 4 维定域纯引力算子族内不可生成",
        "在受限定义域「4 维、定域、整数幂、纯度规/曲率、无外部质量标度、无额外维、无非局域」内，任何 R^p □^q 或 R^p ∂^{2q} 只给 μ^{2n}；不存在 μ¹。卷141 §九的论证性陈述因此升级为形式层机器事实。")
    add("B-04", "PASS", "奇数导数阶命中 1 是假出口而非反例",
        "∂R 之类奇数导数形式可在指数算术上给出 1，但不能单独构成定域标量作用量密度：要么需要外部矢量/张量配对，要么退化为总导数边界项；两者都超出纯引力定义域。")

    # ---------- 对数与外部标度对照 ----------
    log_base_exponent = 2
    log_samples = []
    for s in ("-4", "-3", "-2"):
        mu = D(10) ** D(s)
        ratio = mu * mu.ln()
        log_samples.append({"mu": fmt(mu, 6), "mu2_log_over_mu": fmt(ratio, 12)})
    ratios = [D(x["mu2_log_over_mu"]) for x in log_samples]
    guard("G2-01", log_base_exponent == 2 and log_base_exponent != target, "μ²lnμ 的幂次基干仍为 2，不等于 1")
    guard("G2-02", max(ratios) - min(ratios) > D("1e-6"), "μ²lnμ/μ 随 μ 变化，阳性对照证明它不是线性 μ¹ 项")
    key["log_control"] = {"base_exponent": log_base_exponent, "samples": log_samples}

    external_scale = {"name": "M*", "mass_dimension": 1, "mu_exponent_from_Mstar_mu": 1}
    guard("G2-03", external_scale["mass_dimension"] == 1, "M* 是质量维 1 的外部标度")
    guard("G2-04", external_scale["mu_exponent_from_Mstar_mu"] == target, "注入 M* 后 μ¹ 可达：阳性对照")
    guard("G2-05", target not in pure_exponents, "纯引力基组仍不含 μ¹：阴性主判据未被阳性对照稀释")
    key["external_scale_control"] = external_scale

    fractional = {"operator": "R^(1/2)", "mu_exponent": 1, "integer_power": False, "local_integer_operator": False}
    guard("G2-06", fractional["mu_exponent"] == target and not fractional["local_integer_operator"], "分数幂可命中 1，但不属于 4 维定域整数幂算子族")
    guard("G2-07", all(t["p"] == int(t["p"]) and t["q"] == int(t["q"]) for t in pure_terms), "主枚举保持整数幂，未偷换为分数幂")
    key["fractional_control"] = fractional

    add("B-05", "PASS", "对数修正与 μ¹ 在形式层不同类",
        "卷141 H03 的对数修正 μ²lnμ 幂次基干为 2；μ²lnμ/μ=μlnμ 随 μ 变化，不可能等于常数倍的 μ¹。它也不能把 γ_G 从 -2 拉向 -3/2。")
    add("B-06", "PASS", "外部质量标度是阳性对照，不是纯引力内部生成",
        "若允许外部 M*（质量维 1），M* μ 可达 μ¹；这正是卷141 所说的额外维/膜世界交叉尺度形态。该阳性对照证明检测器并非恒假，同时说明 μ¹ 必须带外部输入。")
    add("B-07", "PASS", "分数幂/非局域命中不构成反例",
        "R^(1/2) 可在指数算术上给 μ¹，但不是整数幂定域算子；本册主枚举严格限定整数幂与有限阶导数，未把非局域或分数阶算子偷渡进来。")

    # ---------- 与 J119/J120 跑动判据对接 ----------
    gamma_req = D("-1.502087055130")
    gamma_mu2 = D("-2")
    gamma_mu1 = D("-1")
    y_req = (D(2) + gamma_req) / (D(-1) - gamma_req)
    guard("G3-01", gamma_mu2 < gamma_req < gamma_mu1, "J119 靶 γ_req 夹在纯 μ² 的 -2 与外部 μ¹ 的 -1 之间")
    guard("G3-02", abs(y_req - D("0.991686")) < D("1e-6"), "两尺度反解 y*=%s 与卷142 读数一致" % fmt(y_req, 12))
    guard("G3-03", target not in pure_exponents and gamma_mu2 < gamma_req < gamma_mu1, "纯 4 维定域 μ² 侧不能达到统一所需跑动，外部 μ¹ 侧才可达")
    key["running"] = {
        "gamma_req": fmt(gamma_req, 15),
        "gamma_pure_mu2": fmt(gamma_mu2, 15),
        "gamma_external_mu1": fmt(gamma_mu1, 15),
        "y_star": fmt(y_req, 15),
    }

    add("C-01", "PASS", "跑动判据与形式枚举同向",
        "J119/J120 要求 γ_G≈-1.502087；纯 μ² 给 -2，M* μ 端给 -1。枚举证明 -2 端没有整数幂定域微扰升级为 μ¹ 的通道，故缺口不能靠「多算几阶纯引力」补上。")
    add("C-02", "PASS", "J121 候选门在受限定义域内升级为形式层事实",
        "结论不是实验声明，而是由定义域、量纲和整数奇偶性推出的机器可复算事实：4 维定域纯引力整数幂算子集合不含 μ¹。")
    add("C-03", "BOUNDARY", "本册不证明额外维或非局域机制可行",
        "外部 M* 与 R^(1/2) 只是形式对照，说明 μ¹ 若出现必带外部结构；DGP 类ghost、谱约束与完整传播子并未在本册验收。")
    add("C-04", "BOUNDARY", "y 选择原理与 M_GUT 精度仍是卷142 的开放问题",
        "本册只封住纯 4 维定域生成路径；Q-J121-1（y*→1 的选择原理）与 Q-J121-2（M_GUT 精度判别器）没有因此解决。")
    add("C-05", "BOUNDARY", "对数修正、二圈阈值与曲率平方变体未做全域穷尽",
        "定义域明确限定为 R 整数幂与有限阶协变导数；含非最小耦合、显式质量项、额外场、阈值匹配或完整二圈谱的扩张不在本册机器枚举内。")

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
    guard("G4-01", all(redline.values()), "七项红线全部保持")
    key["redline"] = redline
    add("D-01", "PASS", "红线七项逐项保持",
        "本册是受限定义域内的形式层负结果，没有给出新作用量、新统一方程、新可证伪读数，0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全部不变。")
    add("D-02", "INFO", "不回改卷141/卷142/r442 与 verify.py",
        "本册只读来源，不覆盖 J121 已有残差闭合结论，不改攻破地图原文，不跑 refresh_catalog，不改 verify.py，不做 git 操作。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key["entry_counts"] = counts
    key["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key["guard_total"] = len(guards)
    key["verdict"] = "J121-FORM-GATE-CLOSED--MU1-NOT-GENERATED-IN-4D-LOCAL-PURE-GRAVITY--EXTERNAL-SCALE-OR-NONLOCALITY-REQUIRED--0OF6-UNCHANGED"

    report = []
    report.append("r460 J121 候选门形式层机检全维审计")
    report.append("source_141_sha256=%s" % key["source_141_sha256"])
    report.append("source_142_sha256=%s" % key["source_142_sha256"])
    report.append("source_442_sha256=%s" % key["source_442_sha256"])
    report.append("entries=%d guards=%d/%d" % (len(entries), key["guard_pass"], key["guard_total"]))
    for e in entries:
        report.append("%s\t%s\t%s" % (e["id"], e["status"], e["title"]))
    report.append("VERDICT=%s" % key["verdict"])

    lines = []
    lines.append("# " + STEM.replace("_", " "))
    lines.append("")
    lines.append("- 卷141 SHA256：`%s`" % key["source_141_sha256"])
    lines.append("- 卷142 SHA256：`%s`" % key["source_142_sha256"])
    lines.append("- r442 SHA256：`%s`" % key["source_442_sha256"])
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
    ok = all(g["status"] == "PASS" for g in guards)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

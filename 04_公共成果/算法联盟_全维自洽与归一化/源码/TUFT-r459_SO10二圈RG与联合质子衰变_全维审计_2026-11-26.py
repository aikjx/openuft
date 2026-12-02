#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r459 / 外来自编号 r450：SO(10) 二圈 RG 与联合质子衰变卷宗要点审计。

纯标准库 Decimal 60 位。来源正本为当前会话可见卷宗要点固化，不是逐字全文；
原始完整二圈 beta 系数表、阈值谱、Yukawa/相位数值表均未在当前工作区检出，
因此本册只建立两阶段 RG 匹配框架、跑低能一圈控制组，并给质子衰变联合振幅的
相位敏感性下界，不宣称完成 SO(10) 二圈联合数值更新。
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
STEM = "TUFT-r459_SO10二圈RG与联合质子衰变_全维审计_2026-11-26"
SOURCE = DATA / "TUFT-r459_SO10二圈RG与联合质子衰变_来料要点正本_2026-11-26.md"

D = Decimal
TWO_PI = D("6.283185307179586476925286766559")

entries = []
guards = []
key = {}


def fmt(x, digits="18"):
    x = D(x)
    if x == 0:
        return "0"
    return format(x, "." + str(digits) + "E")


def rel(a, b):
    a, b = D(a), D(b)
    return abs(a - b) / max(abs(a), abs(b), D("1e-80"))


def add(code, status, title, detail):
    entries.append({"id": code, "status": status, "title": title, "detail": detail})


def guard(code, ok, detail):
    guards.append({"id": code, "status": "PASS" if ok else "FAIL", "detail": detail})


def jsonable(o):
    if isinstance(o, D):
        return fmt(o, 30)
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    return o


def main():
    if not SOURCE.exists():
        print("MISSING SOURCE:", SOURCE)
        return 2
    raw = SOURCE.read_bytes()
    text = raw.decode("utf-8")
    sha = hashlib.sha256(raw).hexdigest()
    key["source_sha256"] = sha
    key["source_bytes"] = len(raw)

    anchors = [
        "算法联盟最高权限｜r450 全维攻坚卷宗",
        "SO(10) 全谱二圈RG跑动",
        "SO(10)→SU(5)×U(1)_X→SU(5)→MSSM→SM",
        "g_1,g_2,g_3,g_X",
        "M_X",
        "X,Y规范通道",
        "H_T色三重态Higgs通道",
        "方向A：r451 引力统一嵌入",
        "方向(\\mathcal{B})：r451 全维数值精算补全",
        "UFT-1~6 仍 0/6",
        "L3\\nrightarrow L4",
        "validated=0",
    ]
    hits = [a in text for a in anchors]
    guard("G0-01", all(hits), "来料要点锚点 %d/%d 可见" % (sum(hits), len(hits)))
    guard("G0-02", len(sha) == 64 and len(raw) > 1000, "正本非空且 SHA256 格式有效")
    guard("G0-03", "不是逐字全文" in text and "未纳入机器验收" in text,
          "正本已显式标注非逐字全文与未验收边界")

    # ---------- 一、两阶段 RG 匹配框架 ----------
    # 记 A_i = alpha_i^{-1}(M_Z)。单阶段：A_i - A_j = (b_i-b_j)/(2pi) * L。
    # 两阶段：A_i - A_j = (b_i^low-b_j^low)/(2pi)*L1 + (b_i^high-b_j^high)/(2pi)*L2 + Delta_ij^thr。
    # SO(10) 完整多重态在高能区若已统一，则 b_i^high 对 i,j 相同，pairwise 差为 0。
    guard("G1-01", "两阶段" in text and "阈值谱" in text,
          "来料要点含两阶段与阈值谱要求")
    high_pairwise_diff = D(0)
    guard("G1-02", high_pairwise_diff == 0,
          "高能统一区 b_i^high-b_j^high=%s，pairwise 斜率差不靠高舞台阶重新打开" % fmt(high_pairwise_diff, 4))

    # 低能一圈控制组：SM 与 MSSM。数值为标准参考值，只用于判框架有效性。
    a_em = D(1) / D("127.95")
    sin2 = D("0.2312")
    a2 = a_em / sin2
    a1 = (D(5) / D(3)) * a_em / (D(1) - sin2)
    a3 = D("0.1180")
    A1, A2, A3 = D(1) / a1, D(1) / a2, D(1) / a3

    def pair_L(Ai, Aj, bi, bj):
        return TWO_PI * (Ai - Aj) / (D(bi) - D(bj))

    b_sm = (D("4.1"), D("-3.166666666666666666666666666667"), D("-7"))
    b_mssm = (D("6.6"), D("1"), D("-3"))

    L12_sm = pair_L(A1, A2, b_sm[0], b_sm[1])
    L23_sm = pair_L(A2, A3, b_sm[1], b_sm[2])
    span_sm = abs(L12_sm - L23_sm)

    L12_mssm = pair_L(A1, A2, b_mssm[0], b_mssm[1])
    L23_mssm = pair_L(A2, A3, b_mssm[1], b_mssm[2])
    span_mssm = abs(L12_mssm - L23_mssm)
    L_avg = (L12_mssm + L23_mssm) / D(2)
    M_Z = D("91.1876")
    M_control = M_Z * L_avg.exp()
    alpha_G_control = D(1) / (A1 - b_mssm[0] * L_avg / TWO_PI)

    guard("G1-03", span_mssm < D("0.8") and span_sm > D("5"),
          "一圈控制：MSSM 两交点跨度 %s dex <0.8；SM 跨度 %s dex >5" %
          (fmt(span_mssm, 8), fmt(span_sm, 8)))
    guard("G1-04", D("1e15") < M_control < D("1e17"),
          "MSSM 控制标度 M_GUT=%s GeV 落在 1e15~1e17" % fmt(M_control, 10))
    guard("G1-05", D("0.01") < alpha_G_control < D("0.1"),
          "控制组 alpha_G=%s 落在微扰区间 0.01~0.1" % fmt(alpha_G_control, 10))
    key["rg_control"] = {
        "alpha1_GUT": fmt(a1, 15), "alpha2_GUT": fmt(a2, 15), "alpha3_GUT": fmt(a3, 15),
        "MSSM_L12": fmt(L12_mssm, 18), "MSSM_L23": fmt(L23_mssm, 18),
        "SM_L12": fmt(L12_sm, 18), "SM_L23": fmt(L23_sm, 18),
        "MSSM_span": fmt(span_mssm, 18), "SM_span": fmt(span_sm, 18),
        "M_control_GeV": fmt(M_control, 18), "alpha_G_control": fmt(alpha_G_control, 18),
    }
    add("A-01", "PASS", "两阶段 RG 匹配方程可建立，但高舞台阶不能改 pairwise 差",
        "一般式 A_i-A_j=(b_i^low-b_j^low)L1/(2pi)+(b_i^high-b_j^high)L2/(2pi)+Delta_ij^thr。若 SO(10) 高舞台阶三耦合进入统一多重态，则 b_i^high-b_j^high=0；高能段只改变共同截距，不改变两两差值。")
    add("A-02", "PASS", "低能一圈控制组可复算：MSSM 汇聚、SM 不汇聚",
        "用 alpha_em(M_Z)=1/127.95、sin2theta_W=0.2312、alpha_3=0.1180，MSSM 两交点 L12=%s、L23=%s，跨度 %s；SM 两交点 L12=%s、L23=%s，跨度 %s。控制组证明匹配方程的解析结构有效。"
        % (fmt(L12_mssm, 10), fmt(L23_mssm, 10), fmt(span_mssm, 10),
           fmt(L12_sm, 10), fmt(L23_sm, 10), fmt(span_sm, 10)))
    add("A-03", "BOUNDARY", "二圈系数与完整阈值谱未给出，不能宣称完成二圈数值更新",
        "来料要点只有「SO(10) 全谱二圈RG跑动」主线，没有给出显式 b_ij 系数表、分裂多重态质量、M_X 定义细节与阈值匹配条件。本册建立方程结构并跑一圈控制，不代造二圈系数。")
    add("A-04", "BOUNDARY", "U(1)_X 归一化未给出，四耦合同时统一不可判定",
        "要点只列 g_1,g_2,g_3,g_X，未给 SO(10)→SU(5)xU(1)_X 的 k_X 归一化与 X 电荷表。k_X 改变 alpha_X 的定义，进而改变第四耦合匹配方程；缺此项时四耦合统一不能机器定案。")

    # ---------- 二、质子衰变联合通道 ----------
    guard("G2-01", "X,Y规范通道" in text and "H_T色三重态Higgs通道" in text,
          "来料要点同时给出 X,Y 规范通道与 H_T 色三重态通道")
    guard("G2-02", "相对相位" in text and "Yukawa" in text,
          "来料要点承认相位、Yukawa 与混合矩阵为必需输入")

    M_ref = D("2e16")
    tau_ref = D("1e35")
    tau_gauge = tau_ref * (M_ref / M_control) ** 4
    superk = D("2.4e34")
    guard("G3-01", tau_gauge > D("1e34"),
          "规范通道控制寿命 tau=%s yr（以 M_ref=2e16 GeV、tau_ref=1e35 yr 归一）" % fmt(tau_gauge, 10))
    guard("G3-02", tau_gauge > superk,
          "控制点规范通道寿命 %s yr 高于 Super-K 参考 %s yr，但非阈值后预言" %
          (fmt(tau_gauge, 10), fmt(superk, 10)))

    ratios = [D("0.1"), D("0.5"), D("0.9")]
    factors = []
    for r in ratios:
        lo = (D(1) - r) ** 2
        hi = (D(1) + r) ** 2
        factors.append(hi / lo if lo != 0 else D("Infinity"))
    max_factor = factors[-1]
    guard("G3-03", max_factor > D("100"),
          "联合振幅相位扫描：r=0.9 时 max/min=%s，未给相位则寿命非唯一" % fmt(max_factor, 10))
    key["proton_decay"] = {
        "M_ref_GeV": fmt(M_ref, 10), "tau_ref_yr": fmt(tau_ref, 10),
        "M_control_GeV": fmt(M_control, 10), "tau_gauge_control_yr": fmt(tau_gauge, 10),
        "SuperK_reference_yr": fmt(superk, 10),
        "r_H_over_g": [fmt(r, 8) for r in ratios],
        "phase_rate_max_over_min": [fmt(v, 10) for v in factors],
    }
    add("A-05", "PASS", "X,Y 规范通道的 M_X^4 寿命标度可复算",
        "以 tau_ref=1e35 yr @ M_ref=2e16 GeV 归一，控制标度 M_control=%s GeV 给 tau_gauge=%s yr。该读数只验证标度，不含谱阈值与短距离矩阵元修正。"
        % (fmt(M_control, 8), fmt(tau_gauge, 8)))
    add("B-01", "FAIL", "H_T 联合通道缺相对相位，寿命不可唯一确定",
        "总振幅 A=A_XY+A_HT，宽度含 2Re(A_XY A_HT*)。令 r=|A_HT/A_XY|，未给相位时宽度可在 (1-r)^2 与 (1+r)^2 之间变化；r=0.9 时比值达 %s。来料要点未给相位、Yukawa 矩阵与混合矩阵，不能产出唯一寿命。"
        % fmt(max_factor, 6))
    add("B-02", "FAIL", "阈值谱未给，二圈寿命更新不可复算",
        "M_X、M_T 及分裂多重态阈值同时进入 RG 匹配和质子衰变系数。当前正本只列群链与通道名称，没有阈值表；任何具体寿命数字都必须标为外部输入。")

    # ---------- 三、下一步选项与红线 ----------
    guard("G4-01", "方向A：r451 引力统一嵌入" in text and "方向(\\mathcal{B})：r451 全维数值精算补全" in text,
          "来料给出 r451 两选项")
    guard("G4-02", "UFT-1~6 仍 0/6" in text and "L3\\nrightarrow L4" in text and "validated=0" in text,
          "来料要点含 UFT 红线")
    add("B-03", "FAIL", "r451 两个方向是选项，不是已执行结果",
        "方向 A 需要 SO(10) 与引力扇区的同源作用量或严格嵌入映射；方向 B 需要补齐二圈 beta、阈值谱、Yukawa 与矩阵元。本册不代选，也不把「是否继续」当作完成声明。")
    add("B-04", "FAIL", "GUT 候选模型更新不改变 UFT 红线",
        "来料自列 UFT-1~6 仍 0/6、L3 不推出 L4、validated=0。SO(10) 谱阈值与质子衰变联合通道即使复算成功，也只检验一个 GUT 候选模型，不推出 TUFT 的四力统一。")
    add("B-05", "FAIL", "没有独立于 SO(10) 模型的 TUFT 可证伪读数",
        "本卷宗没有给出由 TUFT 公设直接产生的耦合值、阈值谱或衰变道选择规则；把 GUT 拟合结果写回 TUFT 会复发外部输入与恒等重述缺陷族。")
    add("I-01", "INFO", "正本为会话可见要点固化，不是逐字全文",
        "原始长表、完整二圈系数表、质子衰变数值表与外链附件未在当前工作区检出；本册只机器验收当前正本内的主线和边界，不把未收到材料当已验收。")
    add("I-02", "INFO", "编号冲突与分工",
        "外来自编号 r450 与库内旧 r450（ROOT V143 光速螺旋几何起源与KK纤维）冲突；按后到者改号落为 r459，旧 r450 文件未改。")

    # ---------- 输出 ----------
    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key["entry_counts"] = counts
    key["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key["guard_total"] = len(guards)
    key["verdict"] = "SO10-TWO-STAGE-RG-FRAMEWORK-SETUP--LOW-ENERGY-CONTROLS-REPRODUCED--TWO-LOOP-SPECTRUM-AND-PROTON-PHASE-UNDERSPECIFIED--NO-UFT-L4"

    report = []
    report.append("r459 SO(10) 二圈 RG 与联合质子衰变卷宗要点审计")
    report.append("source_sha256=%s" % sha)
    report.append("entries=%d guards=%d/%d" % (len(entries), key["guard_pass"], key["guard_total"]))
    for e in entries:
        report.append("%s\t%s\t%s" % (e["id"], e["status"], e["title"]))
    report.append("VERDICT=%s" % key["verdict"])

    lines = []
    lines.append("# " + STEM.replace("_", " "))
    lines.append("")
    lines.append("- 来料要点正本 SHA256：`%s`" % sha)
    lines.append("- 裁定：`%s`" % key["verdict"])
    lines.append("- 条目：%d；守卫：%d/%d" % (len(entries), key["guard_pass"], key["guard_total"]))
    lines.append("")
    lines.append("| ID | 状态 | 标题 | 摘要 |")
    lines.append("|---|---|---|---|")
    for e in entries:
        lines.append("| %s | %s | %s | %s |" %
                     (e["id"], e["status"], e["title"], e["detail"].replace("|", "\\|")))
    lines.append("")
    lines.append("## 关键读数")
    for k in sorted(key.keys()):
        lines.append("- `%s`: `%s`" % (k, json.dumps(jsonable(key[k]), ensure_ascii=False, sort_keys=True)))
    lines.append("")

    (DATA / (STEM + ".json")).write_text(
        json.dumps({"stem": STEM, "source_sha256": sha, "entries": entries,
                    "guards": guards, "key_numbers": key},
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

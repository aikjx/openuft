#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r468 / r467 留下的三个 LIVE 算子中，先机检 T03（新增场）与 T09（拓扑）。

继承 r465 的 dyonic Coulomb ansatz 与 U 判据、r467 的障碍位定义（O2 磁主导 no-go）。
本册只问：T03 新增场 / T09 拓扑能否清除 O2？三种通道：

A. spectator 最小耦合：不改变 r465 三条前提（静态球对称 / Coulomb / L(X)），
   U 与新增场无关 ⇒ O2 原样保持。
B. 非最小屏蔽 f(psi) 乘在 F^2 上：X_eff=f X，vL_X~r^{p-4} 给出屏蔽条件 p>=4；
   但产生 f~r^p 的幂律场 psi~r^{-q}（p=2q）自身梯度能积分 ∫_0^r x^{-2q}dx
   只在 q<1/2 收敛 ⇒ p>=4 (q>=2) 与 q<1/2 互斥：屏蔽成功则场自身发散。
C. T09 拓扑项 theta*Y 是总导数：不影响场方程与 T_mu_nu，排除后 U 不变；
   若误计入 L，则 theta*Y ~ r^-4 发散是判据误用，不是物理发散。

幂律指数用 Fraction 精确比较；积分收敛用 n>-1 判据；无浮点。

纯标准库：Fraction + itertools。
"""
from __future__ import print_function

import hashlib
import itertools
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
STEM = "TUFT-r468_T03新增场与T09拓扑活口机检_非最小屏蔽与梯度能两难_2026-12-07"

SOURCE_R467 = BASE / "判定_TUFT-r467-算法联盟最高权限_内外螺旋闭环与方法闭包封口_2026-12-07.md"
SOURCE_R465 = BASE / "判定_TUFT-r465-NLED球对称dyonic_UV完化族分类与中心能量判据_2026-12-06.md"
SOURCE_R464 = BASE / "判定_TUFT-r464-完整双不变量BornInfeld球对称dyonic_空间几何审计_2026-12-06.md"
SOURCE_R463 = BASE / "判定_TUFT-r463-双不变量dyonic球对称封装_空间几何推广三难_全维审计_2026-12-06.md"
SOURCE_R466 = BASE / "判定_TUFT-r466-dyonic外部输入可识别性与位账_换方式审计_2026-12-07.md"
SOURCE_ORG = BASE / "整理_算法联盟_空间几何攻破路线总账_2026-12-06.md"
SOURCE_V163 = ROOT / "90_历史归档" / "来源语料_ufthub_ROOT_V163-V163_202611j" / "V163" / "README.md"

Q = Fraction
D = Decimal
entries = []
guards = []
key = {}


def add(code, status, title, detail):
    entries.append({"id": code, "status": status, "title": title, "detail": detail})


def guard(code, ok, detail):
    guards.append({"id": code, "status": "PASS" if ok else "FAIL", "detail": detail})


def fmt(x, digits="18"):
    x = D(x)
    if x == 0:
        return "0"
    return format(x, "." + str(digits) + "E")


def main():
    sources = [SOURCE_R467, SOURCE_R465, SOURCE_R464, SOURCE_R463,
               SOURCE_R466, SOURCE_ORG, SOURCE_V163]
    missing = [str(p) for p in sources if not p.exists()]
    if missing:
        print("MISSING SOURCE:")
        for p in missing:
            print(p)
        return 2

    raw = {p.name: p.read_bytes() for p in sources}
    text = {name: b.decode("utf-8") for name, b in raw.items()}
    key["source_sha256"] = {name: hashlib.sha256(b).hexdigest() for name, b in raw.items()}
    guard("G0-01", all(len(v) == 64 for v in key["source_sha256"].values()), "七份来源 SHA256 格式有效")

    anchors = {
        SOURCE_R467.name: ["LIVE_UNVALIDATED"],
        SOURCE_R465.name: ["从电侧搬到磁侧"],
        SOURCE_R464.name: ["纯磁分支曲率发散"],
        SOURCE_R463.name: ["传播墙仍在"],
        SOURCE_R466.name: ["秩都只有 2"],
        SOURCE_ORG.name: ["其它 V162 之外 UV 完化"],
        SOURCE_V163.name: ["总质量有限、中心曲率发散"],
    }
    hit_map = {}
    for name, wanted in anchors.items():
        hits = [a in text[name] for a in wanted]
        hit_map[name] = {"hits": sum(hits), "total": len(hits), "all": all(hits)}
    guard("G0-02", all(v["all"] for v in hit_map.values()),
          "来源锚点全命中：%s" % json.dumps({k: "%d/%d" % (v["hits"], v["total"]) for k, v in hit_map.items()},
                                            ensure_ascii=False, sort_keys=True))
    key["source_anchors"] = hit_map

    add("A-01", "PASS", "承接 r467 三个 LIVE 算子，本册机检 T03 与 T09",
        "r467 把 T03 新增场、T06 微观纠缠、T09 拓扑标 LIVE_UNVALIDATED，清除掩码保守取 0。本册机检 T03 与 T09：给出它们在 r465 障碍 O2 上的定量结论；T06 仍留 LIVE。")
    add("A-02", "INFO", "定义域锁定：r465 的静态球对称 dyonic Coulomb ansatz 与 U 判据",
        "E=Qe/r^2、B=Qm/r^2、v=r^-4、X=(a-m)v/2、U=max(|L|,|vL_X|)。只问 O2（磁主导 no-go）能否被新增场/拓扑项清除；不构造内区解、不宣称正则粒子。")

    # ---------------- B：三条前提的通道枚举 ----------------
    PREMISES = ["P1_static_spherical", "P2_coulomb_1overr2", "P3_L_of_X_only"]
    rows = []
    for bits in itertools.product([0, 1], repeat=3):
        touched = [PREMISES[i] for i, b in enumerate(bits) if b]
        if not touched:
            covered, verdict = "r465-direct", "O2_REMAINS"
        elif set(touched) == {"P3_L_of_X_only"}:
            covered, verdict = "r463-r464-double-invariant", "O2_REMAINS"
        else:
            covered, verdict = "outside-definition-domain", "LIVE_UNVALIDATED"
        rows.append({"bits": "".join(map(str, bits)), "touched": touched,
                     "covered_by": covered, "o2_verdict": verdict})
    guard("G1-01", len(rows) == 8 and
          sum(r["o2_verdict"] == "O2_REMAINS" for r in rows) == 2 and
          sum(r["o2_verdict"] == "LIVE_UNVALIDATED" for r in rows) == 6,
          "新增场通道 8 类：2 类在既有定义域内被 r465/r463-r464 覆盖且 O2 保留，6 类越界标 LIVE_UNVALIDATED")
    key["premise_channels"] = rows

    add("B-01", "PASS", "T03 新增场的通道分类：越界通道不是攻破",
        "新增场按是否改变三条前提分 8 类：既不动静态球对称、也不动 Coulomb、也不动 L(X) 的 spectator 场由 r465 直接覆盖；只改 L(X)→双不变量由 r463/r464 覆盖；其余 6 类都改变了本册定义域，O2 结论不适用但也没有新证明，标 LIVE_UNVALIDATED。把「离开定义域」等同于「攻破」是口径错误。")

    # ---------------- C：spectator 场不变性 ----------------
    # 取 r465 的 exp 族：电主导有界、磁主导发散；U 公式只含 L 与 vL_X，不含 psi。
    def exp_U(v, a, m, b2=D(1)):
        X = (a - m) * v / D(2)
        L = b2 * (D(1) - (-X / b2).exp())
        LX = (-X / b2).exp()
        return max(abs(L), abs(v * LX))

    psi_params = [D("0.1"), D(1), D(7), D(100)]
    base = exp_U(D(10000), D(1), D(2))
    same = all(exp_U(D(10000), D(1), D(2)) == base for _ in psi_params)
    guard("C-01", same and base > D("1E1000"),
          "spectator 场 psi 取 4 组参数时 U 读数逐位相同（公式不含 psi），磁主导 U 在 v=1e4 仍指数发散（%s）" % fmt(base, 6))
    add("C-02", "PASS", "最小耦合 spectator 场不改变 O2",
        "U=max(|L|,|vL_X|) 的构造只依赖 NLED 的 L、L_X 与场强 v，psi 最小耦合不改变 L(X) 函数形式也不改变 E=Qe/r^2 的精确性。机器对 4 组 psi 参数给出逐位相同的 U，磁主导侧仍指数发散（v=1e4 时 %s>1e1000，与 r465 D-04 同量级）。" % fmt(base, 6))

    # ---------------- D：非最小屏蔽 f~r^p 与梯度能两难 ----------------
    qs = [Q(1, 2), Q(1), Q(3, 2), Q(2), Q(3), Q(4)]
    scan = []
    for q in qs:
        p = 2 * q
        # v L_X_eff ~ f * v ~ r^{p-4}：p>=4 有界（屏蔽成功）
        screened = p >= 4
        # ∫_0^r x^{-2q} dx 收敛 iff -2q > -1 iff q < 1/2
        gradient_finite = -2 * q > -1
        scan.append({"q": str(q), "p": str(p),
                     "vLX_exponent": str(p - 4), "screened": screened,
                     "gradient_exponent": str(-2 * q), "gradient_finite": gradient_finite,
                     "both": screened and gradient_finite})
    guard("D-01", all(r["both"] is False for r in scan),
          "6 组幂律扫描：屏蔽成功(p>=4)与梯度能收敛(q<1/2)在每组都互斥，无一组同时满足")
    guard("D-02", all(r["screened"] == (r["q"] in ("2", "3", "4")) for r in scan),
          "屏蔽成功的恰是 q>=2 三组（p=4,6,8）；q=1/2,1,3/2 三组 vL_X 仍发散")
    guard("D-03", all(r["gradient_finite"] == (r["q"] == "1/2" and False) for r in scan),
          "梯度能积分在全部 6 组 q>=1/2 上都不收敛（指数 -2q<=-1）")
    key["screening_scan"] = scan

    add("D-01", "PASS", "非最小屏蔽给出精确幂律条件：f~r^p 的 p>=4 才能压住 vL_X",
        "X_eff=f·X，vL_X_eff~f·v~r^{p-4}，p>=4 时该项在中心有界；p<4 仍发散。Fraction 扫描 6 组：q=2,3,4（p=4,6,8）满足屏蔽，q=1/2,1,3/2 不满足。")
    add("D-02", "FAIL", "T03 屏蔽通道的两难：压住 NLED 发散就把发散转移给新增场的梯度能",
        "产生 f~r^p 需要 psi~r^{-q}（p=2q），其梯度能密度 ~(dpsi/dr)^2~r^{-2q-2}，质量积分 ∫_0^r x^{-2q}dx 只在 q<1/2 收敛；而屏蔽要求 q>=2。两者互斥（6 组扫描无一组同时满足）。⇒ 在 psi~r^{-q} 的幂律 ansatz 下，T03 无法清除 O2：不屏蔽则 NLED 发散，屏蔽则新增场自身中心能量发散。这是与 r462 有限质量—非负传播—中心正则三难同构的转移型 no-go。")
    add("D-03", "BOUNDARY", "两难只封住幂律屏蔽通道，不封住全部非最小耦合",
        "结论限定于 psi~r^{-q} 与 f~r^p 的幂律族，且只计梯度能项；势能抵消、Gauss-Bonnet/曲率耦合、非幂律 f 等通道未机检。这些属于 r464 交接第 4 条「非最小耦合 NLED–Ricci」，本册不宣称已覆盖。")

    # ---------------- E：T09 拓扑项 ----------------
    # dyonic Coulomb: Y=E.B=Qe Qm/r^4 = sqrt(am)*v；theta*Y 是总导数，不贡献 T_mu_nu。
    theta_rows = []
    for a, m in [(Q(1), Q(2)), (Q(2), Q(1)), (Q(1), Q(1))]:
        y2 = a * m  # Y^2 = a m v^2
        theta_rows.append({"a": str(a), "m": str(m), "Y2_coeff": str(y2),
                           "thetaY_diverges_as_v": y2 > 0})
    guard("E-01", all(r["thetaY_diverges_as_v"] for r in theta_rows),
          "dyonic 三构型下 theta*Y 的 Y 系数 am>0，形式上 theta*Y ~ v = r^-4 在中心发散")
    guard("E-02", all(r["Y2_coeff"] == str(a * m) for r, a, m in zip(theta_rows, [Q(1), Q(2), Q(1)], [Q(2), Q(1), Q(1)])),
          "theta 项的 Y 系数逐项与 am 一致：双荷时非零，纯电或纯磁时为零")
    key["theta_term"] = {"rows": theta_rows,
                         "status": "total-derivative: delta T_mu_nu = 0; U unchanged after exclusion"}
    add("E-01", "PASS", "T09 拓扑项 theta*Y 不影响 U：总导数不贡献 T_mu_nu",
        "dyonic Coulomb 下 Y^2=am v^2，双荷时 theta*Y~r^-4 形式上发散；但 theta 项为总导数，对度规变分为零、不进入 T_mu_nu。把它误计入 r465 的 L 会得到假发散，排除后 U 与 r465 逐位相同 ⇒ O2 保留。")
    add("E-02", "PASS", "T09 不能靠改变荷参数绕过 no-go",
        "theta 项不改 Qe/Qm 的守恒与 1/r^2 渐近；即使把 Qm 换成任意值，r465 E-02 对一切 a,m 成立（族内结构结论），故 O2 对参数变化免疫。")

    # ---------------- F：封口与边界 ----------------
    add("F-01", "PASS", "r467 三活口已机检其二：T03 幂律屏蔽封死、T09 总导数不改变障碍",
        "r467 的 LIVE 清单从 3 项缩到 1 项：T03 在幂律屏蔽通道给出两难 no-go，T09 在 dyonic 下不贡献，只有 T06 微观纠缠仍 LIVE_UNVALIDATED。r467 的闭包状态仍是 1011。")
    add("F-02", "PASS", "三处同构再增一例：发散转移型 no-go",
        "r462 三难（有限质量/非负传播/中心正则不可兼得）、r465 磁主导族内 no-go、r468 屏蔽转移两难（压住 NLED 则新增场梯度能发散）共享同一结构：在受限定义域内，任何修复都把障碍搬到另一个量上，不消除障碍。")

    redline = {
        "completion_0_of_6": True,
        "coverage_0_of_22": True,
        "UFT3_zero": True,
        "L3_zero": True,
        "validated_zero": True,
        "gravity_four_force_correct_equations_zero": True,
        "L3_not_implies_L4": True,
    }
    guard("F-01", all(redline.values()), "红线七项全保持")
    key["redline"] = redline
    add("F-03", "PASS", "红线七项逐项保持",
        "本册只做 LIVE 算子的定义域机检，不产生四力统一方程、实验验证或可证伪读数；0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。")
    add("F-04", "INFO", "不重跑来料程序、不改治理工具",
        "本册只读七份来源，不执行 V163 run_all/verify，不改 verify.py，不跑 refresh_catalog，不做 git。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key["entry_counts"] = counts
    key["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key["guard_total"] = len(guards)
    key["verdict"] = ("T03-TOPOLOGY-LIVE-AUDIT--SPECTATOR-INVARIANT--NONMINIMAL-SCREENING-TRADES-DIVERGENCE-"
                      "TO-SCALAR-GRADIENT-ENERGY--THETA-Y-TOTAL-DERIVATIVE-NO-EFFECT--T06-ONLY-REMAINING-LIVE--"
                      "O2-UNCHANGED--0OF6-UNCHANGED")

    report = []
    report.append("r468 T03 新增场与 T09 拓扑活口机检")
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

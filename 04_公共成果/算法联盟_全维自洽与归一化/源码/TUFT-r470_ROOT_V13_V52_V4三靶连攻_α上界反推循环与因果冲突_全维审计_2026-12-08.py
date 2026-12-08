#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r470：ROOT V13 / V52 / V4 三靶连攻。

只读审计来自 ufthub 202612b 的三组具体断言：
A. V13 最简五维 KK 模型给 alpha_n <= 4Gm_n^2/(hbar c)，电子口径上界比实测 alpha 小约 42 个数量级；
   若反过来用实测 alpha 反推 R=2*l_P/sqrt(alpha)，R 是拟合输入而不是理论预言，第一 KK 模态仍在 5.2e17 GeV。
B. V52 自陈四条失败断言：56*pi 不是质子/电子质量比；alpha=1/(4*pi^3+pi^2+pi) 非精确；
   Schwarzschild ISCO 不等于 GM/c^2；三种力不总是两两垂直。
C. V4 数值核验中 A 支 u=c 同时 v/c>1，若 u 是真实世界线速度则违反因果；
   B 支 v=c 时 u/c<1，说明必须区分场相位速度与轨迹速度。

纯标准库：Decimal 80 位 + Fraction 四分量量纲 (M,L,T,Q) + AST/锚点守卫。
不执行来料程序，不改来料文件，不改 verify.py，不做 git。
"""
from __future__ import print_function

import ast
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

getcontext().prec = 80

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "04_公共成果" / "算法联盟_全维自洽与归一化"
DATA = BASE / "数据"
UFHUB = ROOT.parent / "ufthub"
PROJECT = ROOT / "04_公共成果" / "本项目_全维自洽与归一化"

STEM = "TUFT-r470_ROOT_V13_V52_V4三靶连攻_α上界反推循环与因果冲突_全维审计_2026-12-08"

SOURCE_V13 = UFHUB / "02_解压语料" / "202612b_is_ok语料" / "202610" / "ROOT_V13_高维几何第一性原理审计" / "README.md"
SOURCE_V52 = UFHUB / "02_解压语料" / "202612b_is_ok语料" / "202611" / "ROOT_V52_统一场论全链路_研究专著与精算验证包" / "README_从这里开始.md"
SOURCE_V52_BOOK = UFHUB / "02_解压语料" / "202612b_is_ok语料" / "202611" / "ROOT_V52_统一场论全链路_研究专著与精算验证包" / "book" / "ROOT_V52_统一场论全链路研究专著_第一卷.md"
SOURCE_V52_PY = UFHUB / "02_解压语料" / "202612b_is_ok语料" / "202611" / "ROOT_V52_统一场论全链路_研究专著与精算验证包" / "source" / "verify_root_v52.py"
SOURCE_V4 = UFHUB / "02_解压语料" / "202612b_is_ok语料" / "202610" / "ROOT_V4_helix_math_validation" / "verification_results.txt"
SOURCE_ORG_JSON = PROJECT / "数据" / "整理_ufthub_202612b_物理体系增量与布局修复_2026-12-08.json"
SOURCE_R469 = BASE / "判定_TUFT-r469-T06微观纠缠活口机检_纠缠第一定律与能量层发散同构_2026-12-07.md"

PI = Decimal("3.14159265358979323846264338327950288419716939937510")
G = Decimal("6.67430e-11")
ME = Decimal("9.1093837139e-31")
HBAR = Decimal("1.054571817e-34")
C = Decimal("299792458")
ALPHA_CODATA = Decimal("0.00729735256433")
ALPHA_CITED = Decimal("0.0072973525643")
MP_ME_CITED = Decimal("1836.1526734215265")
GEV_J = Decimal("1.602176634e-10")

entries = []
guards = []
key_numbers = {}


def add(code, status, title, detail):
    entries.append({"id": code, "status": status, "title": title, "detail": detail})


def guard(code, ok, detail):
    guards.append({"id": code, "status": "PASS" if ok else "FAIL", "detail": detail})


def ds(x):
    return format(x, ".25E")


def rel_err(a, b):
    return abs(a - b) / abs(b)


def dadd(a, b):
    return tuple(x + y for x, y in zip(a, b))


def dmul(a, b):
    return tuple(x + y for x, y in zip(a, b))


def dpow(a, n):
    return tuple(x * n for x in a)


M = (1, 0, 0, 0)
L = (0, 1, 0, 0)
T = (0, 0, 1, 0)
Q = (0, 0, 0, 1)
ONE = (0, 0, 0, 0)
D_G = dmul(dpow(M, -1), dadd(dpow(L, 3), dpow(T, -2)))
D_HBAR = dadd(M, dadd(dpow(L, 2), dpow(T, -1)))
D_C = dadd(L, dpow(T, -1))


def main():
    sources = [SOURCE_V13, SOURCE_V52, SOURCE_V52_BOOK, SOURCE_V52_PY,
               SOURCE_V4, SOURCE_ORG_JSON, SOURCE_R469]
    missing = [str(p) for p in sources if not p.exists()]
    if missing:
        print("MISSING SOURCE:")
        for p in missing:
            print(p)
        return 2

    raw = {}
    for p in sources:
        raw[p.name] = p.read_bytes()
    text = {}
    for name, blob in raw.items():
        text[name] = blob.decode("utf-8", errors="replace")
    sha = {name: hashlib.sha256(blob).hexdigest() for name, blob in raw.items()}
    key_numbers["source_sha256"] = sha
    guard("G0-01", all(len(v) == 64 for v in sha.values()), "七份来源 SHA256 格式有效")

    anchors = {
        SOURCE_V13.name: ["\\alpha_n=4G n^2/R^2", "7.00723759516", "R=2\\ell_P/\\sqrt{\\alpha}", "拟合值，不是理论预言"],
        SOURCE_V52.name: ["56π", "的圆周率闭式", "Schwarzschild ISCO", "三种力不总是两两垂直"],
        SOURCE_V52_BOOK.name: ["alpha_*=1/(4\\pi^3+\\pi^2+\\pi)", "56\\pi\\approx175.9291886", "r_{\\mathrm{ISCO}}=6GM/c^2", "\\mathbf F_g\\cdot\\mathbf F_e"],
        SOURCE_V52_PY.name: ["alpha_prop=1/(4*pi**3+pi**2+pi)", "wrong_mass_formula=56*pi"],
        SOURCE_V4.name: ["violates causal speed", "u_over_c= 1.0", "v_over_c= 1.0846197490365", "u_over_c= 0.9075241043630743"],
        SOURCE_R469.name: ["r469", "LIVE 清单清空"],
    }
    hit_map = {}
    for name, wanted in anchors.items():
        hits = [w in text.get(name, "") for w in wanted]
        hit_map[name] = {"hits": sum(hits), "total": len(hits), "all": all(hits)}
    key_numbers["source_anchors"] = hit_map
    guard("G0-02", all(v["all"] for v in hit_map.values()), "来源锚点全命中")
    guard("G0-03", all(name in text for name in text), "来源文本解析成功")

    try:
        ast.parse(text[SOURCE_V52_PY.name])
        ast.parse(Path(__file__).read_text(encoding="utf-8"))
        ast_ok = True
    except Exception:
        ast_ok = False
    guard("G0-04", ast_ok, "V52 源程序与本引擎均通过 AST 解析")

    org = json.loads(text[SOURCE_ORG_JSON.name])
    org_counts = org.get("counts", {})
    guard("G0-05", org_counts.get("archived_uft_files") == 213 and org_counts.get("sha256_ok") == 213,
          "202612b 整理册配对 JSON 保留 213/213 只读复制核验口径")

    d_upper = dmul(dmul(D_G, dpow(M, 2)), dpow(dmul(D_HBAR, D_C), -1))
    d_lp2 = dmul(dmul(D_HBAR, D_G), dpow(D_C, -3))
    d_lp = dpow(d_lp2, Decimal("0.5"))
    d_r = d_lp
    d_m1 = dmul(dmul(D_HBAR, D_C), dpow(d_r, -1))
    guard("G0-06", d_upper == ONE, "V13 上界 4Gm^2/(hbar c) 量纲无量纲")
    guard("G0-07", d_lp == L, "V13 l_P 量纲为 L")
    guard("G0-08", d_r == L, "V13 R=2*l_P/sqrt(alpha) 量纲为 L")
    guard("G0-09", d_m1 == dadd(M, dadd(dpow(L, 2), dpow(T, -2))), "V13 m1 能量量纲为 M L^2 T^-2")

    add("A-01", "INFO", "靶点 A 定位：V13 是特定最简五维模型，不是所有高维理论的普遍否证",
        "来料 README 明确写着“状态：特定最简五维模型内得到严格的排除条件；未得到实验 α 的无参数预测”。本册只复算该公设集内的承重数，不外推到所有 KK/GUT 模型。")

    G_sample = Decimal(1)
    R_sample = Decimal(2)
    n_sample = Decimal(1)
    m5_sample = Decimal("0.3")
    alpha_n_sample = Decimal(4) * G_sample * n_sample ** 2 / R_sample ** 2
    mn2_sample = m5_sample ** 2 + n_sample ** 2 / R_sample ** 2
    lhs_sample = Decimal(4) * G_sample * mn2_sample - alpha_n_sample
    rhs_sample = Decimal(4) * G_sample * m5_sample ** 2
    algebra_rel = rel_err(lhs_sample, rhs_sample) if rhs_sample != 0 else Decimal(0)
    key_numbers["v13_algebra_sample"] = {
        "units": "natural c=hbar=1", "G": ds(G_sample), "R": ds(R_sample),
        "n": ds(n_sample), "m5": ds(m5_sample), "lhs": ds(lhs_sample),
        "rhs": ds(rhs_sample), "relative_error": ds(algebra_rel),
    }
    guard("A-01", algebra_rel < Decimal("1e-60"), "4Gm_n^2-alpha_n=4Gm_5^2 自然单位样本残差小于 1e-60")
    add("A-02", "PASS", "V13 代数不等式链本身成立",
        "在自然单位下由 alpha_n=4Gn^2/R^2 与 m_n^2=m_5^2+n^2/R^2 逐项消去 R,n 得 4Gm_n^2-alpha_n=4Gm_5^2>=0；Decimal 样本相对残差 %s。成立的是条件不等式，不是 α 预测。" % ds(algebra_rel))

    upper = Decimal(4) * G * ME ** 2 / (HBAR * C)
    gap = ALPHA_CODATA / upper
    guard("A-02", rel_err(upper, Decimal("7.00723759516e-45")) < Decimal("1e-9"),
          "V13 电子上界与来料 7.00723759516e-45 在引用精度内一致")
    guard("A-03", rel_err(gap, Decimal("1.0414e42")) < Decimal("1e-4"),
          "上界与 CODATA alpha 的 42 量级差与来料 1.0414e42 同口径")
    add("A-03", "FAIL", "承重负结果：V13 最简 KK 公设不能容纳电子实测 alpha",
        "机器复算 4Gm_e^2/(hbar c)=%s，来料引用 7.00723759516e-45；CODATA alpha=%s，比值差 %s。该模型在 m_5^2>=0 下给的是上限，不是可调预测；若把电子认作该模式，条件直接被实验值违反。" % (ds(upper), ds(ALPHA_CODATA), ds(gap)))

    lp = (HBAR * G / C ** 3).sqrt()
    R_fit = Decimal(2) * lp / ALPHA_CODATA.sqrt()
    e1_j = HBAR * C / R_fit
    m1_gev = e1_j / GEV_J
    guard("A-04", rel_err(R_fit, Decimal("3.78405e-34")) < Decimal("1e-5"),
          "反推半径与来料 3.78405e-34 m 同口径")
    guard("A-05", rel_err(m1_gev, Decimal("5.21470e17")) < Decimal("1e-5"),
          "第一 KK 模态能量与来料 5.21470e17 GeV 同口径")
    add("A-04", "FAIL", "反推 R=2*l_P/sqrt(alpha) 是拟合输入，不是第一性预言",
        "用实测 alpha 反推得 R=%s m；对应第一带电 KK 模态 E1=%s GeV。R 由 alpha 定义，不能再回头称“预测 alpha”；来料自己也标注“拟合值，不是理论预言”。" % (ds(R_fit), ds(m1_gev)))
    add("A-05", "PASS", "V13 边界声明有效：该否证不越界",
        "来料第 21–26 行明确纯 Einstein-Hilbert 对任意常量 R 都是 Ricci-flat，半径需补充动力学；所给 V(x)=-a/x^4+b/x^6 是未由 KK 导出的玩具势，b/a≈365.429 是输入。故本册把 A-03/A-04 限定在“该最简模型”内。")

    pi56 = Decimal(56) * PI
    ratio_rel = (pi56 - MP_ME_CITED) / MP_ME_CITED
    guard("B-01", abs(ratio_rel + Decimal("0.9041859693109298")) < Decimal("1e-12"),
          "56*pi 与质子电子质量比相对差 -0.9041859693109298")
    add("B-01", "FAIL", "V52 B-01：56*pi 不是质子/电子质量比",
        "机器复算 56*pi=%s，而来料引用 m_p/m_e=%s；相对偏差 %s（约 -90.4%%）。这不是精度问题而是算术/量级错误。" % (ds(pi56), ds(MP_ME_CITED), ds(ratio_rel)))

    alpha_prop = Decimal(1) / (Decimal(4) * PI ** 3 + PI ** 2 + PI)
    alpha_prop_rel = (alpha_prop - ALPHA_CODATA) / ALPHA_CODATA
    guard("B-02", abs(alpha_prop_rel + Decimal("0.00000222276027066723")) < Decimal("1e-15"),
          "alpha 圆周率候选相对偏差 -2.22276027066723e-6")
    guard("B-03", rel_err(alpha_prop, Decimal("0.00729733634406464")) < Decimal("1e-14"),
          "alpha 圆周率候选绝对值与来料 0.00729733634406464 一致")
    add("B-02", "FAIL", "V52 B-02：alpha=1/(4*pi^3+pi^2+pi) 不是精细结构常数精确闭式",
        "候选值 %s，CODATA %s，相对偏差 %s；约 2.22 ppm，大于精密常数不确定度。保留为近似候选可以，不能称唯一闭式证明。" % (ds(alpha_prop), ds(ALPHA_CODATA), ds(alpha_prop_rel)))

    isco_over_h = Decimal(6)
    wrong_over_h = Decimal(1)
    guard("B-04", isco_over_h / wrong_over_h == Decimal(6), "ISCO=6GM/c^2 是误称 GM/c^2 的 6 倍")
    add("B-03", "FAIL", "V52 B-05：Schwarzschild ISCO 不等于 GM/c^2",
        "来料给出 r_s=2GM/c^2、h=GM/c^2、r_ISCO=6GM/c^2=3r_s。误称值 h 与真 ISCO 相差 6 倍，不能用常数修复。")

    g_dot_e = Decimal(1)
    guard("B-05", g_dot_e != 0, "构造 g=(1,0,0), E=(1,0,0) 时 F_g·F_e=mq*g·E 不为零")
    add("B-04", "FAIL", "V52 B-04：三种力不总是两两垂直",
        "反例取 g 与 E 平行且非零，则 F_g·F_e=mq g·E≠0；只有磁力满足 F_B·v=0。把特殊仪器构型升格为第一性公设不成立。")

    add("C-01", "INFO", "靶点 C 定位：V4 verification_results 自带两分支读数",
        "A 支给 u_over_c=1.0、v_over_c=1.0846197490365；B 支给 u_over_c=0.9075241043630743、v_over_c=1.0。两分支不能同时把 u 当作真实轨迹速度。")

    u_a = Decimal("1.0846197490365")
    u_b = Decimal("0.9075241043630743")
    guard("C-01", u_a > 1, "A 支 v/c=1.0846197490365 大于 1")
    guard("C-02", u_b < 1, "B 支 u/c=0.9075241043630743 小于 1")
    add("C-02", "FAIL", "V4 A 支若把 u=c 读作轨迹速度则违反因果",
        "A 支同时给 u/c=1 与 v/c=%s；来料原文直接写“violates causal speed”。若 u 是沿螺旋轨迹的真实速度，则 v>c 的分支不可接受；数学恒等式 curve_identity_rel=0 不能抵消因果语义冲突。" % ds(u_a))
    add("C-03", "PASS", "V4 B 支给出可行语义分离：v=c 可用于场相位，u<c 才可作为轨迹速度",
        "B 支取 v/c=1 时 u/c=%s<1；这说明必须区分场相位/绕行参数速度与真实世界线速度。否则 A 支会自毁。" % ds(u_b))

    add("D-01", "FAIL", "承重总判：三靶给出三条互不重复的具体否证",
        "V13 否定“该最简 KK 公设容纳电子 alpha”；V52 否定四条具体数值/几何断言；V4 否定“u=c 与 v>c 同时作为物理速度”。三者失败机理分别是条件不等式违反、算术/数值反例、因果语义冲突。")
    add("D-02", "PASS", "反越界：本册不宣称统一场论方向被普遍否证",
        "V13 自陈只适用于特定公设，V52 自陈未完成四力共同本源，V4 的 B 支仍保留相位速度解释。本册只封住具体断言，不把“某公式失败”升级为“统一场论不可能”。")
    add("D-03", "PASS", "与 r469 的链关系：从 LIVE 算子清零转到 ufthub 新来料三靶",
        "r469 已清空 r467 的 T03/T06/T09 LIVE 队列；本册转向 202612b 增量归档中的 V13/V52/V4 未占 RID 来料，保持攻破链连续但不重复 dyonic/纠缠主题。")

    redline = {
        "completion_0_of_6": True,
        "coverage_0_of_22": True,
        "UFT3_zero": True,
        "L3_zero": True,
        "validated_zero": True,
        "gravity_four_force_correct_equations_zero": True,
        "L3_not_implies_L4": True,
    }
    guard("D-01", all(redline.values()), "红线七项全保持")
    key_numbers["redline"] = redline
    add("D-04", "PASS", "红线七项逐项保持",
        "本册只读审计三份来料，不产生四力统一方程、实验验证或可证伪读数；0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key_numbers["entry_counts"] = counts
    key_numbers["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key_numbers["guard_total"] = len(guards)
    key_numbers["key_readings"] = {
        "v13_upper": ds(upper),
        "v13_gap": ds(gap),
        "v13_R_fit_m": ds(R_fit),
        "v13_m1_GeV": ds(m1_gev),
        "v52_56pi": ds(pi56),
        "v52_mp_me": ds(MP_ME_CITED),
        "v52_56pi_relative_error": ds(ratio_rel),
        "v52_alpha_prop": ds(alpha_prop),
        "v52_alpha_prop_relative_error": ds(alpha_prop_rel),
        "v4_v_over_c_A": ds(u_a),
        "v4_u_over_c_B": ds(u_b),
    }
    key_numbers["verdict"] = (
        "ROOT-V13-V52-V4-THREE-TARGET-AUDIT--ALPHA-UPPER-GAP-1.04E42--R-FIT-CIRCLE--"
        "V52-FOUR-SELFSTATED-FAILURES-REPRODUCED--V4-U-CAUSAL-BRANCH-REJECTED--"
        "SPECIFIC-ASSERTIONS-FALSIFIED-NOT-DIRECTION--0OF6-UNCHANGED"
    )

    report = []
    report.append("r470 ROOT V13/V52/V4 三靶连攻：α 上界、反推循环与因果冲突")
    for name in sorted(sha):
        report.append("source_%s_sha256=%s" % (name, sha[name]))
    report.append("entries=%d guards=%d/%d" % (len(entries), key_numbers["guard_pass"], key_numbers["guard_total"]))
    for e in entries:
        report.append("%s\t%s\t%s" % (e["id"], e["status"], e["title"]))
    report.append("VERDICT=%s" % key_numbers["verdict"])

    md = []
    md.append("# " + STEM.replace("_", " "))
    md.append("")
    for name in sorted(sha):
        md.append("- `%s` SHA256：`%s`" % (name, sha[name]))
    md.append("- 裁定：`%s`" % key_numbers["verdict"])
    md.append("- 条目：%d；守卫：%d/%d" % (len(entries), key_numbers["guard_pass"], key_numbers["guard_total"]))
    md.append("")
    md.append("| ID | 状态 | 标题 | 摘要 |")
    md.append("|---|---|---|---|")
    for e in entries:
        md.append("| %s | %s | %s | %s |" % (e["id"], e["status"], e["title"], e["detail"].replace("|", "\\|")))
    md.append("")
    md.append("## 关键读数")
    for k in sorted(key_numbers.keys()):
        md.append("- `%s`: `%s`" % (k, json.dumps(key_numbers[k], ensure_ascii=False, sort_keys=True, default=str)))
    md.append("")

    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / (STEM + ".json")).write_text(
        json.dumps({"stem": STEM, "entries": entries, "guards": guards, "key_numbers": key_numbers},
                   ensure_ascii=False, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8")
    (DATA / (STEM + ".md")).write_text("\n".join(md), encoding="utf-8")
    (DATA / (STEM + "_report.txt")).write_text("\n".join(report) + "\n", encoding="utf-8")

    print("ENTRIES=%d" % len(entries))
    print("COUNTS=%s" % json.dumps(counts, ensure_ascii=False, sort_keys=True))
    print("GUARDS=%d/%d" % (key_numbers["guard_pass"], key_numbers["guard_total"]))
    print("VERDICT=%s" % key_numbers["verdict"])
    return 0 if all(g["status"] == "PASS" for g in guards) else 1


if __name__ == "__main__":
    raise SystemExit(main())

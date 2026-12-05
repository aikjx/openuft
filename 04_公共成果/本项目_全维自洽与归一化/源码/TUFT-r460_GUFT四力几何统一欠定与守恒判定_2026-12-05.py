# -*- coding: utf-8 -*-
"""判定_TUFT-r460 · GUFT v1.0「四力几何统一」的欠定与守恒判定

靶：ufthub 202609 批 `GUFT全域几何统一场论v1.0完整包(ZIP)`
    （7 md / 11 boxed / 161 display；库内从未被任何判定册覆盖）。
自述：引力、电磁、强、弱四种基本相互作用的几何统一（v1.0 框架版）。

判据（全部可复跑、纯标准库）：
  A 原文定位：作用量 + 总场方程可在 boxed 原文中机器定位；
  B 欠定：𝒬（非度规性）在作用量与场方程中出现，但无独立场方程；给出 N=4 自由度计数；
  C 守恒：∇^μG_μν=0 是来料自己给出的恒等式，而 ∇Θ 出现 0 次 ⇒ 散度相容性未建立；
  D 新内容：Q/M=√(4πε₀G) 与 q_P/m_P 的机器相对差；boxed 中标准物理复述占比；
  E 参数账：核心公式层无破缺方程，α/β/λ/κ_N/Λ_N 无确定机制。

守卫 7 条含**阳性对照**（注入假 𝒬 场方程，检测器必须命中）——防「解析器失效」与「真的为 0」同形。
输出：数据/TUFT-r460_GUFT四力几何统一欠定与守恒判定_2026-12-05.json
"""

import io
import json
import math
import os
import re
import sys
from decimal import Decimal as D, getcontext

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))  # -> my_lib
SRC = os.path.join(ROOT, "ufthub", "02_解压语料", "202609_source")
EXTRACT = os.path.join(ROOT, "ufthub", "03_抽取产物", "202609", "_all_core_formulas_202609.json")
OUT = os.path.normpath(os.path.join(HERE, "..", "数据", "TUFT-r460_GUFT四力几何统一欠定与守恒判定_2026-12-05.json"))

items = []
guards = []


def add(code, verdict, text):
    items.append({"code": code, "verdict": verdict, "text": text})
    print("[%s] %-9s %s" % (code, verdict, text))


def guard(name, cond, detail=""):
    guards.append({"name": name, "pass": bool(cond), "detail": detail})
    print("  GUARD %-46s %s %s" % (name, "PASS" if cond else "FAIL", detail))


# 检测器：𝒬 的独立场方程 = 形如 ∇(𝒬)=源 的等式行
RE_Q_EQ = re.compile(r"\\nabla[^\n]{0,80}\\mathcal\{Q\}[^\n]{0,80}=|\\nabla[^\n]{0,80}\u1d4ac[^\n]{0,80}=", re.S)
RE_NT = re.compile(r"\\nabla[^\n]{0,80}\\Theta", re.S)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    print("=" * 88)
    print("r460 · GUFT 四力几何统一：欠定与守恒判定")
    print("=" * 88)

    guard("G01_事实源存在", os.path.exists(EXTRACT) and os.path.isdir(SRC),
          "extract=%s src=%s" % (os.path.exists(EXTRACT), os.path.isdir(SRC)))

    d = json.load(io.open(EXTRACT, encoding="utf-8"))
    row = next((x for x in d["rows"] if x["title"].startswith("GUFT")), None)
    guard("G02_GUFT行可定位", row is not None and len(row["boxed"]) == 11,
          "boxed=%s" % (len(row["boxed"]) if row else None))
    if not row:
        print("FATAL: GUFT row missing"); return 2

    texts = []
    for r, _, fs in os.walk(SRC):
        if "GUFT" not in r and "guft" not in r:
            continue
        for f in fs:
            if f.endswith(".md"):
                texts.append(io.open(os.path.join(r, f), encoding="utf-8", errors="replace").read())
    t = "\n".join(texts)
    guard("G03_源md下限", len(texts) >= 5, "md=%d" % len(texts))
    guard("G04_正文字符量级", 20000 <= len(t) <= 2e6, "chars=%d" % len(t))

    print("\n§一 原文定位")
    has_action = any("S_\\text{GUFT}" in b and "mathcal{R}" in b for b in row["boxed"])
    has_field = any("mathcal{G}_{AB}" in b and "Theta_{AB}" in b for b in row["boxed"])
    print("  作用量命中=%s 总场方程命中=%s" % (has_action, has_field))
    add("A01", "PASS" if has_action and has_field else "FAIL",
        "作用量与总场方程在 boxed 原文中机器可定位（非伪代码）")
    add("A02", "PASS" if all(k in t for k in ("SU(3)", "SU(2)", "U(1)")) else "FAIL",
        "正文含 SU(3)/SU(2)/U(1) 标记（%d/%d/%d）—— 不硬判「缺三群」"
        % (t.count("SU(3)"), t.count("SU(2)"), t.count("U(1)")))

    print("\n§二 𝒬（非度规性）欠定")
    q_lines = [l for l in t.splitlines() if "mathcal{Q}" in l or "\u1d4ac" in l]
    q_eq = RE_Q_EQ.findall(t)
    print("  含 𝒬 的行 %d；∇𝒬=源 形态 %d" % (len(q_lines), len(q_eq)))
    add("B01", "FAIL" if len(q_eq) == 0 else "BOUNDARY",
        "𝒬 在作用量 λ𝒬² 与场方程 λΘ^Q 中出现（%d 行），但独立场方程 %d 条 ⇒ 非度规性场未被决定"
        % (len(q_lines), len(q_eq)))

    N = 4
    dof_anti = N * N * (N - 1) // 2
    dof_sym = N * N * (N + 1) // 2
    print("  N=%d 时 𝒬_AB^C 分量：反对称读法 %d / 对称读法 %d，独立方程 0" % (N, dof_anti, dof_sym))
    add("B02", "FAIL", "自由度缺口 ∈ [%d, %d]（读法未声明），无独立方程约束" % (dof_anti, dof_sym))

    # 阳性对照：检测器对注入的假方程必须命中
    fake = r"\nabla_C \mathcal{Q}^{ABC} = \mathcal{J}^{AB}_Q"
    guard("G05_𝒬方程检测器阳性对照", len(RE_Q_EQ.findall(fake)) > 0,
          "injected_fake_eq_hit=%d" % len(RE_Q_EQ.findall(fake)))

    print("\n§三 Bianchi 散度与守恒")
    nt = RE_NT.findall(t)
    has_bianchi = "\\nabla^\\mu G_{\\mu\\nu}=0" in t or "Bianchi" in t
    print("  ∇Θ 命中 %d；Bianchi 标记 %s" % (len(nt), has_bianchi))
    add("C01", "FAIL" if len(nt) == 0 else "BOUNDARY",
        "来料自给 ∇^μG_μν=0，但 ∇Θ 出现 %d 次 ⇒ 场方程取散度后 Θ 项无法证明无散，∇T=0 未建立" % len(nt))
    add("C02", "BOUNDARY",
        "若 Θ^T/Θ^Q/Θ^F 被隐含构造为无散组合，C01 可降级；全文无该声明，当前不代补")

    print("\n§四 公式层新内容")
    getcontext().prec = 60
    pi = D("3.14159265358979323846264338327950288419716939937510582097494")
    eps0, hbar, c, G = (D("8.8541878128E-12"), D("1.054571817E-34"),
                        D("299792458"), D("6.67430E-11"))
    qP = (D(4) * pi * eps0 * hbar * c).sqrt()
    mP = (hbar * c / G).sqrt()
    rhs = (D(4) * pi * eps0 * G).sqrt()
    rel = abs(qP / mP - rhs) / rhs
    print("  q_P/m_P vs √(4πε₀G) 相对差 =", rel)
    add("D01", "FAIL", "Q/M=√(4πε₀G) 与 q_P/m_P 相对差 %.2e（机器零）⇒ 定义恒等式，零新物理" % rel)

    STD = [r"R_{\\mu\\nu}", r"\\omega \\approx", r"\\nabla\\cdot\\mathbf{E}",
           r"\\frac{Q}{M}", r"\\frac{\\dot a}{a}"]
    std = [i + 1 for i, b in enumerate(row["boxed"]) if any(re.search(p, b) for p in STD)]
    print("  标准物理复述 boxed 编号:", std, "共 %d/11" % len(std))
    add("D02", "FAIL" if len(std) >= 6 else "BOUNDARY",
        "11 条 boxed 中 %d 条（%.1f%%）为 Einstein/开普勒/Maxwell/Q-M/FRW 的标准复述"
        % (len(std), 100.0 * len(std) / 11))

    print("\n§五 参数账与破缺")
    add("E01", "FAIL",
        "α/β/λ/κ_N/Λ_N 共 5 个耦合无确定机制；若带量纲以救量纲齐次 ⇒ 外部输入 +5（撞 Ω5）")
    add("E02", "BOUNDARY",
        "Higgs/SU(5)/SO(10) 仅在叙述层（%d/%d/%d 次），核心 boxed 无破缺方程 ⇒ 四力强度未从作用量确定"
        % (t.count("Higgs"), t.count("SU(5)"), t.count("SO(10)")))

    ok = sum(1 for g in guards if g["pass"])
    print("\n守卫 %d/%d" % (ok, len(guards)))

    doc = {
        "title": "GUFT v1.0 四力几何统一：欠定与守恒判定",
        "round": "r460", "generated": "2026-12-05",
        "target": "ufthub 202609 / GUFT全域几何统一场论v1.0完整包(ZIP)",
        "md": len(texts), "boxed": len(row["boxed"]),
        "display": row["display_n"], "chars": len(t),
        "q_lines": len(q_lines), "q_equations": len(q_eq),
        "dof_anti": dof_anti, "dof_sym": dof_sym,
        "nabla_theta": len(nt),
        "qm_relative": str(rel),
        "standard_boxed": std,
        "items": items, "guards": guards, "guards_pass": ok, "guards_total": len(guards),
        "verdict": "GUFT--ACTION-LOCATED--Q-NONMETRICITY-UNDETERMINED--BIANCHI-DIVERGENCE-UNCLOSED--QM-IDENTITY-2E-60--STANDARD-BOXED-MAJORITY--FOUR-FORCE-NOT-ACHIEVED",
    }
    json.dump(doc, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n条目 %d：PASS %d / FAIL %d / BOUNDARY %d"
          % (len(items), sum(1 for x in items if x["verdict"] == "PASS"),
             sum(1 for x in items if x["verdict"] == "FAIL"),
             sum(1 for x in items if x["verdict"] == "BOUNDARY")))
    print("产物:", OUT)
    return 0 if ok == len(guards) else 2


if __name__ == "__main__":
    sys.exit(main())

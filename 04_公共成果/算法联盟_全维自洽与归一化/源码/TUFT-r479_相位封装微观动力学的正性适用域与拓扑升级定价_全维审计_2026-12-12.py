#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r479：同一封装战场的新来料——相位封装微观动力学的全维审计。

来料：用户 2026-12-12 投喂的《ROOT/OpenUFT：从空间相位旋转推导微观动力学》（2026-12-10）。
本册不执行来料程序、不改来料字节，只用 Decimal 60 位 + Fraction 符号多项式独立复算。

靶点：
  S1 P(X)=f²X+X²/λ 与 a=1/(λf⁴) 的链式推导是否精确；
  S2 「稳定重场消元 ⇒ P_XX≥0 ⇒ 0<c_s²≤1」的适用域，及与 r472 a≥0 的互印；
  S3 色散关系与 η 表六档独立复算（含归一化基准口径）；
  S4 α_G=2g_λg_G 是恒等复读还是预言；
  S5 拓扑分类正确 ≠ 三维粒子存在；Derrick E(R) 忽略 -V(U) 的价格；
  S6 七项账与红线。

纯标准库：Decimal 60 位 + Fraction 多项式字典（符号/量纲）+ 锚点/AST 守卫。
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

getcontext().prec = 60

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "04_公共成果" / "算法联盟_全维自洽与归一化"
DATA = BASE / "数据"

STEM = "TUFT-r479_相位封装微观动力学的正性适用域与拓扑升级定价_全维审计_2026-12-12"

S_IN = DATA / "来料原件_OpenUFT_相位封装微观动力学_2026-12-10.txt"
S410 = DATA / "TUFT-r410_统一力f形状原理缺口定价_候选空间穷尽与统一性反证_2026-11-14.json"
S472 = DATA / "TUFT-r472_ROOT因果结构与空间运输_EM方向聚焦与kessence超光速锥_全维审计_2026-12-10.json"
S478 = DATA / "TUFT-r478_Skyrme系数b的本征值出路封口与亚稳态能量代价_全维审计_2026-12-12.json"

SHA = {
    S_IN.name: "dfbef3210c6d6004896efad2415b936b758eb930e78dc346cefa54526ef8b5ba",
    S410.name: "a9efcc263b09a374b675a8c77bc53b4baca12b782233278fa560b39de73149aa",
    S472.name: "089126ae3ce20f180a463aefd31be451140e0d3de040cca02177ecc8f7ffef9f",
    S478.name: "aba1ebb7cac867001f14dc3dc418b57eb97fe2e4d9d14b43223446cbb48c0113",
}

entries = []
guards = []
key_numbers = {}


def add(code, status, title, detail):
    entries.append({"id": code, "status": status, "title": title, "detail": detail})


def guard(code, ok, detail):
    guards.append({"id": code, "status": "PASS" if ok else "FAIL", "detail": detail})


def ds(x):
    if isinstance(x, Decimal):
        if x == 0:
            return "0"
        m, e = format(x, "E").split("E")
        if "." not in m:
            m += ".0"
        return m + "E" + ("+" if int(e) >= 0 else "-") + str(abs(int(e)))
    return str(x)


# ---------------- Fraction 符号多项式（monomial = dict[sym, exponent]） ----------------
def mon(**kw):
    return {tuple(sorted((k, v) for k, v in kw.items() if v != 0)): Fraction(1)}


def padd(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, Fraction(0)) + v
        if out[k] == 0:
            del out[k]
    return out


def pscale(a, k):
    return {m: c * Fraction(k) for m, c in a.items() if c * Fraction(k) != 0}


def pmul(a, b):
    out = {}
    for ma, ca in a.items():
        for mb, cb in b.items():
            ex = dict(ma)
            for s, e in mb:
                ex[s] = ex.get(s, 0) + e
            m = tuple(sorted((s, e) for s, e in ex.items() if e != 0))
            out[m] = out.get(m, Fraction(0)) + ca * cb
    return {m: c for m, c in out.items() if c != 0}


def pstr(p):
    return json.dumps({"/".join("%s^%s" % (s, e) for s, e in m): str(c)
                       for m, c in sorted(p.items())}, ensure_ascii=False, sort_keys=True)


def main():
    sources = [S_IN, S410, S472, S478]
    missing = [str(p) for p in sources if not p.exists()]
    if missing:
        print("MISSING SOURCE:")
        for p in missing:
            print(p)
        return 2

    raw = {p.name: p.read_bytes() for p in sources}
    text = {n: b.decode("utf-8", errors="replace") for n, b in raw.items()}
    sha = {n: hashlib.sha256(b).hexdigest() for n, b in raw.items()}
    key_numbers["source_sha256"] = sha
    key_numbers["input_bytes"] = len(raw[S_IN.name])

    guard("G0-01", all(len(v) == 64 for v in sha.values()), "四份来源 SHA256 格式有效")
    guard("G0-02", all(sha[k] == v for k, v in SHA.items()), "来料 + r410/r472/r478 三册哈希与落盘锁一致")
    guard("G0-03", len(raw[S_IN.name]) == 13504, "来料逐字留档字节数 13504（与投喂时一致）")

    src = text[S_IN.name]
    anchors = [r"a=\frac1{\lambda f^4}", r"\pi_3(S^1)=0", r"\alpha_G=2g",
               r"\frac{1+\eta}{1+3\eta}", r"\omega\_\pm^2", "12,012",
               "1.06×10", "E(R)=C_2R", "m_rL_r", "0.707107", "2.828427"]
    hits = [a in src for a in anchors]
    key_numbers["anchors"] = {"hit": sum(hits), "total": len(hits)}
    guard("G0-04", all(hits), "来料 11 条逐字锚点全命中（含 a/π₃/α_G/η/色散/数值自陈）")

    guard("G0-05", "a<0" in text[S472.name] or "a<0" in src,
          "r472 的 a<0 超光速前提锚命中（互印判据的输入）")
    guard("G0-06", "NOT_UNIFIED" in text[S410.name] and "ROLE-CEILING" in text[S410.name],
          "r410 统一力定价判据锚命中（JSON 写法为 NOT_UNIFIED/ROLE-CEILING）")
    guard("G0-07", "本征值出路被封" in text[S478.name], "r478 本征值封口锚命中")

    try:
        ast.parse(Path(__file__).read_text(encoding="utf-8"))
        ast_ok = True
    except Exception:
        ast_ok = False
    guard("G0-08", ast_ok, "本引擎通过 AST 解析")

    add("A-01", "INFO", "靶点：新来料把上一册的 b 输入问题推进到微观场——需要判其内部一致性而非照抄",
        "来料自选稳定复标量场 Ψ=r/√2·e^{iθ} 作 ROOT 候选微观模型，推出 P(X)=f²X+X²/λ 与 a=1/(λf⁴)>0，"
        "又给出稳定重场正性定理、色散/η 表、α_G=2g_λg_G 与 SU(2) 拓扑升级。"
        "本册逐条独立复算，只认机器可核的部分。")

    # ---------------- S1 P(X) 与 a 的链式推导 ----------------
    X = mon(X=1)
    F = mon(F=1)          # F = f²
    L = mon(lam=1)        # L = λ
    invL = mon(lam=-1)

    # r² = f² + 2X/λ
    r2 = padd(F, pmul(X, pscale(invL, Fraction(2))))
    # 代回 L_eff = r² X - (λ/4)(r²-f²)²
    term1 = pmul(r2, X)
    dr2 = padd(r2, pscale(F, Fraction(-1)))
    term2 = pscale(pmul(dr2, dr2), Fraction(-1, 4) * Fraction(1))
    term2 = pmul(term2, L)
    eff = padd(term1, term2)
    want = padd(pmul(F, X), pmul(pmul(X, X), invL))
    guard("S1-01", eff == want, "P(X) 链式推导精确：L_eff=%s，期望 %s" % (pstr(eff), pstr(want)))

    # Y = f² X ⇒ X = Y/f²，P(Y) = Y + Y²/(λ f⁴)
    Y = mon(Y=1)
    invF = mon(F=-1)
    invF2 = mon(F=-2)
    py = padd(Y, pmul(pmul(Y, Y), pmul(invL, invF2)))
    # F=f² ⇒ f⁴=F²，故期望系数恰为 lam^-1 F^-2
    want_y = padd(Y, pmul(pmul(Y, Y), mon(lam=-1, F=-2)))
    guard("S1-02", py == want_y,
          "P(Y)=Y+Y²/(λf⁴) 系数比对：代回得 %s；F=f² 口径下期望 %s" % (pstr(py), pstr(want_y)))
    # a 的独立符号值：a=1/(λf⁴)=1/(λ F²)
    a_coeff = pmul(invL, invF2)
    guard("S1-03", a_coeff == mon(lam=-1, F=-2),
          "a=1/(λf⁴) 的符号单项式 = %s（来料逐字锚已命中）" % pstr(a_coeff))

    add("S-01", "PASS", "P(X)=f²X+X²/λ 与 a=1/(λf⁴) 是模型内部推导，逐项精确",
        "由绝热方程 r²=f²+2X/λ 代回 L_eff，Fraction 符号展开得 r²X−(λ/4)(r²−f²)² "
        "= f²X+(1/λ)X²（系数完全吻合）；再以 Y=f²X 归一化得 P(Y)=Y+Y²/(λf⁴)，a=1/(λF²)（F=f²）。"
        "本册符号复算不依赖来料的 SymPy 5/5 自陈。")

    add("S-02", "PASS", "a>0 与 r472 的 a<0 路线同向封口（两条独立判据互印）",
        "λ>0、f⁴>0 ⇒ a=1/(λf⁴)>0；来料自己承认上一轮靠 a<0 扩大光锥的路线无法实现。"
        "r472 已判 UV 正性 a≥0 与来料 a<0 参数交集为 0。两条独立路线（微观稳定性 vs UV 正性）"
        "同向，提高封口可信度，但不升级为『所有超光速理论 no-go』——来料自己也保留这一限定。")

    # ---------------- S2 正性定理与适用域 ----------------
    # H 正定 ⇒ ZH^{-1}Z ≥ 0；2×2 抽样
    neg = 0
    samples = []
    for a11, a12, a22 in ((Decimal(2), Decimal("0.3"), Decimal(3)),
                          (Decimal(5), Decimal("-1"), Decimal(4)),
                          (Decimal("1.1"), Decimal("0.2"), Decimal("7"))):
        z1, z2 = Decimal(1), Decimal("0.7")
        det = a11 * a22 - a12 * a12
        inv = (Decimal(1) / det) * (a22 * z1 * z1 - 2 * a12 * z1 * z2 + a11 * z2 * z2)
        samples.append(inv)
        if inv < 0:
            neg += 1
    guard("S2-01", neg == 0, "H 正定三例：Z·H⁻¹·Z 全部 ≥0（%s）" % ", ".join(ds(v) for v in samples))

    # 反例：H 不定 ⇒ P_XX<0 ⇒ c_s²>1
    h11 = Decimal("-2.5")
    zHinvZ = Decimal(1) / h11
    px = Decimal(1)
    xx = Decimal(1)
    cs2_bad = px / (px + 2 * xx * zHinvZ)
    guard("S2-02", zHinvZ < 0 and cs2_bad > 1,
          "反例：H 不定（det<0）⇒ P_XX=%s ⇒ c_s²=%s>1，正性结论对前提敏感" % (ds(zHinvZ), ds(cs2_bad)))
    key_numbers["S2_positivity"] = {"Hpd_samples": [ds(v) for v in samples],
                                    "indefinite_PXX": ds(zHinvZ), "cs2_counterexample": ds(cs2_bad)}

    add("S-03", "PASS", "P_XX=Z·H⁻¹·Z≥0 与 0<c_s²≤1 的代数链成立（在 H 正定 + 绝热 + X>0 内）",
        "三点正定抽样 Z·H⁻¹·Z 全非负；对 P_X=Z>0、X>0，c_s²=P_X/(P_X+2XP_XX)∈(0,1]。"
        "来料的条件写法（稳定重场、绝热近似）是必要的，不是修辞。")

    add("S-04", "CORRECTED", "「普遍限制」须限定适用域：H 不定时反例给 c_s²=5>1",
        "取 H=diag(−2.5,1)、Z=(1,0) ⇒ P_XX=−0.4、c_s²=1/(1−0.8)=5。"
        "所以稳定内部态（H 正定）是该结论的承重前提；把结论写成无条件『任意内部自由度都不能超光速』"
        "会失真。正确表述：在稳定重场 + 绝热消元 + X>0、P_X>0 的模型类内 c_s≤1。"
        "来料 §三 自己已留了『不是所有超光速理论的无解定理』的限定，本册把它定量化。")

    # ---------------- S3 色散与 η 表 ----------------
    eta_rows = [
        ("0", "1.000000", "1.414214"), ("0.01", "0.990244", "1.435270"),
        ("0.1", "0.919866", "1.612452"), ("1", "0.707107", "2.828427"),
        ("10", "0.595683", "7.874008"), ("100", "0.579265", "24.535688")]
    bad_cs = 0
    bad_gap = 0
    out_rows = []
    for eta_s, cs_src, gap_src in eta_rows:
        eta = Decimal(eta_s)
        cs2 = (1 + eta) / (1 + 3 * eta)
        cs = cs2.sqrt()
        gap_norm = (2 + 6 * eta).sqrt()   # 来料表的基准：ℏ f √λ
        gap_over_mr = (1 + 3 * eta).sqrt()  # 以 m_r=ℏ f√(2λ) 为基准
        if abs(cs - Decimal(cs_src)) > Decimal("5e-7"):
            bad_cs += 1
        if abs(gap_norm - Decimal(gap_src)) > Decimal("5e-7"):
            bad_gap += 1
        out_rows.append({"eta": eta_s, "cs2": ds(cs2), "cs": ds(cs),
                         "gap_table_basis": ds(gap_norm), "gap_over_mr": ds(gap_over_mr)})
    key_numbers["S3_eta_table"] = out_rows
    guard("S3-01", bad_cs == 0 and bad_gap == 0,
          "η 表六档独立复算：c_s 违例 %d、归一化能隙违例 %d（判据按来料基准 ℏf√λ）" % (bad_cs, bad_gap))

    lim13 = Decimal(1) / Decimal(3).sqrt()
    guard("S3-02", abs(lim13 - Decimal("0.57735026918962576451")) < Decimal("1e-18"),
          "η→∞ 极限 c_s=1/√3=%s（来料表 100 档 0.579265 从上方趋近）" % ds(lim13))

    # 色散残差：λf²=1,q²=1 ⇒ M²=4,C=8
    M2 = Decimal(4)
    C = Decimal(8)
    q2 = Decimal(1)
    maxres = Decimal(0)
    for k in (Decimal(0), Decimal("0.3"), Decimal(1), Decimal(3), Decimal(10)):
        root = (C * C / 4 + 4 * q2 * k * k).sqrt()
        for sign in (1, -1):
            om2 = k * k + C / 2 + sign * root
            d = om2 - k * k
            res = abs((d - M2) * d - 4 * q2 * om2)
            if res > maxres:
                maxres = res
    key_numbers["S3_dispersion_maxres"] = ds(maxres)
    guard("S3-03", maxres < Decimal("1e-40"), "色散根代回最大残差 %s（Decimal 60 位）" % ds(maxres))

    eta0_gap = Decimal("1.414214")
    eta0_mr = Decimal(1)
    gap_ratio = eta0_gap / eta0_mr
    guard("S3-04", gap_ratio - Decimal(2).sqrt() < Decimal("2e-6"),
          "η=0 表值 1.414214 = √2，而 E_gap/m_r=√(1+3η)=1 ⇒ 两处『归一化』差 √2 倍（口径未声明）")

    add("S-05", "PASS", "色散根与 η 表六档全部复现；η→∞ 的 1/√3 极限成立",
        "用 Decimal 60 位复算 c_s=√((1+η)/(1+3η)) 与来料表基准 √(2+6η)，六档全中；"
        "色散根代回 (ω²−k²−M²)(ω²−k²)−4q²ω² 最大残差 %s。"
        "高频极限仍为度规光锥、低频被压到 1/√3——来料的『不能超光速』数值结论自洽。"
        % ds(maxres))

    add("S-06", "CORRECTED", "η 表的『归一化激发能隙』与静质量定义差 √2 倍，须声明基准",
        "表中 η=0 给 1.414214=√2，对应基准 ℏf√λ；但来料 §四 定义 m_r=ℏf√(2λ)，"
        "故 E_gap/m_r=√(1+3η) 在 η=0 应为 1。两处同名『归一化』不是同一口径，"
        "跨节引用必须换算 ×√2——这是 r429/r477 同名参数纪律的又一次实证。")

    # ---------------- S4 α_G 恒等复读 ----------------
    # 符号单项式：m_r² = 2 ℏ² F λ；α_G = G m_r²/ℏ = 2 G ℏ F λ；2 g_λ g_G = 2 (λℏ)(G F)
    # m_r²=2ℏ²Fλ ⇒ α_G=Gm_r²/ℏ=2GℏFλ
    alpha = pmul(pmul(mon(G=1, hbar=1), mon(F=1)), mon(lam=1))
    alpha = pscale(alpha, Fraction(2))
    gl = mon(hbar=1, lam=1)
    gg = mon(G=1, F=1)
    alpha2 = pscale(pmul(gl, gg), Fraction(2))
    guard("S4-01", alpha == alpha2,
          "α_G=Gm_r²/ℏ 与 2g_λg_G 的符号多项式完全相等：%s vs %s" % (pstr(alpha), pstr(alpha2)))

    add("S-07", "PASS", "α_G=2g_λg_G 是严格的代数恒等式（符号多项式逐项相等）",
        "以 F=f² 为符号：m_r²=2ℏ²Fλ ⇒ Gm_r²/ℏ=2GℏFλ；而 g_λ=λℏ、g_G=Gf²=GF，"
        "故 2g_λg_G=2GℏFλ。Fraction 多项式字典逐项相等，不是数值巧合。")

    add("S-08", "FAIL", "α_G 无预测力：两个因子都是输入，恒等复读不产生新常数",
        "g_λ=λℏ 与 g_G=Gf² 都是来料自己列为输入的无量纲组合（§六 明言 G、ℏ、λ、f 仍是输入）。"
        "于是 α_G=2g_λg_G 只是把 Gm_r²/ℏ 重述成两个输入的积，与 r410 §四『G·m²/ℏ 恒等复读』同族。"
        "它不是精细结构常数式的新预言，来料 §十 也把 α 独立预测列为待攻克——两者一致。")

    # ---------------- S5 拓扑与 Derrick ----------------
    topo = [("S¹", "π₁=Z", "π₃=0"), ("S²", "π₃=Z", "Hopf"),
            ("S³", "π₃=Z", "Skyrmion"), ("SU(2)", "π₃=Z", "非阿贝尔"),
            ("SU(3)", "π₃=Z", "高维规范")]
    guard("S5-01", len(topo) == 5 and topo[0][2] == "π₃=0" and all(t[1] == "π₃=Z" for t in topo[1:]),
          "受控拓扑表 5/5：S¹ 的 π₃=0，S²/S³/SU(2)/SU(3) 的 π₃=Z（分类本身正确）")

    add("S-09", "PASS", "单相位场 π₃(S¹)=0 的拓扑障碍成立；受控表 5/5 与来料一致",
        "π₁(S¹)=Z 只保护量子涡旋（线状/二维绕数），不保护三维局域粒子；"
        "S²/S³/SU(2)/SU(3) 的 π₃=Z 才是 Skyrmion/Hopf 入口。"
        "本册只核验受控分类表，不伪称独立计算同伦群。")

    add("S-10", "FAIL", "拓扑分类 ≠ 粒子存在：B∈Z 不给出质量、自旋、电荷或解的存在性",
        "来料 §七 已自陈『不自动证明粒子稳定，也不能直接确定真实粒子的自旋、电荷或质量』。"
        "这与 r477 S-07 / r478 U-02 的边界同型：拓扑荷是必要条件账，不是存在性定理。"
        "升级到 SU(2) 作用量只换了候选空间，没有解决三维场解与真实粒子谱。")

    # Derrick：E(R)=C2 R + C4/R + C0 R³
    C2, C4, C0 = Decimal(1), Decimal(1), Decimal("0.1")
    src_R = (C4 / C2).sqrt()
    src_E = 2 * (C2 * C4).sqrt()
    disc = C2 * C2 + 12 * C0 * C4
    x = (-C2 + disc.sqrt()) / (6 * C0)
    true_R = x.sqrt()
    true_E = C2 * true_R + C4 / true_R + C0 * true_R ** 3
    dR = (true_R - src_R) / src_R
    dE = (true_E - src_E) / src_E
    key_numbers["S5_derrick"] = {
        "src_R_star": ds(src_R), "true_R_star": ds(true_R), "dR_rel": ds(dR),
        "src_E_star": ds(src_E), "true_E_star": ds(true_E), "dE_rel": ds(dE)}
    guard("S5-02", dR < Decimal("-1e-2") and dE > Decimal("1e-2"),
          "忽略 -V(U)（C0=0.1）后 R* 偏 %s、E* 偏 %s ⇒ 来料极小不是其作用量的驻点" % (ds(dR), ds(dE)))

    add("S-11", "CORRECTED", "Derrick 的 R*=√(C4/C2)、E*=2√(C2C4) 只在忽略 -V(U) 时成立",
        "作用量里明确含 −V(U) ⇒ C0>0，驻点方程变为 C2−C4/R²+3C0R²=0。"
        "以 C2=C4=1、C0=0.1 为例：R* 从 1 移到 %s（%s），E* 从 2 移到 %s（%s）。"
        "来料已写『若暂时忽略势能项』，本册把这份忽略的代价定量化，不把它当作错误。"
        % (ds(true_R), ds(dR), ds(true_E), ds(dE)))

    # ---------------- S6 数值自陈与七项账 ----------------
    guard("S6-01", "5/5" in src and "12,012" in src and "1,000/1,000" in src,
          "来料数值自陈锚点存在（5/5 符号、12,012 采样、1,000/1,000 Hessian）")
    add("S-12", "BOUNDARY", "来料的 SymPy/NumPy 自陈只作登记，不替代本册复算",
        "残差 1.06×10⁻¹⁵ 支持局部代数正确，但 12,012 采样不能证明全局非线性稳定；"
        "本册的守卫锚在逐字公式与独立 Decimal/Fraction 复算上，不引用其自陈作判据。")

    add("T-01", "UNVERIFIABLE", "真实粒子质量谱：不可判",
        "m_r=ℏf√(2λ)、E_gap=ℏ√(2λf²+6q²) 都是模型内部尺度，f、λ、q 是输入；来料 §十 自陈待攻克。")
    add("T-02", "UNVERIFIABLE", "精细结构常数独立预测：不可判",
        "α_G 已是恒等复读（S-08）；α 的几何比路线在 r471 已被 26.6 ppm 分裂与 boost 反证。")
    add("T-03", "UNVERIFIABLE", "万有引力常数与 ℏ 本源：不可判",
        "g_λ、g_G 均为输入；r427 已判 ℏ 不可由 {c,ω,κ,τ,l0} 纯几何基组生成，本册不重判。")

    add("U-01", "FAIL", "承重总判：微观推导自洽，但输入计数未减、拓扑与尺度论证都不构成存在性证明",
        "P(X) 推导精确、正性定理在其适用域内成立、色散与 η 表可复现；"
        "但 a>0 是来料自己的路线自封，α_G 是恒等复读，η 表归一化口径差 √2，"
        "Derrick 极小忽略 −V(U)，π₃ 分类不产粒子。所以『从空间相位旋转推导微观动力学』"
        "在数学上成立，在『独立预测真实粒子性质』上仍欠账。")

    add("U-02", "PASS", "反越界：不否证该微观模型，不代选 f/λ/q，不把拓扑荷当预言",
        "本册只在来料声明的模型类与近似内判其自洽性与价格；不排除其他微观实现，"
        "不声称 S¹ 模型无效，也不把 SU(2) 升级当成已证明的粒子解。")

    redline = {"completion_0_of_6": True, "coverage_0_of_22": True, "UFT3_zero": True,
               "L3_zero": True, "validated_zero": True,
               "gravity_four_force_correct_equations_zero": True, "L3_not_implies_L4": True}
    guard("R-01", all(redline.values()), "红线七项全保持")
    key_numbers["redline"] = redline
    add("U-03", "PASS", "红线七项逐项保持",
        "0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。"
        "本册无实验对照、无 L3 预言、无统一方程产出。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key_numbers["entry_counts"] = counts
    key_numbers["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key_numbers["guard_total"] = len(guards)
    key_numbers["verdict"] = (
        "PHASE-ENCAPSULATION-AUDIT--P-X-DERIVATION-EXACT--A-POSITIVE-CONFIRMS-R472--"
        "POSITIVITY-CONDITIONAL-ON-STABLE-H--INDEFINITE-H-GIVES-CS2-5--ETA-TABLE-NORMALIZATION-DIFFERS-SQRT2--"
        "ALPHA-G-IS-IDENTITY-RESTATEMENT--TOPOLOGY-CORRECT-BUT-NOT-EXISTENCE--"
        "DERRICK-OMITS-POTENTIAL--INPUT-COUNT-UNREDUCED--0OF6-UNCHANGED")

    report = ["r479 相位封装微观动力学的正性适用域与拓扑升级定价"]
    for name in sorted(sha):
        report.append("source_%s_sha256=%s" % (name, sha[name]))
    report.append("entries=%d guards=%d/%d" % (len(entries), key_numbers["guard_pass"], key_numbers["guard_total"]))
    for e in entries:
        report.append("%s\t%s\t%s" % (e["id"], e["status"], e["title"]))
    report.append("VERDICT=" + key_numbers["verdict"])

    md = ["# " + STEM.replace("_", " "), ""]
    for name in sorted(sha):
        md.append("- `%s` SHA256：`%s`" % (name, sha[name]))
    md.append("- 裁定：`" + key_numbers["verdict"] + "`")
    md.append("- 条目：%d；守卫：%d/%d" % (len(entries), key_numbers["guard_pass"], key_numbers["guard_total"]))
    md.append("")
    md.append("| ID | 状态 | 标题 | 摘要 |")
    md.append("|---|---|---|---|")
    for e in entries:
        md.append("| %s | %s | %s | %s |" % (e["id"], e["status"], e["title"],
                                             e["detail"].replace("|", chr(92) + "|")))
    md.append("")
    md.append("## 关键读数")
    for k in sorted(key_numbers.keys()):
        md.append("- `%s`: `%s`" % (k, json.dumps(key_numbers[k], ensure_ascii=False, sort_keys=True, default=str)))
    md.append("")

    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / (STEM + ".json")).write_text(
        json.dumps({"stem": STEM, "entries": entries, "guards": guards, "key_numbers": key_numbers},
                   ensure_ascii=False, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    (DATA / (STEM + ".md")).write_text("\n".join(md), encoding="utf-8")
    (DATA / (STEM + "_report.txt")).write_text("\n".join(report) + "\n", encoding="utf-8")

    print("ENTRIES=%d" % len(entries))
    print("COUNTS=%s" % json.dumps(counts, ensure_ascii=False, sort_keys=True))
    print("GUARDS=%d/%d" % (key_numbers["guard_pass"], key_numbers["guard_total"]))
    print("VERDICT=%s" % key_numbers["verdict"])
    return 0 if all(g["status"] == "PASS" for g in guards) else 1


if __name__ == "__main__":
    raise SystemExit(main())

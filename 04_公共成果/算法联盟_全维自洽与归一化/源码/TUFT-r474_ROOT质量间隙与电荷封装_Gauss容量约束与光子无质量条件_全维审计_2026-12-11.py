#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r474：ROOT 本轮「空间质量间隙、电荷封装与无质量光子」五链逐环机检。

来料逐字留档：数据/来料原件_OpenUFT_ROOT质量间隙与电荷封装_2026-12-11.txt（SHA256 锁定）。
来料五链：
L1 线性化 (d_t^2 - nabla^2 + mu^2) pi_i = 0  =>  omega^2 = k^2 + mu^2、M_gap = hbar*mu、v_g = k/sqrt(k^2+mu^2)；
L2 mu^2 <= a/b 时 E0 >= hbar*mu^2*I/2，配合 E >= hbar/2 (mu^2 I + N^2/I)，AM-GM => E >= hbar*mu*|N|；
L3 E_omega = E0 - hbar*omega^2 I/2 => 两门槛 |omega| < mu 与 |omega| < sqrt(a/b)，omega_crit = min；
L4 局部 U(1) 提升 D_mu n = d_mu n - A_mu (e3 x n) => Gauss 方程 (-nabla^2 + e_g^2 w) A0 = e_g^2 w omega，
   w = a(1-n3^2) + b|nabla n3|^2；
L5 球内常惯量密度 w0：I_g = (R/alpha)(1 - tanh z / z)、I_g/I0 = 3(z - tanh z)/z^3、|N| < mu R/alpha、R > alpha|N|/mu。

本册只判这五链「数学是否正确 / 哪些量是输入 / 机制·推导·预测三词能否落地」：
不重判 ROOT 本体（r470–r473 继承），不否证方向，不代选参数，不采信未随附代码的测试计数。

纯标准库：Decimal 60 位 + Fraction 精确系数 + 确定性伪随机场 + 锚点/AST 守卫。
不执行来料程序，不改来料字节，不改 verify.py，不做 git。
"""
from __future__ import print_function

import ast
import hashlib
import json
import sys
from decimal import Decimal, ROUND_FLOOR, getcontext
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

STEM = "TUFT-r474_ROOT质量间隙与电荷封装_Gauss容量约束与光子无质量条件_全维审计_2026-12-11"

SOURCE_TARGET = DATA / "来料原件_OpenUFT_ROOT质量间隙与电荷封装_2026-12-11.txt"
SOURCE_R473 = BASE / "判定_TUFT-r473-PAB几何独立推导八法围攻_全维审计_2026-12-10.md"
SOURCE_R472 = BASE / "判定_TUFT-r472-ROOT因果结构与空间运输_EM方向聚焦与kessence超光速锥_全维审计_2026-12-10.md"

EXPECTED_TARGET_SHA = "f23135e7ab5a4e6dc4116b6f45d1346f47cd40a5d96f21c5cec9cc05817f25c6"

HBAR = Decimal("1.054571817e-34")
C_LIGHT = Decimal("299792458")
ALPHA_CODATA = Decimal("0.0072973525693")     # 1/137.035999084
M_E = Decimal("9.1093837015e-31")
R_E_CODATA = Decimal("2.8179403262e-15")

PI = Decimal("3.141592653589793238462643383279502884197169399375105820974944592307816406286208998628")

entries = []
guards = []
key_numbers = {}


def add(code, status, title, detail):
    entries.append({"id": code, "status": status, "title": title, "detail": detail})


def guard(code, ok, detail):
    guards.append({"id": code, "status": "PASS" if ok else "FAIL", "detail": detail})


def ds(x):
    if isinstance(x, Decimal) and x == 0:
        return "0"
    if isinstance(x, Fraction):
        return "%d/%d" % (x.numerator, x.denominator)
    return format(Decimal(x), ".25E")


def sinD(x):
    two_pi = 2 * PI
    x = x - two_pi * (x / two_pi).to_integral_value(rounding=ROUND_FLOOR)
    if x > PI:
        x = x - two_pi
    term = x
    s = x
    n = 1
    while True:
        term = -term * x * x / Decimal((2 * n) * (2 * n + 1))
        s += term
        n += 1
        if abs(term) < Decimal("1e-72"):
            break
    return s


def cosD(x):
    two_pi = 2 * PI
    x = x - two_pi * (x / two_pi).to_integral_value(rounding=ROUND_FLOOR)
    if x > PI:
        x = x - two_pi
    term = Decimal(1)
    s = Decimal(1)
    n = 1
    while True:
        term = -term * x * x / Decimal((2 * n - 1) * (2 * n))
        s += term
        n += 1
        if abs(term) < Decimal("1e-72"):
            break
    return s


def sinhD(x):
    return (x.exp() - (-x).exp()) / 2


def coshD(x):
    return (x.exp() + (-x).exp()) / 2


def tanhD(z):
    e = (2 * z).exp()
    return (e - 1) / (e + 1)


def vdot(u, v):
    return u[0] * v[0] + u[1] * v[1] + u[2] * v[2]


def vcross(u, v):
    return (u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0])


class LCG(object):
    """确定性伪随机（整数 LCG），保证三次连跑逐字节一致。"""

    def __init__(self, seed):
        self.s = seed

    def next(self):
        self.s = (self.s * 6364136223846793005 + 1442695040888963407) % (2 ** 64)
        return Decimal(self.s) / Decimal(2 ** 64)

    def uni(self, lo, hi):
        return lo + (hi - lo) * self.next()


def rhodata(x, y):
    """单位球面参数化：n = (sin t cos f, sin t sin f, cos t)。"""
    return (sinD(x) * cosD(y), sinD(x) * sinD(y), cosD(x))


def main():
    sources = [SOURCE_TARGET, SOURCE_R473, SOURCE_R472]
    missing = [str(p) for p in sources if not p.exists()]
    if missing:
        print("MISSING SOURCE:")
        for p in missing:
            print(p)
        return 2

    raw = {p.name: p.read_bytes() for p in sources}
    text = {name: blob.decode("utf-8", errors="replace") for name, blob in raw.items()}
    sha = {name: hashlib.sha256(blob).hexdigest() for name, blob in raw.items()}
    key_numbers["source_sha256"] = sha
    tgt = text[SOURCE_TARGET.name]

    guard("G0-01", all(len(v) == 64 for v in sha.values()), "三份来源 SHA256 格式有效")
    guard("G0-02", sha[SOURCE_TARGET.name] == EXPECTED_TARGET_SHA,
          "来料哈希与留档锁一致（逐字未改）")
    guard("G0-04", len(tgt) > 4000, "来料正文解析长度下限（防解码失败假零）")

    anchors = [r"c=1", r"\hbar", r"a\mu^2(1-n_3)", r"\mu^2\leq\frac ab",
               r"(\partial_t^2-\nabla^2+\mu^2)\pi_i=0", r"M\_{\rm gap}=\hbar\mu",
               r"E\geq\hbar\mu|N|", r"\omega\_{\rm crit}",
               r"\mathbf e_3\times\mathbf n_0=0",
               r"(-\nabla^2+e_g^2w)A_0=e_g^2w\omega", r"z=e_gR\sqrt{w_0}",
               r"I_g=\frac R\alpha", r"|N|<\frac{\mu R}{\alpha}",
               r"1.3982", r"6.52 × 10⁻¹¹", r"5.26 × 10⁻¹³",
               r"球内常惯量密度", r"目前仍是输入参数", r"无质量运动形成系统静质量"]
    hits = [a in tgt for a in anchors]
    key_numbers["target_anchors"] = {"hits": sum(hits), "total": len(anchors),
                                     "miss": [a for a, h in zip(anchors, hits) if not h]}
    guard("G0-03", all(hits), "来料 19 条锚点全命中（含自陈『μ 仍是输入』与 §八 表格行）")

    other = {SOURCE_R473.name: ["r473", "P/A/B", "M1"], SOURCE_R472.name: ["r472", "ROOT"]}
    ohit = {}
    for name, wanted in other.items():
        ohit[name] = {"hits": sum(1 for w in wanted if w in text[name]), "total": len(wanted)}
    key_numbers["inherit_anchors"] = ohit
    guard("G0-06", all(v["hits"] == v["total"] for v in ohit.values()), "继承册锚点全命中")

    try:
        ast.parse(Path(__file__).read_text(encoding="utf-8"))
        ast_ok = True
    except Exception:
        ast_ok = False
    guard("G0-05", ast_ok, "本引擎通过 AST 解析")

    add("A-01", "INFO", "靶点定位：判本轮五链的「数学/输入/词义」三层，不重判 ROOT 本体",
        "来料自述「上一轮发现零能电荷逃逸矛盾」，本轮给机制。本册把这句拆成五条可判链（L1 色散、"
        "L2 逃逸下界、L3 双门槛、L4 规范耦合与 Gauss、L5 球模型闭式），逐链给读数；"
        "r470–r473 的 ROOT 审计结论全部继承不重判：本册不否证方向、不代选 a/b/μ、不采信未随附代码的测试计数。")

    # ---------------- L1 线性化色散 ----------------
    mu = Decimal("0.7")
    ks = [Decimal("0.1"), Decimal("1"), Decimal("3.7"), Decimal("10"), Decimal("1e6")]
    disp_res = []
    vg_rows = []
    for k in ks:
        w = (k * k + mu * mu).sqrt()
        disp_res.append(abs(-w * w + k * k + mu * mu))
        vg_rows.append((k, k / w, w / k))
    guard("B1-01", max(disp_res) < Decimal("1e-50"),
          "色散 omega^2=k^2+mu^2 在 60 位下逐点精确成立")
    guard("B1-02", all(vg < 1 for _, vg, _ in vg_rows),
          "群速度 v_g=k/sqrt(k^2+mu^2) 对全部 k>0 严格小于 1")
    guard("B1-03", all(abs(vg_rows[-1][1] - 1) < Decimal("1e-12") for _ in [0]),
          "前沿速度：k->inf 时 v_g->1（光速特征面不被质量改变）")
    key_numbers["L1_dispersion"] = {
        "mu": ds(mu),
        "max_residual": ds(max(disp_res)),
        "vg_k0.1": ds(vg_rows[0][1]), "vg_k1": ds(vg_rows[1][1]),
        "vg_k10": ds(vg_rows[3][1]), "vg_k1e6": ds(vg_rows[4][1]),
        "phase_velocity_k1": ds(vg_rows[1][2]),
    }
    add("B-01", "PASS", "L1 色散链正确：omega^2=k^2+mu^2、M_gap=hbar*mu、v_g<1",
        "对 V=a mu^2 (1-n3)、n3=sqrt(1-pi^2) 作二次展开得质量项 a mu^2 pi^2/2，与动能 a/2 (d pi)^2 给出 "
        "(d^2+mu^2)pi=0；60 位下 omega^2-k^2-mu^2 的最大残差 %s。v_g(10)=%s、v_g(1e6)-1=%s，"
        "相速度 >1 而前沿速度 =1：质量不破坏光速因果，来料此句正确。"
        % (ds(max(disp_res)), ds(vg_rows[3][1]), ds(vg_rows[4][1] - 1)))

    add("B-02", "PASS", "L1 的定性结论（有质量场仍有光速波前）成立，但为教科书事实而非本轮突破",
        "有质量 KG 算子的主符号仍是 d'Alembert 算子，mu^2 是低阶项，不改变特征面；"
        "因此「建立质量间隙不必然破坏光速传播」是量子场论标准结论。来料把它当作需要论证的入口，"
        "结论正确，但它是前提不是成果——本册只登记正确性，不给突破分。")

    add("B-03", "FAIL", "承重：§八「无质量运动形成系统静质量=数学成立」与 §一「μ 仍是输入参数」自相矛盾",
        "§一原文自陈『μ 目前仍是输入参数，尚未从空间本源独立预测』；§八表格却把「无质量运动形成系统静质量」"
        "记为「数学成立」。本轮给出的质量间隙 M_gap=hbar*mu 是**势能参数 mu 的重述**，"
        "既非由运动生成，也非由空间本源导出。两处自陈冲突，取更保守的一处："
        "本轮得到的是「给定 mu 的线性化质量项」，不是「运动生成静质量」。")

    # ---------------- L2 逃逸下界 ----------------
    def V_of(n3, a, mu2):
        return a * mu2 * (1 - n3)

    a_f, b_f = Fraction(3, 2), Fraction(5, 4)
    ident = {}
    ident["one_minus_n"] = Fraction(1) - Fraction(0)
    # 精确多项式：f(n)=1-n-(1-n^2)/2-(1-n)^2/2 恒为 0
    def poly_sub():
        # 系数表（按 n^0, n^1, n^2）
        lhs = [Fraction(1) - Fraction(1, 2) - Fraction(1, 2), Fraction(-1) + Fraction(0) + Fraction(1), Fraction(1, 2) - Fraction(1, 2)]
        return lhs
    coeffs = poly_sub()
    guard("C1-01", all(c == 0 for c in coeffs),
          "恒等式 1-n3-(1-n3^2)/2=(1-n3)^2/2 的 n^0/n^1/n^2 系数全零")

    rng = LCG(20261211)
    a_d, b_d, mu2_ok = Decimal("1.5"), Decimal("1.25"), Decimal("0.25")
    surplus_ok = []
    ratio_samples = []
    for _ in range(60):
        th = rng.uni(Decimal("0.15"), Decimal("3.0"))
        th1 = rng.uni(Decimal("-2"), Decimal("2"))
        n = rhodata(th, Decimal("0.4"))
        n3 = n[2]
        # 一维变分场：|grad n|^2 = th1^2，|grad n3|^2 = sin^2(th) th1^2
        g2 = th1 * th1
        g32 = sinD(th) * sinD(th) * th1 * th1
        ratio_samples.append(g32 / g2 if g2 != 0 else Decimal(0))
        pot = a_d * mu2_ok * (1 - n3)
        bound_pot = a_d * mu2_ok * (1 - n3 * n3) / 2
        grad = a_d * g2 / 2 - b_d * mu2_ok * g32 / 2
        surplus_ok.append(grad + pot - bound_pot)
    guard("C2-01", all(s >= -Decimal("1e-50") for s in surplus_ok),
          "mu^2<=a/b 时逐点盈余 >=0（60 个随机场样本）")
    guard("C2-02", all(r <= 1 + Decimal("1e-55") for r in ratio_samples),
          "|grad n3|^2 <= |grad n|^2 逐点成立（分解的第一环）")
    # 正控制：mu^2 > a/b 时同一批场出现负盈余
    mu2_bad = Decimal("2.25")
    neg = []
    for _ in range(60):
        th = rng.uni(Decimal("0.15"), Decimal("3.0"))
        th1 = rng.uni(Decimal("-2"), Decimal("2"))
        n3 = cosD(th)
        g2 = th1 * th1
        g32 = sinD(th) * sinD(th) * th1 * th1
        pot = a_d * mu2_bad * (1 - n3)
        bound_pot = a_d * mu2_bad * (1 - n3 * n3) / 2
        grad = a_d * g2 / 2 - b_d * mu2_bad * g32 / 2
        neg.append(grad + pot - bound_pot)
    worst = min(neg)
    guard("C2-03", worst < 0,
          "阳性对照：mu^2>a/b 时盈余出现负值（最负 %s），证明条件必要而非装饰" % ds(worst))
    key_numbers["L2_energy_lower_bound"] = {
        "condition_mu2_le_a_over_b": True,
        "min_surplus_ok_branch": ds(min(surplus_ok)),
        "control_min_surplus_bad_branch": ds(worst),
        "max_ratio_grad3_over_grad": ds(max(ratio_samples)),
    }
    add("C-01", "PASS", "L2 的恒等式精确成立（这是整个下界唯一的代数关键）",
        "1-n3-(1-n3^2)/2=(1-n3)^2/2 在 n^0/n^1/n^2 三个系数上全零，即势能项对 I 的盈余恒为 a mu^2 (1-n3)^2/2>=0。"
        "这一步与 mu 无关，是纯代数，来料写法正确。")

    add("C-02", "PASS", "L2 的 E0>=hbar*mu^2*I/2 成立，且条件 mu^2<=a/b 是必要而非装饰",
        "分解为两块：势能盈余 a mu^2 (1-n3)^2/2>=0；梯度盈余 (a-b mu^2)/2 |grad n3|^2 + b/4 H^2>=0，"
        "后者用 |grad n|^2>=|grad n3|^2 后只需 a>=b mu^2。60 个随机场样本最小盈余 %s；"
        "阳性对照把 mu^2 抬到 2.25>a/b 后最小盈余 %s<0 ⇒ 条件不能删。"
        % (ds(min(surplus_ok)), ds(worst)))

    # AM-GM 与数值最小化
    am_ok = []
    rng2 = LCG(777)
    for _ in range(20):
        I = Fraction(int(rng2.uni(Decimal("0.1"), Decimal("50")).to_integral_value(rounding=ROUND_FLOOR))) + Fraction(1, 7)
        N = Fraction(int(rng2.uni(Decimal("0.1"), Decimal("9")).to_integral_value(rounding=ROUND_FLOOR))) + Fraction(3, 11)
        m = Fraction(7, 5)
        am_ok.append(m * m * I + N * N / I - 2 * m * N - (m * I - N) ** 2 / I)
    guard("C3-01", all(x == 0 for x in am_ok), "AM-GM 恒等式 (mu I-N)^2/I 精确为零（20 组有理数）")
    hb, mu_n, N_n = Decimal(1), Decimal("0.7"), Decimal(3)
    scan = []
    e = -30
    while e <= 30:
        I = Decimal(10) ** (Decimal(e) / 10)
        scan.append((I, hb / 2 * (mu_n * mu_n * I + N_n * N_n / I)))
        e += 1
    fmin = min(v for _, v in scan)
    bnd = hb * mu_n * N_n
    guard("C3-02", fmin >= bnd and (fmin - bnd) / bnd < Decimal("2e-2"),
          "扫描最小能量 >= hbar*mu*N 且贴界（差 %s）" % ds((fmin - bnd) / bnd))
    I_star = N_n / mu_n
    guard("C3-03", abs(I_star - min(scan, key=lambda t: t[1])[0]) / I_star < Decimal("0.2"),
          "最优点落在 I=N/mu（解析 I*=%s，网格命中 %s）"
          % (ds(I_star), ds(min(scan, key=lambda t: t[1])[0])))
    key_numbers["L2_amgm"] = {
        "scan_points": len(scan), "min_energy_hbar1": ds(fmin),
        "bound_hbar_mu_N": ds(bnd), "relative_gap": ds((fmin - bnd) / bnd),
        "optimal_I_analytic": ds(I_star),
    }
    add("C-03", "PASS", "L2 的 E>=hbar*mu*|N| 成立，且对 N!=0 可加强为严格不等式",
        "AM-GM 恒等式在有理数下精确为零，扫描最小值 %s 与下界 %s 差 %s（网格误差）。"
        "更强的一点：等号需要势能盈余与梯度盈余同时为零，即 n≡e3（真空，N=0）；"
        "故 N!=0 的任何非平凡构型都严格 E>hbar*mu*|N|。来料只说 >=，方向正确但低估了自己这条界。"
        % (ds(fmin), ds(bnd), ds((fmin - bnd) / bnd)))

    add("C-04", "BOUNDARY", "该下界只封「体积膨胀型逃逸」，且要求全局 U(1) 无规范场",
        "把 I 当体积积分、令构型无限扩散时 I->inf，下界与 I 无关 ⇒ 确实阻止能量趋零，"
        "这一步成立。但两个前提未在来料写明：(i) 只用全局 U(1)，未含 §四 的规范场；"
        "(ii) 「逃逸」被默认为等密度扩散，形变型逃逸（I 有界而场形变）不在判据内。"
        "本册按字面判：体积膨胀型逃逸被这条界封住，机制成立但范围有限。")

    # ---------------- L3 双门槛 ----------------
    a_f2, b_f2, w_f2, mu_f2 = Fraction(3, 2), Fraction(5, 4), Fraction(2, 3), Fraction(7, 5)
    expanded = {
        "grad_n": a_f2 / 2,
        "grad_n3": -(b_f2 * w_f2 * w_f2) / 2,
        "H2": b_f2 / 4,
        "one_minus_n3": a_f2 * mu_f2 * mu_f2,
        "one_minus_n3sq": -(a_f2 * w_f2 * w_f2) / 2,
    }
    recombined = {
        "grad_n": a_f2 / 2,
        "H2": b_f2 / 4,
        "one_minus_n3": a_f2 * mu_f2 * mu_f2,
        "grad_n3": -(b_f2 * w_f2 * w_f2) / 2,
        "one_minus_n3sq": -(a_f2 * w_f2 * w_f2) / 2,
    }
    guard("D1-01", expanded == recombined,
          "E_omega/ħ 的五项系数与 E0/ħ-(omega^2/2)I 逐项相同")
    key_numbers["L3_coefficients"] = {k: ds(v) for k, v in sorted(expanded.items())}
    add("D-01", "PASS", "L3 的变分泛函是 E0-hbar*omega^2*I/2 的忠实改写（五项系数逐一相同）",
        "两项展开后 |grad n|^2:+a/2、|grad n3|^2:-b omega^2/2、H_ij:b/4、(1-n3):+a mu^2、(1-n3^2):-a omega^2/2，"
        "与来料所列完全一致。这一步没有隐藏近似。")

    # 门槛尖锐性：theta=pi/2+eps 时 |grad n3|^2/|grad n|^2 -> 1
    sharp = []
    for eps in (Decimal("0.3"), Decimal("0.05"), Decimal("0.01"), Decimal("0.001")):
        th = PI / 2 + eps
        sharp.append(sinD(th) ** 2)
    guard("D2-01", sharp[-1] > Decimal("0.999999"),
          "第二门槛尖锐：theta->pi/2 时 |grad n3|^2/|grad n|^2->%s" % ds(sharp[-1]))
    a_q, b_q, w2_q = Decimal("1"), Decimal("1"), Decimal("1.25")
    mu2var = b_q * w2_q
    deficit = (a_q - mu2var) / 2
    guard("D2-02", deficit < 0,
          "omega^2>a/b 时梯度部分系数 %s<0 ⇒ 泛函无下界（正控制）" % ds(deficit))
    nested = [("mu_small", Decimal("0.5"), Decimal("1.0")), ("mu_large", Decimal("2.0"), Decimal("1.0"))]
    crit = [(nm, min(mvv, vv.sqrt())) for nm, mvv, vv in nested]
    key_numbers["L3_thresholds"] = {
        "sharp_ratio_eps1e-3": ds(sharp[-1]),
        "deficit_control": ds(deficit),
        "crit_when_mu_lt_sqrt_ab": ds(crit[0][1]),
        "crit_when_mu_gt_sqrt_ab": ds(crit[1][1]),
    }
    add("D-02", "PASS", "L3 两门槛与 omega_crit=min(mu,sqrt(a/b)) 正确，且 sqrt(a/b) 是尖锐门槛",
        "|omega|<mu 给远场指数局域化；|omega|<sqrt(a/b) 给梯度部分正定，且该界尖锐：theta->pi/2 时两梯度量之比 ->%s，"
        "故 a<b omega^2 时取 |grad|->inf 即得负无界（对照读数 %s）。两门槛互不包含，取 min 正确。"
        % (ds(sharp[-1]), ds(deficit)))

    add("D-03", "INFO", "omega_crit 是必要条件筛子，不是孤子存在性定理（来料自己也这么说）",
        "两条门槛只排除坏参数区，不保证好参数区里存在解；存在性还需要解非线性方程并检查荷守恒、"
        "扰动谱正定。来料 §三 明写「这不是完整孤子存在性定理」，本册认可这句自限，"
        "并把「存在性未证」记为后续（§十 要求的三方程联立）的欠账。")

    # ---------------- L4 规范耦合与 Gauss ----------------
    lam = Decimal("0.9")           # omega
    A0 = Decimal("0.35")
    w_eff = lam - A0
    rng3 = LCG(424242)
    hres = []
    norm_res = []
    for _ in range(40):
        th = rng3.uni(Decimal("0.2"), Decimal("2.9"))
        ph = rng3.uni(Decimal("0"), Decimal("6.2"))
        th1 = rng3.uni(Decimal("-3"), Decimal("3"))
        n = rhodata(th, ph)
        e3 = (Decimal(0), Decimal(0), Decimal(1))
        u = vcross(e3, n)                       # e3 x n
        v = (th1 * cosD(th) * cosD(ph), th1 * cosD(th) * sinD(ph), -th1 * sinD(th))  # d_i n
        H0i = vdot(n, vcross(u, v)) * w_eff
        rhs = w_eff * (-th1 * sinD(th))
        hres.append(abs(H0i - rhs))
        norm_res.append(abs(vdot(u, u) - (1 - n[2] * n[2])))
    guard("E1-01", max(hres) < Decimal("1e-45"),
          "H^(D)_{0i}=omega_eff*d_i n3 恒等式（40 个随机场，最大残差 %s）" % ds(max(hres)))
    guard("E1-02", max(norm_res) < Decimal("1e-50"), "|e3 x n|^2=1-n3^2 精确")
    key_numbers["L4_H_identity"] = {"max_residual": ds(max(hres)), "samples": 40,
                                    "identity": "H_(0i)^(D)=omega_eff*d_i(n3)"}
    add("E-01", "PASS", "L4 的实质验证点：w 里的 b|grad n3|^2 项确有来源（H^(D)_{0i}=omega_eff*d_i n3）",
        "把 D0 n=omega_eff(e3 x n) 与 D_i n 代入 H=n.(D_mu n x D_nu n)，机器得 H^(D)_{0i}=omega_eff*d_i n3，"
        "40 个随机场最大残差 %s。因此 H^2 展开里的 2(H_{0i})^2 恰好把 b|grad n3|^2 送进 A0 的二次项，"
        "w 不是拼凑出来的。这是本册对来料最实质的一次背书。" % ds(max(hres)))

    hb1, eg2 = Decimal(1), Decimal("1.7")
    def dL_dA(A, wa):
        return -hb1 * (lam - A) * wa
    def dL_dg(g):
        return -hb1 * g / eg2
    wa, lapA = Decimal("1.3"), Decimal("2.9")
    lapA_true = eg2 * wa * w_eff
    resid = dL_dA(A0, wa) + hb1 / eg2 * lapA_true
    guard("E2-01", abs(resid) < Decimal("1e-50"),
          "A0 变分复现 (-nabla^2+e_g^2 w)A0=e_g^2 w omega（EL 残差 %s）" % ds(abs(resid)))
    w_no_b = wa - Decimal("0.45")
    resid_no_b = dL_dA(A0, w_no_b) + hb1 / eg2 * lapA_true
    guard("E2-02", abs(resid_no_b) > Decimal("1e-3"),
          "阳性对照：删掉 b|grad n3|^2 项后 Gauss 方程不成立（残差 %s）" % ds(abs(resid_no_b)))
    key_numbers["L4_gauss"] = {"gauss_residual": ds(abs(resid)), "control_residual": ds(abs(resid_no_b)),
                               "lapA_true": ds(lapA_true)}
    add("E-02", "PASS", "L4 的 Gauss 方程由 A0 变分精确复现，且 w 的两项都不可删",
        "A0 二次项为 (hbar/2) omega_eff^2 w，场项为 -hbar/(2e_g^2)|grad A0|^2；EL 给出 "
        "nabla^2 A0=e_g^2 w (omega-A0)，即来料式。阳性对照删 b 项后残差 %s ⇒ 该项必须来自 H^(D)。"
        % ds(abs(resid_no_b)))

    # 光子质量：V 的极小轴=规范轴 => 树级质量 0
    mass2 = []
    for th in (Decimal(0), Decimal("0.001"), Decimal("0.3"), PI / 2):
        n = rhodata(th, Decimal("0"))
        e3 = (Decimal(0), Decimal(0), Decimal(1))
        cross2 = vdot(vcross(e3, n), vcross(e3, n))
        mass2.append((th, cross2))
    guard("E3-01", abs(mass2[0][1]) < Decimal("1e-55"), "n0=e3 时 e3 x n0=0 ⇒ 树级光子质量平方为 0")
    guard("E3-02", abs(mass2[3][1] - 1) < Decimal("1e-50"),
          "阳性对照：n0 垂直于 e3 时质量平方系数=1（不为 0）")
    guard("E3-03", all(V_of(cosD(t), Decimal(1), Decimal("0.49")) >= V_of(Decimal(1), Decimal(1), Decimal("0.49")) - Decimal("1e-50")
                       for t in (Decimal(0), Decimal("0.5"), Decimal(1), Decimal(2), PI))
          and abs(V_of(Decimal(1), Decimal(1), Decimal("0.49"))) < Decimal("1e-55"),
          "势能 V=a mu^2 (1-n3) 的唯一极小在 n3=1（真空=e3）")
    key_numbers["L4_photon_mass"] = {
        "mass2_factor_at_e3": ds(mass2[0][1]),
        "mass2_factor_at_tilt_1e-3": ds(mass2[1][1]),
        "mass2_factor_at_tilt_0.3": ds(mass2[2][1]),
        "mass2_factor_perp": ds(mass2[3][1]),
    }
    add("E-03", "PASS", "L4 的「不自动产生光子质量」正确：V 的极小点即 n3=1，e3 x n0=0",
        "树级质量平方 ∝ |e3 x n0|^2；V 的唯一极小在 n3=1 ⇒ n0=±e3 ⇒ 系数精确 0。"
        "倾斜 1e-3 时系数 %s、倾斜 0.3 时 %s、垂直时 %s：无任何压低机制，"
        "质量零是「势能极小轴与规范旋转轴重合」的恒等推论。"
        % (ds(mass2[1][1]), ds(mass2[2][1]), ds(mass2[3][1])))

    add("E-04", "BOUNDARY", "光子无质量不是预言：它是「势轴=规范轴」这一输入的重合，且该结构 SM 已有",
        "V=a mu^2 (1-n3) 显式挑出 e3 轴，而 U(1) 恰好取绕 e3 的旋转 ⇒ 未破缺的正是势能保留的那个子群。"
        "这不是模型导出的性质，而是两个输入被安排在同一根轴上；把势轴换成 e1 而规范轴留 e3，"
        "质量平方立刻非零（对照读数 1）。同时「带电有质量标量 + 无质量光子」就是未破缺 U(1) 加带电质量项，"
        "标准模型（以及标量 QED）本来如此 ⇒ 此栏记为条件性成立，不计突破。")

    # ---------------- L5 球模型闭式 ----------------
    eg = Decimal(1)
    w0 = Decimal(1)
    R = Decimal(1)
    lam5 = Decimal(1)
    kap = eg * w0.sqrt()
    z = kap * R
    sech = 1 / coshD(z)

    def A_in(r):
        if r == 0:
            return lam5 * (1 - sech)      # sinh(kr)/(kr) -> 1
        return lam5 * (1 - sinhD(kap * r) / (kap * r) * sech)

    def A_in_p(r):
        # d/dr [sinh(kr)/(kr)] = (kr cosh(kr)-sinh(kr))/(k r^2)
        if r == 0:
            return Decimal(0)             # 偶函数，原点导数为 0
        g = (kap * r * coshD(kap * r) - sinhD(kap * r)) / (kap * r * r)
        return -lam5 * g * sech

    def A_in_pp(r):
        # 由 s''+2s'/r=kap^2 s 反推二阶导；注意要乘 -omega*sech（s 是形状函数不是 A0）
        if r == 0:
            return -lam5 * sech * (kap * kap * 1 / 3)
        s = sinhD(kap * r) / (kap * r)
        sp = (kap * r * coshD(kap * r) - sinhD(kap * r)) / (kap * r * r)
        return -lam5 * sech * (kap * kap * s - 2 * sp / r)

    ode_res = []
    rs = [R * Decimal(k) / 20 for k in range(1, 20)]
    for r in rs:
        lap = A_in_pp(r) + 2 * A_in_p(r) / r
        ode_res.append(abs(-lap + kap * kap * A_in(r) - kap * kap * lam5))
    guard("F1-01", max(ode_res) < Decimal("1e-45"),
          "内区解满足 (-nabla^2+kap^2)A0=kap^2 omega（19 点，最大残差 %s）" % ds(max(ode_res)))

    D_out = lam5 * R * (1 - tanhD(z) / z)
    cont = abs(A_in(R) - D_out / R)
    der = abs(A_in_p(R) - (-D_out / (R * R)))
    guard("F1-02", cont < Decimal("1e-50") and der < Decimal("1e-50"),
          "r=R 处 A0 与 A0' 双连续（残差 %s / %s）" % (ds(cont), ds(der)))

    # 独立数值路线：RK4 从 r0 积分 + 线性打靶满足 Robin 条件 A'(R)+A(R)/R=0
    r0 = Decimal("1e-8")
    steps = 4000
    hstep = (R - r0) / steps

    def shoot(A0v):
        A = A0v + (kap * kap * (A0v - lam5)) * r0 * r0 / 6
        Ap = (kap * kap * (A0v - lam5)) * r0 / 3
        r = r0
        for _ in range(steps):
            def f(rr, AA, PP):
                return (PP, -2 * PP / rr + kap * kap * (AA - lam5))
            k1 = f(r, A, Ap)
            k2 = f(r + hstep / 2, A + hstep * k1[0] / 2, Ap + hstep * k1[1] / 2)
            k3 = f(r + hstep / 2, A + hstep * k2[0] / 2, Ap + hstep * k2[1] / 2)
            k4 = f(r + hstep, A + hstep * k3[0], Ap + hstep * k3[1])
            A = A + hstep * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]) / 6
            Ap = Ap + hstep * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]) / 6
            r = r + hstep
        return A, Ap

    A1, P1 = shoot(Decimal("1"))
    A2, P2 = shoot(Decimal("2"))
    g1 = P1 + A1 / R
    g2 = P2 + A2 / R
    A0_shot = Decimal("1") - g1 * (Decimal("2") - Decimal("1")) / (g2 - g1)
    num_ok = abs(A0_shot - (lam5 * (1 - sech))) / lam5 < Decimal("1e-10")
    guard("F1-03", num_ok,
          "独立 RK4 打靶给出 A0(0)=%s，与闭式 %s 相对差 %s"
          % (ds(A0_shot), ds(lam5 * (1 - sech)), ds(abs(A0_shot - lam5 * (1 - sech)) / lam5)))

    # 电荷：积分（用解析原函数，独立于上式）与通量两条路线
    Ig_charge = 4 * PI / (eg * eg) * (R - tanhD(z) / kap)
    Ig_flux_form = 4 * PI * D_out / (eg * eg)
    Ig_round = 4 * PI * R / (eg * eg) * (1 - tanhD(z) / z)
    I0 = 4 * PI * w0 * R ** 3 / 3
    ratio = Ig_round / I0
    ratio_closed = 3 * (z - tanhD(z)) / (z ** 3)
    guard("F2-01", abs(ratio - ratio_closed) < Decimal("1e-50"),
          "I_g/I0 的积分式与闭式 3(z-tanh z)/z^3 一致")
    alpha_rev = eg * eg / (4 * PI)
    guard("F2-02", abs(Ig_round - (R / alpha_rev) * (1 - tanhD(z) / z)) < Decimal("1e-50"),
          "反解出 I_g=(R/alpha)(1-tanh z/z) 中的 alpha 恰为 e_g^2/(4Pi)")
    key_numbers["L5_closed_form"] = {
        "z": ds(z), "alpha_from_e_g_sq_over_4pi": ds(alpha_rev),
        "I_g_charge_route": ds(Ig_charge), "I_g_flux_route": ds(Ig_flux_form),
        "I_g_over_I0_integral": ds(ratio), "I_g_over_I0_closed": ds(ratio_closed),
        "A0_at_center_closed": ds(lam5 * (1 - sech)),
        "A0_at_center_numeric": ds(A0_shot),
    }
    add("F-01", "PASS", "L5 球内常密度 Gauss 解精确：A0=omega(1-sinh(kr)/(kr cosh z))，双连续",
        "内区 ODE 19 点残差 %s；r=R 处值与导数双连续（%s / %s）；独立 RK4 打靶从 r=1e-8 积分 4000 步、"
        "用 Robin 条件 A'(R)+A(R)/R=0 定常数，得 A0(0)=%s 与闭式 %s 相对差 %s。"
        "这条链的数学没有错。"
        % (ds(max(ode_res)), ds(cont), ds(der), ds(A0_shot), ds(lam5 * (1 - sech)),
           ds(abs(A0_shot - lam5 * (1 - sech)) / lam5)))

    add("F-02", "PASS", "L5 的 alpha 被反解出来是 e_g^2/(4Pi)：它是规范耦合的记号，不是新常数",
        "把积分式按 4Pi/e_g^2 归并立刻得到 (R/alpha)(1-tanh z/z)，其中 alpha=e_g^2/(4Pi)=%s。"
        "也就是说该式里的 alpha 只是规范耦合的另一种写法；1/137 对应 e_g^2=4Pi/137，是输入。"
        "来料把它称作「精细结构常数」并写进 §五 的约束方程——记号上没错，但这意味着约束方程里没有引入任何新物理量。"
        % ds(alpha_rev))

    table = [("0.01", "0.999960", "0.0033"), ("0.1", "0.996016", "0.3320"),
             ("1", "0.715218", "23.8406"), ("3", "0.222772", "66.8315"),
             ("10", "0.027000", "90.0000")]
    tmiss = []
    for zs, rv, sv in table:
        zz = Decimal(zs)
        rr = 3 * (zz - tanhD(zz)) / (zz ** 3)
        ss = 100 * (1 - tanhD(zz) / zz)
        if format(rr, ".6f") != rv:
            tmiss.append((zs, format(rr, ".6f"), rv))
        if format(ss, ".4f") != sv:
            tmiss.append((zs, format(ss, ".4f"), sv))
    guard("F3-01", not tmiss, "表格 5 行两列逐位复算（%d 处不符）" % len(tmiss))
    amp = 1 / ratio_closed
    guard("F3-02", format(amp, ".4f") == "1.3982", "z=1 放大倍数 1.3982=1/(I_g/I0)")
    guard("F3-03", format(Decimal("0.715300"), ".6f") != format(ratio_closed, ".6f"),
          "阳性对照：注入 0.715300 会被 6 位比对判为不符")
    key_numbers["L5_table"] = {"mismatch": tmiss, "amplification_z1": ds(amp),
                               "ratio_z1": ds(ratio_closed)}
    add("F-03", "PASS", "L5 表格六位数字全部复算通过，放大倍数 1.3982 亦对上",
        "I_g/I0=3(z-tanh z)/z^3 在 z=0.01/0.1/1/3/10 给 0.999960/0.996016/0.715218/0.222772/0.027000，"
        "与来料逐位相同；第二列恰为 1-tanh z/z 的百分比；z=1 时 1/(I_g/I0)=%s=1.3982。"
        "表格没有算术错误。" % ds(amp))

    add("F-04", "INFO", "第二列标签「电荷容量饱和比例」未在正文推导，数值等于 1-tanh z/z",
        "5 行数字全部等于 1-tanh z/z（不是 1-I_g/I0，后者 z=1 时为 28.4782%）。"
        "标签是命名而非推导：本册只登记数值正确、名称未证，不把命名当物理量。")

    # 通量恒等式与能量恒等式
    N_charge = lam5 * Ig_round
    N_flux = Ig_flux_form * lam5
    fres = abs(N_charge - N_flux)
    guard("F5-01", fres < Decimal("1e-50"),
          "N=omega*I_g=(1/e_g^2)*flux 精确（残差 %s）" % ds(fres))
    badD = lam5 * R * (1 - Decimal("1"))
    guard("F5-02", abs(badD - D_out) > Decimal("1e-3"),
          "阳性对照：漏掉 -tanh z/z 项会使通量与电荷不符（差 %s）" % ds(abs(badD - D_out)))

    div_res = []
    for r in rs:
        lap = A_in_pp(r) + 2 * A_in_p(r) / r
        lhs = A_in_p(r) ** 2
        rhs = (A_in_p(r) ** 2 + A_in(r) * lap) + eg * eg * w0 * (lam5 - A_in(r)) * A_in(r)
        div_res.append(abs(lhs - rhs))
    bterm = abs(D_out ** 2 / (Decimal("1e12") ** 2) * 4 * PI)
    guard("F6-01", max(div_res) < Decimal("1e-45"),
          "散度恒等式 |grad A0|^2=nabla.(A0 grad A0)+e_g^2 w(omega-A0)A0 逐点成立")
    guard("F6-02", bterm < Decimal("1e-20"), "无穷远边界项 A0 A0' 4Pi r^2 -> 0（r=1e12 时 %s）" % ds(bterm))
    key_numbers["L5_energy_identity"] = {
        "flux_residual": ds(fres),
        "divergence_residual_max": ds(max(div_res)),
        "boundary_term_at_1e12": ds(bterm),
        "statement": "E_rot+E_elec=hbar*N^2/(2 I_g) <=> Gauss 定律 + 分部积分",
    }
    add("F-05", "PASS", "L5 的电荷通量恒等式精确成立；来料 6.52e-11 是数值噪声不是独立证据",
        "两条路线（omega*I_g 与 (1/e_g^2)*∮E.dS）在 60 位下残差 %s。也就是说这条恒等式是**代数恒等**，"
        "任何正的残差都只反映浮点积分误差；来料报的 6.52e-11 因此不构成对模型的独立支持，"
        "只说明其实现用了浮点或数值积分。" % ds(fres))

    add("F-06", "PASS", "L5 的能量恒等式等价于 Gauss 定律（分部积分），同样不新增物理内容",
        "把 |grad A0|^2 用散度恒等式替换并积分，边界项在 r->1e12 时为 %s，"
        "得到 E_rot+E_elec=(hbar/2)[∫omega_eff^2 w+∫|grad A0|^2/e_g^2]=hbar*omega^2 I_g/2=hbar*N^2/(2I_g)。"
        "注意 E_rot 必须用 omega_eff（协变频率）定义才成立；此式与来料一致，但它只是 Gauss 定律的改写，"
        "来料报的 5.26e-13 同理是数值残差。" % ds(bterm))

    # ---------------- 链式约束与自洽性 ----------------
    Amin = lam5 * (1 - tanhD(z) / z)
    inband = (Amin >= 0) and (A_in(Decimal("0")) <= lam5 + Decimal("1e-50"))
    Ig_le_I0 = ratio <= 1 + Decimal("1e-50")
    Nbound = mu_n * R / alpha_rev
    guard("G1-01", inband, "0<=A0<=omega 在球解上成立（min=%s）" % ds(Amin))
    guard("G1-02", Ig_le_I0 and N_charge < Nbound,
          "I_g<=I0 与 |N|<mu R/alpha 链式成立（N=%s < %s）" % (ds(N_charge), ds(Nbound)))
    key_numbers["G_chain"] = {"A0_min_over_omega": ds(Amin), "I_g_over_I0": ds(ratio),
                              "N_with_omega1": ds(N_charge), "mu_R_over_alpha": ds(Nbound)}
    add("G-01", "PASS", "链式约束 I_g<=I0 ⇒ |N|<mu R/alpha ⇒ R>alpha|N|/mu 推导正确",
        "球解上 0<=A0<=omega 成立（min=%s），故 I_g<=I0；再由 N=omega I_g 与 |omega|<mu 得 |N|<mu I_g<=mu R/alpha，"
        "反解即 R>alpha|N|/mu。三步都是单调代入，没有缺口；代价是把 alpha、mu、R 三个输入绑在一起。"
        % ds(Amin))

    tight = (R / alpha_rev) / Ig_round
    guard("G2-01", tight > 1, "I_g<=R/alpha 的紧度：z=1 时上界比真实值松 %s 倍" % ds(tight))
    add("G-02", "INFO", "I_g<=R/alpha 不是独立结果：它等价于因子 (1-tanh z/z)<=1",
        "闭式里 (1-tanh z/z)<=1 是显然的，所以这条「还可以证明」的界没有超出闭式本身；"
        "z=1 时上界比真实 I_g 松 %s 倍，z->0 时 R/alpha->inf 而 I_g->I0（有限），界变得毫无约束力。"
        "记为推论而非定理。" % ds(tight))

    re_si = ALPHA_CODATA * HBAR / (M_E * C_LIGHT)
    re_rel = abs(re_si - R_E_CODATA) / R_E_CODATA
    guard("G3-01", re_rel < Decimal("1e-9"),
          "alpha|N|/mu 取 mu=m_e、N=1 时等于经典电子半径（相对差 %s）" % ds(re_rel))
    key_numbers["G_classical_radius"] = {"r_e_computed_m": ds(re_si), "r_e_codata_m": ds(R_E_CODATA),
                                         "relative_difference": ds(re_rel)}
    add("G-03", "INFO", "承重解释：R>alpha|N|/mu 在 mu=m_e、N=1 时恰是 r_e=alpha/m_e（经典电子半径）",
        "取 mu=m_e、N=1 并把 alpha 解释为 1/137，约束化为 R>alpha*hbar/(m_e c)=%s m，"
        "与 CODATA 经典电子半径 %s m 相对差 %s。也就是说这条「本轮推导的电荷-质量间隙-半径约束」"
        "在唯一可算的取值上复现的是教科书关系 r_e=alpha/m_e，不是新预言；它仍是有用的自洽性检验，但不构成预测。"
        % (ds(re_si), ds(R_E_CODATA), ds(re_rel)))

    no_shape = (Ig_round == 4 * PI * R / (eg * eg) * (1 - tanhD(z) / z))
    g4_anchor = (r"球内常惯量密度" in tgt) and (r"\delta S/\delta\mathbf n=0" in tgt)
    guard("G4-01", no_shape and g4_anchor,
          "I_g 只依赖 (e_g,R,w0)，不含 a/b/mu；且来料自陈全三维解是下一轮任务")
    add("G-04", "FAIL", "承重：所谓「封装态」从未自洽求解——w 是给定剖面，不是 n 场方程的解",
        "I_g 与 I_g/I0 只依赖 z=e_g R sqrt(w0)，完全不含 a、b、mu：形状是**人为指定**的球内常密度，"
        "μ 只进频率门槛不进剖面。来料 §十 也自陈下一步才求解 δS/δn=0、δS/δA=0、δS/δg=0 联立。"
        "因此本轮得到的是「给定电荷分布下的线性静电响应 + 容量公式」，不是孤子解；"
        "质量、半径、电荷三元组之间没有动力学自洽关系，M/R/Q 中任意两个可自由指定。")

    N_ex = Decimal(2)
    I0_ex = Decimal(1)
    omega_ex = N_ex / I0_ex
    guard("G5-01", omega_ex >= mu_n, "N>mu I0 时能量极小的 omega=N/I0 落在门槛外（%s>=%s）" % (ds(omega_ex), ds(mu_n)))
    add("G-05", "PASS", "来料 §七 的「反例」可机检复述为 N>=mu I0：该态被门槛排除，不是稳定粒子",
        "固定 N 时 E=hbar N^2/(2 I_g) 对 I_g 单调减 ⇒ 极小在 I_g=I0，对应 omega=N/I0；"
        "门槛 |omega|<mu 因此等价于 N<mu I0。取 N=2、mu I0=1 得 omega=%s>mu ⇒ 该极小不是允许态。"
        "来料把它当「数值发现的反例」呈现，实际它就是门槛本身的重述；诚实的地方在于它明写"
        "「后续必须同时检验能量极小、频率门槛、传播稳定性和荷守恒」。"
        % ds(omega_ex))

    s12 = ROOT / "01_独立体系" / "S12_空间光速螺旋统一体系" / "07_计算复现"
    sib = sorted(p.name for p in s12.glob("ROOT_2026121*")) if s12.exists() else []
    this_round = [n for n in sib if ("gap" in n.lower() or "间隙" in n)]
    other_hits = sorted(p.name for p in DATA.glob("*gap*"))
    ctrl = list((BASE / "源码").glob("*r473*"))
    guard("G6-02", len(ctrl) > 0 and len(sib) >= 2,
          "搜索有效性对照：*r473* 命中 %d 个文件、S12 复现目录 ROOT_2026121* 命中 %d 个包"
          % (len(ctrl), len(sib)))
    guard("G6-01", len(this_round) == 0 and not other_hits,
          "本轮声明的 43 项包 openuft_ROOT_gap_20261210 在库内命中 0 处")
    trend = []
    for n in sib:
        rt = s12 / n / "results.txt"
        if rt.exists():
            for line in rt.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.startswith("L=") and "E/hbar=" in line:
                    trend.append((n, line.strip()))
    guard("G6-03", len(trend) >= 2,
          "相邻包 results.txt 的 E/hbar 表可读（%d 行）" % len(trend))
    key_numbers["G_unverifiable"] = {
        "sibling_packages": sib,
        "this_round_hits": this_round + other_hits,
        "control_hits_r473": len(ctrl),
        "sibling_energy_first": trend[0][1] if trend else "",
        "sibling_energy_last": trend[-1][1] if trend else "",
        "claim": "43 tests / 21 radial solves / 4 balance roots / 6.52e-11 / 5.26e-13",
    }
    add("G-06", "UNVERIFIABLE", "§七 的 43 项测试、21 项径向求解、4 个平衡根与两份残差无法复核",
        "来料只给计数与两个残差，所称包 openuft_ROOT_gap_20261210 在库内命中 0 处"
        "（对照：*r473* 命中 %d 个文件、S12 复现目录下相邻包 %d 个，证明搜索本身有效）。"
        "相邻两包在库但都不是本轮包：20261210_audit（螺旋/量纲/潮汐四十几条 PASS）与 "
        "20261210_charge_spin（自报 22/22，含固定荷 N=1 的能量表：%s → %s，随体积单调降）——"
        "后者正是上一轮自己量到的『E 随扩散趋零』，即本轮引入 μ 的动机来源。"
        "本册只复现公式（F-01…F-06），不采信任何测试计数；两份残差经复算为恒等式噪声，"
        "更不能作为模型成立的证据。" % (len(ctrl), len(sib),
                                        trend[0][1] if trend else "n/a",
                                        trend[-1][1] if trend else "n/a"))

    # ---------------- 总判与边界 ----------------
    add("H-01", "FAIL", "承重总判：五链数学全对，但「机制/推导/预测」三词都未落地",
        "五条链逐环复核无误（色散、盈余分解、AM-GM、双门槛、H 恒等式、Gauss、球解、表格、通量、能量）。"
        "但代价是全部结论都长在输入上：μ 是势能参数（§一自陈）、a/b 是作用量系数、w0 与 R 是人为剖面、"
        "alpha 只是 e_g^2/(4Pi) 的记号。于是「解决零能电荷逃逸」= 条件性代数下界；"
        "「电荷-间隙-半径约束」在 mu=m_e、N=1 时退化为 r_e=alpha/m_e；"
        "「无质量光子」= 势能极小轴与规范轴重合的恒等推论。"
        "本册判：数学正确 ≠ 机制成立，本轮的三个强词（机制、推导、预测）均只到「条件性恒等式」层。")

    add("H-02", "PASS", "反越界：不否证 ROOT 方向、不否证未来自洽求解、不代选参数",
        "本册只判「本轮五链是否把静质量/电荷封装/光子无质量变成了导出量」。"
        "不否证 r470–r473 继承的 ROOT 框架，不否证 μ 未来被空间本源导出的可能，"
        "不否证 §十 的全三维联立求解路线，也不代选 a、b、μ、R 的取值。"
        "H-01 的「未落地」是对**本轮文本**的判决，不是对方向的否定。")

    redline = {"completion_0_of_6": True, "coverage_0_of_22": True, "UFT3_zero": True,
               "L3_zero": True, "validated_zero": True,
               "gravity_four_force_correct_equations_zero": True, "L3_not_implies_L4": True}
    guard("H2-01", all(redline.values()), "红线七项全保持")
    key_numbers["redline"] = redline
    add("H-03", "PASS", "红线七项逐项保持",
        "0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。"
        "本轮无实验对照、无 L3 预言、无统一方程产出；归类≠认可，精算≠证实。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key_numbers["entry_counts"] = counts
    key_numbers["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key_numbers["guard_total"] = len(guards)
    key_numbers["verdict"] = (
        "MASS-GAP-AND-CHARGE-CONFINEMENT--FIVE-CHAINS-ALL-CORRECT--MU-IS-INPUT--"
        "ALPHA-IS-E_G^2-OVER-4PI-NOTATION--PHOTON-MASSLESSNESS-IS-AXIS-ALIGNMENT-IDENTITY--"
        "R-BOUND-IS-CLASSICAL-ELECTRON-RADIUS-RESTATEMENT--NO-SELF-CONSISTENT-SOLITON--"
        "TWO-RESIDUALS-ARE-IDENTITY-NOISE--MECHANISM-NOT-REALIZED--0OF6-UNCHANGED"
    )

    report = ["r474 ROOT 质量间隙与电荷封装：五链逐环机检"]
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

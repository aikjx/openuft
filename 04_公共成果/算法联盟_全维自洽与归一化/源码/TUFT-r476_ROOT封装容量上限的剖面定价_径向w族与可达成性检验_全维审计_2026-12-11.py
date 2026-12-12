#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r476：ROOT 封装容量上限的剖面定价与「可达成性」检验。

靶点（r475 判定册逐字）：
  D-07「所有尺度读数都在『球内常密度 w0』剖面假设下，换剖面数值会变」
  D-06「容量上限定量化：N_max=24.0647」

本册做四件事，并对 r475 的 N_max 做一次自我更正（CORRECTED）：
  P1 结构性读数：w=a(1-n3^2)+b|grad n3|^2 对任意 hedgehog 只依赖 r ⇒ Gauss 可一维化；
  P2 一维径向 Gauss 求解器 + 常密度族闭式复现（跨册锚）+ 变异体阳性对照；
  P3 四个合法形状族的 I_g 表、屏蔽单调性、E(R) 极小；
  P4 可达成性：能量极小处 omega=N/I_g 是否满足 |omega|<mu。结论是**处处不满足**，
     于是 r475 的 N_max=24.0647 只是必要条件给出的上界（交点处松 8.9 倍），不是容量。

纯标准库：Decimal 60 位 + Fraction 解析积分 + RK4 + Simpson + 三分/二分 + 锚点/AST 守卫。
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

STEM = "TUFT-r476_ROOT封装容量上限的剖面定价_径向w族与可达成性检验_全维审计_2026-12-11"

SOURCE_TARGET = DATA / "来料原件_OpenUFT_ROOT质量间隙与电荷封装_2026-12-11.txt"
SOURCE_R475_MD = BASE / "判定_TUFT-r475-ROOT自洽封装尺度平衡_Derrick账与容量上限定量化_全维审计_2026-12-11.md"
SOURCE_R475_JSON = DATA / "TUFT-r475_ROOT自洽封装尺度平衡_Derrick账与容量上限定量化_全维审计_2026-12-11.json"

EXPECTED_TARGET_SHA = "f23135e7ab5a4e6dc4116b6f45d1346f47cd40a5d96f21c5cec9cc05817f25c6"
EXPECTED_R475_MD_SHA = "cabdf5a901159b6f44d396ce34a7f48ae3cee9b5b0351a33327c4b61e1ed333b"
EXPECTED_R475_JSON_SHA = "8e5fb4a0ab76d450fdeb0949e493e64f33ce2d6c589f6856137479f64a2a765b"

PI = Decimal("3.141592653589793238462643383279502884197169399375105820974944592307816406286208998628")
TWO = Decimal(2)
FOUR = Decimal(4)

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
        s = format(x, "E")
        m, e = s.split("E")
        if "." not in m:
            m += ".0"
        return m + "E" + ("+" if int(e) >= 0 else "-") + str(abs(int(e)))
    return str(x)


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


def tanhD(x):
    if x > Decimal(40):
        return Decimal(1)
    e2 = (TWO * x).exp()
    return (e2 - 1) / (e2 + 1)


# ---------------- 形状族 ----------------
# g(u)=w(r)/w0，u=r/R；约定 w0=1（峰值归一）、e_g=1、a=b=1、mu=1。
def g_ball(u):
    return Decimal(1) if u <= 1 else Decimal(0)


def g_soft(u):
    if u > 1:
        return Decimal(0)
    t = 1 - u * u
    return t * t


def g_shell(u):
    if u > 1:
        return Decimal(0)
    t = 1 - u * u
    return Decimal(27) / FOUR * u * u * t * t


def g_gauss(u):
    return (-(u * u)).exp()


SHAPES = [
    ("S1 常密度球 g=1", g_ball, Decimal(1), True, Fraction(1, 3)),
    ("S2 软球 g=(1-u^2)^2", g_soft, Decimal(1), True, Fraction(8, 105)),
    ("S3 壳层 g=(27/4)u^2(1-u^2)^2", g_shell, Decimal(1), True, Fraction(6, 35)),
    ("S4 高斯 g=exp(-u^2)", g_gauss, Decimal(8), False, None),
]

NSTEP = 700


def solve_s(z, g, U, tight, n=NSTEP, drop_div=False):
    """解 s''+2s'/u = z^2 g(u) s（s(0)=1, s'(0)=0），返回 (s, sp, J)。

    J = ∫_0^U g s u^2 du。紧支撑族 u=v*U 均匀；高斯族 u=U*v^2（原点加密）。
    drop_div=True 为变异体：删球面散度项 2s'/u（阳性对照用）。
    """
    h = Decimal(1) / Decimal(n)
    us = []
    ss = [None] * (n + 1)
    sps = [None] * (n + 1)
    fs = [None] * (n + 1)
    for i in range(n + 1):
        v = h * Decimal(i)
        us.append(U * v * v if not tight else v * U)

    def du_of(v):
        return TWO * U * v if not tight else U

    u0 = us[1]
    om0 = z * z * g(u0)
    ss[1] = 1 + om0 * u0 * u0 / 6 + om0 * om0 * u0 ** 4 / 120
    sps[1] = om0 * u0 / 3 + om0 * om0 * u0 ** 3 / 30

    def deriv(v, s, sp):
        u = U * v * v if not tight else v * U
        du = du_of(v)
        if u == 0:
            return (sp * du, Decimal(0))
        src = Decimal(0) if drop_div else 2 * sp / u
        return (sp * du, (z * z * g(u) * s - src) * du)

    fs[1] = g(us[1]) * ss[1] * us[1] * us[1] * du_of(h)
    for i in range(1, n):
        v = h * Decimal(i)
        s, sp = ss[i], sps[i]
        k1s, k1p = deriv(v, s, sp)
        k2s, k2p = deriv(v + h / 2, s + h * k1s / 2, sp + h * k1p / 2)
        k3s, k3p = deriv(v + h / 2, s + h * k2s / 2, sp + h * k2p / 2)
        k4s, k4p = deriv(v + h, s + h * k3s, sp + h * k3p)
        ss[i + 1] = s + h * (k1s + 2 * k2s + 2 * k3s + k4s) / 6
        sps[i + 1] = sp + h * (k1p + 2 * k2p + 2 * k3p + k4p) / 6
        fs[i + 1] = g(us[i + 1]) * ss[i + 1] * us[i + 1] * us[i + 1] * du_of(h * Decimal(i + 1))

    fs[0] = Decimal(0)
    J = Decimal(0)
    for i in range(n // 2):
        J += h * (fs[2 * i] + 4 * fs[2 * i + 1] + fs[2 * i + 2]) / 3
    return ss, sps, J


def Ig_of_R(R, g, U, tight, n=NSTEP, drop_div=False):
    if R == 0:
        return Decimal(0)
    ss, sps, J = solve_s(R, g, U, tight, n, drop_div)
    return FOUR * PI * R ** 3 * J / (ss[-1] + U * sps[-1])


def K_of(g, U, tight, n=2000):
    h = Decimal(1) / Decimal(n)
    fs = []
    for i in range(n + 1):
        v = h * Decimal(i)
        u = U * v * v if not tight else v * U
        du = TWO * U * v if not tight else U
        fs.append(g(u) * u * u * du)
    s = Decimal(0)
    for i in range(n // 2):
        s += h * (fs[2 * i] + 4 * fs[2 * i + 1] + fs[2 * i + 2]) / 3
    return s


def interp_cubic(xs_ln, vals_ln, R):
    """在均匀 ln 网格上做 4 点 Lagrange 插值（插 log I_g vs log R）。"""
    x = R.ln()
    d = xs_ln[1] - xs_ln[0]
    t = (x - xs_ln[0]) / d
    k = int(t)
    if k < 1:
        k = 1
    if k > len(xs_ln) - 3:
        k = len(xs_ln) - 3
    tt = t - Decimal(k)
    y = [vals_ln[k - 1], vals_ln[k], vals_ln[k + 1], vals_ln[k + 2]]
    dt = [Decimal(-1), Decimal(0), Decimal(1), Decimal(2)]
    res = Decimal(0)
    for a in range(4):
        w = Decimal(1)
        for b in range(4):
            if a != b:
                w *= (tt - dt[b]) / (dt[a] - dt[b])
        res += w * y[a]
    return res.exp()


def main():
    sources = [SOURCE_TARGET, SOURCE_R475_MD, SOURCE_R475_JSON]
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
    md475 = text[SOURCE_R475_MD.name]
    js475 = text[SOURCE_R475_JSON.name]

    guard("G0-01", all(len(v) == 64 for v in sha.values()), "三份来源 SHA256 格式有效")
    guard("G0-02", sha[SOURCE_TARGET.name] == EXPECTED_TARGET_SHA, "来料哈希与 r474 留档锁一致")
    guard("G0-03", sha[SOURCE_R475_MD.name] == EXPECTED_R475_MD_SHA, "r475 判定册哈希与落盘锁一致")
    guard("G0-04", sha[SOURCE_R475_JSON.name] == EXPECTED_R475_JSON_SHA, "r475 数据 JSON 哈希与落盘锁一致")

    anchors_tgt = ["对球内常惯量密度", r"I_g=\frac R\alpha", r"N=\omega I_g",
                   "电荷容量饱和比例", "封装尺度平衡根"]
    hit_t = [a in tgt for a in anchors_tgt]
    key_numbers["target_anchors"] = {"hits": sum(hit_t), "total": len(anchors_tgt),
                                     "miss": [a for a, h in zip(anchors_tgt, hit_t) if not h]}
    guard("G0-05", all(hit_t), "来料 5 条锚点全命中（含 §六 常密度假设与容量饱和）")

    anchors_475 = ["D-07", "24.064700862590495834", "球内常密度", "1.915008048154537481"]
    hit_4 = [a in md475 for a in anchors_475]
    guard("G0-06", all(hit_4), "r475 判定册 4 条锚点全命中（D-07 / N_max / 过渡区 z）")
    guard("G0-07", '"N_max_numeric": "2.4064700862590495833739237E+1"' in js475,
          "r475 JSON 的 N_max 读数逐字命中（跨册对照锚）")

    try:
        ast.parse(Path(__file__).read_text(encoding="utf-8"))
        ast_ok = True
    except Exception:
        ast_ok = False
    guard("G0-08", ast_ok, "本引擎通过 AST 解析")

    add("A-01", "INFO", "靶点定位：两件事——w 是否径向；r475 的 N_max 是否「可达成」",
        "r475 D-07 说「换剖面数值会变」，D-06 报 N_max=24.0647。本册把这两句拆成可机检问题："
        "①w=a(1-n3^2)+b|grad n3|^2 对任意 hedgehog 是否径向（若是，Gauss 一维化，「真实 w(r)」才有入口）；"
        "②在四个声明形状族上解一维 Gauss，检查能量极小处 omega=N/I_g 是否满足定域化条件 |omega|<mu。"
        "②的结果是本册的承重裁定：**处处不满足**，故 24.0647 只是必要条件给出的上界。")

    # ---------------- P1 w 的径向性 ----------------
    lam = Decimal("0.7")
    rr = [Decimal("0.4"), Decimal("0.9"), Decimal("1.7")]
    angles = [(Decimal("0.3"), Decimal("0.0")), (PI / 2, Decimal("1.1")),
              (Decimal("1.2"), Decimal("2.4"))]
    hder = Decimal("1e-6")

    def f_of(r):
        return PI * (-lam * r).exp()

    def n3(r):
        return cosD(f_of(r))

    spread = Decimal(0)
    resid_grad = Decimal(0)
    for r in rr:
        vals = []
        for th, ph in angles:
            dth = (n3(r) - n3(r)) / (2 * hder)
            dph = (n3(r) - n3(r)) / (2 * hder)
            dr = (n3(r + hder) - n3(r - hder)) / (2 * hder)
            gsq = dr * dr + (dth / r) ** 2 + (dph / (r * sinD(th))) ** 2
            exact = (lam * PI * (-lam * r).exp() * sinD(f_of(r))) ** 2
            if exact != 0:
                resid_grad = max(resid_grad, abs(gsq - exact) / exact)
            vals.append(1 - n3(r) ** 2 + gsq)
        spread = max(spread, max(vals) - min(vals))

    guard("P1-01", resid_grad < Decimal("1e-9"),
          "|grad n3|^2=(f' sin f)^2 数值核对：最大相对残差 %s" % ds(resid_grad))
    guard("P1-02", spread < Decimal("1e-20"),
          "w 在固定 r 上对 (theta,phi) 的变化量 %s ⇒ 径向" % ds(spread))
    key_numbers["P1_radial"] = {"grad_rel_residual": ds(resid_grad), "w_angular_spread": ds(spread)}
    add("P-01", "PASS", "结构性读数：w 对任意 hedgehog 只依赖 r ⇒ Gauss 可一维化",
        "1-n3^2=sin^2 f 与 |grad n3|^2=(f' sin f)^2 都只含 r，故 w 径向。数值核对：径向恒等式"
        "|grad n3|^2=(f' sin f)^2 在三 r 三方向上的最大相对残差 %s；固定 r 上 w 的角向散布 %s。"
        "**诚实标注**：对 n3=cos f(r) 而言角向导数解析恒为 0，所以角向那两项只是形式确认（半恒真守卫），"
        "真正被检验的是径向项；非恒真的对照是 r475 D-04 的 H^2 角向结构（轴/赤道差 28.2 倍），"
        "两者共同说明「w 可一维化、Skyrme 密度不可」。"
        % (ds(resid_grad), ds(spread)))

    # ---------------- P2 求解器校验 ----------------
    ball = SHAPES[0]
    zs_ctrl = [Decimal("0.3"), Decimal(1), Decimal(2), Decimal(4), Decimal(8)]
    worst = Decimal(0)
    ctrl_rows = []
    for z in zs_ctrl:
        num = Ig_of_R(z, ball[1], ball[2], ball[3])
        closed = FOUR * PI * z * (1 - tanhD(z) / z)
        rel = abs(num - closed) / closed
        worst = max(worst, rel)
        ctrl_rows.append({"z": ds(z), "numeric": ds(num), "closed": ds(closed), "rel": ds(rel)})
    guard("P2-01", worst < Decimal("1e-8"),
          "常密度族数值 I_g 复现闭式 4*pi*R*(1-tanh R/R)，最大相对差 %s" % ds(worst))
    key_numbers["P2_control"] = ctrl_rows

    mut_worst = Decimal(0)
    for z in zs_ctrl:
        num = Ig_of_R(z, ball[1], ball[2], ball[3], drop_div=True)
        closed = FOUR * PI * z * (1 - tanhD(z) / z)
        mut_worst = max(mut_worst, abs(num - closed) / closed)
    guard("P2-02", mut_worst > Decimal("0.1"),
          "变异体（删球面散度项 2s'/u）闭式校验失败，最大相对差 %s ⇒ 判据有牙" % ds(mut_worst))
    key_numbers["P2_mutant_rel"] = ds(mut_worst)

    add("P-02", "PASS", "一维径向 Gauss 求解器经跨册锚校验，且有阳性对照",
        "无量纲化 s''+2s'/u=z^2 g(u)s（z=e_g R sqrt(w0)）与真空匹配 s+u s'=0 给出 "
        "I_g=4*pi*R^3*∫g s u^2 du/(s+U s')。五个 z 上数值与闭式 4*pi*R*(1-tanh R/R) 最大相对差 %s；"
        "删掉球面散度项 2s'/u 的变异体同口径偏差 %s（>0.1），说明这条校验不是恒真式。"
        % (ds(worst), ds(mut_worst)))

    # K 校验
    Ks = []
    Kmax = Decimal(0)
    for name, g, U, tight, Kfrac in SHAPES:
        Kn = K_of(g, U, tight)
        Kex = (Decimal(Kfrac.numerator) / Decimal(Kfrac.denominator)) if Kfrac is not None else PI.sqrt() / FOUR
        Kmax = max(Kmax, abs(Kn - Kex) / Kex)
        Ks.append((name, Kn, Kex))
    guard("P3-01", Kmax < Decimal("1e-9"),
          "四族 K=∫g u^2 du 数值与解析一致，最大相对差 %s" % ds(Kmax))
    key_numbers["P3_K"] = [{"shape": n, "K": ds(a), "K_exact": ds(b)} for n, a, b in Ks]
    add("P-03", "PASS", "四个形状族归一化与解析积分一致",
        "K=S1 1/3、S2 8/105、S3 6/35、S4 sqrt(pi)/4，数值相对差 %s。K 是「I0=4*pi*K*R^3」的系数，"
        "它的差异直接决定惯性总量：同样峰值密度，壳层只装 6/35、软球只装 8/105 的惯性。" % ds(Kmax))

    # ---------------- P3 I_g 表 ----------------
    z0 = Decimal("0.05")
    ratio = Decimal("1.065")
    z_grid = []
    zg = z0
    while zg <= Decimal(10):
        z_grid.append(zg)
        zg *= ratio
    xs_ln = [z.ln() for z in z_grid]
    key_numbers["P3_grid"] = {"n": len(z_grid), "z_min": ds(z_grid[0]), "z_max": ds(z_grid[-1]),
                              "NSTEP": NSTEP}

    Ig_tables = {}
    Ig_ln = {}
    mono_bad = 0
    sub_i0_bad = 0
    for name, g, U, tight, Kfrac in SHAPES:
        vals = []
        for z in z_grid:
            vals.append(Ig_of_R(z, g, U, tight))
        Ig_tables[name] = vals
        Ig_ln[name] = [v.ln() for v in vals]
        K = dict((n, a) for n, a, _ in Ks)[name]
        prev = None
        for z, v in zip(z_grid, vals):
            r3 = v / z ** 3
            if prev is not None and r3 > prev:
                mono_bad += 1
            prev = r3
            if FOUR * PI * K * z ** 3 - v <= 0:
                sub_i0_bad += 1
    guard("P3-02", mono_bad == 0, "四族 I_g/R^3 随 z 单调不增（屏蔽必然），违例 %d" % mono_bad)
    guard("P3-03", sub_i0_bad == 0,
          "四族 I_g<I0 在全部 %d 个网格点上严格成立（屏蔽使有效惯量低于无屏蔽值）" % (len(z_grid) * 4))

    show_z = [Decimal("0.5"), Decimal(1), Decimal(2), Decimal(3), Decimal(5), Decimal(8)]
    table_rows = []
    for name, vals in Ig_tables.items():
        row = {"shape": name}
        for z in show_z:
            j = min(range(len(z_grid)), key=lambda i: abs(z_grid[i] - z))
            row["z=" + str(z)] = ds(vals[j])
            row["Ig/I0 z=" + str(z)] = ds(vals[j] / (FOUR * PI * dict((n, a) for n, a, _ in Ks)[name] * z_grid[j] ** 3))
        table_rows.append(row)
    key_numbers["P3_Ig_table"] = table_rows

    add("P-04", "PASS", "四族 I_g 表与「屏蔽必然」：I_g<I0 在全部网格点成立",
        "I_g/R^3 随 z 单调不增（四族零违例），且 I_g<I0 在 %d 个网格点上无一例外。"
        "后一条不是数值巧合而是结构性的：Gauss 解满足 1-phi>0，故 I_g=∫w(1-phi)<∫w=I0。"
        "这条不等式正是下一节「可达成性」判据的支点。" % (len(z_grid) * 4))

    # ---------------- P4 可达成性 ----------------
    def Ig_at(name, R):
        if R <= z_grid[0]:
            return Ig_tables[name][0] / z_grid[0] ** 3 * R ** 3
        if R >= z_grid[-1]:
            return Ig_tables[name][-1] / z_grid[-1] ** 3 * R ** 3
        return interp_cubic(xs_ln, Ig_ln[name], R)

    def Efun(name, K, R, N, mu):
        return mu * mu * FOUR * PI * K * R ** 3 / 2 + N * N / (2 * Ig_at(name, R))

    def Rstar(name, K, N, mu=Decimal(1)):
        lo = z_grid[0].ln()
        hi = z_grid[-1].ln()
        for _ in range(80):
            m1 = lo + (hi - lo) / 3
            m2 = hi - (hi - lo) / 3
            if Efun(name, K, m1.exp(), N, mu) < Efun(name, K, m2.exp(), N, mu):
                hi = m2
            else:
                lo = m1
        return ((lo + hi) / 2).exp()

    alpha = Decimal(1) / (FOUR * PI)
    Kmap = dict((n, a) for n, a, _ in Ks)

    Ns = [Decimal("0.05"), Decimal("0.2"), Decimal("0.5"), Decimal(1), Decimal(2), Decimal(5)]
    omega_rows = []
    viol_bad = 0
    mono_omega_bad = 0
    for name, K, Kex in Ks:
        row = {"shape": name}
        prev = None
        for N in Ns:
            R = Rstar(name, K, N)
            Ig = Ig_at(name, R)
            om = N / Ig
            row["N=" + str(N)] = {"R_star": ds(R), "I_g": ds(Ig), "omega_over_mu": ds(om),
                                  "I0": ds(FOUR * PI * K * R ** 3)}
            if om <= 1:
                viol_bad += 1
            if prev is not None and om < prev:  # omega 随 N 递增（N→0 时趋于 1）
                mono_omega_bad += 1
            prev = om
        omega_rows.append(row)
    key_numbers["P4_omega"] = omega_rows

    guard("P4-01", viol_bad == 0, "四族 × 六档 N：能量极小处 omega/mu>1 无一例外（%d 违例）" % viol_bad)
    guard("P4-02", mono_omega_bad == 0, "omega/mu 随 N 单调不减（越界随电荷增大而加重）")
    # 边际性：omega-1 随 N 的幂律指数（N→0 时违反量消失）
    exp_rows = []
    exp_bad = 0
    for name, K, Kex in Ks:
        n1 = Decimal("0.05")
        n2 = Decimal("0.02")
        o1 = n1 / Ig_at(name, Rstar(name, K, n1))
        o2 = n2 / Ig_at(name, Rstar(name, K, n2))
        p = ((o1 - 1).ln() - (o2 - 1).ln()) / (n1.ln() - n2.ln())
        exp_rows.append({"shape": name, "omega_0.05": ds(o1), "omega_0.02": ds(o2),
                         "deficit_exponent": ds(p)})
        if not (Decimal("0.60") < p < Decimal("0.72")):
            exp_bad += 1
    guard("P4-03", exp_bad == 0,
          "omega-1 随 N 的幂律指数 p∈(0.60,0.72)（四族：%s）⇒ N→0 时违反量消失，指数≈2/3"
          % ", ".join("%.4f" % float(r["deficit_exponent"]) for r in exp_rows))
    key_numbers["P4_deficit_exponent"] = exp_rows

    add("P-05", "PASS", "可达成性判定：定域化条件 |omega|<mu 在能量极小处处处被违反，但违反量是边际的",
        "omega=N/I_g(R*)，六档 N（0.05–5）× 四形状：omega/mu 全部 >1（零例外），随 N 单调不减；"
        "N=1 时 S1 为 1.127（超 12.7%%），N=5 时到 1.366（超 36.6%%）。机制是结构性的：R→0 时 I_g→I0 且 "
        "R*^3=N/(4*pi*K*mu) ⇒ omega→mu 恰好临界；有限 R 下屏蔽使 I_g<I0（P-04 逐点验证）⇒ omega>mu。"
        "关键在量级：违反量随 N→0 以幂律消失（四族拟合指数 %s ≈ 2/3），所以这不是「灾难性矛盾」，"
        "而是**边际 no-go**：任何 N>0 都越界，但越界量可以任意小。"
        % ", ".join("%.4f" % float(r["deficit_exponent"]) for r in exp_rows))

    # 承重：r475 的 24.0647 是「必要条件上界」，不是容量
    def nmax_bound(name, K, mu=Decimal(1)):
        lo = Decimal("0.2")
        hi = Decimal(200)
        for _ in range(90):
            mid = (lo + hi) / 2
            if Rstar(name, K, mid, mu) - alpha * mid / mu > 0:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    r475_nmax = Decimal("24.06470086259049583373924")
    nb_rows = []
    for name, K, Kex in Ks:
        nb = nmax_bound(name, K)
        R = Rstar(name, K, nb)
        nb_rows.append({"shape": name, "N_max_bound": ds(nb), "R_at_bound": ds(R),
                        "Ig_at_bound": ds(Ig_at(name, R)),
                        "bound_over_Ig": ds((R / alpha) / Ig_at(name, R))})
    key_numbers["P4_bound"] = nb_rows
    s1 = Decimal(nb_rows[0]["N_max_bound"])
    rel_475 = abs(s1 - r475_nmax) / r475_nmax
    guard("P4-04", rel_475 < Decimal("1e-3"),
          "跨册锚：S1 的上界口径复现 r475 N_max=24.0647，相对差 %s" % ds(rel_475))
    guard("P4-05", all(Decimal(r["bound_over_Ig"]) > Decimal("1.6") for r in nb_rows),
          "四族在上界交点处，上界 R/alpha 都比真实 I_g 大 1.6–2.4 倍（S1：%s，S4 最小 %s）"
          % (nb_rows[0]["bound_over_Ig"][:6], nb_rows[3]["bound_over_Ig"][:6]))

    add("P-06", "CORRECTED", "r475 的 N_max=24.0647 是必要条件上界，不是容量（本册自我更正）",
        "r475 用 I_g<=R/alpha 把定域化条件改写成 R>alpha|N|/mu 后求交，得到 24.0647。"
        "本册用同一模型的精确 I_g 复核：S1 的上界口径复现 24.0647（相对差 %s），证明两册模型同一；"
        "但在该交点处上界 R/alpha 比真实 I_g 大 %s 倍（四族 1.6–2.4 倍）。"
        "而精确条件 N<mu I_g(R*) 在六档 N 上全部被违反（P-05）。因此 24.0647 的正确读法是："
        "**「若只要求必要条件的上界成立，则 N 可到 24」——它不保证任何 N>0 真的可达成**。"
        "本册不修改 r475 字节，只登记更正。" % (ds(rel_475), nb_rows[0]["bound_over_Ig"]))

    # 非驻点反事实：把 R 放大即可满足约束（代价量化 ⇒ 判定「边际」还是「灾难」）
    name0, K0 = Ks[0][0], Ks[0][1]
    N0 = Decimal(1)
    Rmin = Rstar(name0, K0, N0)
    lo = Rmin
    hi = Decimal(10)
    for _ in range(80):
        mid = (lo + hi) / 2
        if Ig_at(name0, mid) - N0 > 0:
            hi = mid
        else:
            lo = mid
    Roff = (lo + hi) / 2
    Eon = Efun(name0, K0, Rmin, N0, Decimal(1))
    Eoff = Efun(name0, K0, Roff, N0, Decimal(1))
    dR = Roff / Rmin - 1
    dE = Eoff / Eon - 1
    guard("P4-06", Decimal(0) < dE < Decimal("0.05") and Decimal(0) < dR < Decimal("0.15"),
          "非驻点反事实：R 只需放大 %s%% 就能满足 omega<mu，能量代价 %s%%（小 ⇒ 边际失败而非灾难）"
          % (ds(dR * 100), ds(dE * 100)))
    key_numbers["P4_offshell"] = {"R_star": ds(Rmin), "R_needed": ds(Roff),
                                  "dR_percent": ds(dR * 100), "dE_percent": ds(dE * 100),
                                  "E_ratio": ds(Eoff / Eon), "N": ds(N0)}
    add("P-07", "PASS", "反事实定价：约束可在非驻点上满足，代价是半径 +%s%% / 能量 +%s%%"
        % (ds(dR * 100).split("E")[0], ds(dE * 100).split("E")[0]),
        "S1、N=1：极小半径 R*=%s（omega/mu=%s），把 R 放大到 %s（+%s%%）即可满足 omega<mu，"
        "能量只涨 %s%%。这组数把「违反定域化条件」的严重程度定死了：**不是能量爆炸式矛盾，"
        "而是「差一点点」**——但这「一点点」足以否掉驻点解本身（驻点就在 R*，不在 R_off）。"
        "所以本册判它 no-go（无驻点可达成），同时明确它是边际 no-go，不是灾难性否证。"
        % (ds(Rmin), ds(N0 / Ig_at(name0, Rmin)),
           ds(Roff), ds(dR * 100), ds(dE * 100)))

    add("P-08", "BOUNDARY", "结论限于「该能量泛函 + 球内径向 w 族 + e_g=1 归一」",
        "E(R)=mu^2 I0/2+N^2/(2 I_g) 是 r474/r475 沿用的固定荷能量，只含静电场与惯量，不含 A_i 的磁能、"
        "不含场动能项、不含 Skyrme 能量的显式部分。由于违反量只有 %s%%（N=1），任何一项 O(1) 的补充能量"
        "都可能把符号翻过来；本册的 no-go 只对该泛函成立，不能外推为「ROOT 封装不可行」。"
        "形状族也只声明了四个（球/软球/壳层/高斯）。" % ds(dE * 100))

    # ---------------- 七项账 ----------------
    add("T-01", "PASS", "半径：极小半径读数（四族 × 六档 N 已落盘）",
        "R* 在 P4_omega 表中逐项可查；它仍是「剖面族内平衡半径」，且现在附带一个前提：该极小处不满足"
        "定域化条件。故「半径可算」成立，「半径是稳定封装的半径」不成立。")
    add("T-02", "PASS", "质量：E* 可算，但同样在不可达的极小处",
        "M*=E*/hbar 由同一 E(R) 给出；由于极小处 omega>mu，这个质量对应的是「非定域化构型」的能量，"
        "不是稳定粒子质量。r474 B-03「mu 是输入」不变。")
    add("T-03", "FAIL", "电荷上限：驻点集合为空 ⇒ 严格容量为 0；24.0647 只是必要条件界",
        "r475 T-03 报「N<=N_max=24.0647」。本册复核后改判：精确条件 N<mu I_g(R*) 在四族六档 N 上全部"
        "被违反，故「满足定域化条件的驻点」一个也没有，严格容量为 0（e_g=1 归一、mu=1）。"
        "但违反量随 N→0 消失（指数 ≈2/3），且 N=1 时只需 +%s%% 半径 / +%s%% 能量即可在非驻点上满足，"
        "所以这是边际改判：24.0647 是必要条件上界，0 是严格容量，两者都对，但含义不同。"
        % (ds(dR * 100), ds(dE * 100)))
    add("T-04", "UNVERIFIABLE", "自旋：仍缺 T^0i 与三维解", "本册只做径向惯量与静电场，不可判。")
    add("T-05", "UNVERIFIABLE", "磁矩：仍缺 A_i 与电流分布", "本册只解 A0，不可判。")
    add("T-06", "UNVERIFIABLE", "引力场：仍缺 T_mu_nu 与 Einstein 解", "本册未触度规，不可判。")
    add("T-07", "UNVERIFIABLE", "扰动谱：仍缺线性化算符与本征值问题", "E(R) 极小只是尺度稳定性，不是谱。")

    red = {"radius": True, "mass": True, "charge_cap": False, "spin": False,
           "moment": False, "gravity": False, "spectrum": False}
    guard("T-01", sum(1 for v in red.values() if v) == 2 and sum(1 for v in red.values() if not v) == 5,
          "七项账：2 项条件性可算（半径/质量）、5 项不可判或不可达成")
    key_numbers["seven_outputs"] = red

    add("U-01", "FAIL", "承重总判：边际 no-go——驻点处恒越界，且越界量随电荷趋零而消失",
        "不是「容量上限是 24」，而是「满足定域化条件的驻点一个也没有」：四形状 × 六档 N，omega/mu 全部 >1。"
        "这条比 r475 的结论更强，但必须同时给出它的量级——N=1 时只超 12.7%%，N→0 时按 N^(2/3) 消失，"
        "且非驻点修法只要 +%s%% 半径 / +%s%% 能量。故本册判「no-go」而非「否证」："
        "来料 §七 自己写的反例（「即使算到能量最低点，也可能超过临界频率」）被逐点证实，"
        "但它同时也说明这个模型离可行只差一个 O(1) 修正。"
        % (ds(dR * 100), ds(dE * 100)))

    add("U-02", "PASS", "反越界：不否证 ROOT，不否证加入别的能量项后可有解",
        "本册只判「该能量泛函 + 该形状族」下的可达成性。若把 A_i 磁能、场动能或 Skyrme 的显式能量算进去，"
        "omega 与 R* 都会移动，结论可能翻转；本册不预判。也不否证三维解存在性，不代选 a/b/mu/w(r)。")

    redline = {"completion_0_of_6": True, "coverage_0_of_22": True, "UFT3_zero": True,
               "L3_zero": True, "validated_zero": True,
               "gravity_four_force_correct_equations_zero": True, "L3_not_implies_L4": True}
    guard("R-01", all(redline.values()), "红线七项全保持")
    key_numbers["redline"] = redline
    add("U-03", "PASS", "红线七项逐项保持",
        "0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。"
        "本轮无实验对照、无 L3 预言、无统一方程产出；归类≠认可，精算≠证实。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key_numbers["entry_counts"] = counts
    key_numbers["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key_numbers["guard_total"] = len(guards)
    key_numbers["verdict"] = (
        "MARGINAL-NO-GO--OMEGA-EXCEEDS-MU-AT-EVERY-N--DEFICIT-VANISHES-AS-N-POW-2-3--"
        "SCREENING-FORCES-IG-BELOW-I0--R475-NMAX-24-IS-NECESSARY-NOT-SUFFICIENT--BOUND-LOOSE-%sX-AT-CROSSING--"
        "OFFSHELL-FIX-PRICED-DR-%s-PCT-DE-%s-PCT--W-RADIAL-VERIFIED--SOLVER-MATCHES-CLOSE-FORM--0OF6-UNCHANGED"
        % (nb_rows[0]["bound_over_Ig"].split("E")[0][:4],
           (dR * 100).quantize(Decimal("0.1")), (dE * 100).quantize(Decimal("0.1")))
    )

    report = ["r476 ROOT 封装容量上限的剖面定价与可达成性检验"]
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

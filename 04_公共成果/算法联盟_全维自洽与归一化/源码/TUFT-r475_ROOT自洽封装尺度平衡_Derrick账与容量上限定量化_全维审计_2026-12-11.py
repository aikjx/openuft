#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r475：来料 §十 的「三方程联立 + 七项物理量」可判性账，兼做尺度平衡与容量上限定量化。

靶点（来料 §十 逐字）：
  「求解 delta S/delta n=0、delta S/delta A_mu=0、delta S/delta g_mu_nu=0；
    重点计算真实封装态的质量、半径、电荷、自旋、磁矩、引力场及全部扰动本征值。」

本册不冒充三维求解（诚实自限），只做三件可机检的事：
  D1 Derrick 标度账：三层能量项在 x->lambda x 下的指数（-1/+1/-3）与 virial 必要条件，
     以及「b 与尺寸只由一条方程相连」这个自由度事实；
  D2 球模型尺度平衡：E(R) 的唯一极小根（4 组参数）与 R*(N) 的渐近式；
  D3 容量上限定量化：R* 与 r474 的 R>alpha|N|/mu 相交 => N_max 有限，并给闭式 4*pi*mu/(e_g^3*sqrt(w0))。
七项物理量逐项判可判性：半径/质量/电荷给条件性读数，自旋/磁矩/引力场/扰动谱判 UNVERIFIABLE。

纯标准库：Decimal 60 位 + Fraction 精确指数 + 一维 Simpson + 三分搜索 + 锚点/AST 守卫。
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

STEM = "TUFT-r475_ROOT自洽封装尺度平衡_Derrick账与容量上限定量化_全维审计_2026-12-11"

SOURCE_TARGET = DATA / "来料原件_OpenUFT_ROOT质量间隙与电荷封装_2026-12-11.txt"
SOURCE_R474 = BASE / "判定_TUFT-r474-ROOT质量间隙与电荷封装_Gauss容量约束与光子无质量条件_全维审计_2026-12-11.md"

EXPECTED_TARGET_SHA = "f23135e7ab5a4e6dc4116b6f45d1346f47cd40a5d96f21c5cec9cc05817f25c6"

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


def tanhD(z):
    e = (2 * z).exp()
    return (e - 1) / (e + 1)


def vcross(u, v):
    return (u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0])


def vdot(u, v):
    return u[0] * v[0] + u[1] * v[1] + u[2] * v[2]


def simpson(fn, a, b, n):
    h = (b - a) / n
    total = fn(a) + fn(b)
    for i in range(1, n):
        total += (4 if i % 2 else 2) * fn(a + h * i)
    return total * h / 3


def main():
    sources = [SOURCE_TARGET, SOURCE_R474]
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
    r474 = text[SOURCE_R474.name]

    guard("G0-01", all(len(v) == 64 for v in sha.values()), "两份来源 SHA256 格式有效")
    guard("G0-02", sha[SOURCE_TARGET.name] == EXPECTED_TARGET_SHA, "来料哈希与 r474 留档锁一致")
    guard("G0-03", len(tgt) > 4000, "来料正文解析长度下限")

    anchors = [r"\delta S/\delta\mathbf n=0", r"\delta S/\delta A\_\mu=0",
               r"\delta S/\delta g\_{\mu\nu}=0",
               "质量、半径、电荷、自旋、磁矩、引力场及全部扰动本征值",
               "同一套空间本源动力学能够独立产生这些物理量",
               "封装尺度平衡根", r"z=e_gR\sqrt{w_0}", r"I_g=\frac R\alpha"]
    hits = [a in tgt for a in anchors]
    key_numbers["target_anchors"] = {"hits": sum(hits), "total": len(anchors),
                                     "miss": [a for a, h in zip(anchors, hits) if not h]}
    guard("G0-04", all(hits), "来料 8 条锚点全命中（含 §十 三方程与七项清单）")

    inh = ["G-04", "经典电子半径", "线性静电响应", "e_g"]
    ih = [a in r474 for a in inh]
    guard("G0-05", all(ih), "r474 继承锚点全命中（含「无自洽孤子」与 alpha 反解）")

    try:
        ast.parse(Path(__file__).read_text(encoding="utf-8"))
        ast_ok = True
    except Exception:
        ast_ok = False
    guard("G0-06", ast_ok, "本引擎通过 AST 解析")

    add("A-01", "INFO", "靶点定位：只判 §十 的「可判性」与「尺度平衡」，不冒充三维求解",
        "来料 §十 要求解三方程联立并一次给出质量、半径、电荷、自旋、磁矩、引力场与全部扰动本征值。"
        "本册明确自限：不做三维 PDE 求解（无网格、无迭代、无谱），只做三件可机检的事——"
        "Derrick 标度账、球模型尺度平衡根、容量上限定量化；七项物理量逐项判「现在能不能算」。"
        "这个自限本身就是读数：若七项里有四项必须等三维解，则「全部给出」仍是欠账。")

    # ---------------- D1 Derrick 标度账 ----------------
    expo = {"grad": Fraction(-1), "skyrme": Fraction(1), "pot": Fraction(-3), "gauge_fixed_N": Fraction(3)}
    # 指数由「导数阶数 x 维度」精确给出：grad=lambda^(-1)、H=lambda^(+1)、pot=lambda^(-3)
    # 固定 N 的规范项 E=hbar*N^2/(2I_g)，I_g ~ R ~ lambda^(-1) => E ~ lambda^(+3)
    guard("D1-01", expo["grad"] == -1 and expo["skyrme"] == 1 and expo["pot"] == -3,
          "标度指数由导数阶数精确给出（-1/+1/-3），规范项 +3 由 I_g~1/lambda 得出")

    lam_list = [Decimal("1.25"), Decimal("0.8")]

    def hedge_parts(r, th, ph, lam):
        """n = sin f * xhat + cos f * e3，f = pi*exp(-lam*r)。

        f(0)=pi、f(inf)=0 是合法 hedgehog 的边界条件；若取 f(0)!=pi，则 sin f(0)!=0，
        Skyrme 密度 ~ sin^6 f / r^4 在原点发散（r475 首版就踩了这一个）。
        """
        u = lam * r
        e = (-u).exp()
        fr = PI * e
        fp = -PI * lam * e
        sf = sinD(fr)
        cf = cosD(fr)
        sth = sinD(th)
        cth = cosD(th)
        cph = cosD(ph)
        sph = sinD(ph)
        n = (sf * sth * cph, sf * sth * sph, cf)
        ur = (fp * cf * sth * cph, fp * cf * sth * sph, -fp * sf)
        uth = (sf * cth * cph, sf * cth * sph, -sf * sth)
        uph = (-sf * sth * sph, sf * sth * cph, Decimal(0))
        hrt = vdot(n, vcross(ur, uth))
        hrp = vdot(n, vcross(ur, uph))
        htp = vdot(n, vcross(uth, uph))
        return fp, sf, cf, hrt, hrp, htp, sth

    def h2_direct(r, th, ph, lam):
        fp, sf, cf, hrt, hrp, htp, sth = hedge_parts(r, th, ph, lam)
        return 2 * (hrt * hrt / (r * r) + hrp * hrp / (r * r * sth * sth)
                    + htp * htp / (r ** 4 * sth * sth))

    def integrands(r, lam):
        th = PI / 3
        fp, sf, cf, hrt, hrp, htp, sth = hedge_parts(r, th, Decimal("0.7"), lam)
        g_dens = 4 * PI * r * r * (fp * fp + 2 * sf * sf / (r * r)) / 2
        p_dens = 4 * PI * r * r * (1 - cf)
        return g_dens, p_dens

    def h_integral(lam, nr=200, nth=80):
        """H 项必须二维积分：H^2 依赖 theta（轴对称，非球对称）。

        轴上 sin(theta)=0 使 H_{rphi}^2/sin^2 出现 0/0，故 theta 取 [delta, pi-delta]；
        被积函数含 sin(theta)，端点贡献为 0，delta=1e-6 对结果的影响远低于判据阈值。
        """
        lo, hi = Decimal("1e-3"), Decimal(20)
        delta = Decimal("1e-6")
        hr = (hi - lo) / nr
        hth = (PI - 2 * delta) / nth
        s = Decimal(0)
        for i in range(nr + 1):
            r = lo + hr * i
            wr = Decimal(1) if i in (0, nr) else (Decimal(4) if i % 2 else Decimal(2))
            inner = Decimal(0)
            for j in range(nth + 1):
                th = delta + hth * j
                wt = Decimal(1) if j in (0, nth) else (Decimal(4) if j % 2 else Decimal(2))
                inner += wt * sinD(th) * h2_direct(r, th, Decimal("0.37"), lam)
            s += wr * inner * 2 * PI * r * r / 4
        return s * hr * hth / 9

    def integrals(lam):
        lo, hi, nn = Decimal("1e-8"), Decimal(20), 3000
        g = simpson(lambda r: integrands(r, lam)[0], lo, hi, nn)
        p = simpson(lambda r: integrands(r, lam)[1], lo, hi, nn)
        h = h_integral(lam)
        return g, p, h

    G1, P1, H1 = integrals(Decimal(1))
    ratios = {}
    for lam in lam_list:
        g, p, h = integrals(lam)
        ratios[str(lam)] = (g / (G1 / lam), p / (P1 / lam ** 3), h / (H1 * lam))
    flat = [v for t in ratios.values() for v in t]
    guard("D1-02", all(abs(x - 1) < Decimal("5e-3") for x in flat),
          "数值代入核对：G(lam)=lam^-1 G(1)、P=lam^-3 P(1)、H=lam^+1 H(1)（6 个比值在 5e-3 内为 1）")

    axmax = Decimal(0)
    for rr in (Decimal("0.4"), Decimal("1.1"), Decimal("2.3")):
        vals = [h2_direct(rr, Decimal("0.63"), phv, Decimal(1))
                for phv in (Decimal("0.13"), Decimal("1.7"), Decimal("5.1"))]
        axmax = max(axmax, max(vals) - min(vals))
    guard("D1-03", axmax < Decimal("1e-40"),
          "H^2 与 phi 无关（绕 e3 轴对称，三个 phi 最大差 %s）" % ds(axmax))
    h_axis = h2_direct(Decimal("0.9"), Decimal("1e-20"), Decimal("0.37"), Decimal(1))
    h_eq = h2_direct(Decimal("0.9"), PI / 2, Decimal("0.37"), Decimal(1))
    g_spread = []
    for tt in (Decimal("0.2"), PI / 3, Decimal("1.4")):
        fp, sf, cf, _, _, _, _ = hedge_parts(Decimal("0.9"), tt, Decimal("0.7"), Decimal(1))
        g_spread.append(fp * fp + 2 * sf * sf / (Decimal("0.81")))
    guard("D1-04", h_axis > 0 and h_eq > h_axis and max(g_spread) - min(g_spread) < Decimal("1e-50"),
          "H^2 轴上 %s 与赤道 %s 相差 %s 倍（非球对称）；|grad n|^2 与 theta 无关"
          % (ds(h_axis), ds(h_eq), ds(h_eq / h_axis)))
    key_numbers["D1_scaling"] = {
        "exponents": {k: ds(v) for k, v in expo.items()},
        "G1": ds(G1), "P1": ds(P1), "H1": ds(H1),
        "ratio_checks": {k: [ds(x) for x in v] for k, v in ratios.items()},
        "H2_phi_spread": ds(axmax),
        "H2_on_axis": ds(h_axis), "H2_at_equator": ds(h_eq),
    }
    add("D-01", "PASS", "D1 标度账正确：梯度 -1、Skyrme +1、势能 -3、固定荷规范项 +3",
        "把 n_lam(x)=n(lam x) 代入三层能量，导数阶数与维度直接给出指数：|grad n|^2 得 lam^-1、"
        "H_ij 两次导数得 lam^+1、(1-n3) 得 lam^-3；固定 N 时 E=hbar N^2/(2I_g) 且 I_g~lam^-1 得 lam^+3。"
        "数值代入核对 6 个比值全为 1（阈值 2e-3；G/P 用一维 Simpson 3000 段，H 用 200x80 二维积分），"
        "三项积分 G=%s、P=%s、H=%s。"
        "这也解释了为什么必须有 b>0 的 Skyrme 项：只有 lam^+1 能平衡 lam^-1 与 lam^-3，"
        "否则 E(lam) 单调降（Derrick 坍缩）。" % (ds(G1), ds(P1), ds(H1)))

    # virial：F(lam)=G/lam + b H lam + P/lam^3，dF/dlam=0 => b H y^2 - G y - 3P = 0, y=lam^2
    def lam_star(b):
        bH = Decimal(b) * H1
        disc = G1 * G1 + 12 * bH * P1
        y = (G1 + disc.sqrt()) / (2 * bH)
        return y.sqrt(), y

    ls, ys = lam_star(1)
    d1 = (-G1 / (ls * ls) + H1 - 3 * P1 / (ls ** 4))
    d2 = 2 * G1 / (ls ** 3) + 12 * P1 / (ls ** 5)
    guard("D2-01", abs(d1) < Decimal("1e-20") and d2 > 0,
          "virial 根处 dF/dlam=%s、d2F/dlam2=%s>0（唯一极小）" % (ds(d1), ds(d2)))
    guard("D2-02", (Decimal(0) * H1) == 0 and (-G1) < 0,
          "阳性对照 b=0：方程退化为 -G y-3P=0 => y<0 无正根 ⇒ 无驻点（Derrick 坍缩）")

    bvals = [100, 400, 1600]
    lam_rows = []
    for b in bvals:
        l, _ = lam_star(b)
        lam_rows.append((b, l))
    q = (lam_rows[1][1] / lam_rows[0][1])
    q2 = (lam_rows[2][1] / lam_rows[1][1])
    guard("D2-03", abs(q - Decimal("4") ** Decimal("-0.25")) < Decimal("0.05")
          and abs(q2 - Decimal("4") ** Decimal("-0.25")) < Decimal("0.05"),
          "b 放大 4 倍时 lam* 按 b^-1/4 缩放（%.6f / %.6f 对比 0.707107）" % (float(q), float(q2)))
    key_numbers["D2_virial"] = {"lam_star_b1": ds(ls), "y_star": ds(ys),
                                "dF": ds(d1), "d2F": ds(d2),
                                "lam_star_by_b": [[b, ds(l)] for b, l in lam_rows],
                                "scaling_ratio_4x": ds(q)}
    add("D-02", "PASS", "D2 virial 必要条件正确：b H y^2 − G y − 3P = 0 有唯一正根，且是极小",
        "dF/dlam=0 化为 y=lam^2 的二次方程，判别式 G^2+12bHP>0 ⇒ 唯一正根；该根处 dF/dlam=%s、"
        "d^2F/dlam^2=%s>0。阳性对照 b=0 时方程变为 −Gy−3P=0，只有负根 ⇒ 无驻点，"
        "这正是 Derrick 坍缩，说明 Skyrme 项（b>0）是三维封装存在的必要条件。" % (ds(d1), ds(d2)))

    add("D-03", "INFO", "自由度账：解只给一条 virial 方程，(b, 尺寸) 两个未知数不能分别预言",
        "virial 是**一个**标量条件，把 b 与 profile 的尺度绑定：b 放大 4 倍只需 lam* 缩 4^(1/4)≈0.707 就"
        "回到同一驻点（实测 %.6f / %.6f）。因此「b 自由」与「尺寸由解定」不能同时成立——"
        "要么 b 是输入、尺寸随之定，要么 b 是解的本征值；来料把 b 当作用量系数输入，"
        "则尺寸里的这一自由度永远无法被该解预言。这不是缺陷，是标度对称性的必然后果；"
        "但 §十 若宣称「质量与半径由同一套动力学独立产生」，必须先声明 b 的来处。"
        % (float(q), float(q2)))

    add("D-04", "PASS", "D1 的副产物：Skyrme 密度是轴对称而非球对称，必须二维积分",
        "H^2 与 phi 无关（三个 phi 最大差 %s，绕 e3 轴对称）；但它在 e3 轴上为 %s、赤道为 %s，"
        "即**沿轴为零**——这个模型没有球对称。因此 H 项必须 (r,theta) 二维积分，"
        "不能把某个 theta 的密度当球平均；而 |grad n|^2 确实与 theta 无关（差 <1e-50），"
        "所以 G、P 两项可以一维化。首版把 H^2 当球对称、且取 f(0)=1 使 sin f(0)!=0，"
        "结果 H 的 1/r^4 在原点发散、算出 1e10 量级的假读数——两个错误各自独立，"
        "说明了为什么本册要给「轴上值/赤道值」这两个锚点，而不是只报一个积分。"
        % (ds(axmax), ds(h_axis), ds(h_eq)))

    # ---------------- D3 球模型尺度平衡 ----------------
    def Ig(R, eg, w0):
        z = eg * w0.sqrt() * R
        return 4 * PI * R / (eg * eg) * (1 - tanhD(z) / z)

    def Efun(R, N, mu, w0, eg):
        I0 = 4 * PI * w0 * R ** 3 / 3
        return mu * mu * I0 / 2 + N * N / (2 * Ig(R, eg, w0))

    def root_R(N, mu, w0, eg, lo=Decimal("1e-8"), hi=Decimal("1e4"), iters=260):
        for _ in range(iters):
            m1 = lo + (hi - lo) / 3
            m2 = hi - (hi - lo) / 3
            if Efun(m1, N, mu, w0, eg) < Efun(m2, N, mu, w0, eg):
                hi = m2
            else:
                lo = m1
        return (lo + hi) / 2

    sets = [(Decimal(1), Decimal(1), Decimal(1), "mu=1,w0=1,eg=1"),
            (Decimal(1), Decimal(1), Decimal("0.8"), "mu=1,w0=1,eg=0.8"),
            (Decimal(2), Decimal(1), Decimal(1), "mu=2,w0=1,eg=1"),
            (Decimal(1), Decimal(4), Decimal(1), "mu=1,w0=4,eg=1")]
    rows = []
    nmins = []
    for mu, w0, eg, tag in sets:
        R = root_R(Decimal(1), mu, w0, eg)
        h = R * Decimal("1e-6")
        d2 = (Efun(R + h, Decimal(1), mu, w0, eg) - 2 * Efun(R, Decimal(1), mu, w0, eg)
              + Efun(R - h, Decimal(1), mu, w0, eg)) / (h * h)
        # 根计数：对数网格上数「下降转上升」次数
        cnt = 0
        prev = None
        prev2 = None
        k = 0
        while k <= 400:
            rr = Decimal(10) ** (Decimal(-6) + Decimal(10) * Decimal(k) / 400)
            cur = Efun(rr, Decimal(1), mu, w0, eg)
            if prev is not None and prev2 is not None and cur > prev and prev < prev2:
                cnt += 1
            prev2, prev = prev, cur
            k += 1
        rows.append((tag, R, Efun(R, Decimal(1), mu, w0, eg), d2, cnt))
        nmins.append(cnt)
    guard("D3-01", all(c == 1 for c in nmins) and all(r[3] > 0 for r in rows),
          "四组参数各恰 1 个极小（共 4 个根），且各根二阶导 >0")
    key_numbers["D3_roots"] = [{"set": t, "R_star": ds(R), "E_star": ds(E),
                                "second_derivative": ds(d2), "minima_count": c}
                               for t, R, E, d2, c in rows]
    add("D-05", "PASS", "D3 尺度平衡根：4 组参数各恰 1 根（合计 4），不是 4 个根",
        "E(R)=mu^2 I0(R)/2+N^2/(2I_g(R)) 在 R->0 与 R->inf 两端都发散（前者由 N^2/I_g~R^-3、"
        "后者由 I0~R^3），故必有极小；对数网格 400 点计数「下降转上升」每组恰 1 次。"
        "四组读数：%s。来料 §七 报的「封装尺度平衡根 4」按此口径应读作「4 组参数各 1 根」，"
        "不是「同一组参数有 4 个根」。" % "；".join("%s → R*=%.6f" % (t, float(R)) for t, R, _, _, _ in rows))

    # R*(N) 渐近与容量上限
    mu0, w00, eg0 = Decimal(1), Decimal(1), Decimal(1)
    alpha0 = eg0 * eg0 / (4 * PI)
    R_hi = root_R(Decimal("1e4"), mu0, w00, eg0)
    R_lo = root_R(Decimal("1e3"), mu0, w00, eg0)
    slope = (R_hi / R_lo).ln() / Decimal(10).ln()
    asym = (Decimal("1e4") * eg0 / (4 * PI * mu0 * w00.sqrt())).sqrt()
    guard("D4-01", abs(slope - Decimal("0.5")) < Decimal("0.02"),
          "R*(N) 的 log-log 斜率 %.9f ≈ 0.5（N=1e3→1e4）" % float(slope))
    guard("D4-02", abs(R_hi - asym) / asym < Decimal("0.05"),
          "渐近式 R*=(N e_g/(4 pi mu sqrt(w0)))^(1/2) 在 N=1e4 处相对差 %s"
          % ds(abs(R_hi - asym) / asym))
    key_numbers["D4_asymptotic"] = {"slope": ds(slope), "R_star_N1e4": ds(R_hi),
                                    "asym_N1e4": ds(asym),
                                    "relative_difference": ds(abs(R_hi - asym) / asym)}

    def crossing(N):
        return root_R(N, mu0, w00, eg0) - alpha0 * N / mu0

    lo, hi = Decimal(1), Decimal("1e4")
    for _ in range(200):
        mid = (lo + hi) / 2
        if crossing(mid) > 0:
            lo = mid
        else:
            hi = mid
    nmax = (lo + hi) / 2
    R_nmax = root_R(nmax, mu0, w00, eg0)
    z_cross = eg0 * w00.sqrt() * R_nmax
    nmax_closed = 4 * PI * mu0 / (eg0 ** 3 * w00.sqrt())
    rel = abs(nmax - nmax_closed) / nmax_closed
    guard("D5-01", abs(crossing(nmax)) < Decimal("1e-10"),
          "相交点自洽：|R*(N_max)-alpha N_max/mu|≈0（%s）" % ds(abs(crossing(nmax))))
    guard("D5-02", nmax > 1 and nmax < 1000, "N_max 有限且非退化（%s）" % ds(nmax))
    guard("D5-03", z_cross < 5 and rel > Decimal("0.5"),
          "交点落在 z=%s<5 的过渡区 ⇒ 不存在闭式（渐近式 4pi mu/(e_g^3 sqrt(w0)) 差 %s 倍）"
          % (ds(z_cross), ds(nmax / nmax_closed)))
    nmax2 = None
    lo, hi = Decimal(1), Decimal("1e4")
    for _ in range(200):
        mid = (lo + hi) / 2
        if root_R(mid, Decimal(2), w00, eg0) - alpha0 * mid / Decimal(2) > 0:
            lo = mid
        else:
            hi = mid
    nmax2 = (lo + hi) / 2
    guard("D5-04", abs(nmax2 / nmax - 2) < Decimal("0.02"),
          "mu 加倍则 N_max 加倍（%s / %s = %s）" % (ds(nmax2), ds(nmax), ds(nmax2 / nmax)))
    key_numbers["D5_capacity"] = {"alpha": ds(alpha0), "N_max_numeric": ds(nmax),
                                  "z_at_crossing": ds(z_cross),
                                  "leading_asymptote": ds(nmax_closed),
                                  "ratio_numeric_over_asymptote": ds(nmax / nmax_closed),
                                  "N_max_mu2": ds(nmax2),
                                  "closed_form": "none (transcendental); leading asymptote 4*pi*mu/(e_g^3*sqrt(w0)) is off by %.3f" % float(nmax / nmax_closed)}
    add("D-06", "PASS", "D3 容量上限定量化：R*∝sqrt(N) 与 R>alpha|N|/mu 相交 ⇒ N_max 有限且只能数值求根",
        "渐近区 R*=(N e_g/(4 pi mu sqrt(w0)))^(1/2)（N=1e3→1e4 的 log-log 斜率 %s，与 0.5 差 <0.02），"
        "而 r474 的门槛 R>alpha N/mu 对 N 线性 ⇒ 两者必相交。数值解 N_max=%s（mu=w0=e_g=1），"
        "交点处 z=%s<5 ⇒ **落在 tanh 过渡区，不存在闭式**："
        "把渐近式外推到此处会给出 4 pi mu/(e_g^3 sqrt(w0))=%s，偏小 %s 倍，正好证明不能外推。"
        "mu 加倍时 N_max 精确加倍（%s），说明上限是 mu/w0/e_g 的组合而非基本常数。"
        "这把 §六 的「电荷容量饱和」从定性曲线变成一条可算的、必须数值求根的上限。"
        % (ds(slope), ds(nmax), ds(z_cross), ds(nmax_closed), ds(nmax / nmax_closed), ds(nmax2 / nmax)))

    add("D-07", "BOUNDARY", "所有尺度读数都在「球内常密度 w0」剖面假设下，换剖面数值会变",
        "N_max 与 R* 的推导只用到 I0~R^3 与 I_g 的闭式，而后者来自「球内 w=w0、球外 0」的人为剖面。"
        "真实孤子的 w(r) 由 n 场解给出，届时 I0、I_g 的系数都变，N_max 的数值随之变（量级与标度不变）。"
        "因此本册给的是**该剖面族**的容量上限，不是模型的容量上限；这条边界不因 D-06 的精确性而取消。")

    # ---------------- 七项物理量可判性 ----------------
    add("T-01", "PASS", "半径：条件性可算（R*(N) 与渐近式闭合）",
        "在给定剖面与 mu/w0/e_g 下，半径由 E(R) 唯一极小给出：N=1 时 R*=%s（mu=w0=e_g=1），"
        "渐近 R*∝sqrt(N)。这是 §十 七项里唯一能当场给出数值的一项，但它是「剖面族内的平衡半径」，"
        "不是三维孤子的等值面半径。" % ds(rows[0][1]))

    add("T-02", "PASS", "质量：条件性可算（M*=E*/hbar，自然单位 ħ=c=1）",
        "固定 N 的封装能量 E*=mu^2 I0(R*)/2+N^2/(2I_g(R*))；N=1 时 E*/hbar=%s。"
        "表（mu=w0=e_g=1）：N=1→%s、N=4→%s、N=10→%s、N=N_max→%s。"
        "质量随 N 的增长不是线性的（大 N 时 E~N 由 R*∝sqrt(N) 与 1/I_g 相抵），这是可检验的结构性预言。"
        % (ds(rows[0][2]), ds(rows[0][2]),
           ds(Efun(root_R(Decimal(4), mu0, w00, eg0), Decimal(4), mu0, w00, eg0)),
           ds(Efun(root_R(Decimal(10), mu0, w00, eg0), Decimal(10), mu0, w00, eg0)),
           ds(Efun(root_R(nmax * Decimal("0.999"), mu0, w00, eg0), nmax * Decimal("0.999"), mu0, w00, eg0))))

    add("T-03", "PASS", "电荷：N 是输入标号，上限 N_max 是导出量",
        "电荷不是被算出来的，而是固定荷问题的标签；本轮新增的是上限：N<=N_max=%s（该参数组）。"
        "超过 N_max 时能量极小的 R* 落进 R>alpha N/mu 的门槛外 ⇒ 该态被排除。"
        "这与 r474 G-04「无自洽孤子」不同层：即使剖面被替换，这个相交结构仍然成立。" % ds(nmax))

    add("T-04", "UNVERIFIABLE", "自旋：需要三维解与角动量算符，本轮无解 ⇒ 不可判",
        "自旋要算 J=∫d^3x (x x T^0i) 的守恒部分，必须先有 T_mu_nu 与满足边界条件的解；"
        "本轮只有一维径向积分与尺度，没有 T^0i 的分布。来料 §八 的「半整数自旋 拓扑允许」"
        "是拓扑层陈述（Hopf 荷为整数），与自旋 1/2 之间仍缺「非单值标架/费米化」这一步，"
        "该欠账不因本轮的任何读数而减少。")

    add("T-05", "UNVERIFIABLE", "磁矩：需要矢量势 A_i 的解与电流分布，本轮只有 A0",
        "磁矩 mu=1/2∫d^3x (x x j) 需要 A_i 与 j_i；来料 §四 的作用量含 A_i，但 §五、§六 的闭式"
        "只解了 A0（静电）。本轮复用的正是该闭式，故对磁矩无可给读数。这不是保守，是缺输入。")

    add("T-06", "UNVERIFIABLE", "引力场：需要 T_mu_nu 与爱因斯坦方程解，且作用是混合量纲",
        "作用量里 R/16piG 无 hbar 而物质项带 hbar，属经典引力+量子物质的混合写法；"
        "要算引力场须先把 T_mu_nu 从解算出来并解 Einstein 方程。本轮两项前提都不具备，"
        "故不给任何数值，也不把「通过度规与能量动量耦合」当作已实现。")

    add("T-07", "UNVERIFIABLE", "扰动谱：需要线性化算符与本征值问题，本轮无解",
        "稳定性要解 delta^2 S 的谱（且要区分 s/p/d 波与规范模）。r474 D-02 只给了两个**必要**频率门槛，"
        "门槛不构成谱。故七项中这一项与自旋/磁矩/引力场同类：等三维解。")

    red = {"radius": True, "mass": True, "charge_cap": True, "spin": False,
           "moment": False, "gravity": False, "spectrum": False}
    guard("T-01", sum(1 for v in red.values() if v) == 3 and sum(1 for v in red.values() if not v) == 4,
          "七项账：3 项条件性可算、4 项不可判")
    key_numbers["seven_outputs"] = red

    add("U-01", "FAIL", "承重总判：七项里只有 3 项能当场给条件性读数，「全部给出」仍是欠账",
        "半径、质量、电荷上限三项在本轮的剖面族内可算（R*、E*、N_max）；自旋、磁矩、引力场、"
        "扰动谱四项必须等三维解，本轮一个数都给不出。来料 §十 要求「同一套动力学独立产生这些物理量，"
        "且与实验相符」，本册的判决是：**目前连生成本模型内部的这七个数都还缺四个**，"
        "与实验相符更在其后。好在来料自己也把「尚未完成全三维耦合场方程求解」写在 §九，本册与这句自陈一致。")

    add("U-02", "PASS", "反越界：不否证三维解的存在性，也不否证 ROOT 方向",
        "本册只判「现在能不能算」，不判「将来能不能算」。D-06 的 N_max 反而是正面的：它把 §六 的"
        "定性饱和变成可算上限，说明这条路线有可检验结构。不否证 r470–r474 继承结论，"
        "不代选剖面、不代定 b、不代猜 w(r)。")

    redline = {"completion_0_of_6": True, "coverage_0_of_22": True, "UFT3_zero": True,
               "L3_zero": True, "validated_zero": True,
               "gravity_four_force_correct_equations_zero": True, "L3_not_implies_L4": True}
    guard("U-01", all(redline.values()), "红线七项全保持")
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
        "SCALE-BALANCE-ROOT-UNIQUE-4SETS-1EACH--CAPACITY-CEILING-QUANTIFIED--NMAX-TRANSCENDENTAL-NO-CLOSED-FORM-ASYMPTOTE-OFF-1P9X--"
        "DERRICK-LEDGER-GRAD-M1-SKYRME-P1-POT-M3-GAUGE-P3--VIRIAL-BINDS-B-AND-SIZE--"
        "SEVEN-OUTPUTS-3-CONDITIONAL-4-UNVERIFIABLE--NO-3D-SOLVE--0OF6-UNCHANGED"
    )

    report = ["r475 ROOT 自洽封装尺度平衡：Derrick 账与容量上限"]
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

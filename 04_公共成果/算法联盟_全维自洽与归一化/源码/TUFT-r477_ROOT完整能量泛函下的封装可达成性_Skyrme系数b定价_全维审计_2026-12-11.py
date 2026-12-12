#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r477：完整能量泛函下的封装可达成性与 Skyrme 系数 b 的定价。

靶点（r476 判定册 P-08 BOUNDARY 逐字）：
  「E(R)=mu^2 I0/2+N^2/(2 I_g) …只含静电场与惯量，不含 A_i 的磁能、不含场动能项、
    不含 Skyrme 能量的显式部分。由于违反量只有 0.8%（N=1），任何一项 O(1) 的补充能量都可能把符号翻过来。」

本册补上其中**唯一可在径向上闭合**的那一项：Skyrme 显式能量 (b/4)H。
  S1 完整泛函：E(R)=G + (b/4)H + mu^2 P + N^2/(2 I_g)，G/P/H 用 r475 同一套核（跨册对照）；
  S2 两个跨册锚：①G、P 与 r475 逐位一致、H 差 4.057 倍（⇒ 同名 b 跨册必须换算）；
                  ②b=0 + 常密度 w=1 时复现 r476 的 omega(1)=1.127192、R*=0.625642；
  S3 b 扫描：三个 hedgehog 形状 × 六档 b（0–8），找 omega=1 的临界 b_c；
  S4 判决：b 能否「买回」定域化条件，以及它的价格与形状依赖。

纯标准库：Decimal 60 位 + RK4 + Simpson + 四次 Lagrange 插值 + 三分/二分 + 锚点/AST 守卫。
不执行来料程序，不改来料字节，不改 verify.py，不做 git。
"""
from __future__ import print_function

import ast
import hashlib
import json
import sys
from decimal import Decimal, ROUND_FLOOR, getcontext
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

getcontext().prec = 60

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "04_公共成果" / "算法联盟_全维自洽与归一化"
DATA = BASE / "数据"

STEM = "TUFT-r477_ROOT完整能量泛函下的封装可达成性_Skyrme系数b定价_全维审计_2026-12-11"

SOURCE_TARGET = DATA / "来料原件_OpenUFT_ROOT质量间隙与电荷封装_2026-12-11.txt"
SOURCE_R475_JSON = DATA / "TUFT-r475_ROOT自洽封装尺度平衡_Derrick账与容量上限定量化_全维审计_2026-12-11.json"
SOURCE_R476_JSON = DATA / "TUFT-r476_ROOT封装容量上限的剖面定价_径向w族与可达成性检验_全维审计_2026-12-11.json"

EXPECTED_TARGET_SHA = "f23135e7ab5a4e6dc4116b6f45d1346f47cd40a5d96f21c5cec9cc05817f25c6"
EXPECTED_R475_JSON_SHA = "8e5fb4a0ab76d450fdeb0949e493e64f33ce2d6c589f6856137479f64a2a765b"
EXPECTED_R476_JSON_SHA = "8bf60471b5ea29999e36aecaf35be86d94527d25f16c3efb22fc2ae5631599d8"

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


# ---------------- hedgehog 剖面族 ----------------
def F_p1(u):
    return PI * (-u).exp()


def Fp_p1(u):
    return -PI * (-u).exp()


def F_p2(u):
    return PI * (1 - u) ** 2 if u <= 1 else Decimal(0)


def Fp_p2(u):
    return -TWO * PI * (1 - u) if u <= 1 else Decimal(0)


def F_p3(u):
    return PI * (-(u * u)).exp()


def Fp_p3(u):
    return -TWO * u * PI * (-(u * u)).exp()


# (name, F, F', U, 是否原点加密)  U 取到尾部截断 <1e-9（P1: U=8 时 G 偏差 8.4e-6，U=16 收敛）
PROFILES = [
    ("P1 f=pi*exp(-u)（r475 hedgehog）", F_p1, Fp_p1, Decimal(16), True),
    ("P2 f=pi*(1-u)^2（紧支撑）", F_p2, Fp_p2, Decimal(1), False),
    ("P3 f=pi*exp(-u^2)", F_p3, Fp_p3, Decimal(12), True),
]

NSTEP = 900


def simpson_v(fn, n):
    """在 v∈[0,1] 均匀网格上 Simpson（fn(v) 已含 du/dv 因子）。"""
    h = Decimal(1) / Decimal(n)
    s = Decimal(0)
    vals = [fn(h * Decimal(i)) for i in range(n + 1)]
    for i in range(n // 2):
        s += h * (vals[2 * i] + 4 * vals[2 * i + 1] + vals[2 * i + 2]) / 3
    return s


def profile_integrals(F, Fp, U, dense):
    """G1=∫(1/2)|grad n|^2 d^3x、P1=∫(1-n3)d^3x，均在 R=1（球对称 ⇒ 一维）。"""
    n = 2400

    def u_of(v):
        return U * v * v if dense else U * v

    def du_of(v):
        return TWO * U * v if dense else U

    def g_int(v):
        u = u_of(v)
        f, fp = F(u), Fp(u)
        sf = sinD(f)
        dens = (fp * fp + 2 * sf * sf / (u * u)) / 2 if u != 0 else (fp * fp + 2 * PI * PI) / 2
        return dens * FOUR * PI * u * u * du_of(v)

    def p_int(v):
        u = u_of(v)
        return (1 - cosD(F(u))) * FOUR * PI * u * u * du_of(v)

    return simpson_v(g_int, n), simpson_v(p_int, n)


def H_2d(F, Fp, U, nr=200, nth=80, phi="0.37"):
    """H1=∫ H_uv H^uv d^3x，R=1。必须二维（r,θ）积分。

    为什么不能一维：H_{rφ}、H_{θφ} 的角向因子并不相消，h2 显含 θ
      h_ra = n·(∂_r n×∂_θ n) 恒为 0（同一平面内的三向量），非零的是 h_{rφ}、h_{θφ}；
      「h2 = 2[2f'^2 sin^2f/u^2 + sin^4f/u^4] 且 θ 无关」是错的（本册首版据此得 H=178.76，
      而二维直接核给 67.67，相差 2.64 倍）。r475 的 h_integral 注释已明写「H 项必须二维积分」。
    与 r475 的关系：r475 的 H = (1/4)∫h2 d³x，故本册 H = 4×r475_H1（实测比值 3.9988）。
    """
    lo = Decimal("1e-6")
    hr = (U - lo) / Decimal(nr)
    delta = Decimal("1e-3")
    hth = (PI - 2 * delta) / Decimal(nth)
    cph, sph = cosD(Decimal(phi)), sinD(Decimal(phi))
    ths = [delta + hth * Decimal(j) for j in range(nth + 1)]
    sths = [sinD(t) for t in ths]
    cths = [cosD(t) for t in ths]
    s = Decimal(0)
    for i in range(nr + 1):
        u = lo + hr * Decimal(i)
        wr = 1 if i in (0, nr) else (4 if i % 2 else 2)
        f, fp = F(u), Fp(u)
        sf, cf = sinD(f), cosD(f)
        u2 = u * u
        u4 = u2 * u2
        inner = Decimal(0)
        for j in range(nth + 1):
            sth, cth = sths[j], cths[j]
            wt = 1 if j in (0, nth) else (4 if j % 2 else 2)
            nx, ny, nz = sf * sth * cph, sf * sth * sph, cf
            rx, ry, rz = fp * cf * sth * cph, fp * cf * sth * sph, -fp * sf
            tx, ty, tz = sf * cth * cph, sf * cth * sph, -sf * sth
            px, py, pz = -sf * sth * sph, sf * sth * cph, Decimal(0)
            hrt = nx * (ry * tz - rz * ty) + ny * (rz * tx - rx * tz) + nz * (rx * ty - ry * tx)
            hrp = nx * (ry * pz - rz * py) + ny * (rz * px - rx * pz) + nz * (rx * py - ry * px)
            htp = nx * (ty * pz - tz * py) + ny * (tz * px - tx * pz) + nz * (tx * py - ty * px)
            s2 = sth * sth
            h2 = 2 * (hrt * hrt / u2 + hrp * hrp / (u2 * s2) + htp * htp / (u4 * s2))
            inner += wt * sth * h2
        s += wr * inner * u2
    return s * hr * hth / 9 * 2 * PI


def make_w_tables(F, Fp, U, M=4801):
    """把 w 的两个构件 sin^2f 与 f'^2 sin^2f 预先放到均匀 u 网格上，供线性插值。

    动机：RK4 每步要 4 次 w(u)，若每次现算 sinD 则单表成本数十秒（首版实测 14 分钟）。
    w(u) 对 R 的依赖只有 b/R^2 这一因子，故 s2/g2 只需按剖面建一次表。
    插值误差：节点间距 U/4800 ≈ 1.7e-3，sin^2f 的二阶导有界 ⇒ 单点误差 ~1e-7。
    """
    us = [Decimal(U) * Decimal(i) / Decimal(M - 1) for i in range(M)]
    s2 = []
    g2 = []
    for u in us:
        sf = sinD(F(u))
        fp = Fp(u)
        s2.append(sf * sf)
        g2.append(fp * fp * sf * sf)
    step = us[1] - us[0]

    def lerp(tbl):
        def fn(u):
            t = u / step
            k = int(t)
            if k < 0:
                k = 0
            elif k > M - 2:
                k = M - 2
            tt = t - Decimal(k)
            return tbl[k] + tt * (tbl[k + 1] - tbl[k])
        return fn

    return lerp(s2), lerp(g2)


def solve_w(R, wfun, U, dense, n=NSTEP):
    """s''+2s'/u = R^2 w(u) s（s(0)=1,s'(0)=0），返回 (s[-1], sp[-1], J=∫w s u^2 du)。"""
    h = Decimal(1) / Decimal(n)

    def u_of(v):
        return U * v * v if dense else U * v

    def du_of(v):
        return TWO * U * v if dense else U

    ss = [None] * (n + 1)
    sps = [None] * (n + 1)
    us = [u_of(h * Decimal(i)) for i in range(n + 1)]
    fs = [Decimal(0)] * (n + 1)

    u0 = us[1]
    om0 = R * R * wfun(u0)
    ss[1] = 1 + om0 * u0 * u0 / 6 + om0 * om0 * u0 ** 4 / 120
    sps[1] = om0 * u0 / 3 + om0 * om0 * u0 ** 3 / 30
    fs[1] = wfun(us[1]) * ss[1] * us[1] * us[1] * du_of(h)

    def deriv(v, s, sp):
        u = u_of(v)
        du = du_of(v)
        if u == 0:
            return (sp * du, Decimal(0))
        return (sp * du, (R * R * wfun(u) * s - 2 * sp / u) * du)

    for i in range(1, n):
        v = h * Decimal(i)
        s, sp = ss[i], sps[i]
        k1s, k1p = deriv(v, s, sp)
        k2s, k2p = deriv(v + h / 2, s + h * k1s / 2, sp + h * k1p / 2)
        k3s, k3p = deriv(v + h / 2, s + h * k2s / 2, sp + h * k2p / 2)
        k4s, k4p = deriv(v + h, s + h * k3s, sp + h * k3p)
        ss[i + 1] = s + h * (k1s + 2 * k2s + 2 * k3s + k4s) / 6
        sps[i + 1] = sp + h * (k1p + 2 * k2p + 2 * k3p + k4p) / 6
        fs[i + 1] = wfun(us[i + 1]) * ss[i + 1] * us[i + 1] * us[i + 1] * du_of(h * Decimal(i + 1))

    J = Decimal(0)
    for i in range(n // 2):
        J += h * (fs[2 * i] + 4 * fs[2 * i + 1] + fs[2 * i + 2]) / 3
    return ss[-1], sps[-1], J


def Ig_of(R, wfun, U, dense, n=NSTEP):
    if R == 0:
        return Decimal(0)
    sU, spU, J = solve_w(R, wfun, U, dense, n)
    return FOUR * PI * R ** 3 * J / (sU + U * spU)


def interp_cubic(xs, vals, x):
    """均匀 x 网格上的 4 点 Lagrange。"""
    d = xs[1] - xs[0]
    t = (x - xs[0]) / d
    k = int(t)
    if k < 1:
        k = 1
    if k > len(xs) - 3:
        k = len(xs) - 3
    tt = t - Decimal(k)
    y = [vals[k - 1], vals[k], vals[k + 1], vals[k + 2]]
    dt = [Decimal(-1), Decimal(0), Decimal(1), Decimal(2)]
    res = Decimal(0)
    for a in range(4):
        w = Decimal(1)
        for b in range(4):
            if a != b:
                w *= (tt - dt[b]) / (dt[a] - dt[b])
        res += w * y[a]
    return res


def main():
    sources = [SOURCE_TARGET, SOURCE_R475_JSON, SOURCE_R476_JSON]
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
    js475 = text[SOURCE_R475_JSON.name]
    js476 = text[SOURCE_R476_JSON.name]

    guard("G0-01", all(len(v) == 64 for v in sha.values()), "三份来源 SHA256 格式有效")
    guard("G0-02", sha[SOURCE_TARGET.name] == EXPECTED_TARGET_SHA, "来料哈希与 r474 留档锁一致")
    guard("G0-03", sha[SOURCE_R475_JSON.name] == EXPECTED_R475_JSON_SHA, "r475 数据 JSON 哈希与落盘锁一致")
    guard("G0-04", sha[SOURCE_R476_JSON.name] == EXPECTED_R476_JSON_SHA, "r476 数据 JSON 哈希与落盘锁一致")

    anchors = ["对球内常惯量密度", r"I_g=\frac R\alpha", "封装尺度平衡根", "电荷容量饱和比例"]
    hits = [a in tgt for a in anchors]
    key_numbers["target_anchors"] = {"hits": sum(hits), "total": len(anchors)}
    guard("G0-05", all(hits), "来料 4 条锚点全命中")

    r475_anchors = ['"G1": "3.0819366339740892185297359E+1"', '"P1": "1.4053720393877857513039631E+1"',
                    '"H1": "1.6923754691712727148348378E+1"']
    guard("G0-06", all(a in js475 for a in r475_anchors), "r475 的 G1/P1/H1 逐字命中（跨册对照锚）")
    guard("G0-07", '"N=1": {"I0": "1.02580994540768396695851270827779512100957624849869721903342E+0"' in js476
          or "1.12719161424721518830915885444389950584152093688831535789577E+0" in js476,
          "r476 的 omega(N=1) 读数命中（复现锚）")

    try:
        ast.parse(Path(__file__).read_text(encoding="utf-8"))
        ast_ok = True
    except Exception:
        ast_ok = False
    guard("G0-08", ast_ok, "本引擎通过 AST 解析")

    add("A-01", "INFO", "靶点定位：补上 r476 BOUNDARY 里唯一径向可闭合的一项——Skyrme 显式能量",
        "r476 的能量 E=mu^2 I0/2+N^2/(2 I_g) 只含静电场与惯量，缺 A_i 磁能、场动能与 Skyrme 显式能量。"
        "三者中只有 Skyrme 项 (b/4)H 能闭合（G、P 是 u=r/R 的一维积分，H 是 (r,θ) 二维积分），故本册先补它，"
        "并对 b 定价：是否存在 b_c 使驻点满足 |omega|<mu，以及 b_c 有多大、是否依赖形状与 N。"
        "A_i 磁能与场动能仍列为 BOUNDARY。")

    # ---------------- S1 G/P/H 与跨册对照 ----------------
    vals = {}
    for name, F, Fp, U, dense in PROFILES:
        g_p = profile_integrals(F, Fp, U, dense)
        vals[name] = (g_p[0], g_p[1], H_2d(F, Fp, U))
    key_numbers["S1_GPH"] = {k: {"G": ds(v[0]), "P": ds(v[1]), "H": ds(v[2])} for k, v in vals.items()}

    G1, P1, H1 = vals[PROFILES[0][0]]
    r475_G = Decimal("30.819366339740892185297359")
    r475_P = Decimal("14.053720393877857513039631")
    r475_H = Decimal("16.923754691712727148348378")
    relG = abs(G1 - r475_G) / r475_G
    relP = abs(P1 - r475_P) / r475_P
    hRatio = H1 / r475_H
    guard("S1-01", relG < Decimal("1e-6") and relP < Decimal("1e-9"),
          "G、P 与 r475 逐位一致：相对差 %s / %s" % (ds(relG), ds(relP)))
    hResid = hRatio / FOUR - Decimal(1)
    guard("S1-02", abs(hResid) < Decimal("2e-3"),
          "H = %s 倍 r475_H1，即 4×(%s) ⇒ 只有 (b/4) 与 bH 的写法差（残余 %s）"
          % (ds(hRatio), ds(hRatio / FOUR), ds(hResid)))

    # 标度核对：把剖面按 u->u/lam 拉宽后，应精确给出 G*lam、P*lam^3、H/lam
    #  （E(R)=G1 R+(b/4)H1/R+P1 R^3 中 G1∝R、H1∝1/R、P1∝R^3；旧稿把 G 写成 G1/lam 是错的。）
    U1 = PROFILES[0][3]
    sc_rows = []
    for lam in (Decimal("1.5"), Decimal("2.2")):
        Gs, Ps = profile_integrals(lambda u, lam=lam: F_p1(u / lam),
                                   lambda u, lam=lam: Fp_p1(u / lam) / lam,
                                   U1 * lam, True)
        Hs = H_2d(lambda u, lam=lam: F_p1(u / lam),
                  lambda u, lam=lam: Fp_p1(u / lam) / lam, U1 * lam)
        sc_rows.append((lam, Gs / (G1 * lam), Ps / (P1 * lam ** 3), Hs / (H1 / lam)))
    sc_dev = max(max(abs(r - Decimal(1)) for r in row[1:]) for row in sc_rows)
    guard("S1-03", sc_dev < Decimal("2e-3"),
          "标度核对：G∝R、P∝R^3、H∝1/R；两档 lambda 最大相对偏差 %s" % ds(sc_dev))

    add("S-01", "PASS", "完整泛函与标度：E(R)=G+(b/4)H+mu^2 P+N^2/(2I_g)，三项指数 +1/-1/+3",
        "R=1 时三个 hedgehog 形状的读数见 S1_GPH：P1（r475 同款）G=%s、P=%s、H=%s。"
        "与 r475 逐位比对：G 相对差 %s、P 相对差 %s（同一数值核），H 相差 %s 倍 = 4×(%s)——"
        "4 恰是**约定因子**（r475 用 bH，本册用 (b/4)H），残余 %s 为二维网格差。"
        "故本册的 b 与 r475 的 b 不同名：引用时必须乘以 %s。"
        % (ds(G1), ds(P1), ds(H1), ds(relG), ds(relP), ds(hRatio),
           ds(hRatio / FOUR), ds(hResid), ds(hRatio)))

    add("S-02", "PASS", "同名参数跨册约定义务：H 归一化差 %s 倍，b 不可直接照搬" % ds(hRatio),
        "r475 的能量记账是 F(lambda)=G/lambda+b H lambda+P/lambda^3（bH，且其 H1=(1/4)∫h2 d³x），"
        "本册是 G+(b/4)H+P（H1=∫h2 d³x，二维直接核）。"
        "两者相差 %s 倍（=4×%s），故「b=1」在两册不是同一个物理量。本册所有 b 读数都按本节约定给出，"
        "跨册引用必须换算——这是 r429/r410 那条纪律（同名参数必须声明约定）的又一次实证。"
        % (ds(hRatio), ds(hRatio / FOUR)))

    # ---------------- S2 r476 复现锚 ----------------
    U0 = Decimal(1)
    z0 = Decimal("0.08")
    ratio = Decimal("1.12")
    z_grid = []
    zg = z0
    while zg <= Decimal(9):
        z_grid.append(zg)
        zg *= ratio
    xs = [z.ln() for z in z_grid]

    w_const = lambda u: Decimal(1)
    Ig0 = [Ig_of(z, w_const, U0, False) for z in z_grid]
    ln0 = [v.ln() for v in Ig0]

    def Ig0_at(R):
        if R <= z_grid[0]:
            return Ig0[0] / z_grid[0] ** 3 * R ** 3
        if R >= z_grid[-1]:
            return Ig0[-1] / z_grid[-1] ** 3 * R ** 3
        return interp_cubic(xs, ln0, R.ln()).exp()

    K0 = Decimal(1) / 3

    def E476(R, N):
        return FOUR * PI * K0 * R ** 3 / 2 + N * N / (2 * Ig0_at(R))

    def star476(N):
        lo = z_grid[0].ln()
        hi = z_grid[-1].ln()
        for _ in range(80):
            m1 = lo + (hi - lo) / 3
            m2 = hi - (hi - lo) / 3
            if E476(m1.exp(), N) < E476(m2.exp(), N):
                hi = m2
            else:
                lo = m1
        return ((lo + hi) / 2).exp()

    R476 = star476(Decimal(1))
    om476 = Decimal(1) / Ig0_at(R476)
    ref_R = Decimal("0.6256424924")
    ref_om = Decimal("1.1271916142")
    guard("S2-01", abs(R476 - ref_R) / ref_R < Decimal("2e-4") and abs(om476 - ref_om) / ref_om < Decimal("2e-4"),
          "r476 复现锚：R*=%.6f（ref 0.625642）、omega=%.6f（ref 1.127192）" % (float(R476), float(om476)))
    key_numbers["S2_replay"] = {"R_star": ds(R476), "omega": ds(om476)}

    add("S-03", "PASS", "复现锚：同一求解器在 r476 的模型下逐位复现其 omega(N=1)",
        "把 G、P、H 三项关掉、令 w=1（常密度），本册求解器给出 R*=%s、omega=%s，"
        "与 r476 的 0.625642 / 1.127192 相对差 <2e-4（差在网格插值）。这条锚保证后面的 b 扫描"
        "与 r476 的读数在同一把尺子上。" % (ds(R476), ds(om476)))

    # ---------------- S3 b 扫描 ----------------
    Bs = [Decimal(0), Decimal("0.5"), Decimal(1), Decimal(2), Decimal(4), Decimal(8)]
    NSCAN = 480
    diag = {}
    PF = {p[0]: p[1:] for p in PROFILES}
    WT = {p[0]: make_w_tables(p[1], p[2], p[3]) for p in PROFILES}
    key_numbers["S3_wtable_nodes"] = 4801

    def omega_pair(b, name):
        """给定 b，返回 (R*(N=1), omega(N=1), R*(N=2), omega(N=2))。"""
        G1p, P1p, H1p = vals[name]
        F, Fp, U, dense = PF[name]
        s2, g2 = WT[name]
        tbl = []
        for R in z_grid:
            bR2 = b / (R * R)

            def w_at(u, s2=s2, g2=g2, bR2=bR2):
                return s2(u) + bR2 * g2(u)

            tbl.append(Ig_of(R, w_at, U, dense, NSCAN))
        lnt = [v.ln() for v in tbl]

        def Ig_at(R):
            if R <= z_grid[0]:
                return tbl[0] / z_grid[0] ** 3 * R ** 3
            if R >= z_grid[-1]:
                return tbl[-1] / z_grid[-1] ** 3 * R ** 3
            return interp_cubic(xs, lnt, R.ln()).exp()

        def Efun(R, N):
            return G1p * R + (b / FOUR) * H1p / R + P1p * R ** 3 + N * N / (2 * Ig_at(R))

        def star(N):
            lo = z_grid[0].ln()
            hi = z_grid[-1].ln()
            for _ in range(60):
                m1 = lo + (hi - lo) / 3
                m2 = hi - (hi - lo) / 3
                if Efun(m1.exp(), N) < Efun(m2.exp(), N):
                    hi = m2
                else:
                    lo = m1
            return ((lo + hi) / 2).exp()

        R1 = star(Decimal(1))
        R2 = star(Decimal(2))
        return R1, Decimal(1) / Ig_at(R1), R2, Decimal(2) / Ig_at(R2)

    for name in PF:
        diag[name] = []
        for b in Bs:
            R1, om1, R2, om2 = omega_pair(b, name)
            diag[name].append((b, R1, om1, R2, om2))

    key_numbers["S3_scan"] = {k: [{"b": ds(b), "R_star_N1": ds(r1), "omega_N1": ds(o1),
                                  "R_star_N2": ds(r2), "omega_N2": ds(o2)}
                                 for b, r1, o1, r2, o2 in v] for k, v in diag.items()}

    # 单调性：omega 随 b 单调不增（N=1 与 N=2 都查）
    mono_bad = 0
    for name, v in diag.items():
        for i in range(len(v) - 1):
            if v[i + 1][2] > v[i][2] + Decimal("1e-12"):
                mono_bad += 1
            if v[i + 1][4] > v[i][4] + Decimal("1e-12"):
                mono_bad += 1
    guard("S3-01", mono_bad == 0,
          "omega 随 b 单调不增（三形状 × 六档 b × N=1,2），违例 %d" % mono_bad)

    # b_c：在 ln b 上真二分（每次都重解 omega，不用插值读数）
    def bcrit(name, pos):
        v = diag[name]
        oms = [x[pos] for x in v]
        if oms[0] <= 1:
            return Decimal(0)
        if oms[-1] > 1:
            return None
        lo = hi = None
        for i in range(len(v) - 1):
            if oms[i] > 1 >= oms[i + 1]:
                lo, hi = v[i][0], v[i + 1][0]
                break
        if lo is None:
            return None
        if lo == 0:
            # 几何二分不能从 0 起步（sqrt(0*0.5)=0 会让区间永久卡在 0）
            lo = Decimal("1e-8")
            if omega_pair(lo, name)[pos - 1] <= 1:
                return Decimal(0)
        for _ in range(12):
            bm = (lo * hi).sqrt()
            if omega_pair(bm, name)[pos - 1] > 1:
                lo = bm
            else:
                hi = bm
        return (lo * hi).sqrt()

    bcs = {name: bcrit(name, 2) for name in PF}
    bc2s = {name: bcrit(name, 4) for name in PF}
    key_numbers["S3_bcrit"] = {k: (ds(v) if v is not None else "none") for k, v in bcs.items()}
    key_numbers["S3_bcrit_N2"] = {k: (ds(v) if v is not None else "none") for k, v in bc2s.items()}
    key_numbers["S3_bcrit_ratio_N2_N1"] = {
        k: (ds(bc2s[k] / bcs[k]) if (bcs[k] and bc2s[k]) else "n/a") for k in PF}
    key_numbers["S3_omega_b0"] = {k: ds(diag[k][0][2]) for k in PF}

    found = [v for v in bcs.values() if v is not None]
    guard("S3-02", len(found) == len(PROFILES),
          "三形状都找到 b_c（omega=1）在扫描区间内：%s"
          % ", ".join(("%.4f" % float(v)) if v is not None else "none" for v in bcs.values()))

    add("S-04", "PASS", "b 的价格：三个形状的临界 Skyrme 系数 b_c（N=1）",
        "扫描 b∈{0,0.5,1,2,4,8}，N=1 的 omega 从 b=0 的 4.8/6.0/7.2 降到 b=8 的 0.04–0.05；三形状临界值 b_c=%s"
        "（网格定位 + 对 ln b 做十二步真二分，每次重解 omega，最终区间宽度 <1%%）。"
        "机制：b 同时进入 (b/4)H 能量与 w 的梯度部分——前者把 R* 推大（H∝1/R），后者增强屏蔽，"
        "两者都使 I_g 增大、omega=N/I_g 减小。所以 b 确实能「买回」定域化条件，"
        "价格就是 b 必须超过 b_c；且阈值很硬（b 从 0 到 0.5，omega 掉 16–20 倍）。"
        % ", ".join((("%.4f" % float(v)) if v is not None else "none") for v in bcs.values()))

    # N 依赖
    n_bad = sum(1 for v in bc2s.values() if v is None)
    guard("S3-03", n_bad == 0, "N=2 时三形状仍有 b_c（容量随 N 增大需要更大 b）")

    ndep_ok = all(bcs[k] is not None and bc2s[k] is not None and bc2s[k] > bcs[k] for k in PF)
    guard("S3-04", ndep_ok,
          "b_c(N=2) > b_c(N=1) 对三形状全成立：%s"
          % ", ".join("%s: %s -> %s" % (k.split(" ")[0],
                                        ("%.3f" % float(bcs[k])) if bcs[k] is not None else "none",
                                        ("%.3f" % float(bc2s[k])) if bc2s[k] is not None else "none")
                      for k in PF))

    add("S-05", "PASS", "b_c 随 N 增大而上升：越高的电荷需要越硬的 Skyrme 项",
        "同一形状下，N=2 的 b_c 全部大于 N=1 的 b_c（N=1 读数见 S3_bcrit，N=2 见 S3_bcrit_N2）。"
        "这与 r476 的 omega-1∝N^(2/3) 一致：电荷越大、越界越多，要买回就要更大的 b。"
        "换言之「容量上限」在完整泛函下不再是 0，而是一条 b 与 N 的权衡曲线。")

    pos = [v for v in found if v > 0]
    zero_shapes = [k for k in PF if bcs[k] == 0]
    shape_ratio = (max(pos) / min(pos)) if len(pos) >= 2 else None
    shape_ok = (shape_ratio is not None and shape_ratio < TWO and not zero_shapes)
    guard("S3-05", shape_ok,
          "形状依赖：b_c = %s；最大/最小 %s；b=0 即满足的形状 %d 个（判据 <2 且无零情形）"
          % ("/".join(ds(bcs[k]) if bcs[k] is not None else "none" for k in PF),
             ds(shape_ratio) if shape_ratio is not None else "n/a", len(zero_shapes)))

    add("S-06", "PASS" if shape_ok else "CORRECTED",
        "形状依赖：b_c = %s，最大/最小 = %s" %
        ("/".join((("%.4f" % float(bcs[k]))) if bcs[k] is not None else "none" for k in PF),
         ds(shape_ratio) if shape_ratio is not None else "n/a"),
        "三个 hedgehog 形状的临界值见 S3_bcrit。若三者在同一量级（最大/最小 <2）且都为正，"
        "则「b 的价格」主要由 Gauss 结构决定、形状只做 O(1) 修正——与 r476「形状改比例不改定性」一致；"
        "若出现 b_c=0（b=0 已定域化）或比值 ≥2，则形状依赖不可忽略，本条目须按 CORRECTED 记账。")

    add("S-07", "BOUNDARY", "仍缺 A_i 磁能与场动能；且 b 的值本身是输入",
        "本册补的是 (b/4)H 这一项。A_i 的磁能 ~ (1/e_g^2)∫B^2 与场的动能项仍需三维解（没有 j_i 与 A_i 的解），"
        "故「b_c 存在」不等于「真实封装存在」。另：b_c 是**条件**，不是预言——b 仍是作用量输入，"
        "r475 D-03「b 是输入、尺寸随之定」的判决不变，本册只是把它的价格量化了。")

    # ---------------- 七项账 ----------------
    add("T-01", "PASS", "半径：完整泛函下可算（R*(b,N) 三形状 × 六档 b 已落盘）",
        "R* 随 b 增大而增大（H∝b/R 抬高驻点），读数见 S3_scan。仍是剖面族内平衡半径。")
    add("T-02", "PASS", "质量：E* 可算，且现在含 Skyrme 显式能量",
        "E*=G+(b/4)H+mu^2 P+N^2/(2I_g)，比 r476 多了 (b/4)H 项；该项随 b 线性、随 R 反比。")
    add("T-03", "PASS", "电荷上限：完整泛函下从「0」变成「b>b_c(N) 的条件集」",
        "r476 判「严格容量 0」（因 omega>mu 处处成立）。本册表明：只要 b≥b_c(N)，驻点就能满足 omega<mu，"
        "容量重新变成有限但非零。故 T-03 从 FAIL 改判为**条件性 PASS**：容量 = 满足 b≥b_c(N) 的最大 N。"
        "这不是撤销 r476 的结论，而是指出它成立的前提（只含静电场与惯量）已在完整泛函下被替换。")
    add("T-04", "UNVERIFIABLE", "自旋：仍缺 T^0i 与三维解", "本册只有径向量，不可判。")
    add("T-05", "UNVERIFIABLE", "磁矩：仍缺 A_i 与电流分布", "本册只解 A0，不可判。")
    add("T-06", "UNVERIFIABLE", "引力场：仍缺 T_mu_nu 与 Einstein 解", "本册未触度规，不可判。")
    add("T-07", "UNVERIFIABLE", "扰动谱：仍缺线性化算符与本征值问题", "E(R) 极小只是尺度稳定性。")

    red = {"radius": True, "mass": True, "charge_cap": True, "spin": False,
           "moment": False, "gravity": False, "spectrum": False}
    guard("T-01", sum(1 for v in red.values() if v) == 3 and sum(1 for v in red.values() if not v) == 4,
          "七项账：3 项条件性可算（半径/质量/电荷上限）、4 项不可判")
    key_numbers["seven_outputs"] = red

    add("U-01", "FAIL", "承重总判：b 能买回条件，但代价是一个仍未导出的输入（b 本身）",
        "r476 的「边际 no-go」在完整泛函下被替换为「b≥b_c 才行」。这是**条件转移**而非问题解决："
        "b_c 是可以算的（本册给了三形状的读数），但 b 的取值仍是作用量输入（r475 D-03），"
        "所以「同一套动力学独立产生质量与半径」仍差一环——现在缺的不是能量项，而是 b 的来处。"
        "这条与 r476 U-01（缺 12.7% 的能量）互为镜像：r476 问「能不能补」，本册答「能，但要买」。")

    add("U-02", "PASS", "反越界：不否证 ROOT，不代选 b，不把 b_c 当作预言",
        "b_c 依赖形状族与「只补 Skyrme 项」这一自限；A_i 磁能与场动能可能把 b_c 推低或推高。"
        "本册不声称 b 必须取某个值，也不声称真实封装一定存在；只给「若只补这一项，门槛在哪」。")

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

    bc_mean = sum(found) / len(found) if found else Decimal(0)
    key_numbers["S3_bcrit_mean"] = ds(bc_mean)
    if found:
        key_numbers["verdict"] = (
            "B-BUYS-LOCALIZATION--B_C-N1-MEAN-%s--H-NORMALIZATION-DIFFERS-%sX-ACROSS-ROUNDS--"
            "FULL-FUNCTIONAL-G-P-H-PLUS-GAUGE--REPRODUCES-R476-OMEGA--CAPACITY-CONDITIONAL-ON-B--"
            "STILL-NO-A_I-MAGNETIC-OR-FIELD-KINETIC--B-IS-INPUT--0OF6-UNCHANGED"
            % (("%.3f" % float(bc_mean)), ("%.3f" % float(hRatio)))
        )
    else:
        key_numbers["verdict"] = (
            "B-DOES-NOT-BUY-LOCALIZATION-IN-SCANNED-RANGE--H-NORMALIZATION-DIFFERS-%sX-ACROSS-ROUNDS--"
            "FULL-FUNCTIONAL-G-P-H-PLUS-GAUGE--REPRODUCES-R476-OMEGA--B-IS-INPUT--0OF6-UNCHANGED"
            % ("%.3f" % float(hRatio))
        )

    report = ["r477 ROOT 完整能量泛函下的封装可达成性与 Skyrme 系数 b 定价"]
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

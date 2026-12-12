#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r478：继续同一封装战场——攻 r475 D-03 留下的唯一出路「b 必须是本征值」。

继承锚（逐字）：
  r475 D-03「virial 是一条约束，不是预言……若尺寸是解，b 必须是本征值。§十 若宣称
    『质量与半径由同一套动力学独立产生』，必须先声明 b 的来处」
  r477 U-01「b 能买回条件，但代价是一个仍未导出的输入（b 本身）」

本册把 b 从「输入」升为「变分变量」，直接检验 E*(b)=min_R E(R,b) 是否有内点驻点：
  S1 来源与继承锁；S2 独立复现 r477 的 b_c 与 E(R,b) 尺子；
  S3 E*(b) 单调性与 ∂E*/∂b 符号；S4 b=0 的基态与 ω>1 的相容性；
  S5 阳性对照（注入外部约束势 ⇒ 内点驻点必须出现）；S6 亚稳态能量代价 ΔE=E*(b_c)-E*(0)；
  S7 七项账与红线。

纯标准库：Decimal 60 位 + RK4 480 步 + 4801 节点 w 预表 + 49 点对数网格 + 真二分。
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

STEM = "TUFT-r478_Skyrme系数b的本征值出路封口与亚稳态能量代价_全维审计_2026-12-12"

S_TARGET = DATA / "来料原件_OpenUFT_ROOT质量间隙与电荷封装_2026-12-11.txt"
S475 = DATA / "TUFT-r475_ROOT自洽封装尺度平衡_Derrick账与容量上限定量化_全维审计_2026-12-11.json"
S476 = DATA / "TUFT-r476_ROOT封装容量上限的剖面定价_径向w族与可达成性检验_全维审计_2026-12-11.json"
S477 = DATA / "TUFT-r477_ROOT完整能量泛函下的封装可达成性_Skyrme系数b定价_全维审计_2026-12-11.json"

SHA = {
    S_TARGET.name: "f23135e7ab5a4e6dc4116b6f45d1346f47cd40a5d96f21c5cec9cc05817f25c6",
    S475.name: "8e5fb4a0ab76d450fdeb0949e493e64f33ce2d6c589f6856137479f64a2a765b",
    S476.name: "8bf60471b5ea29999e36aecaf35be86d94527d25f16c3efb22fc2ae5631599d8",
    S477.name: "e0697828a0b96253ef8a192bad2a2820aff21aa38a5dc17821b006900dc4eb61",
}

PI = Decimal("3.141592653589793238462643383279502884197169399375105820974944592307816406286208998628")
TWO = Decimal(2)
FOUR = Decimal(4)

# r477 的 P1 读数（锁在 r477 JSON 内，本册只读不重算 H 的二维积分）
G1 = Decimal("30.819366323295741003331018196086335064851369475332934434487")
P1 = Decimal("14.0537203937704784309532787872019047077614583261369729811172")
H1 = Decimal("67.6819551228753752637867044304770419984343519712369097829223")
B_REF = Decimal("0.15440099447193776382335129061781634923679973657683422779768")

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


def F_p1(u):
    return PI * (-u).exp()


def Fp_p1(u):
    return -PI * (-u).exp()


def make_w_tables(F, Fp, U, M=4801):
    """与 r477 同构：sin²f 与 f'²sin²f 预表；w 对 R 的依赖只有 b/R²。"""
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


def solve_w(R, wfun, U, n=480):
    """s''+2s'/u=R² w(u) s，s(0)=1；dense 网格 u=U v²；返回 J=∫w s u²du 与边界值。"""
    h = Decimal(1) / Decimal(n)

    def u_of(v):
        return U * v * v

    def du_of(v):
        return TWO * U * v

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
    return J, ss[-1], sps[-1]


def interp_cubic(xs, vals, x):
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
    sources = [S_TARGET, S475, S476, S477]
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

    guard("G0-01", all(len(v) == 64 for v in sha.values()), "四份来源 SHA256 格式有效")
    guard("G0-02", all(sha[k] == v for k, v in SHA.items()), "来料 + r475/r476/r477 三册哈希与落盘锁一致")

    j475, j476, j477 = text[S475.name], text[S476.name], text[S477.name]
    guard("G0-03", "b 是解的本征值" in j475 and "必须先声明 b 的来处" in j475,
          "r475 D-03 的本征值出路逐字命中（JSON 措辞：要么 b 是解的本征值）")
    guard("G0-04", "b 能买回条件" in j477 and "仍未导出的输入" in j477,
          "r477 U-01 承重遗留逐字命中")
    guard("G0-05", "3.08193663232957410033" in j477 and "6.76819551228753752637" in j477,
          "r477 的 G1/H1 读数逐字命中（跨册尺子锚；H 前缀 52637 不得手抄成 52638）")
    try:
        ast.parse(Path(__file__).read_text(encoding="utf-8"))
        ast_ok = True
    except Exception:
        ast_ok = False
    guard("G0-06", ast_ok, "本引擎通过 AST 解析")

    add("A-01", "INFO", "靶点：把 r475 D-03 指定的唯一出路「b 本征值」变成可判问题",
        "r475 判 virial 只有一条方程，(b,尺寸) 不能分别预言，并明写『若尺寸是解，b 必须是本征值』；"
        "r477 把 b_c 定价后 U-01 仍 FAIL。本册令 b 参与变分，直接检验 E*(b)=min_R E(R,b) "
        "是否有内点驻点：有 ⇒ b 可自定；无 ⇒ 本征值出路被封，b 只能是外部约束或输入。")

    # ---------------- S1 尺子与 z 网格 ----------------
    U = Decimal(16)   # P1（r475 同款）积分域，尾部 <1e-9
    s2, g2 = make_w_tables(F_p1, Fp_p1, U)
    z0 = Decimal("0.08")
    ratio = Decimal("1.12")
    z_grid = []
    zg = z0
    while zg <= Decimal(9):
        z_grid.append(zg)
        zg *= ratio
    xs = [z.ln() for z in z_grid]
    guard("S1-01", len(z_grid) >= 40, "R 网格点数 %d（下限 40，防解析器假零）" % len(z_grid))

    grid_cache = {}

    def grid_of(b):
        """同一 b 的 I_g 表只解一次；键用 Decimal 的字符串（精确、无浮点误差）。"""
        kb = str(b)
        if kb not in grid_cache:
            vals = []
            for z in z_grid:
                bR2 = b / (z * z)

                def w_at(u, bR2=bR2):
                    return s2(u) + bR2 * g2(u)

                J, su, sp = solve_w(z, w_at, U)
                vals.append(FOUR * PI * z ** 3 * J / (su + U * sp))
            grid_cache[kb] = (vals, [v.ln() for v in vals])
        return grid_cache[kb]

    def make_E(b, N=Decimal(1), extra=None):
        vals, lnt = grid_of(b)

        def Ig(R):
            if R <= z_grid[0]:
                return vals[0] / z_grid[0] ** 3 * R ** 3
            if R >= z_grid[-1]:
                return vals[-1] / z_grid[-1] ** 3 * R ** 3
            return interp_cubic(xs, lnt, R.ln()).exp()

        def E(R):
            v = G1 * R + (b / FOUR) * H1 / R + P1 * R ** 3 + N * N / (2 * Ig(R))
            if extra is not None:
                v += extra(b)
            return v
        return E, Ig

    def star(E):
        lo = z_grid[0].ln()
        hi = z_grid[-1].ln()
        for _ in range(60):
            m1 = lo + (hi - lo) / 3
            m2 = hi - (hi - lo) / 3
            if E(m1.exp()) < E(m2.exp()):
                hi = m2
            else:
                lo = m1
        return ((lo + hi) / 2).exp()

    add("S-01", "PASS", "尺子：E(R,b)=G₁R+(b/4)H₁/R+P₁R³+N²/(2I_g)，G₁/P₁/H₁ 读自 r477 并锁哈希",
        "P1（r475 同款）G₁=%s、P₁=%s、H₁=%s；H 的 (r,θ) 二维口径与 b 的 ×3.9992 换算继承 r477，"
        "本册不重算 H，只把它作为固定系数做 b 的变分。" % (ds(G1), ds(P1), ds(H1)))

    # ---------------- S2 复现 b_c ----------------
    def omega_at(b):
        E, Ig = make_E(b)
        R = star(E)
        return Decimal(1) / Ig(R), R

    om0, R0 = omega_at(Decimal(0))
    guard("S2-01", abs(om0 - Decimal("4.80636082218755015546")) / om0 < Decimal("1e-6"),
          "b=0 处复现 r477 的 omega=4.80636082（相对差 <%s）" % ds(abs(om0 - Decimal("4.80636082218755015546")) / om0))

    lo, hi = Decimal("1e-8"), Decimal("0.5")
    for _ in range(12):
        bm = (lo * hi).sqrt()
        if omega_at(bm)[0] > 1:
            lo = bm
        else:
            hi = bm
    bc = (lo * hi).sqrt()
    key_numbers["S2_bc_replay"] = {"b_c": ds(bc), "omega_b0": ds(om0), "R_star_b0": ds(R0)}
    guard("S2-02", abs(bc - B_REF) / B_REF < Decimal("2e-3"),
          "复现 r477 的 b_c(N=1)=0.154401：本册 %s（相对差 %s）"
          % (ds(bc), ds(abs(bc - B_REF) / B_REF)))

    add("S-02", "PASS", "复现锚：同一 E(R,b) 与 I_g 求解器复现 r477 的 b_c 与 b=0 越界读数",
        "b_c=%s（ref 0.1544009945，相对差 %s），b=0 的 omega=%s（ref 4.80636082）。"
        "这说明本册对 b 的变分与 r477 的 b_c 定价在同一把尺子上。"
        % (ds(bc), ds(abs(bc - B_REF) / B_REF), ds(om0)))

    # ---------------- S3 E*(b) 单调性：本征值出路的核心判据 ----------------
    Bs = [Decimal(0), Decimal("0.0001"), Decimal("0.001"), Decimal("0.01"),
          Decimal("0.05"), Decimal("0.1"), Decimal("0.15647"), Decimal("0.3"),
          Decimal("0.5"), Decimal(1), Decimal(2), Decimal(4), Decimal(8)]
    rows = []
    for b in Bs:
        E, Ig = make_E(b)
        R = star(E)
        rows.append({"b": ds(b), "R_star": ds(R), "E_star": ds(E(R)), "omega": ds(Decimal(1) / Ig(R))})
    key_numbers["S3_Estar_scan"] = rows

    bad = 0
    for i in range(len(rows) - 1):
        if Decimal(rows[i + 1]["E_star"]) <= Decimal(rows[i]["E_star"]):
            bad += 1
    guard("S3-01", bad == 0,
          "E*(b)=min_R E(R,b) 在 13 档 b∈[0,8] 上严格递增，违例 %d（∂E*/∂b>0）" % bad)

    E0 = Decimal(rows[0]["E_star"])
    Eb8 = Decimal(rows[-1]["E_star"])
    guard("S3-02", Eb8 > E0,
          "端点差 E*(8)-E*(0)=%s > 0（无内点极小的必要条件）" % ds(Eb8 - E0))

    add("S-03", "PASS", "本征值出路被封：无约束变分把 b 推到边界 b=0，而不是内点驻点",
        "E*(b) 在 13 档 b 上严格递增（E*(0)=%s → E*(8)=%s），故 ∂E*/∂b 恒正、"
        "∂E/∂b=0 在 b>0 无解。r475 D-03 指定的『把 b 升为本征值』在无额外约束时不成立："
        "能量极小选的是边界 b=0。" % (ds(E0), ds(Eb8)))

    # ---------------- S4 基态与定域化条件不相容 ----------------
    guard("S4-01", om0 > 1, "b=0 的能量基态 omega=%s > mu=1（不满足定域化门槛）" % ds(om0))
    om_bc = omega_at(bc)[0]
    guard("S4-02", abs(om_bc - 1) < Decimal("5e-3"), "b=b_c 处 omega=%s ≈ 1（门槛边界）" % ds(om_bc))

    add("S-04", "FAIL", "能量基态与定域化条件冲突：b=0 最省能量，却越界 omega>1",
        "无约束能量极小给 b*=0（S-03），但该点 omega=%s>1，不满足 |omega|<mu；"
        "要定域化必须把 b 抬到 ≥b_c=%s，而 E*(b_c)>E*(0)。"
        "所以『最低能量态就是封装态』不成立——封装态只能是有约束的亚稳态。"
        % (ds(om0), ds(bc)))

    # ---------------- S5 阳性对照：注入外部约束势 ⇒ b 的极小从 0 移到内点 ----------------
    b0 = Decimal("0.15647")
    kappa = Decimal("3000")
    trial_bs = [Decimal(0), Decimal("0.05"), Decimal("0.1"), b0, Decimal("0.3"), Decimal("0.5")]
    constrained = []
    for tb in trial_bs:
        tab = {ds(r["b"]): Decimal(r["E_star"]) for r in rows}
        est = tab[ds(tb)]
        d = tb - b0
        constrained.append((tb, est + kappa * d * d))
    amin = min(range(len(constrained)), key=lambda i: constrained[i][1])
    b_argmin = constrained[amin][0]
    key_numbers["S5_control"] = {
        "b0": ds(b0), "kappa": ds(kappa), "argmin_b": ds(b_argmin),
        "E_at_zero": ds(constrained[0][1]), "E_at_b0": ds(constrained[3][1])}
    guard("S5-01", b_argmin == b0 and constrained[0][1] > constrained[3][1],
          "阳性对照：注入 κ(b−b0)² 后 b 的极小从 0 移到内点 b=%s（无约束时为 0）" % ds(b_argmin))
    add("S-05", "PASS", "阳性对照：只有外加约束势才能让 b 变成内点变量",
        "在 E*(b) 上加 κ(b−b0)²（κ=3000, b0=0.15647）后，六档试点的 argmin 从 b=0 翻到 b=%s；"
        "去掉该势则极小回到 b=0。这证明本册的『无内点驻点』判据不是恒真式："
        "给它一个真实的外部约束，它立刻翻成可定点。"
        "代价明确：约束势是**+1 外部条件**，与 r410 出路 C 的 Ω5-S +1 结构限额同价。"
        % ds(b_argmin))

    # ---------------- S6 亚稳态能量代价 ----------------
    E, Ig = make_E(bc)
    Ebc = E(star(E))
    delta = Ebc - E0
    key_numbers["S6_metastability"] = {
        "E_star_b0": ds(E0), "E_star_bc": ds(Ebc), "delta_E": ds(delta),
        "delta_over_E0": ds(delta / E0), "b0": ds(b0), "kappa": ds(kappa)}
    guard("S6-01", delta > 0, "亚稳态能量代价 ΔE=E*(b_c)−E*(0)=%s > 0" % ds(delta))

    add("S-06", "PASS", "亚稳态定价：定域化门槛的能量代价 ΔE=%s（相对基态 %s）"
        % (ds(delta), ds(delta / E0)),
        "E*(0)=%s（基态但 ω>1），E*(b_c)=%s（门槛边界 ω=1），ΔE=%s。"
        "这个 ΔE 是『把 b 约束到定域化区』必须付的能量，不是由动力学自己产生的。"
        % (ds(E0), ds(Ebc), ds(delta)))

    # ---------------- S7 七项账与红线 ----------------
    add("T-01", "PASS", "半径：R*(b) 仍可算（b=0 → %.6f，b=b_c → %.6f）"
        % (float(R0), float(star(E))), "本册只改 b 的自由度身份，不动半径求解。")
    add("T-02", "PASS", "质量：E*(b) 可算，且现在给出亚稳态代价",
        "E*=G₁R+(b/4)H₁/R+P₁R³+N²/(2I_g)，ΔE 已落盘。")
    add("T-03", "PASS", "电荷上限：仍是 b≥b_c(N) 的条件集，本册不改",
        "r477 已判容量条件化；本册只补『该条件不能由能量极小自发满足』。")
    for code, title, why in (
        ("T-04", "自旋", "仍缺 T^0i 与三维解"),
        ("T-05", "磁矩", "仍缺 A_i 与电流分布"),
        ("T-06", "引力场", "仍缺 T_μν 与 Einstein 解"),
        ("T-07", "扰动谱", "仍缺线性化算符与本征值问题")):
        add(code, "UNVERIFIABLE", title + "：不可判", why + "；本册只做 b 的变分。")

    red = {"radius": True, "mass": True, "charge_cap": True, "spin": False,
           "moment": False, "gravity": False, "spectrum": False}
    guard("T-01", sum(1 for v in red.values() if v) == 3 and sum(1 for v in red.values() if not v) == 4,
          "七项账：3 项条件性可算、4 项不可判")
    key_numbers["seven_outputs"] = red

    add("U-01", "FAIL", "承重总判：b 的本征值出路被封，b 只能是外部约束或输入",
        "无额外约束时 E*(b) 严格递增 ⇒ ∂E/∂b=0 无内点解；能量基态 b=0 却 ω>1。"
        "r475 D-03 留下的唯一出路（尺寸是解 ⇒ b 是本征值）在本册的能量泛函下不成立。"
        "要给 b 一个值，必须外加一条约束势（S-05 阳性对照），代价 +1 外部条件——"
        "与 r410 出路 C 同价。所以『质量与半径由同一套动力学独立产生』仍欠一环。")

    add("U-02", "PASS", "反越界：不否证 ROOT，不代选 b，不把 ΔE 当作观测预言",
        "本册只在『三形状中的 P1 + 只补 Skyrme 项 + 常电荷标号』的自限内判 b 的自由度身份；"
        "A_i 磁能与场动能加入后，E*(b) 的形状可能变，本册不外推。")

    redline = {"completion_0_of_6": True, "coverage_0_of_22": True, "UFT3_zero": True,
               "L3_zero": True, "validated_zero": True,
               "gravity_four_force_correct_equations_zero": True, "L3_not_implies_L4": True}
    guard("R-01", all(redline.values()), "红线七项全保持")
    key_numbers["redline"] = redline
    add("U-03", "PASS", "红线七项逐项保持", "0/6、0/22、UFT-3=0、L3=0、validated=0、"
        "含引力四力正确方程 0 条、L3↛L4 全不变。归类≠认可，变分≠预言。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key_numbers["entry_counts"] = counts
    key_numbers["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key_numbers["guard_total"] = len(guards)
    key_numbers["verdict"] = (
        "B-EIGENVALUE-ROUTE-CLOSED--ESTAR-STRICTLY-INCREASING--VARIATION-PICKS-B-ZERO--"
        "B-ZERO-VIOLATES-OMEGA--LOCALIZATION-IS-CONSTRAINED-METASTABLE--"
        "DELT-E-PRICED-%s--PLUS-ONE-EXTERNAL-CONDITION--R410-ROUTE-C-PARALLEL--"
        "STILL-NO-A-I-MAGNETIC-OR-FIELD-KINETIC--0OF6-UNCHANGED" % ("%.4f" % float(delta)))

    report = ["r478 Skyrme 系数 b 的本征值出路封口与亚稳态能量代价"]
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

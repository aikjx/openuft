# -*- coding: utf-8 -*-
"""R 链「三力统一」可判定性审计（纯标准库，Decimal 50 位 + Fraction 精确）。

审计对象：ROOT R5（两阈值 M_T/M_O + 固定 M_U）与 ROOT R7（Pati–Salam 三输入反演）
核心问题：这些「统一」是**预言**还是**零剩余自由度的拟合**？

结构：
  1/α_i(M_Z) = U + [ b_i·L + dT_i·a + dO_i·c ] / (2π)
  其中 U=1/α_U，L=ln(M_U/M_Z)，a=ln(M_U/M_T)，c=ln(M_U/M_O)。
  该式对 (U, a, c) 线性 ⇒ 可精确消元，无需迭代。

判据（全部机读，含反噬）：
  A1 SM 单独：三线两两交点互不相同 ⇒ 不可达，缺陷量化
  A2 固定 M_U=1e16：复算应重现 R5 公布值（否则对象错位）
  A3 放开 M_U：M_T/M_O 随 M_U 大幅漂移 ⇒ 不是预言
  A4 单一多重态能否闭合：共线条件几乎处处不成立 ⇒ 必须 ≥2 个 ⇒ 拟合
  A5 判别力：任意（含故意错误）输入下两阈值拟合仍精确闭合 ⇒ 拟合类判别力 0
  A6 正对照：构造真统一输入 ⇒ 审计器必须判 UNIFIED
  A7 活性：关键读数 +1 后判词必须变化
"""
import io
import json
import os
import sys
from decimal import Decimal as D, getcontext
from fractions import Fraction as F

getcontext().prec = 60

PI = D("3.14159265358979323846264338327950288419716939937510582097494")
TWO_PI = 2 * PI
LN10 = D("2.30258509299404568401799145468436420760110148862877297603333")

MZ = D("91.1876")
U_IN = [D("59.02"), D("29.585"), D("8.4746")]      # 1/α_1,2,3 at M_Z（R5/R7 自述输入）
B = [D("4.1"), D("-19") / D("6"), D("-7")]          # SM 一圈 b
DT = [D(0), D("8") / D("3"), D(0)]                  # 三重态 (1,3,0)  Dirac
DO = [D(0), D(0), D(4)]                             # 八重态 (8,1,0)  Dirac
MU_FIX = D("1e16")
R5_MT = D("7.2633755036e7")
R5_MO = D("3.3135694881e11")
R5_AUINV = D("37.9245511096")


def ln(x):
    return D(x).ln()


def solve3(u, L, mu_fixed_note=""):
    """给定 L，解 (U, a, c)。行结构上三角，直接回代。"""
    U = u[0] - B[0] * L / TWO_PI
    a = (u[1] - B[1] * L / TWO_PI - U) * TWO_PI / DT[1]
    c = (u[2] - B[2] * L / TWO_PI - U) * TWO_PI / DO[2]
    return U, a, c


def crossings(u):
    """SM 单独：两两交点（以 ln(μ/M_Z) 计）。"""
    t12 = TWO_PI * (u[0] - u[1]) / (B[0] - B[1])
    t23 = TWO_PI * (u[1] - u[2]) / (B[1] - B[2])
    t13 = TWO_PI * (u[0] - u[2]) / (B[0] - B[2])
    return t12, t23, t13


def defect_inv_alpha(u, t):
    """在 t 处三线 1/α 的极差（缺陷量）。"""
    vals = [u[i] - B[i] * t / TWO_PI for i in range(3)]
    return max(vals) - min(vals)


def fit_residual(u, L):
    """两阈值拟合后的闭合残差（t* 处三线 1/α 极差）。

    拟合方式：U,a,c 由上三角解出；再由 t* = (L - c) 处检查。
    """
    U, a, c = solve3(u, L)
    # 在 t 处：1/α_i(t) = U + [b_i t + dT_i·max(0, L - t)?? ] —— 用分段精确式：
    # 取 t* 落在 (c, a) 之间（M_O..M_T 区间）的一般情形不存在；改为在 M_U 处校验：
    # 1/α_i(M_Z) 由 U,a,c 反推，与输入比较 ⇒ 残差应为 0（这是拟合的定义）。
    back = [U + (B[i] * L + DT[i] * a + DO[i] * c) / TWO_PI for i in range(3)]
    return max(abs(back[i] - u[i]) for i in range(3))


def reldiff(x, y):
    return abs((x - y) / y) if y != 0 else abs(x)


# ---------------- 表示枚举（单一多重态能否闭合） ----------------
# 矢量型 Dirac 费米子 (C, W, Y) 的一圈增量（GUT 归一化 b_1）：
#   Δb_1 = (4/5)·Y²·dimC·dimW,  Δb_2 = (4/3)·T(W)·dimC,  Δb_3 = (4/3)·T(C)·dimW
TC = {1: F(0), 3: F(1, 2), 8: F(3, 1)}
TW = {1: F(0), 2: F(1, 2), 3: F(2, 1)}
DIMC = {1: 1, 3: 3, 8: 8}
DIMW = {1: 1, 2: 2, 3: 3}
YS = [F(-1), F(-1, 2), F(0), F(1, 6), F(1, 3), F(1, 2), F(2, 3), F(1)]


def delta_b(C, W, Y):
    b1 = F(4, 5) * Y * Y * DIMC[C] * DIMW[W]
    b2 = F(4, 3) * TW[W] * DIMC[C]
    b3 = F(4, 3) * TC[C] * DIMW[W]
    return (b1, b2, b3)


def rep_table():
    seen, out = set(), []
    for C in (1, 3, 8):
        for W in (1, 2, 3):
            for Y in YS:
                v = delta_b(C, W, Y)
                if v == (0, 0, 0):
                    continue
                if v in seen:
                    continue
                seen.add(v)
                out.append(dict(rep="(%d,%d,%s)" % (C, W, str(Y)), db=[float(x) for x in v],
                                db_frac=[str(x) for x in v]))
    return out


def collinear_single(u, L, v):
    """单一多重态闭合的充要条件：w_i = U + (a/2π)·v_i 必须共线。

    w_i = u_i − b_i L/(2π)。用两点差分判共线： (w1−w2)(v2−v3) == (w2−w3)(v1−v2)
    """
    w = [u[i] - B[i] * L / TWO_PI for i in range(3)]
    lhs = (w[0] - w[1]) * (v[1] - v[2])
    rhs = (w[1] - w[2]) * (v[0] - v[1])
    scale = max(abs(lhs), abs(rhs), D("1e-40"))
    return abs(lhs - rhs) / scale


def main():
    L16 = ln(MU_FIX / MZ)
    R = {}

    # ---- A1 SM 单独 ----
    t12, t23, t13 = crossings(U_IN)
    spread = max(t12, t23, t13) - min(t12, t23, t13)
    t_mid = (t12 + t23 + t13) / 3
    dfa = defect_inv_alpha(U_IN, t_mid)
    R["A1_sm_alone"] = dict(t12=str(t12), t23=str(t23), t13=str(t13),
                            spread_ln=str(spread),
                            spread_dex=str(spread / LN10),
                            mu12=str(MZ * t12.exp()), mu23=str(MZ * t23.exp()),
                            defect_inv_alpha=str(dfa),
                            unified=bool(spread < 1e-12))

    # ---- A2 固定 M_U=1e16，复算 R5 公布值 ----
    U, a, c = solve3(U_IN, L16)
    MT = MU_FIX / a.exp()
    MO = MU_FIX / c.exp()
    R["A2_recompute_at_1e16"] = dict(
        alphaU_inv=str(U), M_T=str(MT), M_O=str(MO),
        rel_err_MT=str(reldiff(MT, R5_MT)),
        rel_err_MO=str(reldiff(MO, R5_MO)),
        rel_err_alphaU=str(reldiff(U, R5_AUINV)),
        fit_residual=str(fit_residual(U_IN, L16)),
        match=(reldiff(MT, R5_MT) < D("1e-6") and reldiff(MO, R5_MO) < D("1e-6")),
    )

    # ---- A3 放开 M_U：阈值是否被固定 ----
    sweep = []
    for k in range(12, 21):          # M_U = 1e12 .. 1e20
        MU = D(10) ** k
        Lk = ln(MU / MZ)
        Uk, ak, ck = solve3(U_IN, Lk)
        sweep.append(dict(M_U="1e%d" % k, alphaU_inv=str(Uk),
                          M_T=str(MU / ak.exp()), M_O=str(MU / ck.exp())))
    lmt = [D(s["M_T"]).ln() for s in sweep]
    lmo = [D(s["M_O"]).ln() for s in sweep]
    R["A3_mu_sweep"] = dict(
        points=sweep,
        MT_span_dex=str((max(lmt) - min(lmt)) / LN10),
        MO_span_dex=str((max(lmo) - min(lmo)) / LN10),
        MT_top=str(max(D(s["M_T"]) for s in sweep)),
        MT_bottom=str(min(D(s["M_T"]) for s in sweep)),
        note="M_U 每升 1 dex，ln M_T 降约 (1 - (b1-b2)/dT2) dex",
    )

    # ---- A4 单一多重态共线检验 ----
    reps = rep_table()
    passed = []
    for r in reps:
        v = [D(str(x)) for x in r["db"]]
        resid = collinear_single(U_IN, L16, v)
        r["collinear_resid"] = str(resid)
        if resid < D("1e-12"):
            passed.append(r["rep"])
    R["A4_single_rep"] = dict(rep_count=len(reps), collinear_pass=passed,
                              pass_count=len(passed),
                              sample=[(r["rep"], r["collinear_resid"][:12]) for r in reps[:8]])

    # ---- A5 判别力：任意输入下两阈值拟合都精确闭合 ----
    probes = {
        "input_as_given": U_IN,
        "wrong_alpha_s_0.20": [U_IN[0], U_IN[1], D(1) / D("0.20")],
        "wrong_alpha_s_0.05": [U_IN[0], U_IN[1], D(1) / D("0.05")],
        "all_shifted_+5": [u + 5 for u in U_IN],
        "toy_10_20_30": [D(10), D(20), D(30)],
    }
    disc = {}
    for k, u in probes.items():
        Lk = ln(MU_FIX / MZ)
        disc[k] = dict(fit_residual=str(fit_residual(u, Lk)),
                       M_T=str(MU_FIX / solve3(u, Lk)[1].exp()),
                       M_O=str(MU_FIX / solve3(u, Lk)[2].exp()))
    worst = max(D(v["fit_residual"]) for v in disc.values())
    R["A5_discriminating_power"] = dict(probes=disc, worst_residual=str(worst),
                                        always_closes=bool(worst < D("1e-40")))

    # ---- A6 正对照：构造真统一输入（两条独立构造） ----
    # (i) 纯 SM 共点：u_i = U + b_i·t*/(2π) ⇒ 三线在两两交点 t* 处同点
    Lp = D(32)
    u_sm_unified = [D(38) + B[i] * Lp / TWO_PI for i in range(3)]
    tp = crossings(u_sm_unified)
    spread_sm = max(tp) - min(tp)
    # (ii) 「普适位移」多重态：Δb 三分量相等 ⇒ 不影响差值 ⇒ 仍在 t* 处共点
    def synth_universal(U0, t_star, d):
        return [U0 + (B[i] * t_star + d * t_star) / TWO_PI for i in range(3)]
    u_uni = synth_universal(D(40), D(30), D(1))
    tu = crossings(u_uni)
    spread_uni = max(tu) - min(tu)
    R["A6_positive_control"] = dict(
        sm_synth_spread=str(spread_sm),
        universal_shift_spread=str(spread_uni),
        detected_unified=bool(spread_sm < D("1e-30") and spread_uni < D("1e-30")),
        note="普适位移（完整 GUT 多重态）不改变两两差值，因此不破坏统一——这是该判据的已知不变量",
    )

    # ---- A7 活性：读数必须对扰动有响应（相对判据，非绝对值门限） ----
    u_shift = [U_IN[0] + 1, U_IN[1], U_IN[2]]
    t12b, t23b, t13b = crossings(u_shift)
    dfa_b = defect_inv_alpha(u_shift, (t12b + t23b + t13b) / 3)
    delta = abs(dfa_b - dfa)
    R["A7_activity"] = dict(defect_before=str(dfa), defect_after=str(dfa_b),
                            delta=str(delta),
                            rel_delta=str(delta / dfa),
                            changed=bool(delta > dfa * D("0.01") and delta > D("1e-6")))

    # ---- A8 结构性：拟合矩阵是否上三角（=每个耦合各配一个旋钮） ----
    # 系数矩阵行：[1, dT_i/(2π), dO_i/(2π)]
    Mtx = [[D(1), DT[i] / TWO_PI, DO[i] / TWO_PI] for i in range(3)]
    det = (Mtx[0][0] * (Mtx[1][1] * Mtx[2][2] - Mtx[1][2] * Mtx[2][1])
           - Mtx[0][1] * (Mtx[1][0] * Mtx[2][2] - Mtx[1][2] * Mtx[2][0])
           + Mtx[0][2] * (Mtx[1][0] * Mtx[2][1] - Mtx[1][1] * Mtx[2][0]))
    is_triangular = (Mtx[0][1] == 0 and Mtx[0][2] == 0 and Mtx[1][2] == 0
                     and Mtx[0][0] != 0 and Mtx[1][1] != 0 and Mtx[2][2] != 0)
    det_analytic = DT[1] * DO[2] / (TWO_PI * TWO_PI)
    # 偏导：M_T 是否与 u_3 无关，M_O 是否与 u_2 无关
    def mt_of(u):
        return MU_FIX / solve3(u, L16)[1].exp()
    h = D("1e-20")
    dmt_du3 = (mt_of([U_IN[0], U_IN[1], U_IN[2] + h]) - mt_of(U_IN)) / (h * mt_of(U_IN))
    def mo_of(u):
        return MU_FIX / solve3(u, L16)[2].exp()
    dmo_du2 = (mo_of([U_IN[0], U_IN[1] + h, U_IN[2]]) - mo_of(U_IN)) / (h * mo_of(U_IN))
    R["A8_structure"] = dict(
        is_upper_triangular=bool(is_triangular),
        det=str(det), det_analytic=str(det_analytic),
        det_matches_analytic=bool(abs(det - det_analytic) <= abs(det_analytic) * D("1e-40")),
        dlnMT_du3=str(dmt_du3), dlnMO_du2=str(dmo_du2),
        knob_per_coupling=bool(is_triangular and abs(dmt_du3) < D("1e-18") and abs(dmo_du2) < D("1e-18")),
        dlnMT_du2_analytic=str(TWO_PI / DT[1]), dlnMO_du3_analytic=str(TWO_PI / DO[2]),
    )

    # ---- 判词 ----
    cond = {
        "C1_sm_not_unified": dfa > D("1.0") and spread > D("1.0"),
        "C2_reproduces_R5": R["A2_recompute_at_1e16"]["match"],
        "C3_thresholds_not_fixed": (max(lmt) - min(lmt)) / LN10 > D("1.3"),
        "C4_needs_two_multiplets": len(passed) == 0,
        "C5_fit_has_no_power": R["A5_discriminating_power"]["always_closes"],
        "C6_positive_control_ok": R["A6_positive_control"]["detected_unified"],
        "C7_activity_ok": R["A7_activity"]["changed"],
        "C8_triangular_one_knob": R["A8_structure"]["knob_per_coupling"],
    }
    verdict = ("FORCE-UNIFICATION-IN-R-CHAIN-IS-ZERO-DOF-FIT--"
               if all(cond.values()) else
               "AUDIT-INCONCLUSIVE--")
    verdict += "SM-DEFECT-%s--MT-SPAN-%sDEX--SINGLE-REP-%d/%d--TRIANGULAR-ONE-KNOB"
    verdict = verdict % (str(dfa)[:6], str((max(lmt) - min(lmt)) / LN10)[:5],
                         len(passed), len(reps))

    R["guards"] = cond
    R["verdict"] = verdict
    R["guard_all"] = all(cond.values())
    return R


def fnum(s, nd=6):
    """把 Decimal 字符串格式化为可读形式；禁止截断指数（曾把 2.89E-9 印成 2.89）。"""
    try:
        x = D(str(s))
    except Exception:
        return str(s)
    if x == 0:
        return "0"
    a = abs(x)
    if a >= D("1e-3") and a < D("1e7"):
        return ("%%.%df" % nd) % x
    return ("%%.%dE" % nd) % x


def write_outputs(R):
    here = os.path.dirname(os.path.abspath(__file__))
    base = os.path.dirname(here)          # 本项目_全维自洽与归一化
    ddir = os.path.join(base, "数据")
    os.makedirs(ddir, exist_ok=True)
    jp = os.path.join(ddir, "审计_R链三力统一自由度_2026-12-04.json")
    tp = os.path.join(ddir, "审计_R链三力统一自由度_2026-12-04.txt")
    with io.open(jp, "w", encoding="utf-8") as f:
        json.dump(R, f, ensure_ascii=False, indent=1)
    lines = ["审计：R 链三力统一的自由度与闭合性",
             "verdict : %s" % R["verdict"],
             "guard   : %s" % ("PASS" if R["guard_all"] else "FAIL"),
             ""]
    for k, v in R["guards"].items():
        lines.append("  %-26s %s" % (k, "ok" if v else "FAIL"))
    lines += ["",
              "[A1] SM 单独：t12=%s  t23=%s  t13=%s  极差=%s ln（%.2f dex）"
              % (fnum(R["A1_sm_alone"]["t12"]), fnum(R["A1_sm_alone"]["t23"]),
                 fnum(R["A1_sm_alone"]["t13"]), fnum(R["A1_sm_alone"]["spread_ln"]),
                 float(R["A1_sm_alone"]["spread_dex"])),
              "     1/α 缺陷（t* 取三交点均值）=%s ⇒ 三线不共点"
              % fnum(R["A1_sm_alone"]["defect_inv_alpha"]),
              "[A2] 固定 M_U=1e16：M_T=%s（相对误差 %s）；M_O=%s（%s）；1/α_U=%s（%s）"
              % (fnum(R["A2_recompute_at_1e16"]["M_T"]), fnum(R["A2_recompute_at_1e16"]["rel_err_MT"]),
                 fnum(R["A2_recompute_at_1e16"]["M_O"]), fnum(R["A2_recompute_at_1e16"]["rel_err_MO"]),
                 fnum(R["A2_recompute_at_1e16"]["alphaU_inv"]), fnum(R["A2_recompute_at_1e16"]["rel_err_alphaU"])),
              "[A3] M_U 从 1e12 扫到 1e20：M_T 跨 %s dex（%s … %s）；M_O 跨 %s dex"
              % (fnum(R["A3_mu_sweep"]["MT_span_dex"]), fnum(R["A3_mu_sweep"]["MT_bottom"]),
                 fnum(R["A3_mu_sweep"]["MT_top"]), fnum(R["A3_mu_sweep"]["MO_span_dex"])),
              "[A4] 单一多重态共线通过 %d / %d ⇒ 必须 ≥2 个多重态（即拟合）"
              % (R["A4_single_rep"]["pass_count"], R["A4_single_rep"]["rep_count"]),
              "[A5] 判别力：最差拟合残差=%s（任意输入均精确闭合）"
              % fnum(R["A5_discriminating_power"]["worst_residual"]),
              "[A6] 正对照：纯 SM 合成 spread=%s；普适位移合成 spread=%s ⇒ 可识别真统一"
              % (fnum(R["A6_positive_control"]["sm_synth_spread"]),
                 fnum(R["A6_positive_control"]["universal_shift_spread"])),
              "[A7] 活性：缺陷 %s → %s（Δ=%s，相对 %s）"
              % (fnum(R["A7_activity"]["defect_before"]), fnum(R["A7_activity"]["defect_after"]),
                 fnum(R["A7_activity"]["delta"]), fnum(R["A7_activity"]["rel_delta"])),
              "[A8] 结构：系数矩阵上三角=%s；det=%s（解析 %s，一致=%s）"
              % (R["A8_structure"]["is_upper_triangular"], fnum(R["A8_structure"]["det"]),
                 fnum(R["A8_structure"]["det_analytic"]), R["A8_structure"]["det_matches_analytic"]),
              "     ∂lnM_T/∂u₃=%s（应为 0）；∂lnM_O/∂u₂=%s（应为 0）⇒ 一个耦合配一个旋钮"
              % (fnum(R["A8_structure"]["dlnMT_du3"]), fnum(R["A8_structure"]["dlnMO_du2"])),
              ""]
    with io.open(tp, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return jp, tp


if __name__ == "__main__":
    res = main()
    jp, tp = write_outputs(res)
    print(res["verdict"])
    print("GUARD", "PASS" if res["guard_all"] else "FAIL")
    for k, v in res["guards"].items():
        print("  %-26s %s" % (k, "ok" if v else "FAIL"))
    print("JSON", jp)
    print("TXT ", tp)
    sys.exit(0 if res["guard_all"] else 1)

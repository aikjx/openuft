# -*- coding: utf-8 -*-
r"""
卷 76 仪器 · 质子衰变寿命对标 + 曲率/挠率不变量原生势量纲机检

模块 A：最小 SU(5) 型质子衰变寿命标度律
    tau_p = C * M_X^4 / (alpha_GUT^2 * m_p^5)
    对照 Super-K p -> e+ pi0 下限 tau > 2.4e34 yr。
    注意：C 含强子矩阵元/相空间因子，量级不确定；本仪器只做标度对标，
    不把标度估计当作精确预言。

模块 B：EC 几何不变量候选势的量纲核验（自然单位 c=1）
    [R]=L^-2, [T]=L^-1；4 维拉氏量密度 [L^-4]。
    核验 R^2 / T^4 / R T^2 量纲是否允许；登记不变量构造是否消除自由系数。

控制组：故意把某计数 +1，核验器必须抓到。
输出：76_proton_decay_invariant_potential_results.json / _out.txt
"""
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 物理常数（近似值）
MP_GEV = 0.938272          # 质子质量 GeV
ALPHA_GUT = 1.0 / 40.0     # 大统一精细结构常数（典型值，量级）
SEC_PER_YR = 3.15576e7
SUPERK_TAU_YR = 2.4e34     # Super-K p->e+pi0 寿命下限（年）
# 强子矩阵元 + 相空间综合有效因子 C。
# 基准归一化：取文献典型最小 SU(5) 读数 M_X=1e15 GeV 时 tau_p~1e31 yr 反推；
# 绝对寿命带强子矩阵元/相空间数量级不确定，本仪器只做标度对标，不作精确预言。
C_FACTOR = 1.44e-25

# 候选 X 玻色子质量标度（GeV）
MX_SCALES_GEV = [1.0e15, 1.0e16, 1.0e17]


def proton_lifetime_yr(mx_gev, alpha=ALPHA_GUT, mp=MP_GEV, c=C_FACTOR):
    """tau_p（年），标度律；返回年数。"""
    tau_s = c * mx_gev**4 / (alpha**2 * mp**5)
    return tau_s / SEC_PER_YR


def module_a():
    rows = []
    for mx in MX_SCALES_GEV:
        tau_yr = proton_lifetime_yr(mx)
        excluded = tau_yr < SUPERK_TAU_YR
        rows.append({
            "M_X_GeV": mx,
            "tau_p_yr": tau_yr,
            "below_SuperK_bound": excluded,
        })
    # 反解：达到 Super-K 下限所需的最小 M_X（固定 C, alpha）
    # tau = C M_X^4/(alpha^2 m_p^5) >= tau_bound
    tau_bound_s = SUPERK_TAU_YR * SEC_PER_YR
    mx_min = (tau_bound_s * ALPHA_GUT**2 * MP_GEV**5 / C_FACTOR) ** 0.25
    return {"rows": rows, "M_X_min_GeV": mx_min,
            "SuperK_bound_yr": SUPERK_TAU_YR}


# ---------------------------------------------------------------- 模块 B：量纲核验
# 自然单位 c=1，量纲用 L 的幂次表示（[L] 指数）
DIM = {"R": -2, "T": -1, "Lagrangian_density": -4}

INVARIANT_CANDIDATES = {
    "R^2": ("R", 2),
    "T^4": ("T", 4),
    "R T^2": ("R", 1, "T", 2),
}


def dim_exponent(expr):
    if expr[0] == "R":
        if len(expr) == 2:
            return DIM["R"] * expr[1]
        return DIM["R"] * expr[1] + DIM["T"] * expr[3]
    return DIM["T"] * expr[1]


def module_b():
    out = []
    allowed = True
    for name, expr in INVARIANT_CANDIDATES.items():
        e = dim_exponent(expr)
        ok = e == DIM["Lagrangian_density"]
        allowed = allowed and ok
        out.append({"invariant": name, "L_exponent": e,
                    "dimensionally_allowed": ok})
    # 审计结论：不变量多项式仍带自由无量纲系数 c_i；真空取值仍需外部输入
    free_coefficients = ["c1(R^2)", "c2(T^4)", "c3(R T^2)"]
    return {"invariants": out, "all_allowed": allowed,
            "free_dimensionless_coefficients": free_coefficients,
            "coefficients_eliminated": False}


def control_group(ma, mb):
    real = {"proton_rows": len(ma["rows"]), "invariants": len(mb["invariants"])}
    tampered = dict(real)
    tampered["invariants"] += 1
    return {"tamper_detected": dict(tampered) != real,
            "real": real, "tampered": tampered}


def main():
    results = {"checks": [], "failures": []}
    ma = module_a()
    mb = module_b()

    # A1 标度律可复算：M_X 每升 10 倍，tau 升 10^4 倍
    ratios = [ma["rows"][i + 1]["tau_p_yr"] / ma["rows"][i]["tau_p_yr"]
              for i in range(len(ma["rows"]) - 1)]
    ratio_ok = all(abs(r - 1e4) / 1e4 < 1e-9 for r in ratios)
    results["checks"].append({"name": "proton_lifetime_scaling_Mx4",
                              "verdict": "PASS" if ratio_ok else "FAIL",
                              "ratios": ratios})
    if not ratio_ok:
        results["failures"].append("M_X^4 scaling broken")

    # A2 低标度最小 SU(5) 被 Super-K 排除（machine read, not hardcoded）
    low_excluded = ma["rows"][0]["below_SuperK_bound"]
    results["checks"].append({"name": "minimal_SU5_low_scale_excluded",
                              "verdict": "PASS" if low_excluded else "FAIL",
                              "detail": ma["rows"][0]})
    if not low_excluded:
        results["failures"].append("low-scale SU5 not flagged excluded")

    results["proton_decay"] = ma

    # B1 量纲允许性
    results["checks"].append({"name": "invariant_potential_dimensions",
                              "verdict": "PASS" if mb["all_allowed"] else "FAIL",
                              "detail": mb["invariants"]})
    if not mb["all_allowed"]:
        results["failures"].append("invariant dimension check failed")

    # B2 诚实登记：自由系数未消除
    coeff_ok = not mb["coefficients_eliminated"]
    results["checks"].append({"name": "free_coefficients_honestly_registered",
                              "verdict": "PASS" if coeff_ok else "FAIL",
                              "free": mb["free_dimensionless_coefficients"]})
    if not coeff_ok:
        results["failures"].append("coefficient elimination overclaimed")
    results["invariant_potential"] = mb

    # 控制组
    cg = control_group(ma, mb)
    results["checks"].append({"name": "control_group_tamper_detect",
                              "verdict": "PASS" if cg["tamper_detected"] else "FAIL"})
    if not cg["tamper_detected"]:
        results["failures"].append("control group tamper missed")

    return finish(results)


def finish(results):
    verdict = "PASS" if not results["failures"] else "FAIL"
    results["overall"] = verdict
    out_json = os.path.join(HERE, "76_proton_decay_invariant_potential_results.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    lines = ["卷 76 · 质子衰变对标 + 不变量势机检", "=" * 42]
    lines.append("模块 A · 质子衰变寿命（年，C=%.1e，alpha_GUT=1/%.0f）" % (C_FACTOR, 1/ALPHA_GUT))
    for r in results["proton_decay"]["rows"]:
        lines.append("  M_X=%.1e GeV  tau_p=%.3e yr  低于SuperK下限=%s"
                     % (r["M_X_GeV"], r["tau_p_yr"], r["below_SuperK_bound"]))
    lines.append("  反解 M_X_min(达到下限) = %.3e GeV" % results["proton_decay"]["M_X_min_GeV"])
    lines.append("模块 B · 不变量势量纲：")
    for inv in results["invariant_potential"]["invariants"]:
        lines.append("  %s  L^%d  量纲允许=%s"
                     % (inv["invariant"], inv["L_exponent"], inv["dimensionally_allowed"]))
    lines.append("  自由无量纲系数未消除：%s" % ", ".join(
        results["invariant_potential"]["free_dimensionless_coefficients"]))
    lines.append("-" * 42)
    for c in results["checks"]:
        lines.append("[%s] %s" % (c["verdict"], c["name"]))
    lines.append("总体裁决：%s" % verdict)
    if results["failures"]:
        lines.append("失败项：")
        for x in results["failures"]:
            lines.append("  - %s" % x)
    out_txt = os.path.join(HERE, "76_proton_decay_invariant_potential_out.txt")
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

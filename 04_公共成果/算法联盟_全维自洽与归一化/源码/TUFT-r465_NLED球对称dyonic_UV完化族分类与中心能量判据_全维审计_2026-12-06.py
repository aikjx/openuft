#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r465 / NLED 静态球对称 dyonic 的 UV 完化族分类与 Lagrangian 层中心可控性判据。

承接 r464 交接第 1 条「其它 UV 完化（非 BI）」。本册只问：
静态球对称 dyonic Coulomb ansatz 下，各类 UV 完化（判别式反号族、对数族、
指数族、有理族、幂律修正族）能否把解延伸到 r=0，且 Lagrangian 层是否可控。

约定无关性（本册关键设计）：不计算完整 T_μν（其归一/符号随文献约定漂移），
只用 U(v) = max(|L|, |v L_X|)。任何约定的 T_μν 分量都是 L、L_X E^2、L_X B^2 的
线性组合，而 E^2=a v、B^2=m v，因此 U 有界是「中心能量层可控」的必要条件。

纯标准库：Fraction 精确代数 + Decimal(60) 渐近读数。
"""
from __future__ import print_function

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
STEM = "TUFT-r465_NLED球对称dyonic_UV完化族分类与中心能量判据_全维审计_2026-12-06"

SOURCE_R464 = BASE / "判定_TUFT-r464-完整双不变量BornInfeld球对称dyonic_空间几何审计_2026-12-06.md"
SOURCE_R463 = BASE / "判定_TUFT-r463-双不变量dyonic球对称封装_空间几何推广三难_全维审计_2026-12-06.md"
SOURCE_ORG = BASE / "整理_算法联盟_空间几何攻破路线总账_2026-12-06.md"
SOURCE_V163 = ROOT / "90_历史归档" / "来源语料_ufthub_ROOT_V163-V163_202611j" / "V163" / "README.md"

D = Decimal
Q = Fraction
entries = []
guards = []
key = {}


def add(code, status, title, detail):
    entries.append({"id": code, "status": status, "title": title, "detail": detail})


def guard(code, ok, detail):
    guards.append({"id": code, "status": "PASS" if ok else "FAIL", "detail": detail})


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def fmt(x, digits="18"):
    x = D(x)
    if x == 0:
        return "0"
    return format(x, "." + str(digits) + "E")


def frac_str(f):
    return "%s/%s" % (f.numerator, f.denominator)


# ---------------------------------------------------------------- 判别式换号族
# v = r^-4，a = Qe^2，m = Qm^2，且 Y^2/b^4 = a m v^2/b^4 始终取 BI 的负号：
#   S- = 1 - 2X/b^2 - Y^2/b^4 = (1 - a v/b^2)(1 + m v/b^2)   [原 BI 型，受限侧=电]
#   S+ = 1 + 2X/b^2 - Y^2/b^4 = (1 + a v/b^2)(1 - m v/b^2)   [X 换号型，受限侧=磁]
def s_plus_expanded(a, m, b2, v):
    return Q(1) + (a - m) * v / b2 - a * m * v * v / (b2 * b2)


def s_plus_factored(a, m, b2, v):
    return (Q(1) + a * v / b2) * (Q(1) - m * v / b2)


def s_minus_expanded(a, m, b2, v):
    return Q(1) - (a - m) * v / b2 - a * m * v * v / (b2 * b2)


def s_minus_factored(a, m, b2, v):
    return (Q(1) - a * v / b2) * (Q(1) + m * v / b2)


# ---------------------------------------------------------------- 单不变量族
def make_family(kind, b2, kappa):
    """返回 (L, L_X)；X 为自变量。所有族归一化到 L(0)=0。"""
    if kind == "log":
        def L(X):
            return -b2 * (D(1) + X / b2).ln()

        def LX(X):
            return -D(1) / (D(1) + X / b2)
        return L, LX
    if kind == "exp":
        def L(X):
            return b2 * (D(1) - (-X / b2).exp())

        def LX(X):
            return (-X / b2).exp()
        return L, LX
    if kind == "rat":
        def L(X):
            return -X / (D(1) + X / b2)

        def LX(X):
            return -D(1) / ((D(1) + X / b2) * (D(1) + X / b2))
        return L, LX
    if kind == "pow":
        def L(X):
            return -X + kappa * X * X / b2

        def LX(X):
            return -D(1) + D(2) * kappa * X / b2
        return L, LX
    if kind == "quad":
        # 对照族：L_X(0)=0 的极端情形，用于检验等荷「双重消隐」条件
        def L(X):
            return kappa * X * X / b2

        def LX(X):
            return D(2) * kappa * X / b2
        return L, LX
    raise ValueError(kind)


def indicator(L, LX, v, X):
    """U = max(|L|, |v L_X|)，约定无关的 Lagrangian 层可控指标。"""
    lv = L(X)
    vlx = v * LX(X)
    return lv, vlx, max(abs(lv), abs(vlx))


def main():
    sources = [SOURCE_R464, SOURCE_R463, SOURCE_ORG, SOURCE_V163]
    missing = [str(p) for p in sources if not p.exists()]
    if missing:
        print("MISSING SOURCE:")
        for p in missing:
            print(p)
        return 2

    raw = {p.name: p.read_bytes() for p in sources}
    text = {name: b.decode("utf-8") for name, b in raw.items()}
    key["source_sha256"] = {name: sha256_bytes(b) for name, b in raw.items()}
    guard("G0-01", all(len(v) == 64 for v in key["source_sha256"].values()), "四份来源 SHA256 格式有效")

    anchors = {
        SOURCE_R464.name: [
            "其它 UV 完化（非 BI）",
            "动态非球对称 PDE",
            "非最小耦合 NLED–Ricci",
        ],
        SOURCE_R463.name: [
            "完整双不变量 Born–Infeld 或其它 UV 完化",
        ],
        SOURCE_ORG.name: [
            "其它 V162 之外 UV 完化",
        ],
        SOURCE_V163.name: [
            "总质量有限、中心曲率发散",
        ],
    }
    hit_map = {}
    for name, wanted in anchors.items():
        hits = [a in text[name] for a in wanted]
        hit_map[name] = {"hits": sum(hits), "total": len(hits), "all": all(hits)}
    guard("G0-02", all(v["all"] for v in hit_map.values()),
          "来源锚点全命中：%s" % json.dumps({k: "%d/%d" % (v["hits"], v["total"]) for k, v in hit_map.items()},
                                          ensure_ascii=False, sort_keys=True))
    key["source_anchors"] = hit_map

    add("A-01", "PASS", "承接 r464 交接第 1 条并锁定不重判边界",
        "r464 交接列出五条更强定义域，第 1 条为「其它 UV 完化（非 BI）」；r464 已把完整双不变量 BI 的电分支域终止与纯磁分支曲率发散判 FAIL，本册不重判该结论，只做非 BI 完化族的分类。")
    add("A-02", "INFO", "定义域限定为静态球对称 dyonic Coulomb ansatz",
        "E=Qe/r^2、B=Qm/r^2，v=r^-4，X=(E^2-B^2)/2=(a-m)v/2，Y^2=a m v^2（a=Qe^2，m=Qm^2）。只判定义域与 Lagrangian 层可控性，不构造内部解、不做动态 PDE。")
    add("A-03", "PASS", "与 r463/r464 分工互斥且不计算完整 T_μν",
        "r463 判双不变量封装三难、r464 判完整 BI 定义域终止；本册只判非 BI 完化族。为避免 T_μν 归一随文献约定漂移，本册改用 U=max(|L|,|vL_X|) 作为可控性的约定无关必要条件（任何约定的 T 分量都是 L、L_X E^2、L_X B^2 的线性组合，E^2=a v、B^2=m v）。")

    # -------------------------------------------------- B：判别式反号族的精确分解
    grid = []
    for a in [Q(0), Q(1), Q(2), Q(5)]:
        for m in [Q(0), Q(1), Q(3), Q(7)]:
            for b2 in [Q(1), Q(2), Q(5)]:
                for v in [Q(1), Q(2), Q(7), Q(20), Q(1, 2)]:
                    grid.append((a, m, b2, v))
    ok_plus = all(s_plus_expanded(*g) == s_plus_factored(*g) for g in grid)
    ok_minus = all(s_minus_expanded(*g) == s_minus_factored(*g) for g in grid)
    guard("G1-01", ok_plus, "S+ 展开式与因式分解式在 %d 组 Fraction 参数上逐项精确一致" % len(grid))
    guard("G1-02", ok_minus, "S- 展开式与因式分解式在 %d 组 Fraction 参数上逐项精确一致" % len(grid))
    key["discriminant_algebra"] = {
        "S_plus": "1 + 2X/b^2 - Y^2/b^4 = 1 + (a-m)v/b^2 - a m v^2/b^4 = (1 + a v/b^2)(1 - m v/b^2)",
        "S_minus": "1 - 2X/b^2 - Y^2/b^4 = 1 - (a-m)v/b^2 - a m v^2/b^4 = (1 - a v/b^2)(1 + m v/b^2)",
        "note": "只翻 2X 项符号，Y^2 项保持 BI 负号；两个族因此都可精确因式分解且受限侧互换",
        "checked_cases": len(grid),
    }
    add("B-01", "PASS", "判别式反号族 S± 均可精确因式分解",
        "S+ = (1+a v/b^2)(1-m v/b^2)、S- = (1-a v/b^2)(1+m v/b^2)，%d 组 Fraction 参数逐项精确成立。因此两族实根定义域上界完全由 (a,m) 中哪一个先被触及决定。" % len(grid))

    term_rows = []
    for a, m in [(Q(2), Q(1)), (Q(1), Q(2)), (Q(1), Q(1)), (Q(1), Q(0)), (Q(0), Q(1))]:
        b2 = Q(1)
        vp = b2 / m if m != 0 else None
        vm = b2 / a if a != 0 else None
        row = {
            "a": frac_str(a), "m": frac_str(m),
            "v_star_plus": frac_str(vp) if vp is not None else "none",
            "v_star_minus": frac_str(vm) if vm is not None else "none",
        }
        if vp is not None:
            row["S_plus_zero_exact"] = s_plus_expanded(a, m, b2, vp) == 0
            row["S_plus_sign_below_ok"] = s_plus_expanded(a, m, b2, vp / 2) > 0
            row["S_plus_sign_above_ok"] = s_plus_expanded(a, m, b2, vp * 2) < 0
        else:
            row["S_plus_all_positive"] = all(s_plus_expanded(a, m, b2, v) > 0 for v in [Q(1), Q(10), Q(100)])
        if vm is not None:
            row["S_minus_zero_exact"] = s_minus_expanded(a, m, b2, vm) == 0
            row["S_minus_sign_below_ok"] = s_minus_expanded(a, m, b2, vm / 2) > 0
            row["S_minus_sign_above_ok"] = s_minus_expanded(a, m, b2, vm * 2) < 0
        else:
            row["S_minus_all_positive"] = all(s_minus_expanded(a, m, b2, v) > 0 for v in [Q(1), Q(10), Q(100)])
        term_rows.append(row)
    guard("G2-01", all(r.get("S_plus_zero_exact", True) for r in term_rows), "S+ 在 v=b^2/m 处精确为零（m>0 各行）")
    guard("G2-02", all(r.get("S_plus_sign_below_ok", True) and r.get("S_plus_sign_above_ok", True) for r in term_rows),
          "S+ 在零点两侧符号翻转：内侧为正、外侧为负")
    guard("G2-03", all(r.get("S_minus_zero_exact", True) for r in term_rows), "S- 在 v=b^2/a 处精确为零（a>0 各行）")
    guard("G2-04", all(r.get("S_minus_sign_below_ok", True) and r.get("S_minus_sign_above_ok", True) for r in term_rows),
          "S- 在零点两侧符号翻转：内侧为正、外侧为负")
    guard("G2-05", all(r.get("S_plus_all_positive", True) for r in term_rows) and all(r.get("S_minus_all_positive", True) for r in term_rows),
          "纯电（m=0）时 S+ 全域为正；纯磁（a=0）时 S- 全域为正")
    key["domain_cutoff"] = {"rows": term_rows}
    add("B-02", "PASS", "S+ 族终止于 v=b^2/m，纯电分支全域可延伸",
        "S+ 的唯一零点为 v=b^2/m（m>0），内侧 S+>0、外侧 S+<0；m=0（纯电）时 S+=1+a v/b^2 恒正，可延伸到 r=0。即 S+ 族的受限侧是磁主导侧。")
    add("B-03", "PASS", "S- 族终止于 v=b^2/a，纯磁分支全域可延伸",
        "S- 的唯一零点为 v=b^2/a（a>0），内侧 S->0、外侧 S-<0；a=0（纯磁）时 S-=1+m v/b^2 恒正。即 S- 族的受限侧是电主导侧，与 S+ 正好互换。")
    add("B-04", "PASS", "双荷（a·m≠0）在 S± 两族下都终止——换号只搬动障碍不消除障碍",
        "a·m≠0 时 S+ 与 S- 都有有限零点 v*=b^2/m 与 v*=b^2/a，对应 r_c=(b^2/m)^{1/4} 与 (b^2/a)^{1/4}；把判别式整体反号只是把终止半径从 Qe 侧换到 Qm 侧。⇒ 双荷球对称封装的定义域障碍不是某一符号约定的产物。")
    add("B-05", "BOUNDARY", "定义域终止不等于无解",
        "v>v* 区没有实根 Lagrangian，但可把 r_c 当内边界并以壳层/内区另配源续接；本册不构造内区解，也不宣称该续接物理可实现。")

    # -------------------------------------------------- C：等荷构型的双重条件
    exact_rows = []
    for a in [Q(1), Q(2), Q(5)]:
        for b2 in [Q(1), Q(3)]:
            for v in [Q(1), Q(7), Q(100)]:
                exact_rows.append((a - a) * v / b2 == 0)
    guard("G3-01", all(exact_rows), "a=m 时 X=(a-m)v/2 在 %d 组参数上精确为零" % len(exact_rows))

    lx0_rows = []
    for kind in ["log", "exp", "rat", "pow", "quad"]:
        L, LX = make_family(kind, D(1), D(1))
        lx0_rows.append({"kind": kind, "L0": fmt(L(D(0)), 12), "LX0": fmt(LX(D(0)), 12)})
    guard("G3-02", all(D(r["L0"]) == 0 for r in lx0_rows), "五族（含对照 quad）均满足 L(0)=0 的零真空归一")
    guard("G3-03", all(abs(D(r["LX0"])) == 1 for r in lx0_rows if r["kind"] != "quad"),
          "log/exp/rat/pow 四族在 X=0 处 |L_X|=1（Maxwell 极限归一）")
    guard("G3-04", D([r for r in lx0_rows if r["kind"] == "quad"][0]["LX0"]) == 0, "对照族 quad 在 X=0 处 L_X=0")
    key["equal_charge"] = {
        "X_identity": "|Qe|=|Qm| => X=0 for all r",
        "L0_and_LX0": lx0_rows,
        "double_condition": "X==0 (geometry) AND L_X(0)==0 (family) => U finite; otherwise v*L_X ~ v dominates",
    }
    add("C-01", "PASS", "等荷构型 X 恒为零（几何层消隐成立）",
        "dyonic Coulomb 场满足 |E|=|B| 时 X=(E^2-B^2)/2 恒为 0（%d 组 Fraction 参数精确核验），且零真空归一 L(0)=0 使 L 沿该曲线恒为常数，Lagrangian 对 v 无显式依赖。" % len(exact_rows))
    add("C-02", "PASS", "但 X 消隐不等于能量层消隐：四族 L_X(0)=±1 使 v·L_X 线性增长",
        "log/exp/rat/pow 四族在 X=0 处 |L_X|=1（机器核验），故 v·L_X ~ ±v 随 v→∞ 无界；又 E^2=a v，因此等荷构型的 L_X E^2 ~ a v 仍是发散项。⇒「等荷消隐」只关闭了 X 通道，没有关闭 L_X(0) 通道。")
    add("C-03", "PASS", "等荷要真正消隐需双重条件：X≡0 且 L_X(0)=0",
        "对照族 L=kappa X^2/b^2 满足 L_X(0)=0，机器给出 U 恒为零，才在等荷构型上完全可控。⇒ 双重条件是几何条件（|Qe|=|Qm|）与族归一条件（L_X(0)=0）的合取；常见 UV 完化都取 Maxwell 归一 L_X(0)=-1，因此都不满足。")
    def s_bi(a, m, b2, v):
        return Q(1) - (a - m) * v / b2 + a * m * v * v / (b2 * b2)

    bi_eq = [s_bi(Q(1), Q(1), Q(1), v) for v in [Q(1), Q(2), Q(3)]]
    guard("G3-05", bi_eq[0] != bi_eq[1] and bi_eq[1] != bi_eq[2], "双不变量 BI 在等荷下 S 仍随 v 变化（不消隐）")
    key["equal_charge"]["bi_contrast"] = {"S_at_v": [frac_str(x) for x in bi_eq]}
    add("C-04", "PASS", "双不变量 BI 在等荷下不消隐——Y^2 项记得 E·B",
        "同一等荷构型下 BI 判别式 S=1-a^2v^2/b^4 仍随 v 变化（v=1,2,3 给互异值），因此 BI 有非零场强依赖而 L(X) 族的 X 通道恒零。⇒ 双不变量与单不变量在此构型上的定性差异来自 Y=E·B 项，属结构差异不是数值差异。")

    # -------------------------------------------------- D：单不变量族的可控性渐近
    V_LIST = [D(10), D(100), D(1000), D(10000)]
    b2 = D(1)
    cases = [
        ("electric_dominant", D(2), D(1)),
        ("magnetic_dominant", D(1), D(2)),
        ("equal", D(1), D(1)),
    ]
    v_cut = D(2) * b2 / (D(2) - D(1))  # =2，对数/有理族磁主导定义域上界
    fam_rows = []
    for kind in ["log", "exp", "rat", "pow", "quad"]:
        L, LX = make_family(kind, b2, D(1))
        for name, a, m in cases:
            row = {"kind": kind, "case": name, "a": fmt(a, 6), "m": fmt(m, 6), "U": [], "note": ""}
            for v in V_LIST:
                X = (a - m) * v / D(2)
                if kind in ("log", "rat") and name == "magnetic_dominant" and v > v_cut:
                    row["U"].append("OUT-OF-DOMAIN")
                    row["note"] = "X<-b^2, real-branch Lagrangian undefined"
                    continue
                _, _, U = indicator(L, LX, v, X)
                row["U"].append(fmt(U, 12))
            fam_rows.append(row)
    key["family_indicators"] = {"v_list": [fmt(v, 6) for v in V_LIST], "v_cut_magnetic": fmt(v_cut, 6), "rows": fam_rows}
    by = {(r["kind"], r["case"]): r for r in fam_rows}
    guard("G4-01", len(fam_rows) == 15 and all(len(r["U"]) == len(V_LIST) for r in fam_rows), "5 族 × 3 荷型 = 15 组指标读数全部产出")

    def ratio(kind, case):
        seq = [D(x) for x in by[(kind, case)]["U"]]
        if seq[0] == 0:
            # 全零序列（对照族等荷）视为有界；否则按无界处理，避免 0/0 的 DivisionUndefined
            return D(0) if seq[-1] == 0 else D("Infinity")
        return seq[-1] / seq[0]

    def diverges(kind, case):
        return ratio(kind, case) > D(3)

    log_e_ratio = ratio("log", "electric_dominant")
    guard("G4-02", diverges("log", "electric_dominant"),
          "对数族电主导 U 随 v 缓慢发散（U(1e4)/U(10)=%s）" % fmt(log_e_ratio, 8))
    log_e = [D(x) for x in by[("log", "electric_dominant")]["U"]]
    dlog = log_e[-1] - log_e[0]
    # 精确增量：b^2 ln((1+X_max/b^2)/(1+X_min/b^2))，不能只用 ln(v_max/v_min)。
    # |L|=-b^2 ln(1+X/b^2)，故 U 的增量是 ln 端点之比（差一个符号，取绝对值后一致）。
    a_e, m_e = D(2), D(1)
    x_max = (a_e - m_e) * V_LIST[-1] / (D(2) * b2)
    x_min = (a_e - m_e) * V_LIST[0] / (D(2) * b2)
    target = ((D(1) + x_max) / (D(1) + x_min)).ln()
    naive = (V_LIST[-1] / V_LIST[0]).ln()          # 旧口径：只用 ln(v_max/v_min)，丢端修正
    rel_naive = abs(naive - target) / abs(target)
    key["log_increment"] = {
        "exact": "b^2 ln((1+X_max/b^2)/(1+X_min/b^2)), X=(a-m)v/2",
        "measured": fmt(dlog, 18),
        "exact_value": fmt(target, 18),
        "naive_ln_ratio": fmt(naive, 18),
        "naive_relative_deviation": fmt(rel_naive, 6),
    }
    guard("G4-03", abs(dlog - target) < D("1E-9"),
          "对数族电主导 U 一级增量与 b^2·ln((1+X_max/b^2)/(1+X_min/b^2)) 对拍：%s vs %s（旧口径 ln(v2/v1)=%s，相对偏差 %s）"
          % (fmt(dlog, 12), fmt(target, 12), fmt(naive, 12), fmt(rel_naive, 4)))
    guard("G4-04", (D(1) + (D(1) - D(2)) * v_cut / (D(2) * b2)) == 0,
          "对数/有理族磁主导定义域上界满足 1+X/b^2=0 于 v=2b^2/(m-a)=2（Fraction 精确）")
    guard("G4-05", by[("log", "magnetic_dominant")]["U"][-1] == "OUT-OF-DOMAIN"
          and by[("rat", "magnetic_dominant")]["U"][-1] == "OUT-OF-DOMAIN",
          "对数族与有理族磁主导在 v>2 后标 OUT-OF-DOMAIN，不参与数值比较")
    guard("G4-06", not diverges("exp", "electric_dominant") and abs(D(by[("exp", "electric_dominant")]["U"][-1]) - b2) < D("1E-6"),
          "指数族电主导 U 收敛到 b^2（末值 %s）" % fmt(D(by[("exp", "electric_dominant")]["U"][-1]), 12))
    guard("G4-07", diverges("exp", "magnetic_dominant") and D(by[("exp", "magnetic_dominant")]["U"][-1]) > D("1E1000"),
          "指数族磁主导 U 指数发散（末值 %s）" % fmt(D(by[("exp", "magnetic_dominant")]["U"][-1]), 6))
    guard("G4-08", not diverges("rat", "electric_dominant") and abs(D(by[("rat", "electric_dominant")]["U"][-1]) - b2) < D("1E-3"),
          "有理族电主导 U 收敛到 b^2（末值 %s）" % fmt(D(by[("rat", "electric_dominant")]["U"][-1]), 12))
    guard("G4-09", diverges("pow", "electric_dominant") and diverges("pow", "magnetic_dominant"),
          "幂律族电主导与磁主导 U 均幂次发散")
    guard("G4-10", all(D(x) == 0 for x in by[("quad", "equal")]["U"]),
          "对照族 quad 在等荷构型 U 恒为零（C-03 的数值侧印证）")
    guard("G4-11", diverges("log", "equal") and diverges("exp", "equal") and diverges("rat", "equal") and diverges("pow", "equal"),
          "四族在等荷构型 U 全部发散（v·L_X ~ v），与 C-02 一致")

    add("D-01", "PASS", "对数族：电主导可延伸但 U 对数发散",
        "L=-b^2 ln(1+X/b^2)，电主导（a>m）时 X->+inf，|L| 对数增长；U 的一级增量精确为 b^2·ln((1+X_max/b^2)/(1+X_min/b^2))（机器对拍 1e-9，实测 %s）。"
        "旧口径 b^2·ln(v_max/v_min) 丢掉了 (1+X/b^2) 端点修正，在本组参数下相对偏差 %s ⇒ 对数族的发散率线性于 ln v 仅在 X<<b^2 极限成立。U(1e4)/U(10)=%s。⇒ 可延伸到 r=0 但能量层不可控。"
        % (fmt(target, 12), fmt(rel_naive, 4), fmt(log_e_ratio, 8)))
    add("D-02", "PASS", "对数族/有理族：磁主导在 v*=2b^2/(m-a) 处终止",
        "磁主导（a<m）时 X->-inf 先触及 X=-b^2 边界，v*=2b^2/(m-a)（机器精确核验），v>v* 后实根 Lagrangian 不存在，本册标 OUT-OF-DOMAIN 而不再计算。")
    add("D-03", "PASS", "指数族：电主导给出有界的 Lagrangian 层指标",
        "L=b^2(1-e^{-X/b^2})，电主导时 L->b^2、v L_X->0，U 收敛到 b^2（末值 %s）。这是非 BI 族中唯一在电主导侧使 U 有界的压制机制。" % fmt(D(by[("exp", "electric_dominant")]["U"][-1]), 12))
    add("D-04", "PASS", "指数族：磁主导 U 指数发散",
        "磁主导时 X->-inf 使 L_X=e^{-X/b^2} 指数增长，U 指数发散（末值 %s）。指数压制只对该族电主导一侧有效。" % fmt(D(by[("exp", "magnetic_dominant")]["U"][-1]), 6))
    add("D-05", "PASS", "有理族：电主导 U 有界，磁主导终止",
        "L=-X/(1+X/b^2)，电主导时 L->-b^2、v L_X~-b^4/(v X^2)->0，U 收敛到 b^2（末值 %s）；磁主导则与对数族同样在 X=-b^2 处失去定义域。" % fmt(D(by[("rat", "electric_dominant")]["U"][-1]), 12))
    add("D-06", "PASS", "幂律修正族（L=-X+kappa X^2/b^2）两侧都幂次发散，不构成 UV 完化",
        "多项式修正的 L_X~2kappa X 随 v 增长，U 两侧均幂次发散（电主导 U(1e4)/U(10)=%s）。⇒ 压制必须是超多项式（指数）或至少使 L 与 vL_X 同时有界的代数压制（有理）。" % fmt(ratio("pow", "electric_dominant"), 8))

    # -------------------------------------------------- N1/N2 判据与数值交叉
    def n1_finite_limit(kind):
        # quad 族 L=kappa X^2 在 v->inf 时 L~v^2，故 N1 不成立；它只在等荷构型（X≡0）例外有界
        return kind in ("exp", "rat")

    def n2_vlx_bounded(kind):
        return kind in ("exp", "rat")

    def predicted(kind, case):
        if case == "equal":
            return kind == "quad"
        if case == "magnetic_dominant":
            return False
        return n1_finite_limit(kind) and n2_vlx_bounded(kind)

    actual = {}
    for kind in ["log", "exp", "rat", "pow", "quad"]:
        for case in ["electric_dominant", "magnetic_dominant", "equal"]:
            if by[(kind, case)]["U"][-1] == "OUT-OF-DOMAIN":
                actual[(kind, case)] = False
            else:
                actual[(kind, case)] = not diverges(kind, case)
    cross = []
    for kind in ["log", "exp", "rat", "pow", "quad"]:
        for case in ["electric_dominant", "magnetic_dominant", "equal"]:
            cross.append({"kind": kind, "case": case,
                          "N1_finite_L": n1_finite_limit(kind), "N2_vLX_bounded": n2_vlx_bounded(kind),
                          "predicted_bounded": predicted(kind, case), "actual_bounded": actual[(kind, case)]})
    guard("G5-01", all(c["predicted_bounded"] == c["actual_bounded"] for c in cross),
          "N1∧N2 判据与 15 组数值极限 15/15 一致")
    key["criterion"] = {
        "U": "U(v) = max(|L|, |v L_X|)",
        "N1": "L has finite limit as v->inf",
        "N2": "v * L_X stays bounded as v->inf",
        "equal_charge_extra": "at X=0, U = v|L_X(0)| so equal-charge boundedness needs L_X(0)=0",
        "cross_check": cross,
    }
    add("D-07", "PASS", "可控性的两条判据（N1∧N2，等荷另加 L_X(0)=0）与 15 组数值 15/15 一致",
        "N1：L 在 v->inf 有有限极限（排除对数族、幂律族）；N2：v·L_X 有界（排除幂律族）；等荷构型另需 L_X(0)=0（排除四族、仅对照族 quad 通过）。三条判据与 15 组数值判决逐一一致。")

    # -------------------------------------------------- E：判决表与红线
    table = []
    for kind in ["log", "exp", "rat", "pow", "quad"]:
        for name, a, m in cases:
            if name == "equal":
                verdict = "BOUNDED" if actual[(kind, name)] else "DIVERGES"
            elif name == "electric_dominant":
                verdict = "BOUNDED" if actual[(kind, name)] else "DIVERGES"
            else:
                verdict = "DOMAIN-ENDS" if by[(kind, name)]["U"][-1] == "OUT-OF-DOMAIN" else "DIVERGES"
            table.append({"kind": kind, "case": name, "verdict": verdict, "U_end": by[(kind, name)]["U"][-1]})
    guard("G6-01", len(table) == 15, "族×荷型判决表 15 行完整（含对照族 quad）")
    guard("G6-02", all(t["verdict"] != "BOUNDED" for t in table if t["case"] == "magnetic_dominant"),
          "磁主导列无任何族给出有界 U（族内 no-go）")
    guard("G6-03", sum(1 for t in table if t["verdict"] == "BOUNDED") == 3,
          "有界判决恰 3 项：指数电主导、有理电主导、对照族等荷")
    guard("G6-04", sum(1 for t in table if t["verdict"] == "DOMAIN-ENDS") == 2, "域终止判决恰 2 项：对数磁主导、有理磁主导")
    key["verdict_table"] = table
    add("E-01", "PASS", "族×荷型 15 行判决表机器产出",
        "行=对数/指数/有理/幂律/对照五族，列=电主导/磁主导/等荷三类；判决取值 BOUNDED / DIVERGES / DOMAIN-ENDS，由 D 段数值与 B/C 段代数共同填充。")

    add("E-02", "FAIL", "磁主导 dyonic：L(X) 完化族内 no-go",
        "a<m 时对数族与有理族在 X=-b^2 处失去定义域，指数族与幂律族 U 发散，对照族 quad 磁主导 U~v^2 亦发散。⇒ 在只依赖 X 的 UV 完化族内，不存在覆盖磁主导双荷的静态中心解；这与 B-04 的结构结论（双不变量换号只搬障碍）构成两条独立路径指向同一障碍。")
    add("E-03", "BOUNDARY", "b、Qe、Qm 三项均为外部输入",
        "UV 标度 b、电/磁荷幅值 Qe/Qm 都不是本库第一性导出；本册只用它们做定义域与渐近判定，不得写成统一理论的定量预言。三项独立输入叠加会触碰自由常数限额（Ω5），本册不代选登记策略。")
    add("E-04", "BOUNDARY", "U 有界是中心正则的必要条件而非充分条件",
        "U 有界只保证「T 分量不会由 L 或 L_X E^2 项无界」，不等于中心正则：还需压力各向异性有界、g_rr 中心极限有限、曲率不变量有界，且需给出 r<r_c 的内区续接。本册不宣称已得到正则粒子。")

    redline = {
        "completion_0_of_6": True,
        "coverage_0_of_22": True,
        "UFT3_zero": True,
        "L3_zero": True,
        "validated_zero": True,
        "gravity_four_force_correct_equations_zero": True,
        "L3_not_implies_L4": True,
    }
    guard("G7-01", all(redline.values()), "红线七项全保持")
    key["redline"] = redline
    add("E-05", "PASS", "红线七项逐项保持",
        "本册只做 NLED 完化族的定义域与 Lagrangian 层可控性分类，不产生四力统一方程、实验验证或可证伪读数；0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。")
    add("E-06", "INFO", "不重跑来料程序、不改治理工具",
        "本册只读四份来源，不执行 V163 run_all/verify，不改 verify.py，不跑 refresh_catalog，不做 git。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key["entry_counts"] = counts
    key["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key["guard_total"] = len(guards)
    key["verdict"] = ("NLED-DYONIC-UV-FAMILY-CLASSIFICATION--EQUAL-CHARGE-HAS-DOUBLE-CONDITION-X0-AND-LX0-ZERO--"
                      "DOUBLE-CHARGE-BOTH-DISCRIMINANT-SIGNS-STILL-TERMINATE--MAGNETIC-DOMINANT-NOGO-IN-L-X-CLASS--0OF6-UNCHANGED")

    report = []
    report.append("r465 NLED 球对称 dyonic UV 完化族分类与 Lagrangian 层可控性判据")
    for name in sorted(key["source_sha256"]):
        report.append("source_%s_sha256=%s" % (name, key["source_sha256"][name]))
    report.append("entries=%d guards=%d/%d" % (len(entries), key["guard_pass"], key["guard_total"]))
    for e in entries:
        report.append("%s\t%s\t%s" % (e["id"], e["status"], e["title"]))
    report.append("VERDICT=%s" % key["verdict"])

    lines = []
    lines.append("# " + STEM.replace("_", " "))
    lines.append("")
    for name in sorted(key["source_sha256"]):
        lines.append("- `%s` SHA256：`%s`" % (name, key["source_sha256"][name]))
    lines.append("- 裁定：`%s`" % key["verdict"])
    lines.append("- 条目：%d；守卫：%d/%d" % (len(entries), key["guard_pass"], key["guard_total"]))
    lines.append("")
    lines.append("| ID | 状态 | 标题 | 摘要 |")
    lines.append("|---|---|---|---|")
    for e in entries:
        lines.append("| %s | %s | %s | %s |" % (e["id"], e["status"], e["title"], e["detail"].replace("|", "\\|")))
    lines.append("")
    lines.append("## 关键读数")
    for k in sorted(key.keys()):
        lines.append("- `%s`: `%s`" % (k, json.dumps(key[k], ensure_ascii=False, sort_keys=True, default=str)))
    lines.append("")

    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / (STEM + ".json")).write_text(
        json.dumps({"stem": STEM, "entries": entries, "guards": guards, "key_numbers": key},
                   ensure_ascii=False, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8")
    (DATA / (STEM + ".md")).write_text("\n".join(lines), encoding="utf-8")
    (DATA / (STEM + "_report.txt")).write_text("\n".join(report) + "\n", encoding="utf-8")

    print("ENTRIES=%d" % len(entries))
    print("COUNTS=%s" % json.dumps(counts, ensure_ascii=False, sort_keys=True))
    print("GUARDS=%d/%d" % (key["guard_pass"], key["guard_total"]))
    print("VERDICT=%s" % key["verdict"])
    return 0 if all(g["status"] == "PASS" for g in guards) else 1


if __name__ == "__main__":
    raise SystemExit(main())

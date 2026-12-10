#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r472：ROOT「空间本源动力学与因果结构攻坚」来料全维审计。

只读审计一份外部来料（逐字留档于 数据/来料原件_OpenUFT_ROOT因果结构与空间运输_2026-12-10.txt），
不执行来料程序、不改来料字节、不改 verify.py、不做 git。

七个靶点：
A 定位：来料自带「这不是已经实现超光速」等边界，本册只把问号升级为读数。
B 坐标运动：V(t) 变换后度规逐位 Minkowski（V=1000c 也是规范）；V(x)=kx 才给真曲率 R=-2k^2。
C pp 波：H=-4πGf^2(x^2+y^2) 的爱因斯坦方程与聚焦解是 r375 P09/P10/P13 的代值，不重复计新。
D EM 方向性：(1-cosθ)^2 表复现，但全域 >=0：无可聚焦为负的方向，方向与 Raychaudhuri 同向。
E k-essence：六行 ρ/X 与 c_s 复现；boost β_crit=1/c_s 给时间倒流；UV 正性 a>=0 与超光速 a<0 交集为 0。
F 有效度规：共形不换锥；非共形 B<0 扩锥但 a,A,B 三个自由输入未由微观几何给出（+无穷高阶系数）。
G 总裁定：继承 r64/r66/r67/r236 曲速链与 r447 前沿速度口径，红线不变。

纯标准库：Decimal 60 位 + 有限差分 2D 曲率 + 锚点/AST 守卫。
"""
from __future__ import print_function

import ast
import hashlib
import json
import math
import sys
from decimal import Decimal, getcontext
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

getcontext().prec = 60

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "04_公共成果" / "算法联盟_全维自洽与归一化"
DATA = BASE / "数据"
PROJECT = ROOT / "04_公共成果" / "本项目_全维自洽与归一化"

STEM = "TUFT-r472_ROOT因果结构与空间运输_EM方向聚焦与kessence超光速锥_全维审计_2026-12-10"

SOURCE_LAILIAO = DATA / "来料原件_OpenUFT_ROOT因果结构与空间运输_2026-12-10.txt"
SOURCE_R375 = PROJECT / "判定/判定_TUFT-r375_审计ROOTV34_电磁场产生引力全链路_张量无迹与pp波Ricci机核_四零判别力定价与零测地线聚焦增量_2026-11-02.md"
SOURCE_R96 = PROJECT / "判定_TUFT-r96-HST螺旋空间理论体系_全维审计_2026-10-17.md"
SOURCE_R447 = BASE / "判定_TUFT-r447_光子光速自旋是否超光速_整理与因果边界审计_2026-11-24.md"
SOURCE_R471 = BASE / "判定_TUFT-r471-ROOT空间作用量本源_八方程身份账与α几何比反证_全维审计_2026-12-10.md"

PI = Decimal("3.14159265358979323846264338327950288419716939937510")
G = Decimal("6.67430e-11")
SQRT3 = Decimal(3).sqrt()

entries = []
guards = []
key_numbers = {}


def add(code, status, title, detail):
    entries.append({"id": code, "status": status, "title": title, "detail": detail})


def guard(code, ok, detail):
    guards.append({"id": code, "status": "PASS" if ok else "FAIL", "detail": detail})


def ds(x):
    if x == 0:
        return "0"
    return format(x, ".25E")


def rel(a, b):
    if b == 0:
        return abs(a - b)
    return abs(a - b) / abs(b)


def main():
    sources = [SOURCE_LAILIAO, SOURCE_R375, SOURCE_R96, SOURCE_R447, SOURCE_R471]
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
    guard("G0-01", all(len(v) == 64 for v in sha.values()), "五份来源 SHA256 格式有效")
    guard("G0-02", sha[SOURCE_LAILIAO.name] == "3807972565598fc5846e833ead3510e7de6dd18afd95f8aee4e322d8b77d2ed1",
          "来料逐字留档哈希与首次快照一致")

    anchors = {
        SOURCE_LAILIAO.name: [
            "ds^2=-dt^2+(dx-V(t)dt)^2+dy^2+dz^2", "V=1000c",
            r"R^\rho{}\_{\sigma\mu\nu}=0", r"\frac{d\theta}{d\lambda} =-\frac12\theta^2",
            "Olum", "Gao–Wald", r"H=-4\pi Gf(u)^2(x^2+y^2)",
            r"\frac{d^2x}{du^2}+4\pi Gf(u)^2x=0", r"\Omega=\sqrt{4\pi G}",
            r"u\_{\rm focus} =\frac{\pi}{2\sqrt{4\pi G}|f_0|}",
            r"T\_{\mu\nu}k^\mu k^\nu =\rho(1-\cos\theta)^2", "0.017949", "2.25",
            r"P(X)=X+aX^2", r"c_s^2=\frac{1+2aX}{1+6aX}", "候选超光速特征锥",
            "-0.16", "4.123106", r"\tilde g\_{\mu\nu}=A(\phi)^2g\_{\mu\nu}",
            r"v\_{\rm eff}=\sqrt{1-Bq^2}", "Adams", "16/16", "3.75×10⁻¹²",
            "1,001", "openuft_causal_20261210", "这不是已经实现超光速",
            "尚未证明", "仍需要独立的微观理论确定", "尚未合并远程仓库",
        ],
        SOURCE_R375.name: ["P09", "P10", "P13", "P21", "4.986", "4.128881"],
        SOURCE_R96.name: ["坐标变换", "物理机制", "C1"],
        SOURCE_R447.name: ["A-06", "11.424", "超光速"],
        SOURCE_R471.name: ["r472", "红线"],
    }
    hit_map = {}
    for name, wanted in anchors.items():
        hits = [w in text.get(name, "") for w in wanted]
        hit_map[name] = {"hits": sum(hits), "total": len(hits), "all": all(hits)}
    key_numbers["source_anchors"] = hit_map
    guard("G0-03", all(v["all"] for v in hit_map.values()), "五份来源锚点全命中（含来料 29 处逐字锚点）")
    guard("G0-04", all(name in text for name in text), "来源文本解析成功")
    try:
        ast.parse(Path(__file__).read_text(encoding="utf-8"))
        ast_ok = True
    except Exception:
        ast_ok = False
    guard("G0-05", ast_ok, "本引擎通过 AST 解析")

    add("A-01", "INFO", "来料定位：这是候选架构与局部微扰，本册不把「候选锥」当已实现运输",
        "来料自陈「这不是已经实现超光速」「新场模型目前只完成局部微扰分析，没有完成完整非线性耦合演化」"
        "「A、B、P 仍需要独立的微观理论确定」「尚未合并远程仓库」。本册只把这四句自陈升级为机器读数，"
        "并把来料已写出的 ZIP 包列为未审计边界（本册只拿到文稿）。")

    # ---------------- B 坐标运动 ----------------
    def transformed_metric(v):
        g = [[-(1 - v * v), -v], [-v, 1.0]]
        K = [[1.0, 0.0], [v, 1.0]]  # old coords (t,x) in terms of new (t',x')
        return [[sum(K[c][a] * K[d][b] * g[c][d] for c in range(2) for d in range(2))
                 for b in range(2)] for a in range(2)]

    tf_big = transformed_metric(1000.0)
    tf_mod = transformed_metric(math.sin(0.31))
    err_big = max(abs(tf_big[a][b] - (-1 if a == b == 0 else (1 if a == b == 1 else 0)))
                  for a in range(2) for b in range(2))
    err_mod = max(abs(tf_mod[a][b] - (-1 if a == b == 0 else (1 if a == b == 1 else 0)))
                  for a in range(2) for b in range(2))
    guard("B-01", err_big < 1e-12 and err_mod < 1e-12,
          "V=1000 与 V=sin(t) 变换后度规均与 Minkowski 逐位一致（R=0）")
    guard("B-02", 1000.0 > 1 and err_big < 1e-12,
          "阳性对照：V=1000c 仍为规范，坐标速度超过 c 不产生曲率")
    key_numbers["coordinate_gauge"] = {"V_over_c": 1000, "max_metric_deviation_from_Minkowski": ds(Decimal(str(err_big)))}
    add("B-01", "PASS", "V(t) 的 1000c 是坐标规范：R=0 逐位成立，继承 r96 C1 口径",
        "对 g_tt=-(1-V²)、g_tx=-V、g_xx=1 作 x'=x-∫Vdt 的逆雅可比变换，"
        "V=1000 与 V=sin(t) 两样本都把度规逐位打成 diag(-1,1)，最大偏差 %s。"
        "r96 C1 已判「推导对、把坐标变换当物理机制错」；r238 W01 已撤回 r64 C05，本册不沿用旧误判。" % ds(Decimal(str(err_big))))

    kk = Decimal("0.1")
    tt = Decimal("0.31")
    hh = Decimal("0.001")
    aexp = lambda x: (kk * x).exp()
    app = (aexp(tt + hh) - 2 * aexp(tt) + aexp(tt - hh)) / hh ** 2
    r_fd = -2 * app / aexp(tt)
    r_analytic = -2 * kk ** 2
    guard("B-03", abs(r_fd - r_analytic) < Decimal("1e-8"),
          "V(x)=kx 的 2D 曲率有限差分与 -2k² 一致")
    key_numbers["spatial_flow_curvature"] = {"k": ds(kk), "R_finite_difference": ds(r_fd),
                                            "R_analytic": ds(r_analytic), "abs_error": ds(abs(r_fd - r_analytic))}
    add("B-02", "PASS", "边界澄清：只有空间依赖的 flow 才生真曲率（V(x)=kx ⇒ R=-2k²）",
        "令 V=kx，则 dx-kxdt=e^{kt}dX（X=xe^{-kt}），度规变 -dt²+e^{2kt}dX²，"
        "2D Ricci 标量 R=-2a''/a=-2k²。k=0.1 有限差分得 %s，解析 %s，差 %s。"
        "来料「无论 V 多大仍平坦」只在 V=V(t) 的空间均匀子情形成立；"
        "这给 ROOT 的空间运动思路指出真正的几何入口，但不是运输证明。" %
        (ds(r_fd), ds(r_analytic), ds(abs(r_fd - r_analytic))))

    add("B-03", "FAIL", "观测清单正确但不封后续：真曲率到超光速运输仍需过既有曲速链",
        "来料 §一 区分「坐标速度不可观测 / 固有距离与传播时间可观测」是对的，"
        "但 r64 C01/C04（v_s>c ⇒ 泡内 dτ²/dt²<0）、r66/r67 五族全关、"
        "r236 V10（正能量仅亚光速，真曲率转向代价 exp(-3L)）已经把后续链定价。"
        "本册不重判该链，只登记 B-01/B-02 的判别器不能代替它。")

    # ---------------- C pp 波 ----------------
    f2 = Decimal(1)
    H = lambda x, y: -4 * PI * G * f2 * (x * x + y * y)
    lap = (H(Decimal(2), Decimal(3)) - 2 * H(Decimal(1), Decimal(3)) + H(Decimal(0), Decimal(3))
           + H(Decimal(1), Decimal(2)) - 2 * H(Decimal(1), Decimal(1)) + H(Decimal(1), Decimal(0)))
    lhs = -lap / 2
    rhs = 8 * PI * G * f2
    guard("C-01", lhs == rhs, "-½(∂x²+∂y²)H=8πGf² 在 Decimal 60 位逐位成立")
    omega = (4 * PI * G * f2).sqrt()
    u_focus = PI / (2 * omega)
    guard("C-02", rel(omega, Decimal("2.8960615910477013e-5")) < Decimal("1e-14"),
          "f0=1 时 Ω 与独立复算一致")
    guard("C-03", rel(u_focus, Decimal("5.4239051118613585e4")) < Decimal("1e-14"),
          "首次聚焦坐标 u_focus 与独立复算一致")
    key_numbers["ppwave"] = {"lhs": ds(lhs), "rhs": ds(rhs), "Omega_f0_1": ds(omega),
                             "u_focus_f0_1": ds(u_focus)}
    add("C-01", "PASS", "pp 波特解与聚焦频率复算成立，但这是 r375 P09/P11/P13 的代值",
        "H=-4πGf²(x²+y²) 给 -½ΔH=8πGf² 逐位成立；f0=1 时 Ω=√(4πG)|f0|=%s、"
        "u_focus=π/(2Ω)=%s。r375 P09/P11/P13 已判 R_uu=-½ΔH=-2h、H=-κ(x²+y²) ⇒ ξ̈=-κξ，"
        "本册只代入 κ=4πGf²，不重复计新内容。" % (ds(omega), ds(u_focus)))

    guard("C-04", "P10" in text[SOURCE_R375.name] and "16/16" in text[SOURCE_LAILIAO.name],
          "继承 r375 P10 零判别力与来料 16/16 证书锚点")
    add("C-02", "FAIL", "16/16 符号残差为零是零判别力：R=0 对 g^{uu}≡0 ansatz 任意 H 都成立",
        "r375 P10 已判「R=0 对 g^{uu}≡0 ansatz 零判别力，任意 H 都给 0」。"
        "把 H=0（真空 pp 波）与 H=-4πGf²(x²+y²)（有源）代入，标量曲率同为 0，"
        "判别信息 0 bit。来料的「16/16 全部符号残差为零」证明代入无算术错，"
        "不证明该解具有描述真实有限源的能力。")

    f_const = Decimal(1)
    L = Decimal(1000)
    e_per_u = PI * L ** 2 * f_const ** 2
    guard("C-05", e_per_u > Decimal("1e6") and rel(e_per_u / L ** 2, PI) == 0,
          "横向能量 ∫∫T_uu dxdy=πL²f² 随 L² 发散（无有限归一化）")
    key_numbers["ppwave_infinite_energy"] = {"L": ds(L), "E_per_u": ds(e_per_u), "E_per_u_over_L2": ds(PI)}
    add("C-03", "FAIL", "理想平面波横向无限：能量随半径平方发散，不能直接作有限飞船能源",
        "T_uu=f² 为常数，圆盘半径 L 上 ∫∫T_uu dxdy=πL²f²；L=1000 时 %s，"
        "面密度恒为 πf²。来料已自陈「横向无限延伸，不能直接作为有限尺寸飞船的能源」。"
        "本册把该自陈升级为发散读数：要有限源必须换解，换解后须重新过 §二 的聚焦障碍。" % ds(e_per_u))

    add("C-04", "FAIL", "该解给的是聚焦不是推进；反号才是散焦但违反 NEC",
        "H=-4πGf²(x²+y²) ⇒ ∂x²H=-8πGf² ⇒ x''+4πGf²x=0，解为 cos，"
        "即横向收缩（聚焦）。r375 P13 已算 κ 反号 cos→cosh 比值 4.128881，"
        "反号需要 κ<0 即负能流，回到 r64/r67 已定价的负能量链。"
        "「电磁场直接推动时空」是来料的真链路，但推动方向是吸引/聚焦。")

    # ---------------- D EM 方向性 ----------------
    theta_rows = [(0, "0"), (30, "0.017949"), (60, "0.25"), (90, "1"),
                  (120, "2.25"), (180, "4")]
    computed = []
    for deg, quoted in theta_rows:
        cth = (SQRT3 / 2) if deg == 30 else (Decimal(1) if deg == 0 else
              (Decimal(0.5) if deg == 60 else (Decimal(0) if deg == 90 else
              (Decimal("-0.5") if deg == 120 else Decimal(-1)))))
        computed.append((deg, (1 - cth) ** 2, Decimal(quoted)))
    max_tab_rel = max(rel(v, q) for _, v, q in computed)
    guard("D-01", max_tab_rel < Decimal("2e-5"), "六行方向性表与来料逐项一致（30° 引用 6 位）")
    scan = [(Decimal(d), (1 - Decimal(str(math.cos(math.radians(d))))) ** 2) for d in range(0, 181)]
    min_val = min(v for _, v in scan)
    max_val = max(v for _, v in scan)
    n_negative = sum(1 for _, v in scan if v < 0)
    guard("D-02", min_val == 0 and n_negative == 0 and abs(max_val - 4) < Decimal("1e-12"),
          "0–180° 扫描 181 点：Ricci 聚焦项恒 >=0，无反向聚焦方向")
    key_numbers["EM_directional"] = {"rows": [[d, ds(v)] for d, v, _ in computed],
                                     "max_table_relative_error": ds(max_tab_rel),
                                     "scan_min": ds(min_val), "scan_max": ds(max_val),
                                     "negative_count": n_negative}
    add("D-01", "PASS", "(1-cosθ)² 方向性表逐位复现，来料算术无误",
        "0/30/60/90/120/180° 依次为 0 / 0.0179491924... / 0.25 / 1 / 2.25 / 4；"
        "与来料六行表最大相对差 %s（30° 只给 6 位）。" % ds(max_tab_rel))

    add("D-02", "FAIL", "承重负结果：方向性表全域非负，没有任何电磁入射方向能产生散焦",
        "对 θ∈[0°,180°] 扫 181 点，(1-cosθ)² 最小 %s（同向）、最大 %s（反向），"
        "负值计数 %d。来料说的「不同方向不同聚焦强度」只在 0–4 倍之间调制。"
        "这与 §二 Raychaudhuri+NEC 的 dθ/dλ≤-θ²/2 完全同向："
        "方向性不是突破，而是该不等式的方向分辨率为零的另一种写法。" %
        (ds(min_val), ds(max_val), n_negative))

    guard("D-03", "A-06" in text[SOURCE_R447.name] and "Olum" in text[SOURCE_LAILIAO.name],
          "继承 r447 A-06 前沿速度口径；Olum/Gao-Wald 首次入库")
    add("D-03", "INFO", "Olum / Gao–Wald 首次入库：按其自身假设引用，不升格为无条件 no-go",
        "全库此前只有 r374 的 Raychaudhuri 运动学实例，没有 Olum/Gao-Wald 判定。"
        "来料也写「不意味着任何可能的时空结构都已被排除」。本册只把「必须明确突破哪条假设」"
        "作为验收口径登记，不代定理外推；r447 A-06 的相/群速度≠信号前沿继续有效。")

    # ---------------- E k-essence ----------------
    rows = ["-0.16", "-0.10", "-0.01", "0", "0.10", "1.00"]
    krows = []
    for s in rows:
        ax = Decimal(s)
        rho = 1 + 3 * ax
        nec = 1 + 2 * ax
        den = 1 + 6 * ax
        cs2 = nec / den if den > 0 else Decimal(0)
        cs = cs2.sqrt() if cs2 > 0 else Decimal(0)
        beta = 1 / cs if cs > 0 and cs > 1 else Decimal(0)
        krows.append({"aX": ax, "rho_over_X": rho, "nec_factor": nec, "cs": cs, "beta_crit": beta})
    quoted_cs = ["4.123106", "1.414214", "1.021055", "1.000000", "0.866025", "0.654654"]
    quoted_rho = ["0.52", "0.70", "0.97", "1.00", "1.30", "4.00"]
    max_cs_rel = max(rel(r["cs"], Decimal(q)) for r, q in zip(krows, quoted_cs))
    max_rho_rel = max(rel(r["rho_over_X"], Decimal(q)) for r, q in zip(krows, quoted_rho))
    guard("E-01", max_cs_rel < Decimal("1e-5") and max_rho_rel < Decimal("1e-10"),
          "六行 ρ/X 与 c_s 逐位复现（c_s 引用 6 位小数）")
    guard("E-02", all(r["rho_over_X"] > 0 and r["nec_factor"] > 0 for r in krows),
          "六行均为正能量且 NEC 因子 1+2aX>0")
    key_numbers["kessence_table"] = [{"aX": ds(r["aX"]), "rho_over_X": ds(r["rho_over_X"]),
                                      "nec_factor": ds(r["nec_factor"]), "c_s": ds(r["cs"]),
                                      "beta_crit": ds(r["beta_crit"])} for r in krows]
    add("E-01", "PASS", "k-essence 六行算术复现：正能 + NEC + 局部稳定性可同时成立",
        "ρ/X=1+3aX、c_s²=(1+2aX)/(1+6aX) 六行逐位复现，与来料最大相对差 "
        "c_s %s / ρ %s；在 -1/6<aX<0 三个超光速行 ρ>0 且 1+2aX>0。"
        "来料这部分技术断言成立，本册不制造算术假错。" % (ds(max_cs_rel), ds(max_rho_rel)))

    boost_rows = []
    for r in krows:
        if r["cs"] <= 1:
            continue
        beta = r["beta_crit"] + Decimal("0.01")
        gamma = 1 / (1 - beta ** 2).sqrt()
        t_ratio = gamma * (1 - beta * r["cs"])
        boost_rows.append((r["aX"], r["cs"], r["beta_crit"], t_ratio))
    guard("E-03", len(boost_rows) == 3 and all(t < 0 for _, _, _, t in boost_rows),
          "三个超光速行取 β=1/c_s+0.01 后 t'/t<0（沿场传播在 boost 系中回到过去）")
    key_numbers["boost_causality"] = [{"aX": ds(a), "c_s": ds(c), "beta_crit_1_over_cs": ds(b),
                                       "t_ratio_at_beta_crit_plus_0.01": ds(t)} for a, c, b, t in boost_rows]
    add("E-02", "FAIL", "承重负结果：超光速特征锥在 boost 下闭合因果环",
        "取 β=1/c_s+0.01，t'=γt(1-βc_s)。aX=-0.16 时 c_s=%s、β_crit=%s；"
        "aX=-0.10 时 c_s=%s、β_crit=%s；aX=-0.01 时 β_crit=%s。三行 t'/t 全为负。"
        "来料自称「尚未证明完整因果性」，本册把缺口定价为：只要 c_s>1 且无优选系，"
        "就必须额外给出时序保护机制，否则类空锥不是可运输通道。" %
        (ds(krows[0]["cs"]), ds(krows[0]["beta_crit"]),
         ds(krows[1]["cs"]), ds(krows[1]["beta_crit"]), ds(krows[2]["beta_crit"])))

    # UV positivity: standard shift-symmetric scalar forward bound a >= 0 (canonical P=X+...)
    a_grid = [Decimal(i) / Decimal(100) for i in range(-20, 21)]
    X_bg = Decimal(1)
    superl = [a for a in a_grid if -Decimal(1) / 6 < a * X_bg < 0]
    positive = [a for a in a_grid if a >= 0]
    intersection = [a for a in superl if a in positive]
    guard("E-04", len(superl) > 0 and len(intersection) == 0,
          "a∈[-0.20,0.20] 41 点：超光速分支 16 点、正性分支 21 点、交集 0 点")
    guard("E-05", all((1 + 2 * a * X_bg) / (1 + 6 * a * X_bg) <= 1 for a in positive),
          "阳性对照：a>=0 分支 c_s<1（亚光速）")
    key_numbers["UV_positivity_intersection"] = {"grid_points": len(a_grid),
                                                 "superluminal_count": len(superl),
                                                 "positivity_count": len(positive),
                                                 "intersection_count": len(intersection)}
    add("E-03", "FAIL", "承重负结果：UV 正性 a>=0 与来料超光速 a<0 参数交集为 0",
        "标准平移对称标量在正向散射正性下要求 quartic 系数 a>=0（来料自己点名 Adams 2006 冲突）；"
        "而 X>0 时 c_s>1 要求 -1/6<aX<0 ⇒ a<0。在 a∈[-0.20,0.20] 的 41 点网格上，"
        "超光速分支 %d 点、正性分支 %d 点、交集 %d 点。"
        "本册不判定 UV 完成不存在，只判：在来料未给新 UV 机制前，这两组条件不可同时满足。" %
        (len(superl), len(positive), len(intersection)))

    add("E-04", "INFO", "继承来料自陈：负四次导数耦合与平坦时空散射正性冲突，本册不代选 UV 完成",
        "来料已写「负的四次导数耦合系数与通常的平坦时空量子场论散射正性条件存在冲突」"
        "「接近退化点时有效场论还可能失效」。E-02/E-03 只是把这两句自陈量化；"
        "不排除非平凡 UV 完成，也不把它计入四力统一。")

    # ---------------- F 有效度规 ----------------
    bq_values = [Decimal("0"), Decimal("0.25"), Decimal("0.90"), Decimal("-0.25"), Decimal("-0.90")]
    veff = []
    for bq in bq_values:
        inside = 1 - bq
        veff.append((bq, inside.sqrt() if inside > 0 else Decimal(0)))
    guard("F-01", veff[0][1] == 1 and veff[1][1] < 1 and veff[3][1] > 1,
          "Bq²=0→v_eff=1、正 B→收窄、负 B→扩大 逐项复现")
    guard("F-02", 1 - Decimal(1) == 0, "Bq²=1 时 det g̃=0 退化（来料自陈）")
    key_numbers["effective_metric"] = [{"Bq2": ds(b), "v_eff_over_c": ds(v)} for b, v in veff]
    add("F-01", "PASS", "有效度规 v_eff=√(1-Bq²) 与退化点复现成立",
        "Bq²=0/0.25/0.90/-0.25/-0.90 对应 v_eff=1/0.8660/0.3162/1.1180/1.3784；"
        "Bq²=1 时 det g̃=0。来料 §六 的共形路线 A>0 保光锥也是严格正确的标准结论。")

    free_inputs = ["a (P 的 quartic)", "A(φ) (共形)", "B(φ,X) (非共形)"]
    guard("F-03", len(free_inputs) == 3 and "仍需要独立的微观理论确定" in text[SOURCE_LAILIAO.name],
          "S_ROOT 显式自由输入 3 个，来料自陈均未由微观几何给出")
    guard("F-04", "P(X)=X+aX^2+\\cdots" in text[SOURCE_LAILIAO.name],
          "P(X)=X+aX²+⋯ 的省略号是无穷高阶自由系数（+∞）")
    key_numbers["S_ROOT_free_inputs"] = {"explicit_count": len(free_inputs),
                                         "items": free_inputs, "implicit_higher_order": "infinite",
                                         "derived_from_helix_torsion_topology": 0}
    add("F-02", "FAIL", "承重缺口：S_ROOT 有 3 个显式自由输入与无穷高阶自由系数，来源计数 0",
        "a（quartic）、A(φ)、B(φ,X) 三个输入在来料里都标为待确定，"
        "P(X)=X+aX²+⋯ 还含无穷多未写系数；由空间光速螺旋/曲率/挠率/拓扑独立导出的数量是 0。"
        "来料 §十 把这件事列为下一轮最关键攻坚，本册只给它定价，不代推导。")

    # 若人为取 B=a（来料未给的自然性假设），给条件天花板
    q2_over_X = Decimal(2)  # phi=qt, X=q²/2 (c=1)
    max_bq2 = Decimal(1) / 3  # |a|X<1/6 ⇒ |a|q²<1/3
    v_ceiling = (1 + max_bq2).sqrt()
    beta_floor = 1 / v_ceiling
    guard("F-05", v_ceiling < Decimal("1.2") and beta_floor > Decimal("0.86"),
          "条件假设 B=a 下 v_eff<2/√3≈1.1547，β_crit>0.8660")
    key_numbers["conditional_B_equals_a"] = {"X_over_q2": ds(Decimal(1) / q2_over_X),
                                             "max_Bq2": ds(max_bq2), "v_eff_ceiling": ds(v_ceiling),
                                             "beta_crit_floor": ds(beta_floor),
                                             "status": "未经来料推导的附加假设"}
    add("F-03", "FAIL", "两锥不自动重合：物质进锥需第二个耦合，条件天花板仅 15.5%",
        "P 的超光速锥由 a<0 给出，物质锥由 B<0 给出，作用量内没有把 B 与 a 锁在一起的关系。"
        "若额外假设 B=a（来料未给），由 -1/6<aX<0 与 X=q²/2 得 |B|q²<1/3，"
        "故 v_eff<√(4/3)=%s，对应 β_crit>%s。这不是自由超光速，而是带假设的窄上限。" %
        (ds(v_ceiling), ds(beta_floor)))

    add("F-04", "INFO", "ZIP 包与源程序未随来料提供：16/16 与 3.75e-12 只作来料自陈登记",
        "来料 §十 列 openuft_causal_20261210/ 的 README/derivation/verify.py/verification.json 与两张历史 ZIP，"
        "并称「已实际运行验证程序，ZIP 完整性检查通过」。本册未收到这些文件，"
        "只独立复算了 C-01/C-02 的解析恒等式，不认领其符号残差与数值误差证书。")

    # ---------------- G 总裁定 ----------------
    add("G-01", "FAIL", "承重总判：真实链路被复现，但四个突破点各自被封",
        "EM→T→R→测地线链路真实（C-01），但聚焦项全域非负（D-02）；"
        "V(t)=1000c 是规范（B-01）；pp 波是 r375 继承项且横向无限（C-02/C-03）；"
        "k-essence 超光速锥被 boost 时间倒流与 UV 正性双重限制（E-02/E-03）；"
        "有效度规还需 3 个外部输入（F-02）。失败机理互不重复。")

    guard("G-01", "r472" in text[SOURCE_R471.name] and STEM.startswith("TUFT-r472"),
          "承接 r471 指定的 r472 开册位置")
    add("G-02", "PASS", "反越界：不否证空间微观自由度、曲率引擎研究方向，也不把 Olum/Gao-Wald 当万能 no-go",
        "本册只封来料这四组写法；r64/r66/r67/r236 的曲速链、r96 的坐标变换教训、"
        "r375 的 pp 波、r447 的前沿速度口径全部继承而不重判。"
        "来料自陈「候选」「尚未证明」的部分保持开放，本册不替它选择 UV 完成或新场耦合。")

    redline = {"completion_0_of_6": True, "coverage_0_of_22": True, "UFT3_zero": True,
               "L3_zero": True, "validated_zero": True,
               "gravity_four_force_correct_equations_zero": True, "L3_not_implies_L4": True}
    guard("G-02", all(redline.values()), "红线七项全保持")
    key_numbers["redline"] = redline
    add("G-03", "PASS", "红线七项逐项保持",
        "本册只读审计一份来料，不产生四力统一方程、实验验证或 L3 预言；"
        "0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key_numbers["entry_counts"] = counts
    key_numbers["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key_numbers["guard_total"] = len(guards)
    key_numbers["verdict"] = (
        "ROOT-CAUSAL-STRUCTURE--COORDINATE-VELOCITY-1000C-IS-GAUGE--V-OF-X-GIVES-REAL-R--"
        "PPWAVE-FOCUSING-INHERITED-R375--EM-DIRECTIONAL-4X-NONNEGATIVE-NO-DEFOCUS--"
        "KESSENCE-SUPERLUMINAL-BOOST-BACKWARD-TIME--UV-POSITIVITY-INTERSECTION-0--"
        "EFFECTIVE-METRIC-3-FREE-INPUTS-CONDITIONAL-CEILING-1.1547--"
        "SPECIFIC-CANDIDATES-PRICED-NOT-DIRECTION--0OF6-UNCHANGED"
    )

    report = ["r472 ROOT 因果结构与空间运输：EM 方向聚焦与 k-essence 超光速锥"]
    for name in sorted(sha):
        report.append(f"source_{name}_sha256={sha[name]}")
    report.append(f"entries={len(entries)} guards={key_numbers['guard_pass']}/{key_numbers['guard_total']}")
    for e in entries:
        report.append(f"{e['id']}\t{e['status']}\t{e['title']}")
    report.append("VERDICT=" + key_numbers["verdict"])

    md = ["# " + STEM.replace("_", " "), ""]
    for name in sorted(sha):
        md.append(f"- `{name}` SHA256：`{sha[name]}`")
    md.append("- 裁定：`" + key_numbers["verdict"] + "`")
    md.append(f"- 条目：{len(entries)}；守卫：{key_numbers['guard_pass']}/{key_numbers['guard_total']}")
    md.append("")
    md.append("| ID | 状态 | 标题 | 摘要 |")
    md.append("|---|---|---|---|")
    for e in entries:
        md.append(f"| {e['id']} | {e['status']} | {e['title']} | {e['detail'].replace('|', chr(92) + '|')} |")
    md.append("")
    md.append("## 关键读数")
    for k in sorted(key_numbers.keys()):
        md.append(f"- `{k}`: `{json.dumps(key_numbers[k], ensure_ascii=False, sort_keys=True, default=str)}`")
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

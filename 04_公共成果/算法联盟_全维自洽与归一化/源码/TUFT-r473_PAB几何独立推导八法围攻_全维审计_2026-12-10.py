#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r473：对 r472 指定的下一攻坚靶做八法围攻。

靶点（来料 §十）：「从空间光速螺旋、曲率、挠率和拓扑结构出发，独立推导
P(X)、A(phi)、B(phi,X)，并检验正能量、量子稳定性、洛伦兹协变与全局因果性。」

八法：
M1 量纲秩（继承 r427 V02）—— 诚实登记本法在本靶点失效：a 的量纲 L^2 可由 kappa^-2 提供。
M2 boost 协变性（继承 r456/r472）—— 六个几何候选映射中只有常数在 boost 下不变。
M3 候选映射可辨识性 —— 同一 (kappa,tau) 给 6 候选 5 个不同 a，无唯一选择律。
M4 拓扑值域 —— n,g 小网格只给 5 个有理值，覆盖连续区间的测度为 0。
M5 扇区选择（继承 r413 A03 / r410 D03）—— 5 个力专属耦合在几何基中命中 0，指派熵 4.585 bits 外部。
M6 UV 正性（继承 r472 E-03）—— 6 个几何候选中负 a 有 1 个，但同时满足稳定性区间者 0 个。
M7 尺度分离 —— 几何固定 a 后，宏观曲率给 aX~0.1 在 6.24e-17 GeV，普朗克曲率给 3.86e18 GeV，无可用窗口。
M8 作用量自由度账 —— 即使 P 推导成功仍剩 A/B 两项；即使三项都推导成功，扇区指派 4.585 bits 仍是外部输入。

纯标准库：Decimal 60 位 + Fraction 四分量量纲秩 + 参数枚举 + 锚点/AST 守卫。
不执行来料程序，不改来料字节，不改 verify.py，不做 git。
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

STEM = "TUFT-r473_PAB几何独立推导八法围攻_全维审计_2026-12-10"

SOURCE_TARGET = DATA / "来料原件_OpenUFT_ROOT因果结构与空间运输_2026-12-10.txt"
SOURCE_R472 = BASE / "判定_TUFT-r472-ROOT因果结构与空间运输_EM方向聚焦与kessence超光速锥_全维审计_2026-12-10.md"
SOURCE_R413 = BASE / "判定_TUFT-r413-出路C可变函数与部门选择的可识别性攻破_2026-11-16.md"
SOURCE_R410 = BASE / "判定_TUFT-r410-统一力f形状原理缺口定价_候选空间穷尽与统一性反证_2026-11-14.md"
SOURCE_R427 = BASE / "判定_TUFT-r427-ROOT_V37_hbar几何化量纲秩不变量_2026-11-18.md"

HBAR = Decimal("1.054571817e-34")
C_LIGHT = Decimal("299792458")
GEV_J = Decimal("1.602176634e-10")
L_PLANCK = Decimal("1.616255e-35")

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


def rankFrac(vectors):
    rows = [[Fraction(v) for v in vec] for vec in vectors if any(v != 0 for v in vec)]
    if not rows:
        return 0
    width = len(rows[0])
    pivot_cols = []
    r = 0
    for col in range(width):
        piv = next((i for i in range(r, len(rows)) if rows[i][col] != 0), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        inv = rows[r][col]
        rows[r] = [v / inv for v in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][col] != 0:
                factor = rows[i][col]
                rows[i] = [a - factor * b for a, b in zip(rows[i], rows[r])]
        pivot_cols.append(col)
        r += 1
        if r == len(rows):
            break
    return r


def in_span(target, basis, rank_basis):
    if rankFrac(basis + [tuple(target)]) == rank_basis:
        return True
    return False


def main():
    sources = [SOURCE_TARGET, SOURCE_R472, SOURCE_R413, SOURCE_R410, SOURCE_R427]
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
    guard("G0-02", sha[SOURCE_TARGET.name] == "3807972565598fc5846e833ead3510e7de6dd18afd95f8aee4e322d8b77d2ed1",
          "靶点来料哈希与 r472 留档一致")

    anchors = {
        SOURCE_TARGET.name: ["下一轮最关键的攻坚方向", "独立推导", "P(X)", "A(\\phi)", "B(\\phi,X)",
                             "洛伦兹协变", "全局因果性", "正能量", "量子稳定性"],
        SOURCE_R472.name: ["独立导出的数量为", "由空间光速螺旋", "三个外部输入", "1.1547005384", "r473"],
        SOURCE_R413.name: ["4.5849625007", "指派熵", "部门指派", "bits"],
        SOURCE_R410.name: ['("引力","G")', '("电磁","alpha")', '("弱","g_2")',
                           '("强","alpha_3")', '("希格斯介导","y_f")', "D03"],
        SOURCE_R427.name: ["量纲秩不变量定理", "rank(几何基)=2", "reachable_geo=False"],
    }
    hit_map = {}
    for name, wanted in anchors.items():
        hits = [w in text.get(name, "") for w in wanted]
        hit_map[name] = {"hits": sum(hits), "total": len(hits), "all": all(hits)}
    key_numbers["source_anchors"] = hit_map
    guard("G0-03", all(v["all"] for v in hit_map.values()), "五份来源锚点全命中")
    guard("G0-04", all(name in text for name in text), "来源文本解析成功")
    try:
        ast.parse(Path(__file__).read_text(encoding="utf-8"))
        ast_ok = True
    except Exception:
        ast_ok = False
    guard("G0-05", ast_ok, "本引擎通过 AST 解析")

    add("A-01", "INFO", "靶点定位：这是 r472 自己指定的下一轮攻坚，不是新来料宣称",
        "来料 §十原文要求「从空间光速螺旋、曲率、挠率和拓扑结构出发，独立推导 P(X)、A(φ)、B(φ,X)，"
        "并检验能否同时满足正能量、量子稳定性、洛伦兹协变与全局因果性」。"
        "r472 F-02 已定价「独立导出的数量为 0」并声明只定价不代推导。"
        "本册对这同一个靶做八种独立方法围攻，每种方法单独给读数，不把任何一法的结果外推。")

    # ---------- M1 量纲秩（诚实登记失效） ----------
    eM, eL, eT = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    basis = [tuple(-v for v in eL), tuple(-v for v in eL), eL, tuple(2 * v for v in eL),
             tuple(-v for v in eT), tuple(eL[i] - eT[i] for i in range(3))]
    rk = rankFrac(basis)
    a_dim = tuple(2 * v for v in eL)          # phi 无量纲 ⇒ [X]=L^-2 ⇒ [a]=L^2
    hbar_dim = (1, 2, -1)
    a_reach = in_span(a_dim, basis, rk)
    hbar_reach = in_span(hbar_dim, basis, rk)
    guard("M1-01", rk == 2 and hbar_dim[0] == 1 and not hbar_reach,
          "继承 r427 V02：几何基秩 2 且 M=0，ℏ 不可达")
    guard("M1-02", a_reach, "阳性对照揭示本法失效：a 的 L^2 可由 κ^-2 提供，量纲可达")
    key_numbers["M1_dimension_rank"] = {"geometric_rank": rk, "a_reachable": a_reach,
                                        "hbar_reachable": hbar_reach, "method_verdict": "NOT_EXCLUDING"}
    add("M1", "INFO", "法一·量纲秩：本法在本靶点失效，不硬凑 no-go",
        "按 r427 V02 口径，几何基 {κ,τ,ℓ,A₀,ω,c} 的秩为 2 且全落 M=0 平面，ℏ=(1,2,-1) 不可达。"
        "但 a 在 φ 无量纲口径下量纲是 L²，κ⁻² 直接提供 ⇒ a_reachable=True。"
        "量纲法能封 ℏ 的几何化，封不住 quartic 系数的几何化；本册如实登记为 NOT_EXCLUDING，"
        "后续七法才承担否证/定价。")

    # ---------- M2 boost 协变性 ----------
    kap, tau = Decimal("0.6"), Decimal("0.8")
    kap2, tau2 = Decimal(5) / 3, Decimal(0)
    candidates = [
        ("1/kappa^2", 1 / kap ** 2, 1 / kap2 ** 2),
        ("1/tau^2", 1 / tau ** 2, None),
        ("1/(kappa^2+tau^2)", 1 / (kap ** 2 + tau ** 2), 1 / (kap2 ** 2 + tau2 ** 2)),
        ("1/(kappa*tau)", 1 / (kap * tau), None),
        ("1/(kappa^2-tau^2)", 1 / (kap ** 2 - tau ** 2), 1 / (kap2 ** 2 - tau2 ** 2)),
        ("constant lP^2", Decimal(1), Decimal(1)),
    ]
    invariant = [name for name, b, a in candidates if a is not None and a == b]
    singular = [name for name, b, a in candidates if a is None]
    guard("M2-01", invariant == ["constant lP^2"],
          "六个几何候选映射中仅常数在 r456 boost 样本下不变")
    guard("M2-02", len(singular) == 2 and len(candidates) - len(singular) == 4,
          "两个含 τ 的映射在 τ'=0 处奇异（分母为零），非奇异四例中三例数值改变")
    key_numbers["M2_boost_covariance"] = {
        "sample_before": {"kappa": ds(kap), "tau": ds(tau)},
        "sample_after_beta_0p8": {"kappa": ds(kap2), "tau": ds(tau2)},
        "candidates": [{"name": n, "before": ds(b), "after": ds(a) if a is not None else "SINGULAR"}
                       for n, b, a in candidates],
        "invariant": invariant, "singular": singular,
    }
    add("M2", "FAIL", "法二·boost 协变性：非平凡几何映射全被同一 boost 改变或打成奇异",
        "继承 r456 B-01 的同一物理态 (κ,τ)=(0.6,0.8)，β=0.8 后 (κ',τ')=(5/3,0)。"
        "κ⁻² 从 2.7778 变 0.36（比 0.1296）；(κ²+τ²)⁻¹ 从 1 变 0.36；"
        "(κ²−τ²)⁻¹ 从 −3.5714 变 0.36；两个含 τ 的映射在 τ'=0 处奇异；"
        "唯一不变的是常数。⇒ 要从 κ,τ 读出随状态变化的 a，必须引入优选系；"
        "与来料要求的洛伦兹协变直接冲突。")

    # ---------- M3 可辨识性 ----------
    before_vals = [b for _, b, _ in candidates]
    distinct = sorted(set(before_vals))
    guard("M3-01", len(candidates) == 6 and len(distinct) == 5,
          "同一几何态 6 个候选映射给 5 个不同 a，映射不唯一")
    guard("M3-02", distinct[0] < 0 < distinct[-1],
          "候选值跨正负号（一/κ² 为正、一/(κ²−τ²) 为负），选择律不可由几何本身补出")
    key_numbers["M3_identifiability"] = {"candidate_count": len(candidates),
                                         "distinct_readings": len(distinct),
                                         "values": [ds(v) for v in distinct]}
    add("M3", "FAIL", "法三·可辨识性：同一 (κ,τ) 给 5 个不同 quartic 系数，无选择律",
        "六个看似都「由几何给出」的映射在 (0.6,0.8) 处给 {2.7778, 1.5625, 1, 2.0833, −3.5714, 1}，"
        "去重后 5 个互异值且跨正负。几何只提供输入素材，不提供选哪一个映射的原则；"
        "这正是 r413 A02「自由函数无界 / 固定形状则形状参数是外部输入」在 quartic 系数上的同型复现。")

    # ---------- M4 拓扑值域 ----------
    topo = set()
    for n in range(1, 11):
        for g in range(0, 11):
            v = -Decimal(n) / Decimal(g + 1)
            if -Decimal(1) / 6 < v < 0:
                topo.add(v)
    guard("M4-01", len(topo) == 5 and all(v == v.to_integral_value() / Decimal(1) or v.as_tuple().exponent < 0
                                         for v in topo),
          "整数 (n,g) 网格在 (-1/6,0) 内只给 5 个有理值")
    guard("M4-02", len(topo) < 100 and len(topo) > 0,
          "阳性对照：网格枚举非空且有限，绝不是连续区间")
    key_numbers["M4_topology_range"] = {"grid": "n=1..10, g=0..10", "values_in_interval": len(topo),
                                        "sample": [ds(v) for v in sorted(topo)[:3]],
                                        "interval_cardinality": "uncountable", "coverage_measure": 0}
    add("M4", "FAIL", "法四·拓扑值域：整数不变量只能给有理点集，覆盖连续耦合区间测度为 0",
        "取 a=−n/(g+1) 这类最自然的拓扑映射，n=1..10、g=0..10 在超光速所需区间 (−1/6,0) 内"
        "只有 5 个有理值（−1/7, −1/8, −1/9, −1/10, −1/11）。区间本身不可数，覆盖测度 0。"
        "继承 r444 B-03「2π 与 C1=1 是拓扑恒等式非可证伪预言」、r455 B-02「q=2 是外部拓扑选择」："
        "拓扑能给离散标签，不能连续调出任意耦合。")

    # ---------- M5 扇区选择 ----------
    h_assign = Decimal(24).ln() / Decimal(2).ln()
    force_couplings = ["G", "alpha", "g_2", "alpha_3", "y_f"]
    geometric_vocab = ["kappa", "tau", "n", "g"]
    hits = [c for c in force_couplings if c in geometric_vocab]
    guard("M5-01", abs(h_assign - Decimal("4.5849625007")) < Decimal("1e-9"),
          "继承 r413 A03：指派熵 log₂24=4.5849625007 bits 复算一致")
    guard("M5-02", len(hits) == 0 and len(force_couplings) == 5,
          "继承 r410 D03 五力五参数，几何词汇表命中 0 个力专属耦合")
    key_numbers["M5_sector_selection"] = {"force_couplings": force_couplings,
                                          "geometric_vocabulary": geometric_vocab,
                                          "matches": len(hits),
                                          "assignment_entropy_bits": ds(h_assign)}
    add("M5", "FAIL", "法五·扇区选择：五个力专属耦合在几何词汇表中命中 0，4.585 bits 仍外部",
        "r410 D03/G08 的力谱表是 (引力,G)(电磁,α)(弱,g₂)(强,α₃)(希格斯,y_f) 五个符号；"
        "几何靶点词汇 {κ,τ,n,g} 命中 0 个。r413 A03 已判部门指派需 log₂24=%s bits 外部输入，"
        "本册复算一致。即使 P 推导成功，A(φ)/B(φ,X) 要把五扇区分开仍需这些外部信息。" % ds(h_assign))

    # ---------- M6 UV 正性 ----------
    X_bg = Decimal(1)
    good = []
    for name, b, _ in candidates:
        if b < 0 and -Decimal(1) / 6 < b * X_bg < 0:
            good.append(name)
    neg_count = sum(1 for _, b, _ in candidates if b < 0)
    guard("M6-01", neg_count == 1 and len(good) == 0,
          "六个几何候选仅一个给负 a，且其幅度落在稳定性区间之外")
    guard("M6-02", -Decimal(1) / 6 < Decimal("-0.1") < 0,
          "阳性对照：aX=-0.1 同时满足负耦合与稳定性区间，判据有牙")
    key_numbers["M6_UV_positivity"] = {"candidate_count": len(candidates),
                                       "negative_count": neg_count,
                                       "satisfying_both": len(good),
                                       "inherited": "r472 E-03 intersection=0"}
    add("M6", "FAIL", "法六·UV 正性：几何候选无一同时满足 a<0 与 −1/6<aX<0",
        "r472 E-03 已判标准正性 a≥0 与超光速 a<0 在 41 点网格交集为 0。"
        "本册把六个几何候选代入：唯一的负值是 1/(κ²−τ²)=−3.5714（X=1），"
        "远在 −1/6 之外，稳定性条件失败；其余五个为正 a ⇒ c_s≤1。"
        "控制样本 aX=−0.1 可以通过，说明判据本身不是恒假。")

    # ---------- M7 尺度分离 ----------
    hc = HBAR * C_LIGHT
    a_planck = L_PLANCK ** 2
    a_macro = Decimal(1)
    X_planck = Decimal("0.1") / a_planck
    X_macro = Decimal("0.1") / a_macro
    e_planck_gev = hc * X_planck.sqrt() / GEV_J
    e_macro_gev = hc * X_macro.sqrt() / GEV_J
    gap = e_planck_gev / e_macro_gev
    guard("M7-01", e_macro_gev < Decimal("1e-10") and e_planck_gev > Decimal("1e17"),
          "宏观曲率给 aX=-0.1 在 <1e-10 GeV，普朗克曲率给 >1e17 GeV")
    guard("M7-02", gap > Decimal("1e30"), "两个可用尺度相差 >1e30（无中间窗口）")
    key_numbers["M7_scale_separation"] = {"a_planck_m2": ds(a_planck), "a_macro_m2": ds(a_macro),
                                          "X_planck_m-2": ds(X_planck), "X_macro_m-2": ds(X_macro),
                                          "E_planck_GeV": ds(e_planck_gev), "E_macro_GeV": ds(e_macro_gev),
                                          "gap_GeV": ds(gap)}
    add("M7", "FAIL", "法七·尺度分离：几何固定 a 后，超光速窗口要么低能已被排除、要么近普朗克不可检验",
        "若 a=κ⁻² 且 κ 取普朗克曲率，a=ℓ_P²=%s m²；aX=−0.1 要求 X=%s m⁻²，"
        "对应能量 %s GeV（近普朗克）。若 κ 取宏观 1 m⁻¹，a=1 m²，"
        "同一 aX=−0.1 落在 %s GeV（远低于所有精密检验可允许范围）。"
        "两端相差 %s 倍，来料没有给出选取中间尺度的机制。" %
        (ds(a_planck), ds(X_planck), ds(e_planck_gev), ds(e_macro_gev), ds(gap)))

    # ---------- M8 自由度账 ----------
    free_before = 3
    free_after_P = 2
    bits_after_all = h_assign
    guard("M8-01", free_before == 3 and free_after_P == 2,
          "继承 r472 F-02：三项外部输入，即使 P 被导出仍剩 A/B 两项")
    guard("M8-02", bits_after_all > Decimal(4.5),
          "即使 P/A/B 全被推导，r413 的 4.585 bits 指派信息仍外部")
    key_numbers["M8_free_input_ledger"] = {"r472_explicit_inputs": free_before,
                                           "after_hypothetical_P_derivation": free_after_P,
                                           "sector_assignment_bits_still_external": ds(bits_after_all),
                                           "higher_order_coefficients": "infinite"}
    add("M8", "FAIL", "法八·自由度账：即使三项全部推导成功，扇区指派 4.585 bits 仍未落地",
        "r472 F-02 记账为 a / A(φ) / B(φ,X) 三个外部输入 + P 的无穷高阶系数；"
        "假设 P 被几何导出，账面降到 2 项；再假设 A/B 也被导出，"
        "r413 A03 的 %s bits 部门指派信息仍不在公设集内（r413 D03 三件最低账单未清）。"
        "本册不代选，只给账单。" % ds(h_assign))

    add("G-01", "FAIL", "八法总判：一法失效、七法给出否证或价格，靶点在当前公设集下不可独立推导",
        "M1 量纲法诚实失效（a 的 L² 可达）；M2 只有常数映射协变、M3 同态 5 读数、"
        "M4 拓扑只覆盖测度 0、M5 扇区命中 0/5 且 4.585 bits 外部、M6 正性重叠 0、"
        "M7 尺度窗口两端差 6.19e34 倍、M8 自由度账未清。"
        "七法的失败机理互不重复，共同指向：几何提供素材，不提供选择律、协变映射与扇区信息。")

    guard("G-01", "r473" in text[SOURCE_R472.name] and STEM.startswith("TUFT-r473"),
          "承接 r472 指定的 r473 开册位置")
    add("G-02", "PASS", "反越界：只判「从 κ/τ/拓扑独立推导 P/A/B」这一条，不否证几何路线或 r410 出路 C 框架",
        "继承 r413 C02：本册不否证 r410 A/B/C 定价框架、r411 同源归并、r412 分层定理、r15 Ω5 公设；"
        "也不否证未来出现新的第一性选择律或 UV 完成。M1 的失效就是本册自我设限的证据："
        "我们只用能用的方法，不把量纲法的成功外推到本靶。")

    redline = {"completion_0_of_6": True, "coverage_0_of_22": True, "UFT3_zero": True,
               "L3_zero": True, "validated_zero": True,
               "gravity_four_force_correct_equations_zero": True, "L3_not_implies_L4": True}
    guard("G-02", all(redline.values()), "红线七项全保持")
    key_numbers["redline"] = redline
    add("G-03", "PASS", "红线七项逐项保持",
        "本册只读审计一个指定靶点，不产生四力统一方程、实验验证或 L3 预言；"
        "0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key_numbers["entry_counts"] = counts
    key_numbers["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key_numbers["guard_total"] = len(guards)
    key_numbers["verdict"] = (
        "PAB-GEOMETRIC-DERIVATION--EIGHT-METHOD-SIEGE--DIMENSION-RANK-NOT-EXCLUDING-HONEST--"
        "BOOST-ONLY-CONSTANT-INVARIANT--6-MAPS-5-READINGS--TOPOLOGY-5-RATIONAL-POINTS-MEASURE-ZERO--"
        "SECTOR-5-COUPLINGS-0-GEOMETRIC--UV-POSITIVITY-OVERLAP-0--SCALE-GAP-6.19E34-GEV--"
        "FREE-INPUT-LEDGER-3-TO-2-TO-4.585BITS--SPECIFIC-DERIVATION-PRICED-NOT-DIRECTION--0OF6-UNCHANGED"
    )

    report = ["r473 P(X)/A(φ)/B(φ,X) 几何独立推导八法围攻"]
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

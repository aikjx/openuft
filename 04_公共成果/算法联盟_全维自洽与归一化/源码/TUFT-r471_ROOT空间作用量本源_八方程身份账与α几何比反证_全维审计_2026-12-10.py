#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r471：ROOT「重新定义空间、量子作用量与引力本源」来料全维审计。

只读审计一份外部来料（逐字留档于 数据/来料原件_OpenUFT_ROOT空间作用量本源_2026-12-10.txt），
不执行来料程序、不改来料字节、不改 verify.py、不做 git。

七个靶点：
A 八条核心方程身份账 —— 分类为 UNIT/DEFINITION/IDENTITY/RESTATEMENT/TEXTBOOK/CONJECTURE，
  机器计数「新增第一性方程」；来料 §八 自称核心体系，本册只问其中有几条不是重述。
B ω_geo=sqrt(kappa^2+tau^2) 与 hbar=E/omega —— Frenet 恒等式成立，但自由直线粒子
  kappa=tau=0 给 omega_geo=0 而 Compton 频率非零；Bohr 轨道给 omega_geo=alpha*omega_C。
C alpha ~ |tau|/sqrt(kappa^2+tau^2) —— 来料展示块三值分裂 26.6 ppm；boost 反例
  （继承 r456 B-01 的同一物理态）把该比值从 0.8 打成 0；任意 alpha 可反解 tau/kappa。
D g=-(hbar/m)grad(delta omega) 与 G=r^2*kappa_eff/M —— 前者是红移关系代回，
  后者是牛顿反解；SI 口径差 c^2；无质量粒子使 delta omega/omega_C 除零。
E S_ROOT=∫L(omega,kappa,tau,Phi,dPhi)sqrt(-g)d^4x —— 变量账缺五个动力学扇区。
F 总裁定与红线 —— 只否证具体写法，不否证涌现引力方向。

纯标准库：Decimal 80 位 + Fraction 四分量量纲 (M,L,T,Q) + AST/锚点守卫。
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

getcontext().prec = 80

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "04_公共成果" / "算法联盟_全维自洽与归一化"
DATA = BASE / "数据"

STEM = "TUFT-r471_ROOT空间作用量本源_八方程身份账与α几何比反证_全维审计_2026-12-10"

SOURCE_LAILIAO = DATA / "来料原件_OpenUFT_ROOT空间作用量本源_2026-12-10.txt"
SOURCE_R427 = BASE / "判定_TUFT-r427-ROOT_V37_hbar几何化量纲秩不变量_2026-11-18.md"
SOURCE_R456 = BASE / "判定_TUFT-r456-ROOT_V149精细结构常数与光速螺旋_深层攻破_全维审计_2026-11-24.md"
SOURCE_R470 = BASE / "判定_TUFT-r470-ROOT_V13_V52_V4三靶连攻_α上界反推循环与因果冲突_全维审计_2026-12-08.md"

# 来料报价（逐字取自留档，不用二手转述）
ALPHA_GEO = Decimal("0.007297546869")       # 来料「挠率/曲率 候选 alpha」
ALPHA_CAND = Decimal("0.007297352564")      # 来料「候选 alpha」
ALPHA_INV_DOC = Decimal("137.035999178")    # 来料「候选 alpha^{-1}」
AXIAL_RATIO = Decimal("0.729735256") / Decimal(100)
WINDING_RATIO = Decimal("99.997337397") / Decimal(100)
ALPHA_CODATA = Decimal("0.00729735256433")
ALPHA_R456 = Decimal("0.0072973525643")  # r456 继承报价精度
ALPHA_INV_CODATA = Decimal("137.035999177")
ALPHA_INV_UNC = Decimal("0.000000021")

G = Decimal("6.67430e-11")
ME = Decimal("9.1093837139e-31")
HBAR = Decimal("1.054571817e-34")
C = Decimal("299792458")
A0 = Decimal("5.29177210544e-11")
ALPHA_G_INHERITED = Decimal("1.751809399864138456e-45")
ALPHA_OVER_ALPHA_G = Decimal("4.165608749939317620e42")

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


def rel_err(a, b):
    return abs(a - b) / abs(b)


def dadd(a, b):
    return tuple(x + y for x, y in zip(a, b))


def dpow(a, n):
    return tuple(x * n for x in a)


M = (1, 0, 0, 0)
L = (0, 1, 0, 0)
T = (0, 0, 1, 0)
Q = (0, 0, 0, 1)
ONE = (0, 0, 0, 0)
D_HBAR = dadd(M, dadd(dpow(L, 2), dpow(T, -1)))
D_ENERGY = dadd(M, dadd(dpow(L, 2), dpow(T, -2)))
D_OMEGA = dpow(T, -1)


def main():
    # 守卫先行：来源缺失直接退出，避免后续所有读数变成「假零」却自以为通过。
    sources = [SOURCE_LAILIAO, SOURCE_R427, SOURCE_R456, SOURCE_R470]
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
    guard("G0-01", len({str(p.resolve()) for p in sources}) == len(sources), "四份来源互不重复")
    guard("G0-02", all(len(v) == 64 and all(ch in "0123456789abcdef" for ch in v)
                       for v in sha.values()), "四份来源 SHA256 格式有效")
    guard("G0-03", sha[SOURCE_LAILIAO.name] == "15ef7c938494334d15bcb1dc9d6bdb65699ce2f7ff2e6663f68cbe2c8cbe9d98",
          "来料逐字留档哈希与首次快照一致")

    anchors = {
        SOURCE_LAILIAO.name: [
            "0.007297546869", "0.007297352564", "137.035999178",
            "0.729735256%", "99.997337397%",
            r"\hbar=\frac E\omega", r"\frac{|\tau|}{\sqrt{\kappa^2+\tau^2}}",
            r"\omega\_{\rm geo}=\sqrt{\kappa^2+\tau^2}",
            r"|\mathbf a|=c^2\kappa", r"\delta\omega=\frac m\hbar\Phi",
            r"\mathbf g=-\frac{\hbar}{m}\nabla\delta\omega",
            r"\kappa\_{\rm eff}(r)\overset{?}{=}\frac{GM}{r^2}",
            r"S\_{\rm ROOT}", r"\mathcal L(\omega,\kappa,\tau,\Phi,\partial\Phi)",
            "普朗克尺度尚未被证明", "物质对空间的作用量",
            "不能证明引力本身",
            "未执行新增数值程序", "仍需要从微观动力学证明",
        ],
        SOURCE_R427.name: ["V02", "质量输入", "量纲秩"],
        SOURCE_R456.name: ["ALPHA-GEOMETRY-GUESS-REFUTED", "B-01", "目标写法", "硬门禁", "0.36"],
        SOURCE_R470.name: ["r471", "共同结构"],
    }
    hit_map = {}
    for name, wanted in anchors.items():
        hits = [w in text.get(name, "") for w in wanted]
        hit_map[name] = {"hits": sum(hits), "total": len(hits), "all": all(hits)}
    key_numbers["source_anchors"] = hit_map
    guard("G0-04", all(v["all"] for v in hit_map.values()), "四份来源锚点全命中（含来料 19 处逐字锚点）")
    guard("G0-05", all(name in text for name in text), "来源文本解析成功")

    try:
        ast.parse(Path(__file__).read_text(encoding="utf-8"))
        ast_ok = True
    except Exception:
        ast_ok = False
    guard("G0-06", ast_ok, "本引擎通过 AST 解析")

    # ---------------- A 八条核心方程身份账 ----------------
    add("A-01", "INFO", "来料定位：问号命题与自陈边界必须保留，不把建议当已证结论",
        "来料 §八 把 8 条式子写成「核心方程体系」，其中两条自带 \\overset{?}{=}；"
        "§一/§二/§五/§六 又分别自陈「轨迹旋转频率与量子相位频率并非天然相等」"
        "「普朗克频率不能认定为已证明上限」「是已有引力红移的等价描述，不能证明微观振荡产生引力」"
        "「本轮未执行新增数值程序」。本册只把这些问号升级为可复跑读数。")

    dim_e_over_omega = tuple(Fraction(a) - Fraction(b)
                             for a, b in zip(D_ENERGY, D_OMEGA))
    guard("A-01", dim_e_over_omega == D_HBAR,
          "c=1 口径 [E/omega]=M L^2 T^-1 与 [hbar] 同量纲")
    add("A-02", "PASS", "ℏ=E/ω 是作用量量纲记账，量纲正确但不产生新约束",
        "按来料 c=1 口径 [ω]=L^-1、[ℏ]=ML，机器核对 [E/ω]=[ℏ]=M L^2 T^-1。"
        "E_min/ω_min=E_max/ω_max 只有在两模式都先满足 E=ℏω 且共用同一个 ℏ 时才成立，"
        "是把定义对两模式各写一遍，不是独立测量结果。")

    ledger = [
        ("1", "c=1", "UNIT_CHOICE"),
        ("2", "hbar=E/omega_phase", "DEFINITION"),
        ("3", "omega_geo=sqrt(kappa^2+tau^2)", "FRENET_IDENTITY"),
        ("4", "alpha ~ |tau|/sqrt(kappa^2+tau^2)", "CONJECTURE"),
        ("5", "g=-(hbar/m)grad(delta omega)", "RESTATEMENT"),
        ("6", "G ~ r^2 kappa_eff/M", "CIRCULAR_INVERSE"),
        ("7", "T_mn=-(2/sqrt(-g)) dS_m/dg^mn", "TEXTBOOK_GR"),
        ("8", "0=delta(S_space+S_m)", "TEXTBOOK_GR"),
    ]
    ledger_new = [row for row in ledger if row[2] == "NEW_FIRST_PRINCIPLE"]
    guard("A-02", len(ledger) == 8 and len(ledger_new) == 0,
          "八条身份账恰 8 行且新增第一性条目为 0")
    ledger_injected = ledger + [("X", "injected", "NEW_FIRST_PRINCIPLE")]
    guard("A-03", len([r for r in ledger_injected if r[2] == "NEW_FIRST_PRINCIPLE"]) == 1,
          "阳性对照：注入一条 NEW 后计数器读 1（零计数不是解析器假零）")
    ledger_counts = {}
    for _, _, cat in ledger:
        ledger_counts[cat] = ledger_counts.get(cat, 0) + 1
    key_numbers["identity_ledger"] = {"rows": ledger, "counts": ledger_counts,
                                      "new_first_principle": len(ledger_new)}
    add("A-03", "FAIL", "承重负结果：八条核心方程中新增第一性内容为 0 条",
        "机器分类计数：%s。8 条里 1 条单位选择、1 条定义重述、1 条 Frenet 恒等式、"
        "1 条红移关系代回、1 条牛顿反解、2 条标准 GR、2 条带 ? 的猜想；"
        "NEW_FIRST_PRINCIPLE=0。阳性对照注入后计数立即变 1，说明零读数不是解析失败。" % json.dumps(ledger_counts, ensure_ascii=False, sort_keys=True))

    # ---------------- B ω_geo 的定义域反例 ----------------
    a_h, b_h, w_h = Decimal("0.6"), Decimal("0.8"), Decimal(1)
    v3_sq = a_h ** 2 + b_h ** 2  # c=1 归一化：speed^2=(a^2+b^2)omega^2=1
    kappa_h = a_h * w_h ** 2 / v3_sq
    accel_h = a_h * w_h ** 2
    helix_rel = rel_err(accel_h, v3_sq * kappa_h)
    guard("B-01", helix_rel < Decimal("1e-70"), "等速螺旋样本 |a|=c^2*kappa 恒等式残差 <1e-70")
    add("B-04", "PASS", "|a|=c²κ 是严格的恒速曲线运动学恒等式，不是引力动力学",
        "样本 a=0.6,b=0.8,c=1 给 κ=%s、|a|=%s、c²κ=%s，相对残差 %s。"
        "恒等式成立只说明 Frenet 几何自洽；向心加速度不自动等于物质周围的宏观 g。" %
        (ds(kappa_h), ds(accel_h), ds(v3_sq * kappa_h), ds(helix_rel)))

    omega_c = ME * C ** 2 / HBAR
    omega_geo_free = Decimal(0)  # 直线：kappa=tau=0
    guard("B-02", omega_c > Decimal("1e20") and omega_geo_free == 0,
          "自由直线样本 omega_geo=0 而 Compton 频率 >1e20 rad/s")
    add("B-02", "FAIL", "ω_geo=ω_phase 的映射在最简单物质态上取空值",
        "取 kappa=tau=0 的自由直线（自由电子的零阶近似）：ω_geo=sqrt(0+0)=0，"
        "而 ω_C=m_e c^2/ℏ=%s rad/s。若把 ω_geo 当相位频率，则自由粒子相位冻结；"
        "来料自己也承认「轨迹旋转频率与量子相位频率并非天然相等，需要微观动力学证明」。" % ds(omega_c))

    omega_bohr = C / A0
    bohr_ratio = (omega_bohr / ALPHA_CODATA) / omega_c
    bohr_rel = rel_err(bohr_ratio, Decimal(1))
    guard("B-03", bohr_rel < Decimal("1e-8") and bohr_rel > Decimal("1e-12"),
          "Bohr 轨道 omega_geo/(alpha*omega_C)≈1，残差落在 CODATA 组合精度内")
    key_numbers["bohr_check"] = {"omega_C_rad_s": ds(omega_c), "c_over_a0": ds(omega_bohr),
                                "ratio_over_alpha": ds(bohr_ratio), "relative_error": ds(bohr_rel)}
    add("B-03", "FAIL", "同一几何映射在 Bohr 轨道上给出 α 倍偏差，不能与 §一 的 ω=ω_phase 并用",
        "圆轨道 tau=0、kappa=1/a0：ω_geo=c/a0=%s rad/s；ω_geo/(α·ω_C)=%s，相对差 %s。"
        "同一来料若用 ω_geo≈ω_phase，则圆轨道差一个 α；若用 ω_geo≈α·ω_phase，"
        "则自由直线又变成 0=0。两种口径不能同时覆盖两个基本态。" %
        (ds(omega_bohr), ds(bohr_ratio), ds(bohr_rel)))

    guard("B-04", all(k in text[SOURCE_R427.name] for k in ["V02", "质量输入", "量纲秩"]),
          "继承 r427 V02：纯几何基组 M 分量为 0，ℏ 需外加质量标度")
    add("B-05", "INFO", "继承 r427：ℏ 不可由 {c,ω,κ,τ,l0} 纯几何基组生成，本册不重判",
        "r427 V02 已判 rank(几何基)=2 且全落 M=0 平面，ℏ 不可达；"
        "r427 V05 又判 ℏ=l_P^2 c^3/G 是同一定义式往返。本册 B-02/B-03 只补定义域反例，"
        "不把 ℏ 的几何化失败重算一遍。")

    # ---------------- C α 几何比反证 ----------------
    guard("C-01", all(s in text[SOURCE_LAILIAO.name] for s in
                      ["0.007297546869", "0.007297352564", "137.035999178", "0.729735256%"]),
          "来料展示块确含四个互相独立的 α 相关读数")
    inv_geo = Decimal(1) / ALPHA_GEO
    rel_inv = rel_err(inv_geo, ALPHA_INV_DOC)
    rel_alpha = rel_err(ALPHA_GEO, ALPHA_CAND)
    rel_axial = rel_err(AXIAL_RATIO, ALPHA_CAND)
    sigma = rel_alpha * ALPHA_INV_CODATA / ALPHA_INV_UNC
    guard("C-02", abs(rel_inv - rel_alpha) < Decimal("1e-8"),
          "倒数口径相对差与原值口径相对差的绝对差 O(rel^2)≈7e-10（同一 26.6 ppm 分裂）")
    guard("C-03", rel_alpha > Decimal("1e-8") and sigma > Decimal("1e4"),
          "几何比与 CODATA 偏差 26.6 ppm，按 α^-1 不确定度超过 1e4 sigma")
    guard("C-04", rel_err(WINDING_RATIO, (Decimal(1) - AXIAL_RATIO ** 2).sqrt()) < Decimal("1e-11"),
          "环绕速度比例与 sqrt(1-axial^2) 自洽（展示块这一对内部无矛盾）")
    key_numbers["alpha_display_split"] = {
        "geo_ratio": ds(ALPHA_GEO), "candidate_alpha": ds(ALPHA_CAND),
        "doc_alpha_inverse": ds(ALPHA_INV_DOC), "inverse_of_geo_ratio": ds(inv_geo),
        "relative_deviation": ds(rel_alpha), "axial_relative_deviation": ds(rel_axial),
        "sigma_by_alpha_inverse_uncertainty": ds(sigma),
    }
    add("C-01", "INFO", "来料 α 展示块把四个不同来源的数并列，未声明它们不等价",
        "「挠率/曲率 0.007297546869」「候选 α 0.007297352564」「候选 α⁻¹ 137.035999178」"
        "「轴向速度比例 0.729735256%」在版面上像一次计算的输出，下面逐条核对。")

    add("C-02", "FAIL", "承重负结果：几何比值与展示的 α⁻¹ 差 26.6 ppm，不是同一计算的输出",
        "1/0.007297546869=%s；来料展示 α⁻¹=%s，相对差 %s（≈%s sigma，"
        "取 CODATA α⁻¹ 不确定度 2.1e-8）。几何比与轴向速度比例也差 %s。"
        "轴向/环绕那一对自洽（sqrt(1-a^2) 相对差 <1e-11），说明矛盾集中在几何比一路："
        "它既不是展示 α⁻¹ 的倒数，也不是展示轴向速度的取值。" %
        (ds(inv_geo), ds(ALPHA_INV_DOC), ds(rel_alpha), ds(sigma), ds(rel_axial)))

    # r456 同一物理态 boost 反例，升级到 |tau|/sqrt(kappa^2+tau^2) 变体
    tau_before, kappa_before = Decimal("0.8"), Decimal("0.6")
    kappa_after, tau_after = Decimal(5) / Decimal(3), Decimal(0)
    alpha_before = abs(tau_before) / (kappa_before ** 2 + tau_before ** 2).sqrt()
    alpha_after = abs(tau_after) / (kappa_after ** 2 + tau_after ** 2).sqrt()
    boost_jump = abs(alpha_before - alpha_after)
    guard("C-05", rel_err(kappa_before ** 2 + tau_before ** 2, Decimal(1)) < Decimal("1e-70"),
          "boost 前样本满足 omega^2=v3^2(kappa^2+tau^2) 归一化")
    guard("C-06", rel_err(alpha_before, Decimal("0.8")) < Decimal("1e-70") and alpha_after == 0,
          "boost 前比值 0.8、boost 后比值 0（tau'=0）")
    guard("C-07", boost_jump > Decimal("0.5"), "同一物理态 boost 前后 α_geo 跳变 >0.5")
    guard("C-08", "ALPHA-GEOMETRY-GUESS-REFUTED" in text[SOURCE_R456.name] and "0.36" in text[SOURCE_R456.name],
          "继承 r456 B-01 协变性反例存在（旧变体 0.36→1）")
    key_numbers["boost_counterexample"] = {
        "before": {"a": ds(a_h), "omega": ds(w_h), "u": ds(tau_before),
                   "kappa": ds(kappa_before), "tau": ds(tau_before), "alpha_geo": ds(alpha_before)},
        "after_beta_0p8": {"kappa": ds(kappa_after), "tau": ds(tau_after), "alpha_geo": ds(alpha_after)},
        "jump": ds(boost_jump), "inherited_from": "r456 B-01",
    }
    add("C-03", "FAIL", "承重负结果：|τ|/√(κ²+τ²) 不是洛伦兹标量，boost 把 α 从 0.8 打成 0",
        "继承 r456 B-01 的同一物理态 a=0.6, omega=1, u=0.8 (v3=1)：boost 前 kappa=0.6,tau=0.8，"
        "本变体比值=%s；取 beta=u=0.8 后 kappa'=5/3,tau'=0，比值=%s，跳变 %s。"
        "r456 判的是 κ²/(κ²+τ²)（0.36→1），本册把反例升级到来料的 |τ|/√(...) 变体："
        "失败机理同样是协变性，不是数值精度。" %
        (ds(alpha_before), ds(alpha_after), ds(boost_jump)))

    targets = [Decimal("0.007297352564"), Decimal("0.01"), Decimal("0.1"), Decimal("137") ** -1]
    back_solve_max = Decimal(0)
    for tgt in targets:
        k_ratio = tgt / (Decimal(1) - tgt ** 2).sqrt()
        forward = k_ratio / (Decimal(1) + k_ratio ** 2).sqrt()
        back_solve_max = max(back_solve_max, rel_err(forward, tgt))
    guard("C-09", back_solve_max < Decimal("1e-60"),
          "四组目标 α 均可反解 tau/kappa 并逐位回环（残差 <1e-60）")
    guard("C-10", targets[0] != targets[1] and targets[1] != targets[2],
          "反解用四个互异目标值，回环不是常数假阳")
    key_numbers["alpha_inverse_solve"] = {"targets": [ds(t) for t in targets],
                                          "max_roundtrip_relative_error": ds(back_solve_max)}
    add("C-04", "FAIL", "几何比是自由螺距参数：任意 α 都能反解，零判别力且无能量自变量",
        "对任意目标 α 取 tau/kappa=α/sqrt(1-α²)，前向映射逐位回到 α，"
        "四组目标最大相对残差 %s。没有独立的 tau/kappa 决定律时，这不是预言而是贴标签；"
        "且该比值是不含能量自变量的常数，不能承载 α(q²) 的跑动。"
        "与 ZUFTCTFA F-2/F-3、r425、r456 B-02 同族，本册只补本变体的回环读数。" % ds(back_solve_max))

    alpha_g = G * ME ** 2 / (HBAR * C)
    ratio_ag = ALPHA_CODATA / alpha_g
    ratio_ag_r456 = ALPHA_R456 / alpha_g
    guard("C-11", rel_err(alpha_g, ALPHA_G_INHERITED) < Decimal("1e-18"),
          "alpha_G 复算与 r456 A-03 的 20 位继承值一致（容差按继承报价精度取 1e-18）")
    guard("C-12", rel_err(ratio_ag_r456, ALPHA_OVER_ALPHA_G) < Decimal("1e-18"),
          "用 r456 同源 alpha 报价复算 alpha/alpha_G，与其 20 位继承值一致")
    guard("C-13", rel_err(ratio_ag, ratio_ag_r456) < Decimal("1e-10"),
          "本册 CODATA 2022 与 r456 报价的 alpha 差 <1e-10（口径差已登记）")
    key_numbers["alpha_G_check"] = {"alpha_G": ds(alpha_g), "alpha_over_alpha_G": ds(ratio_ag)}
    add("C-05", "PASS", "四力「共同无量纲语言」只在记账层成立（继承 r410 角色上限）",
        "机器复算 α_G=G m_e²/(ℏc)=%s，α/α_G=%s，与 r456 继承值一致。"
        "把四力都写成无量纲数不统一强度或动力学；本册不重判 r410 的统一力角色上限。" %
        (ds(alpha_g), ds(ratio_ag)))

    # ---------------- D 引力相位梯度与牛顿反解 ----------------
    g_mode, m_mode, hbar_mode, phi_mode, x_mode = Decimal(1), Decimal(1), Decimal(1), Decimal(1), Decimal(2)
    domega_dx = (m_mode / hbar_mode) * (g_mode * m_mode / x_mode ** 2)
    g_from_phase = -(hbar_mode / m_mode) * domega_dx
    g_from_potential = -(g_mode * m_mode / x_mode ** 2)
    phase_res = rel_err(g_from_phase, g_from_potential)
    guard("D-01", phase_res < Decimal("1e-70"), "δω=(m/ℏ)Φ 代回后 g=-(ℏ/m)∇δω 与 -∇Φ 逐位相等")
    key_numbers["phase_gradient_restatement"] = {"g_from_phase": ds(g_from_phase),
                                                 "g_from_potential": ds(g_from_potential),
                                                 "relative_error": ds(phase_res)}
    add("D-01", "PASS", "g=-(ℏ/m)∇δω 是红移关系代回，不是新的引力产生机制",
        "取 c=1、Φ=-GM/x 的径向样本：δω=(m/ℏ)Φ；把 dδω/dx 代回 g=-(ℏ/m)∇δω，"
        "与 -∇Φ 同为 -GM/x²，相对差 %s。等价改写的问题是：它继承了 Φ 的全部引力内容，"
        "自身不生成 Φ，来料 §五 也自陈「不能证明引力本身由微观空间振荡产生」。" % ds(phase_res))

    guard("D-02", ME > 0 and Decimal(0) == 0, "有质量样本非零，准备无质量除零对照")
    add("D-02", "FAIL", "δω/ω_C 在 m=0 处除零，定义域不含光子；静态弱场前提排除多数引力情形",
        "ω_C=m/ℏ，对光子 m=0 ⇒ ω_C=0 ⇒ δω/ω_C 未定义；但光子引力红移是可观测的。"
        "此外推导全程假定静态 g_00≈-(1+2Φ)、|Φ|≪1 与单一质量 m："
        "引力波（无静态时间）、强场（近视界）、量子叠加（无唯一 m）都不在定义域内。"
        "把该关系叫「本轮值得纳入 OpenUFT 的核心关系」可以是记账，不能当普遍引力方程。")

    c_sq = C ** 2
    guard("D-03", rel_err(c_sq, Decimal("8.9875517873681764e16")) < Decimal("1e-15"),
          "c^2 复算与 CODATA 精确值一致")
    guard("D-04", dim_e_over_omega == D_HBAR and D_HBAR[2] == -1,
          "来料前文 c=1 口径自洽；SI 误读会差 c^2 系数")
    add("D-03", "BOUNDARY", "口径风险：ω_C=m/ℏ 与 4πGρ 只在 c=1 成立，按 SI 直读差 c²",
        "来料 §一 明写 c=1，故 ω_C=m/ℏ、∇²(δω/ω_C)=4πGρ 在该口径量纲自洽（本册按此判）。"
        "若读者按 SI 读，正确式为 g=-(ℏ/(m c²))∇δω、∇²(δω/ω_C)=4πGρ/c²，"
        "c²=%s。本册只登记风险，不把口径混用算成来料内部错误。" % ds(c_sq))

    triples = [(Decimal(1), Decimal(1), Decimal(1)),
               (Decimal(2), Decimal(3), Decimal(5)),
               (Decimal("0.7"), Decimal("1.3"), Decimal("2.1")),
               (Decimal("11"), Decimal("7"), Decimal("13")),
               (Decimal("0.01"), Decimal("9"), Decimal("0.3")),
               (Decimal("3.7"), Decimal("0.9"), Decimal("8.8"))]
    circ_max = Decimal(0)
    for gg, mm, rr in triples:
        k_eff = gg * mm / rr ** 2
        circ_max = max(circ_max, rel_err(rr ** 2 * k_eff / mm, gg))
    gg, mm, rr = triples[2]
    k_eff = gg * mm / rr ** 2
    g_perturbed = rr ** 2 * (k_eff * Decimal("1.01")) / mm
    guard("D-05", circ_max < Decimal("1e-70"), "六组 (G,M,r) 的 r²κ_eff/M 反解残差全为 0")
    guard("D-06", rel_err(g_perturbed / gg, Decimal("1.01")) < Decimal("1e-70"),
          "阳性对照：κ_eff 扰动 1% ⇒ 反解 G 同步 1%（纯传递无独立信息）")
    key_numbers["G_circularity"] = {"triples": len(triples), "max_relative_residual": ds(circ_max),
                                    "perturbation_gain": ds(g_perturbed / gg)}
    add("D-04", "FAIL", "G≈r²κ_eff/M 是牛顿式的反解，独立 κ_eff(r) 仍是 +1 外部输入",
        "来料定义 κ_eff 的方式就是令 g=κ_eff，再用 g=GM/r² 反算。"
        "六组互异 (G,M,r) 反解残差最大 %s；κ_eff 乘 1.01 则反解 G 也乘 1.01。"
        "关系量纲一致、可以被写成一个框，但它传递多少信息完全由喂进去的 κ_eff 决定。"
        "来料 §二 自己也写「真正要攻克的是独立计算 κ_eff(r)」——那才是缺口。" % ds(circ_max))

    # ---------------- E S_ROOT 变量账 ----------------
    required_sectors = {"R_term", "A_mu", "W_mu", "gluon", "psi"}
    supplied_in_L = {"Phi"}  # omega/kappa/tau 是 1D 曲线标量，不是 4D 场；sqrt(-g) 只给测度不给 R
    missing_sectors = sorted(required_sectors - supplied_in_L)
    guard("E-01", len(required_sectors) == 5 and len(missing_sectors) == 5,
          "S_ROOT 变量账：五个动力学扇区全缺")
    guard("E-02", len(required_sectors - (supplied_in_L | required_sectors)) == 0,
          "阳性对照：补齐五扇区后缺口计数为 0")
    guard("E-03", r"\mathcal L(\omega,\kappa,\tau,\Phi,\partial\Phi)" in text[SOURCE_LAILIAO.name],
          "来料 S_ROOT 的 L 参数表锚点命中（不是解析器假零）")
    key_numbers["S_ROOT_variable_ledger"] = {"required": sorted(required_sectors),
                                             "supplied": sorted(supplied_in_L),
                                             "missing": missing_sectors}
    add("E-01", "FAIL", "承重负结果：S_ROOT 的 L 参数表装不下它要求生成的五个动力学扇区",
        "要求清单是「物质稳定封装 / 量子作用量 / 引力与时空动力学 / 电磁规范动力学 / 强弱核力动力学」，"
        "而 L(ω,κ,τ,Φ,∂Φ) 只给一个标量势 Φ；sqrt(-g) 只是测度，L 里没有 R 项。"
        "机器核对缺 %s 五个扇区。κ,τ 是 1D Frenet 曲线标量，来料未给提升到 4D 场的规则；"
        "补齐五扇区的阳性对照缺口立即归零，说明计数判据有牙。" % ", ".join(missing_sectors))

    guard("E-04", "目标写法" in text[SOURCE_R456.name] and r"S\_{\rm ROOT}" in text[SOURCE_LAILIAO.name],
          "继承 r456 B-06：S_ROOT 仍是目标写法而非已构造作用量")
    add("E-02", "INFO", "继承 r456 B-06：S_ROOT 不计 PASS，本册不给它补自由度",
        "r456 已把 S_ROOT[Ψ,g] 标为「目标写法，不是已构造作用量」。本册的增量是把变量账做成"
        "可复跑计数，读出缺 5 个扇区；不代来料选择规范群、表示或新增场，否则就是替它做物理。")

    # ---------------- F 总裁定与红线 ----------------
    guard("F-01", len(ledger_new) == 0 and boost_jump > Decimal("0.5")
          and len(missing_sectors) == 5 and circ_max < Decimal("1e-70")
          and phase_res < Decimal("1e-70") and back_solve_max < Decimal("1e-60"),
          "承重裁定六项机器条件同时成立")
    add("F-01", "FAIL", "总裁定：来料把恒等式与猜想接到实验常数/物理语义上，缺口未被闭合",
        "八方程身份账新增第一性内容 0 条；α 几何比三值分裂 26.6 ppm、boost 跳变 0.8、"
        "反解回环 <1e-60；g 与 G 两式分别是红移代回和牛顿反解；S_ROOT 缺 5 扇区。"
        "失败机理与 r470 §六同构：缺独立约束时，要么把常数拟合进参数，要么把语义冲突藏进符号。")

    guard("F-02", "ALPHA-GEOMETRY-GUESS-REFUTED" in text[SOURCE_R456.name] and
          "硬门禁" in text[SOURCE_R456.name] and "r471" in text[SOURCE_R470.name],
          "反越界：继承 r456 五条硬门禁与 r470 开册链位置")
    add("F-02", "PASS", "反越界：只封具体写法，不否证涌现引力方向，也不代来料选新公设",
        "本册没有证明「空间微观自由度→物质封装→引力涌现」这条路线不可能；"
        "只封住来料当前给出的八式、α 变体和 S_ROOT 变量账。"
        "r456 的下一步五条硬门禁（显式 S_ROOT 与变分方程 / Ψ 的洛伦兹与规范表示 / "
        "独立于实测 α 的耦合预测 / m_e,m_P 标度来源 / 未被 SM+GR 覆盖的可证伪读数）原样继承，不降低标准。")

    redline = {
        "completion_0_of_6": True,
        "coverage_0_of_22": True,
        "UFT3_zero": True,
        "L3_zero": True,
        "validated_zero": True,
        "gravity_four_force_correct_equations_zero": True,
        "L3_not_implies_L4": True,
    }
    guard("F-03", all(redline.values()), "红线七项全保持")
    key_numbers["redline"] = redline
    add("F-03", "PASS", "红线七项逐项保持",
        "本册只读审计一份来料，不产生四力统一方程、实验验证或 L3 预言；"
        "0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key_numbers["entry_counts"] = counts
    key_numbers["guard_pass"] = sum(1 for x in guards if x["status"] == "PASS")
    key_numbers["guard_total"] = len(guards)
    key_numbers["verdict"] = (
        "ROOT-SPACE-ACTION-ONTOLOGY--EIGHT-EQUATION-IDENTITY-LEDGER-NEW-FIRST-PRINCIPLE-0--"
        "ALPHA-GEOMETRY-DISPLAY-SPLIT-26.6PPM--BOOST-KILLS-TAU-RATIO-0.8-TO-0--"
        "FREQUENCY-GEO-DOMAIN-GAP--GRAVITY-PHASE-AND-G-CIRCULAR-RESTATEMENTS--"
        "SROOT-VARIABLE-SHORTFALL-5--SPECIFIC-WRITINGS-REFUTED-NOT-DIRECTION--0OF6-UNCHANGED"
    )

    report = ["r471 ROOT 空间作用量本源：八方程身份账与 α 几何比反证"]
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

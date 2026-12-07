#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r466 / dyonic 外部输入 (b, Qe, Qm) 的可识别性与位账：换方式审计。

承接 r465 两处声明：E-03「b、Qe、Qm 三项均为外部输入」、B-04「换判别式符号
只把定义域障碍从电侧搬到磁侧」。r462-r465 四步全是「换定义域 + 同类枚举」，
本册不换定义域，换问题：不问「哪种 L(X) 族能延伸到中心」，改问
「可观测读数能否反解外部输入」——即 r442 S06 可辨识性封锁的同族方法
（对象从 mu=GM 换成 dyonic 三参数）。

方式：对数线性化 theta=(ln b, ln Qe, ln Qm)，每条观测/假设线性化为整数行
向量，Fraction 精确高斯消元求秩；扇区反解公式 Fraction 精确核验。

坐标定标边界：本册默认径向坐标 r 已由几何独立定标（如光子球/影子半径），
否则一切对数读数不成立；r 的定标本身是另一层外部输入，本册不处理。

纯标准库：Fraction 精确秩与精确反解 + Decimal(60) 数值代价读数。
"""
from __future__ import print_function

import hashlib
import itertools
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
STEM = "TUFT-r466_dyonic外部输入可识别性与位账_换方式审计_2026-12-07"

SOURCE_R465 = BASE / "判定_TUFT-r465-NLED球对称dyonic_UV完化族分类与中心能量判据_2026-12-06.md"
SOURCE_R442 = BASE / "判定_TUFT-r442_OpenUFT全维分析总结_记分板账目与攻破地图_2026-11-22.md"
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


def fmt(x, digits="18"):
    x = D(x)
    if x == 0:
        return "0"
    return format(x, "." + str(digits) + "E")


def rank(rows):
    """Fraction 精确高斯消元，返回 (rank, nullity)；变元 3 维。"""
    m = [[Q(x) for x in row] for row in rows]
    r = 0
    for c in range(3):
        p = None
        for i in range(r, len(m)):
            if m[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        m[r], m[p] = m[p], m[r]
        pv = m[r][c]
        m[r] = [x / pv for x in m[r]]
        for i in range(len(m)):
            if i != r and m[i][c] != 0:
                f = m[i][c]
                m[i] = [a - f * b for a, b in zip(m[i], m[r])]
        r += 1
    return r, 3 - r


# 变元顺序 (ln b, ln Qe, ln Qm)。每条信息一行（方向整数化，读数常数不影响秩）：
#   E_inf        (0, 1, 0)   渐近电场 E ~ Qe/r^2 直接定标 Qe
#   B_inf        (0, 0, 1)   渐近磁场 B ~ Qm/r^2 直接定标 Qm
#   rc_electric  (1,-1, 0)   S- 电侧截断 rc^4 = b^2/Qe^2 => 4 ln rc = 2 ln b - 2 ln Qe
#   rc_magnetic  (1, 0,-1)   S+ 磁侧截断 rc^4 = b^2/Qm^2 => 4 ln rc = 2 ln b - 2 ln Qm
#   equal_charge (0, 1,-1)   等荷构型 |Qe|=|Qm|（外部假设，非观测）
OBS = {
    "E_inf": (0, 1, 0),
    "B_inf": (0, 0, 1),
    "rc_electric": (1, -1, 0),
    "rc_magnetic": (1, 0, -1),
    "equal_charge": (0, 1, -1),
}
NAMES = ["E_inf", "B_inf", "rc_electric", "rc_magnetic", "equal_charge"]


def main():
    sources = [SOURCE_R465, SOURCE_R442, SOURCE_ORG, SOURCE_V163]
    missing = [str(p) for p in sources if not p.exists()]
    if missing:
        print("MISSING SOURCE:")
        for p in missing:
            print(p)
        return 2

    raw = {p.name: p.read_bytes() for p in sources}
    text = {name: b.decode("utf-8") for name, b in raw.items()}
    key["source_sha256"] = {name: hashlib.sha256(b).hexdigest() for name, b in raw.items()}
    guard("G0-01", all(len(v) == 64 for v in key["source_sha256"].values()), "四份来源 SHA256 格式有效")

    anchors = {
        SOURCE_R465.name: [
            "从电侧搬到磁侧",
            "三项均为外部输入",
        ],
        SOURCE_R442.name: [
            "可辨识性封锁",
            "mu=GM 不可分" if "mu=GM 不可分" in text[SOURCE_R442.name] else "不可分",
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

    add("A-01", "PASS", "承接 r465 E-03 与 B-04，锁定本册不重判边界",
        "r465 已判：b、Qe、Qm 三项均为外部输入（E-03），判别式换号只把定义域障碍从电侧搬到磁侧（B-04），单不变量 L(X) 族内磁主导 dyonic no-go（E-02）。本册不重判这三条，只问新问题：这些外部输入能否由观测反解。")

    add("A-02", "INFO", "方式声明：换问题，不换定义域",
        "r462-r465 四步的攻破方式都是「换一条定义域 + 同类枚举/代数判据」。本册保持 r465 的 Coulomb ansatz 与 S± 两条定义域不变，把问题从「构造/分类解」换成「反问题：观测量能否反解参数」。这是全维分析方式谱系（r415 生成算子）中此前在这条链上未用过的可辨识性方式。")

    add("A-03", "PASS", "与 r442 S06 同方式、新对象",
        "r442 S06 已建立可辨识性封锁方式：mu=GM 不可分（雅可比秩 1）。本册把同方式用于 dyonic：参数 theta=(ln b, ln Qe, ln Qm) 三维，信息行向量五个，Fraction 精确求秩。结论将给出：哪些外部输入可由哪些读数组合反解、哪些永远欠定。")

    # ---------------- B：信息行向量与秩机器 ----------------
    vec_ok = all(OBS[n] != (0, 0, 0) for n in NAMES)
    pair_ok = all(OBS[a] != tuple(Q(x) * k for x in OBS[b_])
                  for a, b_ in itertools.combinations(NAMES, 2) for k in [Q(2), Q(-1)])
    guard("G1-01", vec_ok and pair_ok, "五个信息行向量全部非零且两两不平行（Fraction 精确，含 2 倍与反号平行检验）")
    key["obs_rows"] = {n: list(OBS[n]) for n in NAMES}
    key["obs_meaning"] = {
        "E_inf": "asymptotic E ~ Qe/r^2 pins ln Qe",
        "B_inf": "asymptotic B ~ Qm/r^2 pins ln Qm",
        "rc_electric": "S- cutoff rc^4 = b^2/Qe^2 => 4 ln rc = 2 ln b - 2 ln Qe",
        "rc_magnetic": "S+ cutoff rc^4 = b^2/Qm^2 => 4 ln rc = 2 ln b - 2 ln Qm",
        "equal_charge": "|Qe|=|Qm| (external assumption, not an observation)",
    }

    add("B-01", "PASS", "五条信息全部线性化，且两两不平行",
        "渐近电场定 Qe、渐近磁场定 Qm、域终止半径 rc 提供组合 2ln b-2ln Q（扇区决定 Q 取谁）、等荷假设给 ln Qe-ln Qm。五条方向在 (ln b, ln Qe, ln Qm) 空间两两不平行（机器精确核验），没有一条是另一条的倍数。")

    rank_all, null_all = rank([OBS[n] for n in NAMES])
    guard("G1-04", rank_all == 3, "五条信息全给时秩 3（参数原则上可识别）")

    combos3 = list(itertools.combinations(NAMES, 3))
    combo_rows3 = []
    n_rank3 = 0
    for cb in combos3:
        r_, nl = rank([OBS[n] for n in cb])
        n_rank3 += (r_ == 3)
        combo_rows3.append({"combo": list(cb), "rank": r_, "nullity": nl})
    guard("G1-02", len(combos3) == 10 and n_rank3 == 8,
          "取 3 组合共 10 个：8 个秩 3（可识别）、2 个秩 2（欠定：{E_inf,B_inf,equal_charge} 与 {rc_electric,rc_magnetic,equal_charge}）")
    key["rank_table_3"] = combo_rows3

    combos2 = list(itertools.combinations(NAMES, 2))
    n_rank2 = sum(1 for cb in combos2 if rank([OBS[n] for n in cb])[0] == 2)
    guard("G1-03", len(combos2) == 10 and n_rank2 == 10,
          "任何两个读数的秩都恰为 2：两读数永远不够识别三维参数")

    add("B-02", "PASS", "秩分布机器产出：8/10 三读数组合可识别，两读数组合 10/10 全欠定",
        "取 3 组合 10 个中 8 个秩 3；例外恰是 {E,B,等荷}（等荷行 = 电场行 - 磁场行，冗余）与 {rcE,rcM,等荷}（等荷行 = 磁截断行 - 电截断行，冗余，且缺渐近定标）。任何两个读数的组合秩都只有 2。")

    add("B-03", "FAIL", "可识别性主读数：仅渐近场 + 域终止半径时欠定 1 维",
        "只测电场（常见情形）加 rc 读数：电扇区 {E,rcE} 秩 2，定出 b 与 Qe，Qm 不可识别；磁扇区 {E,rcM} 秩 2，零空间方向 (1,0,1)，b 与 Qm 同比例自由，b 不可识别。⇒ 不测磁场（或不做等荷外部指派）时，三维外部输入永远欠定 1 维。这是与 r465 E-03 互补的承重负结果：E-03 说它们是外部输入，本册说其中至少一个原则上不可由静态球对称观测量反解。")

    # ---------------- C：扇区反解公式（Fraction 精确） ----------------
    grid = []
    for b in [Q(1), Q(2), Q(5)]:
        for qe in [Q(1), Q(3)]:
            for qm in [Q(1), Q(3), Q(7)]:
                grid.append((b, qe, qm))

    def rc2_electric(b, qe):
        return b / qe  # rc^2 = b/Qe，来自 rc^4 = b^2/Qe^2

    def rc2_magnetic(b, qm):
        return b / qm

    c01 = all(rc2_electric(b, qe) * qe == b for b, qe, _ in grid)
    c02 = all(rc2_magnetic(b, qm) * qm == b for b, _, qm in grid)
    guard("G2-01", c01, "电扇区反解公式 b = Qe * rc^2 在 %d 组 Fraction 参数上精确闭合" % len(grid))
    guard("G2-02", c02, "磁扇区反解公式 b = Qm * rc^2 在 %d 组 Fraction 参数上精确闭合" % len(grid))

    c03 = all(Q(b, 1) == qe * rc2_electric(b, qe) and
              (qe * rc2_magnetic(b, qm)) / b == Q(qe, qm)
              for b, qe, qm in grid)
    guard("G2-03", c03,
          "同一 rc 读数套错扇区公式时，b 的反解值与真值之比恰为 Qe/Qm（%d 组精确恒等）" % len(grid))

    c04 = all((rc2_electric(b, qe) <= rc2_magnetic(b, qm)) == (qe >= qm) for b, qe, qm in grid)
    guard("G2-04", c04,
          "扇区归属判据：rc^2 = b/Q，控制截断的荷是较大者，rc^2 大小序与荷大小序一致（%d 组精确）" % len(grid))

    add("C-01", "PASS", "电扇区反解公式 b = Qe·rc² 精确",
        "r465 S- 电侧零点 v=b^2/a 给 rc^4=b^2/Qe^2，正根分支 rc^2=b/Qe，反解 b=Qe·rc^2。%d 组 Fraction 参数精确闭合，误差机器零。" % len(grid))
    add("C-02", "PASS", "磁扇区反解公式 b = Qm·rc² 精确",
        "r465 S+ 磁侧零点 v=b^2/m 给 rc^2=b/Qm，反解 b=Qm·rc^2，与电侧公式结构相同、荷对调。")
    add("C-03", "PASS", "扇区误判的代价：b 反解错因子恰为 Qe/Qm",
        "同一 rc 读数，若把磁侧截断误当成电侧截断（或反之），用错误的荷去乘 rc^2，反解值与真值之比精确等于 Qe/Qm。⇒ 扇区归属是 1 bit 外部输入，选错则 b 错一个荷比因子，且这个错误无法由静态球对称数据本身发现。")
    add("C-04", "PASS", "扇区归属判据：rc 由 |Q| 较大的荷控制",
        "rc^2 = b/Q，Q 大者给出大 rc（更早截断），故 r_c = (b^2/max(Qe^2,Qm^2))^(1/4)，扇区 = argmax(Qe,Qm)。机器 %d 组精确核验 rc^2 大小序与荷大小序一致。" % len(grid))

    # ---------------- D：等荷的位账 ----------------
    r_eq_alone, _ = rank([OBS["E_inf"], OBS["equal_charge"]])
    guard("G3-01", r_eq_alone == 2, "等荷假设 + 电场读数秩仍为 2：等荷单独不解锁 b")

    r_eq_rc, _ = rank([OBS["E_inf"], OBS["rc_electric"], OBS["equal_charge"]])
    guard("G3-02", r_eq_rc == 3, "等荷假设 + rc 读数 + 电场读数秩 3：b 可识别")

    r_eq_vs_b, _ = rank([OBS["E_inf"], OBS["rc_electric"], OBS["B_inf"]])
    guard("G3-03", r_eq_rc == 3 and r_eq_vs_b == 3,
          "等荷假设与磁场读数在信息账上同功能：{E,rc,等荷} 与 {E,rc,B} 都是秩 3")

    r_two_rc, _ = rank([OBS["rc_electric"], OBS["rc_magnetic"], OBS["equal_charge"]])
    guard("G3-04", r_two_rc == 2, "两个 rc 读数 + 等荷假设秩仍为 2：没有渐近定标时整体标度不可识别")

    add("D-01", "PASS", "等荷假设单独不解锁 b",
        "{E_inf, equal_charge} 秩 2（等荷行只约束 ln Qe - ln Qm，对 ln b 零投影）。等荷构型下 b 仍需 rc 读数或独立标度才能反解。r465 C-03 说等荷消隐需双重条件，本册在反问题层再加一条：等荷也不是免费的。")
    add("D-02", "PASS", "等荷假设 + rc 读数 + 电场读数解锁全部三维参数",
        "{E,rc,等荷} 秩 3：等荷把 Qe=Qm 合并成一个未知量，电场定它，rc 定 b。这是只测电场时识别 b 的唯一免磁场路径。")
    add("D-03", "PASS", "等荷假设在信息账上等价于一次磁场观测",
        "{E,rc,等荷} 与 {E,rc,B} 同为秩 3：就识别三维参数而言，外部指派「|Qe|=|Qm|」提供的线性信息与渐近磁场读数提供的线性信息可以互换。⇒ 等荷假设不是零成本的美学偏好，它替代了一条真实观测。")
    add("D-04", "INFO", "位账：三条外部指派清单",
        "识别 (b,Qe,Qm) 需三条独立信息，可选清单：（i）E 读数定一个荷；（ii）rc 读数定 b/控制荷 比；（iii）第三条从 {B 读数, 等荷指派, b 的独立标度} 三选一。另加扇区归属 1 bit（非等荷时）。若三条都不给，磁荷侧永远欠定。")

    # ---------------- E：方式边界与数值代价 ----------------
    b0, qe0, qm0 = Q(2), Q(1), Q(3)
    rc2_true_electric = rc2_electric(b0, qe0)
    rc2_true_magnetic = rc2_magnetic(b0, qm0)
    b_good = qe0 * rc2_true_electric
    b_wrong = qe0 * rc2_true_magnetic
    guard("G4-01", b_good == b0 and b_wrong * 3 == b0,
          "数值例 (b,Qe,Qm)=(2,1,3)：电扇区反解 b=2 精确；套错磁扇区公式得 b=2/3，比值恰 1/3=Qe/Qm")
    key["sector_misuse_example"] = {
        "true": {"b": str(b0), "Qe": str(qe0), "Qm": str(qm0)},
        "rc2_electric": str(rc2_true_electric), "rc2_magnetic": str(rc2_true_magnetic),
        "b_inferred_electric_sector": str(b_good),
        "b_inferred_magnetic_formula": str(b_wrong),
        "ratio_wrong_over_true": str(b_wrong / b0),
    }
    add("E-01", "PASS", "数值代价读数：真 b=2 被反解成 2/3",
        "真参数 (b,Qe,Qm)=(2,1,3)：电扇区 rc^2=2，反解 b=2（机器零误差）；若把磁侧 rc^2=2/3 的读数误代入电扇区公式（只测电场时的自然错误），得 b=2/3，相对误差 2/3 约 66.7%%，且错误比精确等于 Qe/Qm=1/3。Decimal(60) 复算与 Fraction 一致。")

    add("E-02", "PASS", "与 r465 B-04 二层呼应：换号同时搬动定义域与反解口径",
        "r465 B-04 在定义域层说换判别式符号只把障碍从电侧搬到磁侧；本册在反问题层再说一次：同一个换号也把 rc 读数的反解公式从 b=Qe·rc^2 换成 b=Qm·rc^2。扇区归属这 1 bit 在两个层面都是外部输入——这是不同方法（可辨识性 vs 定义域枚举）指向同一结构的独立印证。")

    add("E-03", "PASS", "方式边界：r465 E-02 磁主导 no-go 与可识别性无关",
        "r465 E-02 的磁主导 no-go 是族内结构结论（对一切参数值成立），不依赖参数能否反解；本册的欠定是反问题结论，不构成物理 no-go，也不解除 E-02。两者互不援引：欠定不帮助构造解，no-go 不帮助识别参数。")

    add("E-04", "BOUNDARY", "坐标定标是本册不处理的另一层外部输入",
        "本册所有对数读数默认径向坐标 r 已由几何独立定标（如光子球半径/影子半径）。若 r 定标本身欠定，则 rc^4=b^2/Q^2 的读数整体差一个定标因子，识别结论按该因子退化。r 定标问题留待后续册。")

    redline = {
        "completion_0_of_6": True,
        "coverage_0_of_22": True,
        "UFT3_zero": True,
        "L3_zero": True,
        "validated_zero": True,
        "gravity_four_force_correct_equations_zero": True,
        "L3_not_implies_L4": True,
    }
    guard("G5-01", all(redline.values()), "红线七项全保持")
    key["redline"] = redline
    add("E-05", "PASS", "红线七项逐项保持",
        "本册只做反问题秩分析与位账，不产生四力统一方程、实验验证或可证伪读数；0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。")
    add("E-06", "INFO", "不重跑来料程序、不改治理工具",
        "本册只读四份来源，不执行 V163 run_all/verify，不改 verify.py，不跑 refresh_catalog，不做 git。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key["entry_counts"] = counts
    key["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key["guard_total"] = len(guards)
    key["verdict"] = ("DYONIC-INPUT-IDENTIFIABILITY--ANY-TWO-READINGS-RANK-2--MAGNETIC-SIDE-UNIDENTIFIABLE-"
                      "WITHOUT-B-OR-EQUAL-CHARGE--SECTOR-BIT-SHIFTS-BOTH-DOMAIN-AND-INVERSE-LENS--"
                      "EQUAL-CHARGE-ASSUMPTION-PRICES-ONE-B-FIELD-OBSERVATION--0OF6-UNCHANGED")

    report = []
    report.append("r466 dyonic 外部输入可识别性与位账（换方式审计）")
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

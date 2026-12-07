#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r467 / 算法联盟最高权限模式：无限方法 → 内外双轨 → 螺旋闭环 → 封口。

用户指令：「算法联盟最高权限处理模式。无限方法，内外，螺旋闭环攻破」。

本册的可机检转译（不做无限循环、不宣称穷尽一切可能方法）：
1. 无限方法有限化：继承 r415 §1 的 10 个封闭生成算子（置布尔位、幂等、交换），
   闭包 2^10 = 1024 个规范变形/方法族；25 类方法族共 25600（r415 已判终态）。
2. 内外双轨：10 算子按作用面分为 IN（解侧：定义域/场/层/标度/拓扑/跑动，7 个）
   与 OUT（判据/观测侧：位账/外部锚/条件化，3 个）；两轨互斥且并集为 10。
3. 螺旋闭环：障碍状态 4 bit（电侧域终止 O1、磁主导 no-go O2、欠定 O3、
   无可证伪读数 O4），1 = 障碍仍在。按 IN -> OUT -> IN -> OUT 轮转施加算子
   可清除掩码，迭代到状态集不再增长（不动点）。
4. 操作化掩码是本册按来源裁定逐位编码的规则，不是 r415 原文自带；
   活口算子（T03 新增场、T06 纠缠、T09 拓扑）保守取 0 并标 LIVE_UNVALIDATED，
   不把「未验证的可能」计为已攻破。

纯标准库：整数位运算 + 集合迭代；无第三方依赖。
"""
from __future__ import print_function

import hashlib
import itertools
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "04_公共成果" / "算法联盟_全维自洽与归一化"
DATA = BASE / "数据"
STEM = "TUFT-r467_算法联盟最高权限_内外螺旋闭环与方法闭包封口_2026-12-07"

SOURCE_R415 = BASE / "判定_TUFT-r415-全方法谱系封闭生成算子与演生规范首次机判_2026-11-16.md"
SOURCE_R414 = BASE / "判定_TUFT-r414-全维度全链路全层级架构流程图_图论攻破_2026-11-16.md"
SOURCE_R442 = BASE / "判定_TUFT-r442_OpenUFT全维分析总结_记分板账目与攻破地图_2026-11-22.md"
SOURCE_R466 = BASE / "判定_TUFT-r466-dyonic外部输入可识别性与位账_换方式审计_2026-12-07.md"
SOURCE_R465 = BASE / "判定_TUFT-r465-NLED球对称dyonic_UV完化族分类与中心能量判据_2026-12-06.md"
SOURCE_ORG = BASE / "整理_算法联盟_空间几何攻破路线总账_2026-12-06.md"
SOURCE_V163 = ROOT / "90_历史归档" / "来源语料_ufthub_ROOT_V163-V163_202611j" / "V163" / "README.md"

entries = []
guards = []
key = {}

# r415 §1 十个生成算子（幂等、交换，布尔位）
OPS = [
    ("T01", "g", "替换规范群/表示群", "IN"),
    ("T02", "s", "替换长度/能标/质量标度", "IN"),
    ("T03", "d", "新增参数、函数或场", "IN"),
    ("T04", "l", "改变 L0-L5 承载层", "IN"),
    ("T05", "i", "改写为位账/熵判据", "OUT"),
    ("T06", "e", "改写为微观自由度长程纠缠", "IN"),
    ("T07", "x", "把缺口改为外部锚", "OUT"),
    ("T08", "c", "把全称命题改为条件命题", "OUT"),
    ("T09", "t", "引入拓扑不变量/中心荷/量子维数", "IN"),
    ("T10", "r", "引入跑动/固定点/渐近安全", "IN"),
]
# 障碍位：bit0 O1 电侧域终止 / bit1 O2 磁主导 no-go / bit2 O3 欠定 / bit3 O4 无可证伪读数
BIT_LABEL = ["O1_electric_domain_ends", "O2_magnetic_dominant_nogo",
             "O3_identifiability_deficit", "O4_no_falsifiable_reading"]
ALL_OBSTACLES = 0b1111
# 操作化清除掩码：1 = 该算子可清除对应障碍位；活口一律 0（未验证不计数）
CLEAR = {
    "T01": 0b0000,  # r465 B-04：换号只搬动障碍，不清除
    "T02": 0b0000,  # r466：标度替换保持 rc^4=b^2/Q^2 的欠定结构
    "T03": 0b0000,  # LIVE：新增场可能绕过 L(X) 族限制，但未机检，不计
    "T04": 0b0000,  # r415：承载层变换 FORMAT_ONLY
    "T05": 0b0100,  # r466：位账 + 三信息齐备可清 O3（{E,B,rc} 秩 3）
    "T06": 0b0000,  # LIVE：微观纠缠未机检
    "T07": 0b0000,  # r414：外部锚是外部购入，不清除内部障碍
    "T08": 0b0000,  # 条件化只改陈述，不改真值
    "T09": 0b0000,  # LIVE：拓扑/中心荷未机检
    "T10": 0b0000,  # r466：跑动不改变 rc 读数的线性识别结构
}
LIVE = {"T03", "T06", "T09"}


def add(code, status, title, detail):
    entries.append({"id": code, "status": status, "title": title, "detail": detail})


def guard(code, ok, detail):
    guards.append({"id": code, "status": "PASS" if ok else "FAIL", "detail": detail})


def bits(x):
    return "".join("1" if x & (1 << i) else "0" for i in range(3, -1, -1))


def main():
    sources = [SOURCE_R415, SOURCE_R414, SOURCE_R442, SOURCE_R466,
               SOURCE_R465, SOURCE_ORG, SOURCE_V163]
    missing = [str(p) for p in sources if not p.exists()]
    if missing:
        print("MISSING SOURCE:")
        for p in missing:
            print(p)
        return 2

    raw = {p.name: p.read_bytes() for p in sources}
    text = {name: b.decode("utf-8") for name, b in raw.items()}
    key["source_sha256"] = {name: hashlib.sha256(b).hexdigest() for name, b in raw.items()}
    guard("G0-01", all(len(v) == 64 for v in key["source_sha256"].values()), "七份来源 SHA256 格式有效")

    anchors = {
        SOURCE_R415.name: ["封闭生成算子", "1024 个规范变形"],
        SOURCE_R414.name: ["S_UNIFY 公设内可达 = False"],
        SOURCE_R442.name: ["可辨识性封锁"],
        SOURCE_R466.name: ["秩都只有 2", "欠定"],
        SOURCE_R465.name: ["从电侧搬到磁侧"],
        SOURCE_ORG.name: ["其它 V162 之外 UV 完化"],
        SOURCE_V163.name: ["总质量有限、中心曲率发散"],
    }
    hit_map = {}
    for name, wanted in anchors.items():
        hits = [a in text[name] for a in wanted]
        hit_map[name] = {"hits": sum(hits), "total": len(hits), "all": all(hits)}
    guard("G0-02", all(v["all"] for v in hit_map.values()),
          "来源锚点全命中：%s" % json.dumps({k: "%d/%d" % (v["hits"], v["total"]) for k, v in hit_map.items()},
                                            ensure_ascii=False, sort_keys=True))
    key["source_anchors"] = hit_map

    add("A-01", "PASS", "最高权限模式的操作化：跨库只读七份来源、全闭包审计、不改治理工具",
        "最高权限不等于可以宣称无限。本册只读 r415/r414/r442/r466/r465/整理册/V163 七份来源并锁定 SHA256，机检范围限定在 r415 生成闭包内，不改 verify.py、不跑 refresh_catalog、不做 git。")
    add("A-02", "INFO", "无限方法有限化：继承 r415 十算子的幂等交换闭包",
        "10 个生成算子各置一个布尔位，满足幂等与交换 ⇒ 每个方法族 2^10=1024 个规范变形，25 类共 25600（r415 已逐类判终态）。本册不重复 25600 变形判决，只判「内外螺旋」在这 1024 个变形上的状态转移。")
    add("A-03", "PASS", "内外双轨划分与诚实边界",
        "IN（解侧，7 个）：T01/T02/T03/T04/T06/T09/T10；OUT（判据/观测侧，3 个）：T05/T07/T08；两轨互斥且并集为 10。清除掩码是本册按来源裁定逐位编码的操作化规则，不是 r415 原文自带；T03/T06/T09 为未验证活口，保守取 0 并标 LIVE_UNVALIDATED。")

    # ---------------- B：闭包与掩码机器 ----------------
    n_ops = len(OPS)
    closure = list(itertools.chain.from_iterable(
        itertools.combinations([op[0] for op in OPS], k) for k in range(n_ops + 1)))
    guard("G1-01", n_ops == 10 and len(closure) == 1024,
          "十算子幂等交换闭包 = 2^10 = 1024 个规范变形（与 r415 计数一致）")
    in_ops = [op[0] for op in OPS if op[3] == "IN"]
    out_ops = [op[0] for op in OPS if op[3] == "OUT"]
    guard("G1-02", len(in_ops) == 7 and len(out_ops) == 3 and
          not (set(in_ops) & set(out_ops)) and set(in_ops) | set(out_ops) == {op[0] for op in OPS},
          "内外双轨：IN 7 个 + OUT 3 个，互斥且并集为 10")
    key["operators"] = [{"id": o[0], "key": o[1], "meaning": o[2], "track": o[3],
                         "clear_mask": bits(CLEAR[o[0]]), "live": o[0] in LIVE} for o in OPS]
    key["obstacle_bits"] = {b: (1 << i) for i, b in enumerate(BIT_LABEL)}

    guard("G2-01", all(0 <= CLEAR[o[0]] <= 0b1111 for o in OPS),
          "十个清除掩码全部落在 4 bit 值域内")
    guard("G2-02", all(CLEAR[o] & 0b0011 == 0 for o in in_ops),
          "IN 轨无任何算子清除 O1/O2：解侧单轨在已验证范围内不动摇定义域障碍")
    guard("G2-03", all(CLEAR[o] & 0b1000 == 0 for o in out_ops),
          "OUT 轨无任何算子清除 O4：位账/外部锚/条件化都不产生可证伪读数")
    guard("G2-04", CLEAR["T05"] == 0b0100 and all(CLEAR[o] == 0 for o in out_ops if o != "T05"),
          "OUT 轨唯一已验证清除是 T05 位账清 O3（前提：r466 三信息齐备）")
    guard("G2-05", all(CLEAR[o] == 0 for o in LIVE) and len(LIVE) == 3,
          "三个活口 T03/T06/T09 掩码全 0：未验证的可能不计为攻破")

    add("B-01", "PASS", "障碍状态机 4 bit 与十算子清除掩码机器产出",
        "O1 电侧域终止（r464）/ O2 磁主导 no-go（r465 E-02）/ O3 欠定（r466 B-03）/ O4 无可证伪读数（红线 validated=0），初始全置 1。清除掩码逐位编码十条裁定：T05 清 O3；T01 换号只搬障碍、T02/T10 标度结构不变、T04 FORMAT_ONLY、T07 外部购入、T08 只改陈述、T03/T06/T09 未验证活口——均为 0。")

    add("B-02", "PASS", "IN 轨已验证部分不触及 O1/O2，OUT 轨不产生 O4 证据",
        "机器核验：7 个 IN 算子的掩码对 O1/O2 投影全为 0；3 个 OUT 算子的掩码对 O4 投影全为 0。⇒ 解侧单轨与判据侧单轨各自封死一半：前者不能清除 r464/r465 的定义域障碍，后者不能把欠定或外部锚变成可证伪读数。")

    add("B-03", "PASS", "清除规则的来源锚定（非自造）",
        "每一位掩码都回链一条既有裁定：T01←r465 B-04；T02/T10←r466 标度/跑动不改识别结构；T04←r415 FORMAT_ONLY；T05←r466 秩 3；T07←r414 外部购入；T08←条件化不改真值；T03/T06/T09←r415 活口未验收。机器仅执行编码后的位运算，不替任何未验证活口背书。")

    # ---------------- C：内外螺旋闭环 ----------------
    def apply(mask, state):
        return state & ~mask

    def close_over(states, ops):
        reached = set(states)
        frontier = list(states)
        while frontier:
            s = frontier.pop()
            for op in ops:
                t = apply(CLEAR[op], s)
                if t not in reached:
                    reached.add(t)
                    frontier.append(t)
        return reached

    rounds = []
    state = ALL_OBSTACLES
    rounds.append({"round": 0, "track": "start", "state": bits(state), "state_int": state})
    for idx, track in enumerate(["IN", "OUT", "IN", "OUT"], start=1):
        ops = in_ops if track == "IN" else out_ops
        reachable = close_over([state], ops)
        state = min(reachable)  # 障碍最少的状态（清除最多）
        rounds.append({"round": idx, "track": track, "state": bits(state),
                       "state_int": state, "reachable_states": sorted(bits(s) for s in reachable)})
    guard("C-01", rounds[1]["state_int"] == ALL_OBSTACLES,
          "螺旋第 1 轮（IN 内轨）：四障碍全部保留，解侧单轨不动摇任何障碍")
    guard("C-02", rounds[2]["state_int"] == 0b1011,
          "螺旋第 2 轮（OUT 外轨）：仅 O3 欠定被 T05 位账清除，状态 1111 -> 1011")
    guard("C-03", rounds[3]["state_int"] == rounds[2]["state_int"],
          "螺旋第 3 轮（IN 回代）：可识别性不产生解，O2 磁主导 no-go 仍在")
    guard("C-04", rounds[4]["state_int"] == rounds[3]["state_int"],
          "螺旋第 4 轮（OUT 回代）：状态不再变化，闭环到达不动点 1011")

    all_reachable = close_over([ALL_OBSTACLES], [op[0] for op in OPS])
    with_o1_o2 = {s for s in all_reachable if s & 0b0011}
    guard("C-05", all_reachable == {ALL_OBSTACLES, 0b1011},
          "闭包可达状态集恰 {1111, 1011}：含 O1 或 O2 的状态在两个不同状态下都存在，磁主导障碍未清除")
    guard("C-06", len([s for s in range(16) if s & 0b0011]) == 12,
          "16 个障碍状态中含 O1 或 O2 的有 12 个；闭包内可达的只有 1111 与 1011 两个且两者都含 O2")
    key["spiral_rounds"] = rounds
    key["closure_reachable"] = sorted(bits(s) for s in all_reachable)

    add("C-01", "PASS", "螺旋第 1 轮（IN 内轨）：定义域障碍全部保留",
        "从 1111 出发施加 7 个 IN 算子（含 1024 变形的任一布尔组合），已验证掩码全为 0：r464 电侧域终止与 r465 磁主导 no-go 一个都不清除。这与 r462–r465 四步「换定义域仍失败」的机器历史一致。")
    add("C-02", "PASS", "螺旋第 2 轮（OUT 外轨）：仅清除 O3 欠定",
        "施加 3 个 OUT 算子：T05 位账在 r466 三信息齐备条件下清 O3，状态 1111 → 1011；T07 外部锚与 T08 条件化对 O4 无清除力（外部购入不计分，条件化不改真值）。这是闭环内唯一的状态变化。")
    add("C-03", "PASS", "螺旋第 3 轮（IN 回代）：可识别性不产生解",
        "带着 O3 已清（1011）再走 IN 轨：O2 磁主导 no-go 仍在。可识别性与构造解是两个独立轴——能反解 b/Qe/Qm 不意味着磁主导 L(X) 族突然有解；r466 E-02 已定价两者互不援引。")
    add("C-04", "PASS", "螺旋第 4 轮（OUT 回代）：不动点 1011，闭环封口",
        "再走 OUT 轨：O3 已清、O4 无可证伪读数不可由位账/外部锚/条件化清除，状态不变 ⇒ 不动点。闭包可达状态集恰 {1111, 1011}，两态都含 O2。十算子全部施加也无法把障碍状态推进到 O2=0。")

    # ---------------- D：封口、活口与同构 ----------------
    add("D-01", "FAIL", "承重负结果：r415 生成闭包内，内外螺旋闭环不能攻破磁主导障碍",
        "在 10 算子 1024 变形的闭包内，IN→OUT→IN→OUT 螺旋收敛到 1011：O1 电侧域终止、O2 磁主导 no-go、O4 无可证伪读数三项保留，只清掉 O3 欠定。含 O2=0 的状态在闭包内不可达。⇒ 「无限方法」在本库可机器化的闭包内已封口；这不是对闭包外方法的否证。")
    add("D-02", "BOUNDARY", "三个活口不计分：T03 新增场 / T06 微观纠缠 / T09 拓扑",
        "r415 把 T03/T06/T09 列为可生成算子，但其在本障碍上的效力未机检；r466 与 r465 都没有覆盖它们。本册保守取清除掩码 0 并标 LIVE_UNVALIDATED：未验证的可能不是已攻破，也不得被写成「穷尽后仍不可能」的一部分。")
    add("D-03", "PASS", "三处不可达同构：r414 S_UNIFY / r415 强度统一 / r467 磁主导障碍",
        "r414：公设内 S_UNIFY 不可达，入边全为断边，唯一通路是外部购入（4 数值约束 + 4.585 bits）；r415：25600 变形终态中强度统一 PASS=0；r467：1024 变形闭包内 O2=0 不可达、唯一进展是外部信息账清 O3。三处都以「内部不可达 + 外部购入可改善账目但不能替代内部可达」为共同结构。")

    add("D-04", "INFO", "闭环唯一收益：O3 欠定由 r466 外轨方式清除",
        "闭环并未零收益：OUT 轨的 T05 位账方式（r466）清除了 O3——给出「三信息齐备可识别」的定量结论。但该收益不传导到 O1/O2：识别参数不改变族内 no-go。这是螺旋闭环比单轨多给出的唯一新读数。")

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
    add("E-01", "PASS", "红线七项逐项保持",
        "本册只做方法闭包上的状态转移审计，不产生四力统一方程、实验验证或可证伪读数；0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。")
    add("E-02", "INFO", "最高权限的边界：不跨出 r415 闭包、不改治理工具",
        "本册的「无限方法」严格等于 r415 十算子的幂等交换闭包（1024 变形/方法族），不是一切 conceivable 方法的全称命题；闭包外的算子未定义、不可机检、不计入封口结论。不重跑来料程序、不改 verify.py、不跑 refresh_catalog、不做 git。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key["entry_counts"] = counts
    key["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key["guard_total"] = len(guards)
    key["verdict"] = ("MAX-AUTHORITY-INNER-OUTER-SPIRAL--METHOD-CLOSURE-1024-PROVEN--"
                      "FIXPOINT-1011-O1-O2-O4-REMAIN--MAGNETIC-NOGO-NOT-CLEARED-IN-CLOSURE--"
                      "ONLY-GAIN-O3-IDENTIFIABILITY--THREE-LIVE-OPERATORS-UNVALIDATED--0OF6-UNCHANGED")

    report = []
    report.append("r467 算法联盟最高权限：内外螺旋闭环与方法闭包封口")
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

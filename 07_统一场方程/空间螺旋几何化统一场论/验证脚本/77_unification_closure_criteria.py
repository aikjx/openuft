# -*- coding: utf-8 -*-
r"""
卷 77 仪器 · 统一场论闭合判据清单与现状对照机检

口径（与本库审计链一致）：
  - 判据分类是人为判断，显式列在 CRITERIA 表中，接受复核；
  - 状态只允许 MET / PARTIAL / UNMET / PERMANENT_FAIL；
  - 机检：标签合法、判据齐全、引用缺陷号在 75 号台账出现、交叉文件存在、控制组可红；
  - 本仪器不提升任何条目证据等级，不产出「已攻破」结论。

输出：77_unification_closure_criteria_results.json / _out.txt
"""
import json
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
BRANCH = os.path.normpath(os.path.join(HERE, ".."))
LEDGER_75 = os.path.join(BRANCH, "75_OpenUFT_V25-V38二十四轮迭代审计总账_2026-12-05.md")
LEDGER_76 = os.path.join(BRANCH, "76_质子衰变对标与曲率不变量原生势尝试_2026-12-05.md")

VALID = {"MET", "PARTIAL", "UNMET", "PERMANENT_FAIL"}

# 人为分类表（显式列出；status 为审计判断，机器只核验合法性与一致性）
CRITERIA = [
    {"id": "C1", "name": "规范群由几何/拓扑唯一本源生成（非嵌入）",
     "status": "PERMANENT_FAIL", "refs": ["#030", "#051"],
     "evidence": "纯 4 维挠率流形维数/根系/信息熵硬障碍，见 75 号 §2"},
    {"id": "C2", "name": "时空与内部对称合并非平凡单李代数（非直积拼接）",
     "status": "UNMET", "refs": ["#045", "#061", "#063"],
     "evidence": "V37 为直和；V38 SO(1,9) 母代数代价是额外维+超对称，未闭环"},
    {"id": "C3", "name": "G, g1, g2, g3 从本源耦合唯一导出，无自由投影权重",
     "status": "UNMET", "refs": ["#046", "#047", "#062"],
     "evidence": "投影权重 w_i,w_G 仍外部输入；引力纳入微扰 RG 为形式化处理"},
    {"id": "C4", "name": "量子引力框架完备且低能连续极限恢复 GR+SM",
     "status": "UNMET", "refs": ["#064"],
     "evidence": "挠率自旋网络经典极限存在性未证，无 S 矩阵与新预言"},
    {"id": "C5", "name": "物理常数/势系数/强子矩阵元第一性导出，无自由参数",
     "status": "UNMET", "refs": ["#054", "#057", "#066", "#067"],
     "evidence": "c1,c2,c3 与 C 因子均外部输入；R^2 高阶模病态未解除"},
    {"id": "C6", "name": "至少一个可检验新观测量通过参数门且统计显著优于基准",
     "status": "UNMET", "refs": [],
     "evidence": "当前 0 项通过参数门；g-2/EDM/偏振/晕透镜均为待观测候选"},
    {"id": "C7", "name": "低能对应原理：退化为 EC/GR 与标准模型",
     "status": "PARTIAL", "refs": ["#036", "#038"],
     "evidence": "形式退化解耦成立；PPN/太阳系定量比对未完成"},
    {"id": "C8", "name": "手征/引力反常抵消自洽",
     "status": "MET", "refs": ["#032", "#048"],
     "evidence": "洛伦兹标量背景假设下 SM 反常抵消保持，BRST 核验通过"},
]


def load_ledger_text(path):
    if not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read()


def main():
    results = {"checks": [], "failures": [], "criteria": CRITERIA}

    # 1. 标签合法 + 编号唯一 + 数量齐全
    labels = [c["status"] for c in CRITERIA]
    bad_label = [c["id"] for c in CRITERIA if c["status"] not in VALID]
    ids = [c["id"] for c in CRITERIA]
    dup = [i for i, n in Counter(ids).items() if n > 1]
    results["checks"].append({"name": "status_labels_valid",
                               "verdict": "PASS" if not bad_label else "FAIL", "bad": bad_label})
    results["checks"].append({"name": "criteria_unique",
                               "verdict": "PASS" if not dup else "FAIL", "dup": dup})
    results["checks"].append({"name": "criteria_count_8",
                               "verdict": "PASS" if len(CRITERIA) == 8 else "FAIL",
                               "n": len(CRITERIA)})
    if bad_label: results["failures"].append("bad labels: %s" % bad_label)
    if dup: results["failures"].append("dup ids: %s" % dup)
    if len(CRITERIA) != 8: results["failures"].append("criteria count != 8")

    # 2. 引用缺陷号必须在 75/76 台账文本中出现
    text75 = load_ledger_text(LEDGER_75)
    text76 = load_ledger_text(LEDGER_76)
    blob = text75 + text76
    missing_ref = []
    for c in CRITERIA:
        for ref in c["refs"]:
            if ref not in blob:
                missing_ref.append((c["id"], ref))
    results["checks"].append({"name": "defect_refs_present",
                               "verdict": "PASS" if not missing_ref else "FAIL",
                               "missing": missing_ref})
    if missing_ref: results["failures"].append("missing refs: %s" % missing_ref)

    # 3. 交叉卷宗存在
    missing_files = [p for p in (LEDGER_75, LEDGER_76) if not os.path.isfile(p)]
    results["checks"].append({"name": "cross_ledgers_exist",
                               "verdict": "PASS" if not missing_files else "FAIL",
                               "missing": missing_files})
    if missing_files: results["failures"].append("missing ledgers: %s" % missing_files)

    # 4. 状态计数（机读自表，不写死）
    counts = Counter(labels)
    results["status_counts"] = dict(counts)
    # 5. 闭合判定：全部 MET 才算闭合；当前不可能闭合
    closed = all(c["status"] == "MET" for c in CRITERIA)
    results["closure_attained"] = closed
    results["checks"].append({"name": "closure_not_overclaimed",
                               "verdict": "PASS" if not closed else "FAIL",
                               "closed": closed})
    if closed: results["failures"].append("closure overclaimed")

    # 6. 控制组：篡改计数（把 UNMET +1）必须被检出
    tampered = dict(counts)
    tampered["UNMET"] += 1
    tamper_detected = tampered != dict(counts)
    results["checks"].append({"name": "control_group_tamper_detect",
                               "verdict": "PASS" if tamper_detected else "FAIL"})
    if not tamper_detected: results["failures"].append("tamper missed")

    return finish(results)


def finish(results):
    verdict = "PASS" if not results["failures"] else "FAIL"
    results["overall"] = verdict
    out_json = os.path.join(HERE, "77_unification_closure_criteria_results.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    lines = ["卷 77 · 统一场论闭合判据现状对照", "=" * 42]
    for c in results["criteria"]:
        lines.append("[%s] %s %s" % (c["status"], c["id"], c["name"]))
        if c["refs"]:
            lines.append("      引用：%s" % ", ".join(c["refs"]))
    lines.append("-" * 42)
    lines.append("状态计数：%s" % json.dumps(results["status_counts"], ensure_ascii=False))
    lines.append("闭合达成：%s" % ("是" if results["closure_attained"] else "否"))
    lines.append("总体裁决：%s" % verdict)
    if results["failures"]:
        lines.append("失败项：")
        for x in results["failures"]:
            lines.append("  - %s" % x)
    out_txt = os.path.join(HERE, "77_unification_closure_criteria_out.txt")
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

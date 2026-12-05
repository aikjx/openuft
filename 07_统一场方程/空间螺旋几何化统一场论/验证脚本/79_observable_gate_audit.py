# -*- coding: utf-8 -*-
r"""
卷 79 仪器 · C6 可检验观测量台账与参数门审计

过门条件（三条同时满足）：
  G1 给出定量预言模板（振幅/能谱/截面/相位，非定性叙述）；
  G2 与基准模型（SM / ΛCDM）存在可统计判别的差异；
  G3 预言参数非人为微调，且通过既有实验上限。

候选观测量台账（人为分类显式列出；机器核验标签齐全、过门计数一致）。
输出：79_observable_gate_audit_results.json / _out.txt
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

OBSERVABLES = [
    {
        "id": "O1", "name": "引力波额外标量/矢量偏振",
        "bound": "LIGO/Virgo/KAGRA 双致密并合事件未见 +/× 之外偏振证据",
        "framework_status": "仅有混合偏振模板形式，无定量振幅/相位预测（#039）",
        "g1": False, "g2": False, "g3": False,
        "verdict": "FAIL",
    },
    {
        "id": "O2", "name": "缪子 g-2 挠率圈修正",
        "bound": "FNAL/BNL 联合 a_mu 反常已测，标准模型预测存在张力",
        "framework_status": "修正 Δa_mu 依赖输入 λ_T，未给出独立第一性预言",
        "g1": False, "g2": False, "g3": False,
        "verdict": "FAIL",
    },
    {
        "id": "O3", "name": "电子电偶极矩 EDM",
        "bound": "d_e 上限 ~1e-29 e·cm 量级（ACME 等）",
        "framework_status": "挠率 CP 破坏耦合未定量，无 EDM 数值模板",
        "g1": False, "g2": False, "g3": False,
        "verdict": "FAIL",
    },
    {
        "id": "O4", "name": "挠率晕弱透镜 / 星系旋转曲线",
        "bound": "SPARC 旋转曲线、KiDS/DES 弱剪切统计约束",
        "framework_status": "贝叶斯证据未优于 NFW/ΛCDM；指数衰减与 Mpc 尺度存在矛盾（#037/#040/#022）",
        "g1": False, "g2": False, "g3": False,
        "verdict": "FAIL",
    },
    {
        "id": "O5", "name": "质子衰变 p→e+π0",
        "bound": "Super-K 下限 τ_p>2.4e34 yr",
        "framework_status": "低标度 SU5 型已被排除（76 号）；高标度分支无独立衰变预言",
        "g1": False, "g2": False, "g3": False,
        "verdict": "FAIL",
    },
]

VALID = {"PASS", "FAIL"}


def main():
    results = {"checks": [], "failures": [], "observables": OBSERVABLES}

    # 1. 标签合法 + 编号唯一
    bad = [o["id"] for o in OBSERVABLES if o["verdict"] not in VALID]
    ids = [o["id"] for o in OBSERVABLES]
    dup = [i for i, n in __import__("collections").Counter(ids).items() if n > 1]
    results["checks"].append({"name": "labels_valid", "verdict": "PASS" if not bad else "FAIL", "bad": bad})
    results["checks"].append({"name": "ids_unique", "verdict": "PASS" if not dup else "FAIL", "dup": dup})
    if bad: results["failures"].append("bad labels: %s" % bad)
    if dup: results["failures"].append("dup: %s" % dup)

    # 2. 过门计数：G1&G2&G3 全真才算 PASS；机读布尔，不写死 verdict
    passed = []
    for o in OBSERVABLES:
        gate_pass = o["g1"] and o["g2"] and o["g3"]
        consistent = (o["verdict"] == "PASS") == gate_pass
        if not consistent:
            results["failures"].append("verdict 与闸门不一致: %s" % o["id"])
        if gate_pass:
            passed.append(o["id"])
    results["passed_gate"] = passed
    results["checks"].append({"name": "gate_verdict_consistent",
                              "verdict": "PASS" if not any("不一致" in f for f in results["failures"]) else "FAIL"})

    # 3. 过门数量必须为 0（当前无通过参数门的新预言）
    results["checks"].append({"name": "zero_passed_prediction",
                              "verdict": "PASS" if len(passed) == 0 else "FAIL",
                              "n_passed": len(passed)})
    if len(passed) != 0:
        results["failures"].append("存在误记为过门的预言: %s" % passed)

    # 4. 控制组：把 O1 三个闸门全篡改为 True，闸门一致性必须抓到
    tampered = dict(OBSERVABLES[0])
    tampered["g1"] = tampered["g2"] = tampered["g3"] = True
    tamper_gate = tampered["g1"] and tampered["g2"] and tampered["g3"]
    tamper_detected = (tampered["verdict"] == "PASS") != tamper_gate
    results["checks"].append({"name": "control_group_tamper_detect",
                              "verdict": "PASS" if tamper_detected else "FAIL"})
    if not tamper_detected:
        results["failures"].append("控制组未抓到篡改")

    return finish(results)


def finish(results):
    verdict = "PASS" if not results["failures"] else "FAIL"
    results["overall"] = verdict
    out_json = os.path.join(HERE, "79_observable_gate_audit_results.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    lines = ["卷 79 · 可检验观测量参数门台账", "=" * 42]
    for o in results["observables"]:
        lines.append("[%s] %s %s" % (o["verdict"], o["id"], o["name"]))
        lines.append("      现状：%s" % o["framework_status"])
    lines.append("-" * 42)
    lines.append("过门预言数：%d" % len(results["passed_gate"]))
    for c in results["checks"]:
        lines.append("[%s] %s" % (c["verdict"], c["name"]))
    lines.append("总体裁决：%s" % verdict)
    if results["failures"]:
        lines.append("失败项：")
        for x in results["failures"]:
            lines.append("  - %s" % x)
    out_txt = os.path.join(HERE, "79_observable_gate_audit_out.txt")
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

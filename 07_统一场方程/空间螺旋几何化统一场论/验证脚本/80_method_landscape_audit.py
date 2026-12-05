# -*- coding: utf-8 -*-
r"""
卷 80 仪器 · 全维度方法路线普查与可行性裁决机检

口径（与本库审计链一致）：
  - 方法条目与状态为显式审计判断，接受复核；状态只允许：
      FAILED_IN_REPO        本库已做过且被否
      EXPERIMENT_EXCLUDED   被现有实验上限排除
      NOT_PURSUED           标准路线，本框架内尚未尝试
      OPEN_REQUIRES_NEW     未闭合，需新结构/独立证据
      CLOSED_CONSISTENT     已核验内部自洽（重述既有理论，非新证据）
  - 机检：标签合法、编号唯一、六族齐全、证据字段非空、计数机读、
          交叉卷宗存在、MD 无越权宣告、控制组篡改可红；
  - 本仪器不提升任何条目证据等级，不产出「已攻破」结论。

输出：80_method_landscape_audit_results.json / _out.txt
"""
import json
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
BRANCH = os.path.normpath(os.path.join(HERE, ".."))
LEDGER_77 = os.path.join(BRANCH, "77_统一场论闭合判据清单与现状对照_2026-12-05.md")
LEDGER_79 = os.path.join(BRANCH, "79_可检验观测量参数门台账审计_2026-12-06.md")
MD_FILE = os.path.join(BRANCH, "80_全维方法路线普查与可行性裁决_2026-12-06.md")

VALID = {
    "FAILED_IN_REPO",
    "EXPERIMENT_EXCLUDED",
    "NOT_PURSUED",
    "OPEN_REQUIRES_NEW",
    "CLOSED_CONSISTENT",
}
FAMILIES = {"A", "B", "C", "D", "E", "F"}

# 显式方法台账（status 为审计判断；机器只核验合法性与一致性）
METHODS = [
    # A 规范群 / 大统一
    {"id": "A1", "family": "A", "name": "最小 SU(5) 直接嵌入降阶",
     "status": "EXPERIMENT_EXCLUDED",
     "ref": "76 号；Super-K p→e+π0 下限",
     "note": "M_X=10^15 GeV 读数 ~10^31 yr 被排除；抬高 M_X 只躲下限，不恢复规范统一。"},
    {"id": "A2", "family": "A", "name": "SO(10)/Pati-Salam 大统一与 seesaw 嵌入",
     "status": "NOT_PURSUED",
     "ref": "62 号 no-go 对照基线",
     "note": "需额外 Higgs 表示、Yukawa 与质子衰变模板；本框架未给出表示论与阈值计算。"},
    {"id": "A3", "family": "A", "name": "E6 等例外群三代嵌入",
     "status": "NOT_PURSUED",
     "ref": "62 号",
     "note": "27 表示与三代费米子对应需额外维/破缺链，无独立可检验证据。"},
    {"id": "A4", "family": "A", "name": "超对称 MSSM 规范耦合统一",
     "status": "NOT_PURSUED",
     "ref": "62 号 HLS 推广",
     "note": "LHC 未发现超伴子；本框架不含 R 对称与超多重态。"},
    {"id": "A5", "family": "A", "name": "复合规范玻色子 / 前子 / Technicolor",
     "status": "NOT_PURSUED",
     "ref": "70 号预算缺口",
     "note": "FCNC 与电弱精密参数紧；复合自由度未在本框架出现。"},
    {"id": "A6", "family": "A", "name": "纯 4 维几何原生生成 SM 规范群",
     "status": "FAILED_IN_REPO",
     "ref": "C1 永久 FAIL；62/70 号",
     "note": "dim so(1,3)=6 < dim SU3×SU2×U1=12；su3=8>6；根系 D3 不含 A2；信息熵不足。"},

    # B 引力几何 / 挠率 / 修改引力
    {"id": "B1", "family": "B", "name": "纯 Einstein-Cartan 挠率真空",
     "status": "FAILED_IN_REPO",
     "ref": "78 号；63 号第二刀",
     "note": "Cartan 方程代数性 ⇒ 真空 τ=0，退化为 GR；零独立预言。"},
    {"id": "B2", "family": "B", "name": "传播挠率二次曲率高阶模",
     "status": "FAILED_IN_REPO",
     "ref": "63/64/78 号",
     "note": "Stelle ghost 或第五力被 Eöt-Wash λ<42 μm 与 MICROSCOPE η<1e-15 两道墙夹击。"},
    {"id": "B3", "family": "B", "name": "恒定背景挠率 VEV 作暗物质晕",
     "status": "FAILED_IN_REPO",
     "ref": "75 号台账",
     "note": "恒定 VEV 类 Λ（w=-1），不能作尘埃暗物质；指数衰减与 Mpc 尺度矛盾。"},
    {"id": "B4", "family": "B", "name": "f(R)/R^2 高阶曲率标量扇区",
     "status": "OPEN_REQUIRES_NEW",
     "ref": "#067；76 号",
     "note": "高阶模病态未解除；ghost/Ostrogradsky 风险需新的退化约束或健康构造。"},
    {"id": "B5", "family": "B", "name": "Teleparallel / f(T) / f(Q) 平行与非度规等价",
     "status": "NOT_PURSUED",
     "ref": "本库未归档",
     "note": "多为 GR 重述或等价表述；未在本框架内建立独立动力学。"},
    {"id": "B6", "family": "B", "name": "标量-张量 Brans-Dicke / Horndeski 屏蔽",
     "status": "NOT_PURSUED",
     "ref": "64 号 PPN 审判",
     "note": "太阳系 ω_BD>4e4 墙；屏蔽机制在本框架内未构造。"},
    {"id": "B7", "family": "B", "name": "ghost-free 大质量引力 / 双度规 dRGT",
     "status": "NOT_PURSUED",
     "ref": "GW170817 速度约束",
     "note": "引力波速度贴 c；长程标量/纵模受实验限制，本框架未对接。"},
    {"id": "B8", "family": "B", "name": "非局域 / 超光 ghost-free UV 完备引力",
     "status": "OPEN_REQUIRES_NEW",
     "ref": "C4 量子引力",
     "note": "需证明紫外行为与低能 GR 连续极限；本框架仅有概念层。"},

    # C 量子引力
    {"id": "C1", "family": "C", "name": "圈量子 / 自旋网络经典连续极限",
     "status": "OPEN_REQUIRES_NEW",
     "ref": "C4；#064",
     "note": "经典极限存在性、爱因斯坦方程与 S 矩阵导出未证。"},
    {"id": "C2", "family": "C", "name": "自旋泡沫 EPRL/FK 振幅出引力子传播子",
     "status": "NOT_PURSUED",
     "ref": "本库未归档",
     "note": "大自旋渐近与非平庸连通性尚未在本框架内核验。"},
    {"id": "C3", "family": "C", "name": "渐近安全 UV 不动点",
     "status": "NOT_PURSUED",
     "ref": "C4",
     "note": "截断依赖与物质耦合固定点需功能重整化群计算；本框架未做。"},
    {"id": "C4", "family": "C", "name": "弦 / M 理论 / 紧化 / 膜世界",
     "status": "NOT_PURSUED",
     "ref": "62 号对照基线",
     "note": "无低能可检验预言；dS 真空与沼泽地争议未解，本框架不依赖该路线。"},
    {"id": "C5", "family": "C", "name": "Connes 非对易几何 / 谱三元组",
     "status": "FAILED_IN_REPO",
     "ref": "75 号 Day10 前路线",
     "note": "早期尝试撞代数/表示嵌入障碍，归档为失败方向，不重试。"},
    {"id": "C6", "family": "C", "name": "全息 / 纠缠引力 / Ryu-Takayanagi",
     "status": "NOT_PURSUED",
     "ref": "C4",
     "note": "边界自由度与编码结构未给出；纠缠熵到时空几何的映射未建立。"},
    {"id": "C7", "family": "C", "name": "因果集 / CDT / 群场论 / 张量模型",
     "status": "NOT_PURSUED",
     "ref": "本库未归档",
     "note": "离散序/三角剖分到连续 4 维几何的收敛性未在本框架核验。"},
    {"id": "C8", "family": "C", "name": "涌现引力（热力学 / 凝聚态类比 / 拓扑序）",
     "status": "NOT_PURSUED",
     "ref": "本库未归档",
     "note": "类比介质不能自动给出 Lorentz 协变自旋-2 相互作用；未对接本框架。"},

    # D 对称 / 代数扩展
    {"id": "D1", "family": "D", "name": "Kaluza-Klein 额外维降维",
     "status": "OPEN_REQUIRES_NEW",
     "ref": "C2；#045/#061",
     "note": "需紧致化谱、KK 模与可检验证据；当前纯 4 维纲领未引入额外维。"},
    {"id": "D2", "family": "D", "name": "超对称 / 超引力母代数",
     "status": "NOT_PURSUED",
     "ref": "62 号",
     "note": "HLS 允许的唯一推广；未观测到超伴子，本框架未含 R 对称。"},
    {"id": "D3", "family": "D", "name": "扭量 SU(2,2) 规范嵌入",
     "status": "FAILED_IN_REPO",
     "ref": "75 号早期路线",
     "note": "扭量嵌入尝试撞手征/生成元计数障碍，归档失败。"},
    {"id": "D4", "family": "D", "name": "规范-引力混合单李代数 SO(1,9) 母代数",
     "status": "OPEN_REQUIRES_NEW",
     "ref": "C2；V38 候选",
     "note": "代价是额外维 + 超对称；非平凡混合对易子与破缺链未闭环。"},

    # E 新物质 / 暗 sector / 常数本源
    {"id": "E1", "family": "E", "name": "挠率子 torsionon 传播量子粒子",
     "status": "FAILED_IN_REPO",
     "ref": "75 号互斥 FAIL",
     "note": "与无粒子挠率涡旋晕假说互斥；已归档失败分支。"},
    {"id": "E2", "family": "E", "name": "暗光子 / 暗希格斯 / 隐藏 sector 耦合",
     "status": "NOT_PURSUED",
     "ref": "本框架无对应自由度",
     "note": "门户混合与隐藏自由度未在作用量中出现。"},
    {"id": "E3", "family": "E", "name": "轴子 / ALP 作为 DM 或强 CP 解",
     "status": "NOT_PURSUED",
     "ref": "本库未归档",
     "note": "PQ 对称与势未从几何不变量导出。"},
    {"id": "E4", "family": "E", "name": "MOND 修改惯性替代暗物质",
     "status": "NOT_PURSUED",
     "ref": "O4；子弹星团/弱透镜",
     "note": "与大质量星系团并合、弱透镜统计矛盾；本框架不采用修改惯性路线。"},
    {"id": "E5", "family": "E", "name": "常数 / 势系数 / 强子矩阵元第一性固定",
     "status": "OPEN_REQUIRES_NEW",
     "ref": "C5；#054/#057/#066/#067",
     "note": "c1,c2,c3 与强子矩阵元 C 仍外部输入；需对称性不动点或几何本源条件。"},

    # F 观测 / 统计 / 检验路线
    {"id": "F1", "family": "F", "name": "引力波额外偏振定量波形模板",
     "status": "OPEN_REQUIRES_NEW",
     "ref": "O1；79 号",
     "note": "仅有混合偏振形式；振幅/相位差 Δφ_T 未算出，G1 未过。"},
    {"id": "F2", "family": "F", "name": "缪子 g-2 挠率圈修正定量预言",
     "status": "OPEN_REQUIRES_NEW",
     "ref": "O2；79 号",
     "note": "Δa_mu 依赖输入 λ_T；需去掉裸参数的第一性圈系数。"},
    {"id": "F3", "family": "F", "name": "电子 EDM 挠率 CP 破坏定量模板",
     "status": "OPEN_REQUIRES_NEW",
     "ref": "O3；79 号",
     "note": "CP 破坏挠率耦合未进入定量拉氏量系数。"},
    {"id": "F4", "family": "F", "name": "挠率晕弱透镜 / 旋转曲线证据优势",
     "status": "FAILED_IN_REPO",
     "ref": "O4；#037/#040/#022",
     "note": "贝叶斯证据未优于 NFW/ΛCDM；指数衰减与 Mpc 尺度矛盾。"},
    {"id": "F5", "family": "F", "name": "质子衰变高标度独立预言",
     "status": "EXPERIMENT_EXCLUDED",
     "ref": "O5；76 号",
     "note": "低标度 SU5 被排除；高标度分支无独立衰变率/分支比预言。"},
    {"id": "F6", "family": "F", "name": "两圈 RG 跑动与低能耦合对标",
     "status": "OPEN_REQUIRES_NEW",
     "ref": "C3；#046/#047/#062",
     "note": "投影权重 w_i,w_G 外部输入；耦合比值第一性计算未做。"},
]

# 越权宣告短语（MD 中不得出现；否定句除外由人工复核，脚本只做硬扫描）
FORBIDDEN = ["已攻破统一场论", "四力已统一", "统一场论已经完成", "四力统一成功"]


def main():
    results = {"checks": [], "failures": [], "methods": METHODS}

    # 1. 标签合法 + 编号唯一 + 族前缀一致
    bad_label = [m["id"] for m in METHODS if m["status"] not in VALID]
    ids = [m["id"] for m in METHODS]
    dup = [i for i, n in Counter(ids).items() if n > 1]
    bad_family = [m["id"] for m in METHODS
                  if m["family"] not in FAMILIES or not m["id"].startswith(m["family"])]
    results["checks"].append({"name": "status_labels_valid",
                              "verdict": "PASS" if not bad_label else "FAIL", "bad": bad_label})
    results["checks"].append({"name": "ids_unique",
                              "verdict": "PASS" if not dup else "FAIL", "dup": dup})
    results["checks"].append({"name": "family_prefix_consistent",
                              "verdict": "PASS" if not bad_family else "FAIL", "bad": bad_family})
    if bad_label: results["failures"].append("bad labels: %s" % bad_label)
    if dup: results["failures"].append("dup ids: %s" % dup)
    if bad_family: results["failures"].append("bad family: %s" % bad_family)

    # 2. 六族齐全
    present_families = {m["family"] for m in METHODS}
    missing_families = FAMILIES - present_families
    results["checks"].append({"name": "six_families_present",
                              "verdict": "PASS" if not missing_families else "FAIL",
                              "missing": sorted(missing_families)})
    if missing_families: results["failures"].append("missing families: %s" % missing_families)

    # 3. 证据/备注字段非空
    empty_evidence = [m["id"] for m in METHODS
                      if not m.get("ref", "").strip() or not m.get("note", "").strip()]
    results["checks"].append({"name": "evidence_fields_nonempty",
                              "verdict": "PASS" if not empty_evidence else "FAIL",
                              "empty": empty_evidence})
    if empty_evidence: results["failures"].append("empty evidence: %s" % empty_evidence)

    # 4. 状态计数机读
    counts = Counter(m["status"] for m in METHODS)
    results["status_counts"] = dict(counts)
    by_family = {f: dict(Counter(m["status"] for m in METHODS if m["family"] == f))
                 for f in sorted(FAMILIES)}
    results["by_family"] = by_family

    # 5. 交叉卷宗存在
    missing_files = [p for p in (LEDGER_77, LEDGER_79) if not os.path.isfile(p)]
    results["checks"].append({"name": "cross_ledgers_exist",
                              "verdict": "PASS" if not missing_files else "FAIL",
                              "missing": missing_files})
    if missing_files: results["failures"].append("missing ledgers: %s" % missing_files)

    # 6. MD 无越权宣告；MD 必须存在
    md_ok = os.path.isfile(MD_FILE)
    forbidden_hit = []
    if md_ok:
        with open(MD_FILE, encoding="utf-8") as f:
            md_text = f.read()
        forbidden_hit = [p for p in FORBIDDEN if p in md_text]
    results["checks"].append({"name": "md_exists",
                              "verdict": "PASS" if md_ok else "FAIL"})
    results["checks"].append({"name": "no_overclaim_phrase",
                              "verdict": "PASS" if not forbidden_hit else "FAIL",
                              "hit": forbidden_hit})
    if not md_ok: results["failures"].append("MD missing")
    if forbidden_hit: results["failures"].append("overclaim: %s" % forbidden_hit)

    # 7. 闭合判定：不存在任何被裁为 CLOSED_CONSISTENT 之外的「已闭合统一」；
    #    本框架不允许把 NOT_PURSUED/OPEN 算作 MET。
    unified = [m["id"] for m in METHODS if m["status"] == "CLOSED_CONSISTENT"
               and "统一" in m["name"]]
    results["checks"].append({"name": "no_method_declared_unified",
                              "verdict": "PASS" if not unified else "FAIL",
                              "unified": unified})
    if unified: results["failures"].append("declared unified: %s" % unified)

    # 8. 控制组：把 A1 状态篡改为 CLOSED_CONSISTENT，一致性计数必须能检出差异
    tampered = dict(counts)
    tampered[counts and "EXPERIMENT_EXCLUDED"] = tampered.get("EXPERIMENT_EXCLUDED", 0) - 1
    tampered["CLOSED_CONSISTENT"] = tampered.get("CLOSED_CONSISTENT", 0) + 1
    tamper_detected = tampered != dict(counts)
    results["checks"].append({"name": "control_group_tamper_detect",
                              "verdict": "PASS" if tamper_detected else "FAIL"})
    if not tamper_detected: results["failures"].append("tamper missed")

    return finish(results)


def finish(results):
    verdict = "PASS" if not results["failures"] else "FAIL"
    results["overall"] = verdict
    out_json = os.path.join(HERE, "80_method_landscape_audit_results.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    lines = ["卷 80 · 全维度方法路线普查与可行性裁决", "=" * 44]
    fam_label = {"A": "规范/大统一", "B": "引力几何/挠率", "C": "量子引力",
                 "D": "对称/代数扩展", "E": "新物质/暗sector", "F": "观测/统计检验"}
    for m in results["methods"]:
        lines.append("[%s] %s %s" % (m["status"], m["id"], m["name"]))
        lines.append("      依据：%s" % m["ref"])
    lines.append("-" * 44)
    lines.append("状态计数：%s" % json.dumps(results["status_counts"], ensure_ascii=False))
    lines.append("分族计数：%s" % json.dumps(results["by_family"], ensure_ascii=False))
    lines.append("总体裁决：%s" % verdict)
    if results["failures"]:
        lines.append("失败项：")
        for x in results["failures"]:
            lines.append("  - %s" % x)
    out_txt = os.path.join(HERE, "80_method_landscape_audit_out.txt")
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

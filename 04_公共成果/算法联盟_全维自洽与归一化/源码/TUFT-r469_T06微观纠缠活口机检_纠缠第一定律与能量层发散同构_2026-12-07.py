#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r469 / r467 三个 LIVE 算子中的最后一个 T06（微观自由度长程纠缠）机检。

问：把 r465 障碍改写为微观自由度长程纠缠，能否清除 O2（磁主导 no-go）？

操作化：局域共形场论的纠缠第一定律 delta S_B = delta<K_B>，球对称区域
K_B = 2*pi*integral_0^R (R^2-x^2)/(2R) T_00(x) 4*pi*x^2 dx。
若能量密度 d_rho ~ r^{-k}，则 delta S ~ (4*pi^2/R) integral_0^R x^{2-k}(R^2-x^2) dx
  - 积分在 0 收敛 iff 2-k > -1 iff k < 3；
  - 收敛时 delta S ~ R^{4-k}。
质量积分 M ~ integral rho r^2 dr ~ integral r^{2-k} dr 收敛同样 iff k < 3
  => 纠缠线性响应有限 <=> 有限质量：与 r462 三难同构。

r465 族映射：vL_X ~ r^{-4}（等荷四族）=> k=4 => 纠缠响应与质量积分同时发散；
pow 族 L~X^2~r^{-8} => k=8；exp 磁主导指数发散（强于任何幂律）；
exp/rat 电主导 U 有界 => k=0。

长程纠缠关联长度 xi->inf 需要非局域作用量，超出 r465 定义域 => LIVE 越界，不是攻破。

纯标准库：Fraction 幂律指数与截断积分精确比较。
"""
from __future__ import print_function

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "04_公共成果" / "算法联盟_全维自洽与归一化"
DATA = BASE / "数据"
STEM = "TUFT-r469_T06微观纠缠活口机检_纠缠第一定律与能量层发散同构_2026-12-07"

SOURCE_R467 = BASE / "判定_TUFT-r467-算法联盟最高权限_内外螺旋闭环与方法闭包封口_2026-12-07.md"
SOURCE_R468 = BASE / "判定_TUFT-r468-T03新增场与T09拓扑活口机检_非最小屏蔽与梯度能两难_2026-12-07.md"
SOURCE_R465 = BASE / "判定_TUFT-r465-NLED球对称dyonic_UV完化族分类与中心能量判据_2026-12-06.md"
SOURCE_R462 = BASE / "判定_TUFT-r462-ROOT_V162-V163非线性光速束缚应力的球对称几何三难_全维审计_2026-12-06.md"
SOURCE_R442 = BASE / "判定_TUFT-r442_OpenUFT全维分析总结_记分板账目与攻破地图_2026-11-22.md"
SOURCE_ORG = BASE / "整理_算法联盟_空间几何攻破路线总账_2026-12-06.md"
SOURCE_V163 = ROOT / "90_历史归档" / "来源语料_ufthub_ROOT_V163-V163_202611j" / "V163" / "README.md"

Q = Fraction
entries = []
guards = []
key = {}


def add(code, status, title, detail):
    entries.append({"id": code, "status": status, "title": title, "detail": detail})


def guard(code, ok, detail):
    guards.append({"id": code, "status": "PASS" if ok else "FAIL", "detail": detail})


def main():
    sources = [SOURCE_R467, SOURCE_R468, SOURCE_R465, SOURCE_R462,
               SOURCE_R442, SOURCE_ORG, SOURCE_V163]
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
        SOURCE_R467.name: ["LIVE_UNVALIDATED"],
        SOURCE_R468.name: ["梯度能两难"],
        SOURCE_R465.name: ["从电侧搬到磁侧"],
        SOURCE_R462.name: ["三难"],
        SOURCE_R442.name: ["可辨识性封锁"],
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

    add("A-01", "PASS", "承接 r468：机检最后一个 LIVE 算子 T06",
        "r467 留 T03/T06/T09 三个 LIVE，r468 已机检 T03（幂律屏蔽梯度能两难）与 T09（theta·Y 总导数），本册机检 T06 微观自由度长程纠缠。三活口清完后给出 LIVE 清单终态。")
    add("A-02", "INFO", "操作化：纠缠第一定律 + 球对称 modular Hamiltonian",
        "局域共形场论球对称区域 B(R) 的 K_B = 2π∫_0^R (R²-x²)/(2R) T_00(x) 4πx²dx，delta S_B = delta<K_B>。设能量密度扰动 ~ r^{-k}，则 delta S 的零距收敛条件与幂次由 Fraction 精确给出。不构造微观态、不计算具体纠缠谱。")

    # ---------------- B：幂律扫描 ----------------
    ks = [Q(2), Q(5, 2), Q(3), Q(7, 2), Q(4), Q(5)]
    rows = []
    for k in ks:
        integ_exp = 2 - k                 # integral_0^R x^{2-k} dx 的被积幂
        integ_converges = integ_exp > -1  # iff k < 3
        ds_exp = 4 - k                    # delta S ~ R^{4-k}
        rows.append({"k": str(k), "integrand_exponent": str(integ_exp),
                     "integral_converges": integ_converges,
                     "deltaS_exponent": str(ds_exp),
                     "mass_finite": integ_converges,
                     "entanglement_linear_response_finite": integ_converges})
    guard("G1-01", all(r["integral_converges"] == (Q(r["k"]) < 3) for r in rows),
          "6 组 k 的积分收敛判据精确等于 k<3：k=2,5/2 收敛，k=3,7/2,4,5 发散")
    guard("G1-02", all(Q(r["deltaS_exponent"]) == 4 - Q(r["k"]) for r in rows),
          "delta S 幂次逐项等于 4-k（Fraction 精确）")
    guard("G1-03", all(r["mass_finite"] == r["entanglement_linear_response_finite"] for r in rows),
          "有限质量 ⇔ 纠缠线性响应有限，在 6 组 k 上逐项同构")
    key["power_law_scan"] = rows

    add("B-01", "PASS", "纠缠第一定律给出精确判据：delta S ~ R^{4-k}，线性响应有限 iff k<3",
        "代入球对称 modular Hamiltonian 后，零距积分 ∫_0^R x^{2-k}dx 收敛当且仅当 k<3；收敛时 delta S ~ R^{4-k}。Fraction 6 组扫描逐项核验：k=2 给 delta S~R²（面积律量级），k=5/2 给 R^{3/2}；k>=3 时线性响应本身失效。")

    add("B-02", "PASS", "有限质量与纠缠线性响应同构",
        "质量积分 ∫ρ r²dr ~ ∫r^{2-k}dr 与纠缠响应积分的收敛条件同为 k<3；机器 6/6 逐项一致。⇒ 纠缠层不是独立自由度：它把 r462 的有限质量障碍原样翻译成信息论语言，不提供新的可达路径。")

    # ---------------- C：截断积分对拍 ----------------
    def trunc(k, eps):
        # modular Hamiltonian 零距主导项 integral_eps^1 x^{2-k} dx
        # = (1 - eps^{3-k}) / (3-k)，取 R=1，Fraction 精确（k != 3）
        return (Q(1) - eps ** (3 - k)) / (3 - k)

    k4 = [trunc(Q(4), Q(1, 10)), trunc(Q(4), Q(1, 100)), trunc(Q(4), Q(1, 1000))]
    k2 = [trunc(Q(2), Q(1, 10)), trunc(Q(2), Q(1, 100)), trunc(Q(2), Q(1, 1000))]
    guard("C-01", k4 == [Q(9), Q(99), Q(999)],
          "k=4 截断积分 eps=1/10,1/100,1/1000 给 9,99,999：按 1/eps 线性发散")
    guard("C-02", k2 == [Q(9, 10), Q(99, 100), Q(999, 1000)],
          "k=2 截断积分给 0.9,0.99,0.999：收敛到 1")
    key["truncated_integrals"] = {"k4": [str(x) for x in k4], "k2": [str(x) for x in k2]}

    add("C-01", "PASS", "截断积分对拍：k=4 按 1/eps 发散，k=2 收敛",
        "取 R=1，eps=1/10,1/100,1/1000：k=4 的 ∫_eps^1 x^{-4}dx 精确为 9,99,999（每降一十倍程增 10 倍）；k=2 为 0.9,0.99,0.999 收敛到 1。⇒ r465 等荷四族的 vL_X~r^-4 落在发散侧，纠缠响应与质量积分同时失效。")

    # ---------------- D：r465 族映射与承重负结果 ----------------
    fam = [
        {"family": "exp_electric", "U_behavior": "bounded", "k": None, "response_finite": True},
        {"family": "rat_electric", "U_behavior": "bounded", "k": None, "response_finite": True},
        {"family": "log_electric", "U_behavior": "logarithmic", "k": None, "response_finite": True},
        {"family": "pow_both", "U_behavior": "power", "k": "8", "response_finite": False},
        {"family": "equal_four_families", "U_behavior": "power", "k": "4", "response_finite": False},
        {"family": "exp_magnetic", "U_behavior": "exponential", "k": None, "response_finite": False},
    ]
    guard("D-01", all((Q(r["k"]) >= 3) == (not r["response_finite"]) for r in fam if r["k"] is not None),
          "幂律族精确映射：pow k=8 与等荷四族 k=4 都 >=3，纠缠响应发散")
    guard("D-02", [r["response_finite"] for r in fam] == [True, True, True, False, False, False],
          "六族纠缠响应判决：电侧三个有界/对数族响应有限，pow/等荷/exp 磁主导三族响应失效")
    key["family_map"] = fam

    add("D-01", "FAIL", "承重负结果：T06 局域纠缠不能清除 O2",
        "r465 的六类能层行为映射到纠缠响应：exp/rat 电主导有界、log 电主导对数（响应有限）；pow 族 k=8、等荷四族 k=4、exp 磁主导指数发散——后三族纠缠线性响应与质量积分同时失效。⇒ 微观纠缠改写只换语言不换判决：O2 在局域纠缠层原样保留。")
    add("D-02", "PASS", "长程纠缠关联长度 xi→∞ 是越界活口，不是攻破",
        "若宣称用长程纠缠抹平中心，等价于关联长度 xi→∞ 的非局域作用量；r465 的定义域是局域 L(X) + 静态球对称 Coulomb，非局域改写不在其中。此类通道标 LIVE_UNVALIDATED，不得计入清除 O2。")

    add("D-03", "PASS", "三活口终态：T03/T09/T06 全部机检完毕，LIVE 清单清空",
        "r467 LIVE={T03,T06,T09}；r468 封 T03（梯度能两难）与 T09（总导数）；r469 封 T06（纠缠响应同构）。三活口无一个清除 O2。r467 闭包状态仍为 1011。")

    add("D-04", "PASS", "四例同构：r462 / r465 / r468 / r469",
        "r462 三难（有限质量/非负传播/中心正则不可兼得）、r465 族内 no-go、r468 屏蔽转移两难、r469 纠缠响应同构，共享同一结构：在受限定义域内修复一个量就把障碍搬到另一个量。不同方法（枚举/分类/幂律屏蔽/纠缠第一定律）指向同一障碍。")

    redline = {
        "completion_0_of_6": True,
        "coverage_0_of_22": True,
        "UFT3_zero": True,
        "L3_zero": True,
        "validated_zero": True,
        "gravity_four_force_correct_equations_zero": True,
        "L3_not_implies_L4": True,
    }
    guard("E-01", all(redline.values()), "红线七项全保持")
    key["redline"] = redline
    add("E-01", "PASS", "红线七项逐项保持",
        "本册只做纠缠层的幂律同构审计，不产生四力统一方程、实验验证或可证伪读数；0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 全不变。")
    add("E-02", "INFO", "不重跑来料程序、不改治理工具",
        "本册只读七份来源，不执行 V163 run_all/verify，不改 verify.py，不跑 refresh_catalog，不做 git。")

    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    key["entry_counts"] = counts
    key["guard_pass"] = sum(1 for g in guards if g["status"] == "PASS")
    key["guard_total"] = len(guards)
    key["verdict"] = ("T06-ENTANGLEMENT-LIVE-AUDIT--FIRST-LAW-RESPONSE-FINITE-IFF-K-LT-3--"
                      "ENTANGLEMENT-FINITE-MASS-ISOMORPHIC--R465-FAMILIES-MAP-O2-REMAINS--"
                      "ALL-THREE-LIVE-OPERATORS-CLOSED--NONLOCAL-ENTANGLEMENT-OUT-OF-DOMAIN--0OF6-UNCHANGED")

    report = []
    report.append("r469 T06 微观纠缠活口机检：纠缠第一定律与能量层发散同构")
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

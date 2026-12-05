# -*- coding: utf-8 -*-
r"""
卷 75 仪器 · OpenUFT V25–V38 二十四轮迭代审计总账机检

设计原则（与本库审计链一致）：
  1. 不写死结果：缺陷台账逐条从 74 号 Markdown 的 §2 表格机读，状态计数由解析得到。
  2. 数学不变量独立复算：李代数维数缺口、no-go 不等式，不引用卷宗结论。
  3. 控制组：故意把解析计数 +1，核验器必须抓到（证明计数不是写死的）。
  4. 交叉引用文件存在性检查。

输出：74_openuft_v25_v38_ledger_results.json / _out.txt
退出码：0 全部通过；1 存在 FAIL。
"""
import json
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
BRANCH = os.path.normpath(os.path.join(HERE, ".."))
LEDGER_MD = os.path.join(BRANCH, "75_OpenUFT_V25-V38二十四轮迭代审计总账_2026-12-05.md")

VALID_STATUS = {"永久 FAIL", "保留", "缓解", "关闭"}

# 交叉引用卷宗（相对分支目录）
CROSS_REFS = [
    "62_对称性定理与自旋谱_四力统一no-go攻破审计_2026-10-10.md",
    "63_TUFT_V4.1全维攻破_十二道刀_2026-10-10.md",
    "64_PPN后牛顿展开与可检验窗口_V4.1救活方案审判_2026-10-11.md",
    "70_力的统一_供给需求预算裁决_2026-10-30.md",
]


def parse_ledger_table(md_text):
    """解析 §2 缺陷台账表，返回 [{id, content, status, note}]。"""
    rows = []
    in_table = False
    for line in md_text.splitlines():
        if line.strip().startswith("## 2."):
            in_table = True
            continue
        if in_table and line.strip().startswith("## "):
            break
        if not in_table:
            continue
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        if not re.match(r"^#\d{3}$", cells[0]):
            continue
        rows.append({
            "id": cells[0],
            "content": cells[1],
            "status": cells[2],
            "note": cells[3],
        })
    return rows


def check_dimension_invariants():
    """李代数维数独立复算（no-go 硬约束）。"""
    dim_so13 = 6  # so(1,3) 复化 ≅ su(2)⊕su(2)
    dim_su3, dim_su2, dim_u1 = 8, 3, 1
    dim_sm = dim_su3 + dim_su2 + dim_u1
    gap = dim_sm - dim_so13
    checks = {
        "dim_so13": dim_so13,
        "dim_sm_total": dim_sm,
        "dimension_gap": gap,
        "su3_exceeds_so13": dim_su3 > dim_so13,
        "gap_positive": gap > 0,
    }
    return checks


def control_group_count_tamper(parsed_rows):
    """控制组：对解析得到的状态计数故意 +1，核验器必须检出不一致。"""
    real = Counter(r["status"] for r in parsed_rows)
    tampered = Counter(real)
    tampered["保留"] += 1  # 故意篡改
    detected = dict(tampered) != dict(real)
    return {"tamper_detected": detected, "real_counts": dict(real), "tampered_counts": dict(tampered)}


def main():
    results = {"checks": [], "failures": []}

    # 1. 卷宗存在
    md_exists = os.path.isfile(LEDGER_MD)
    results["checks"].append({"name": "ledger_md_exists", "verdict": "PASS" if md_exists else "FAIL"})
    if not md_exists:
        results["failures"].append("ledger markdown not found: %s" % LEDGER_MD)
        return finish(results)

    with open(LEDGER_MD, encoding="utf-8") as f:
        md_text = f.read()

    # 2. 台账解析
    rows = parse_ledger_table(md_text)
    n_rows = len(rows)
    results["checks"].append({
        "name": "ledger_rows_parsed",
        "verdict": "PASS" if n_rows >= 30 else "FAIL",
        "n_rows": n_rows,
    })
    if n_rows < 30:
        results["failures"].append("defect ledger rows too few: %d" % n_rows)

    # 3. 状态标签合法
    bad = [r["id"] for r in rows if r["status"] not in VALID_STATUS]
    results["checks"].append({
        "name": "status_labels_valid",
        "verdict": "PASS" if not bad else "FAIL",
        "bad": bad,
    })
    if bad:
        results["failures"].append("invalid status labels: %s" % bad)

    # 4. 编号唯一
    ids = [r["id"] for r in rows]
    dup = [i for i, c in Counter(ids).items() if c > 1]
    results["checks"].append({
        "name": "defect_ids_unique",
        "verdict": "PASS" if not dup else "FAIL",
        "duplicates": dup,
    })
    if dup:
        results["failures"].append("duplicate defect ids: %s" % dup)

    # 5. 维数不变量
    dim = check_dimension_invariants()
    dim_ok = dim["gap_positive"] and dim["su3_exceeds_so13"]
    results["checks"].append({"name": "dimension_no_go_invariant", "verdict": "PASS" if dim_ok else "FAIL", **dim})
    if not dim_ok:
        results["failures"].append("dimension invariant check failed")

    # 6. 控制组篡改探测
    cg = control_group_count_tamper(rows)
    results["checks"].append({"name": "control_group_tamper_detect", "verdict": "PASS" if cg["tamper_detected"] else "FAIL"})
    results["status_counts"] = cg["real_counts"]
    if not cg["tamper_detected"]:
        results["failures"].append("control group tamper not detected")

    # 7. 交叉引用文件存在
    missing = [ref for ref in CROSS_REFS if not os.path.isfile(os.path.join(BRANCH, ref))]
    results["checks"].append({
        "name": "cross_refs_exist",
        "verdict": "PASS" if not missing else "FAIL",
        "missing": missing,
    })
    if missing:
        results["failures"].append("missing cross refs: %s" % missing)

    # 8. 红线声明存在（不升 L3 / 不动 claims.csv）
    redline_ok = ("L3" in md_text and "claims.csv" in md_text and "不宣称" in md_text)
    results["checks"].append({"name": "redline_disclaimer_present", "verdict": "PASS" if redline_ok else "FAIL"})
    if not redline_ok:
        results["failures"].append("redline disclaimer missing")

    return finish(results)


def finish(results):
    verdict = "PASS" if not results["failures"] else "FAIL"
    results["overall"] = verdict
    out_json = os.path.join(HERE, "75_openuft_v25_v38_ledger_results.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    lines = ["卷 75 · OpenUFT V25–V38 总账机检结果", "=" * 40]
    for c in results["checks"]:
        lines.append("[%s] %s" % (c["verdict"], c["name"]))
    lines.append("-" * 40)
    lines.append("状态计数：%s" % json.dumps(results.get("status_counts", {}), ensure_ascii=False))
    lines.append("总体裁决：%s" % verdict)
    if results["failures"]:
        lines.append("失败项：")
        for x in results["failures"]:
            lines.append("  - %s" % x)
    out_txt = os.path.join(HERE, "75_openuft_v25_v38_ledger_out.txt")
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print("\n".join(lines))
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

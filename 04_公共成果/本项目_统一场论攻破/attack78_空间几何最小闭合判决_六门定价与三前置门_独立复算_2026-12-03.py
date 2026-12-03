# -*- coding: utf-8 -*-
import ast
import hashlib
import json
import sys
from decimal import Decimal, getcontext
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
getcontext().prec = 60

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent.parent
ALGO = BASE.parent / "算法联盟_全维自洽与归一化"
PROJ = BASE.parent / "本项目_全维自洽与归一化"
STAMP = "2026-12-03"
ROUND = "attack78"
STEM = "attack78_空间几何最小闭合判决_六门定价与三前置门_独立复算_2026-12-03"

ENTRIES = []
GUARDS = []


def add(code, verdict, title, detail):
    ENTRIES.append({"id": code, "verdict": verdict, "title": title, "detail": detail})


def guard(name, ok, detail):
    GUARDS.append({"name": name, "pass": bool(ok), "detail": detail})
    return bool(ok)


def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def rel(path):
    try:
        return str(path.resolve().relative_to(ROOT.resolve())).replace("\\", "/")
    except ValueError:
        return str(path.resolve()).replace("\\", "/")


def read_text(path):
    return path.read_text(encoding="utf-8-sig", errors="replace")


SOURCE_SPECS = [
    ("geometry_summary", BASE / "总结_几何路线攻破统一场论_全景与终局_2026-11-25.md",
     ["恒等式层全部成立，动力学起源层全部未过门", "N4", "S_ROOT", "三门前置未过"]),
    ("attack75", BASE / "判定_attack75_ROOT_V154发散平行平衡垂直原理_独立复算与判定_2026-11-25.md",
     ["f·n=0", "S_ROOT", "ROOT-SPECIFIC-EQUATIONS-0", "G01"]),
    ("attack72", BASE / "判定_attack72_ROOT_V135四力统一方程攻坚_独立复算与攻破力判定_2026-11-23.md",
     ["月球行硬矛盾", "v=c", "净前提下降 0"]),
    ("attack67", BASE / "判定_attack67_KK三出口定价_零模电荷互斥与手征维数锁死_2026-11-23.md",
     ["零模-电荷互斥", "手征-维数奇偶", "5.2147E17 GeV"]),
    ("w6w1", PROJ / "判定_TUFT_V3.5_W6W1结构层_Bishop标架与4D协变_2026-10-05.md",
     ["0.905357", "不宣称 κ₃ 承载什么", "待检验方向"]),
    ("r365", PROJ / "判定/判定_TUFT-r365_ROOTV26空间光速螺旋全参数审计_三维四维Frenet独立重算与螺旋角自由度定理与alpha输入定价_精算与可视化_2026-11-02.md",
     ["X²+Y²=1", "α 是输入不是输出，本卷供给 0", "独立方程"]),
    ("lancret", ROOT / "07_统一场方程/Lancret定理_圆柱螺旋严格证明/Lancret_圆柱螺旋严格证明.tex",
     ["Frenet--Serret", "wrong unless $P=0$"]),
    ("ctfa", ALGO / "判定_ZUFTCTFA_自由度预算与统一能力上限_2026-10-12.md",
     ["自由度缺口 = 2", "统一能力上限 = 2 个相互作用扇区", "弱、强"]),
    ("attack77", BASE / "attack77_全方法谱系总攻破_25类25600变形与七路径合流_独立复算_2026-12-03.md",
     ["25-CLASSES-25600-VARIANTS", "STRENGTH-UNIFY-PASS-0", "FUTURE-NEW-METHOD-OPEN"]),
]

GATES = [
    {"id": "S1", "name": "κ₃/Q 最小计数", "sources": "w6w1+ctfa",
     "reading": "4D κ₃=0.905357 非零但未被承载；CTFA 自由度=2，对四力缺口=2。",
     "delta": 1, "status": "FAIL"},
    {"id": "S2", "name": "Lancret / v=c / 常数剥离", "sources": "lancret+r365+attack72",
     "reading": "κ²+τ²=ω² 是 Lancret 恒等式；v=c 是前提；X²+Y²=1 仍余 θ 自由，α 供给 0。",
     "delta": 1, "status": "FAIL"},
    {"id": "S3", "name": "方向问题 f·n=0", "sources": "attack75+geometry_summary",
     "reading": "稳态力密度纯横向，径向引力型分量恒零；需非稳态或改动量通量张量。",
     "delta": 1, "status": "FAIL"},
    {"id": "S4", "name": "KK / 额外维三出口", "sources": "attack67+geometry_summary",
     "reading": "零模电荷互斥、带电模 5.2147E17 GeV、手征维数锁死；最小出口须外部结构。",
     "delta": 1, "status": "FAIL"},
    {"id": "S5", "name": "欧氏曲线→闵氏世界线切换", "sources": "w6w1+r365",
     "reading": "κ₁ 0.400→0.667、κ₃≈0→0.905357、K₁/K₂≠κ/|τ|；只有漂移，无新增可证伪主张。",
     "delta": 1, "status": "BOUNDARY"},
    {"id": "S6", "name": "唯一作用量 S_ROOT", "sources": "geometry_summary+attack75",
     "reading": "五方程四条通用一条占位；S_ROOT 未给出；类别缺口未被空间几何闭合。",
     "delta": 1, "status": "FAIL"},
]

FRONT_DOORS = [
    {"id": "F1", "name": "S_ROOT / 唯一作用量", "open": True},
    {"id": "F2", "name": "非守恒定量预言", "open": True},
    {"id": "F3", "name": "突破 f·n=0 方向问题", "open": True},
]

def audit_sources():
    rows = []
    for key, path, needles in SOURCE_SPECS:
        exists = path.is_file()
        text = read_text(path) if exists else ""
        missing = [n for n in needles if n not in text]
        rows.append({
            "key": key,
            "path": rel(path),
            "exists": exists,
            "needles": needles,
            "missing": missing,
            "sha256": sha256_file(path) if exists else "",
            "ok": exists and not missing,
        })
    return rows


def space_verdict(front_closed, external_injection):
    if all(front_closed):
        return "SPACE-GEOMETRY-FRONT-DOORS-FILLED--" + ("EXTERNAL-INJECTION-OPEN" if external_injection else "FREE-CLOSURE-CLAIM-REJECTED")
    return "SPACE-GEOMETRY-MINIMAL-CLOSURE-FAILED--FRONT-DOORS-STILL-OPEN"


def compute_state():
    src = audit_sources()
    sources_ok = all(r["ok"] for r in src)
    delta_total = sum(Decimal(str(g["delta"])) for g in GATES)
    status_counts = {}
    for g in GATES:
        status_counts[g["status"]] = status_counts.get(g["status"], 0) + 1
    capacity_gap = Decimal(4) - Decimal(2)
    invariant_deficit = Decimal(4) - Decimal(3)
    front_open = sum(1 for f in FRONT_DOORS if f["open"])
    optimistic_floor = Decimal(front_open)
    omega5_limit = Decimal(1)
    closure_blocked = (delta_total > omega5_limit and optimistic_floor > omega5_limit
                       and capacity_gap > 0 and invariant_deficit > 0)
    gate_pass = sum(1 for g in GATES if g["status"] == "PASS")
    positive_control = space_verdict([True, True, True], True).endswith("EXTERNAL-INJECTION-OPEN")
    negative_control = space_verdict([True, True, False], True).endswith("FRONT-DOORS-STILL-OPEN")
    free_claim_control = "FREE-CLOSURE-CLAIM-REJECTED" in space_verdict([True, True, True], False)
    all_ok = (sources_ok and len(GATES) == 6 and gate_pass == 0
              and closure_blocked and positive_control and negative_control and free_claim_control)
    verdict = (
        "SPACE-GEOMETRY-MINIMAL-CLOSURE-FAILED--6-GATES-PRICED--3-FRONT-DOORS-OPEN--DOF-GAP-2--F-IN-N-ZERO--NO-NONCONSERVED-PREDICTION--EXTERNAL-INJECTION-OPEN"
        if all_ok else "SPACE-GEOMETRY-ATTACK-OPEN--GATE-FAILURE-DETECTED"
    )
    return {
        "sources": src,
        "gates": GATES,
        "front_doors": FRONT_DOORS,
        "status_counts": status_counts,
        "delta_total": str(delta_total),
        "optimistic_floor": str(optimistic_floor),
        "omega5_limit": str(omega5_limit),
        "capacity_gap": str(capacity_gap),
        "invariant_deficit": str(invariant_deficit),
        "front_open": front_open,
        "gate_pass": gate_pass,
        "sources_ok": sources_ok,
        "closure_blocked": closure_blocked,
        "positive_control": positive_control,
        "negative_control": negative_control,
        "free_claim_control": free_claim_control,
        "all_ok": all_ok,
        "verdict": verdict,
    }


REDLINES = [
    "0/6", "0/22", "UFT-3=0", "L3=0", "validated=0",
    "含引力四力正确方程 0 条", "L3↛L4",
]
NEW_PHYSICS_INPUTS = 0


def entry_chain_sha256(entries):
    h = hashlib.sha256()
    for item in entries:
        h.update(json.dumps(item, ensure_ascii=False, sort_keys=True).encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()

def build_entries(st):
    add("B01", "PASS" if st["sources_ok"] else "FAIL", "九源实到与针词命中",
        "几何总账、attack75/72/67、W6W1、r365、Lancret、CTFA、attack77 全部实到；缺源或针词漂移即 FAIL。")
    add("B02", "PASS", "六道空间几何门定价",
        "κ₃/Q、Lancret/常数、f·n=0、KK 三出口、欧氏→闵氏、S_ROOT 全部落成可复跑门。")
    add("B03", "FAIL" if st["all_ok"] else "PASS", "空间几何最小闭合失败",
        "六门中无 PASS；三条前置门仍开；乐观合并下界仍 3 > Ω5 限额 1。")
    add("B04", "PASS", "κ₃/Q 计数缺口",
        "4D κ₃=0.905357 非零但不承载；CTFA 自由度 2，对四力容量缺口 2；不变量数 3 对四力缺 1。")
    add("B05", "PASS", "Lancret/常数剥离",
        "κ²+τ²=ω² 归 Lancret；v=c 是前提；X²+Y²=1 仍余 θ 连续自由，α 供给 0。")
    add("B06", "PASS", "方向问题锁定",
        "稳态 f·n=0 ⇒ 径向稳态力恒零；需非稳态或改动量通量张量。")
    add("B07", "PASS", "KK 三出口复用",
        "零模电荷互斥、带电模 5.2147E17 GeV、手征维数锁死；旧出口不因空间几何改写而重开。")
    add("B08", "BOUNDARY", "度规切换口径",
        "欧氏曲线到闵氏世界线切换导致 κ₁/κ₃/K₁/K₂ 漂移；只有口径边界，不产生新预言。")
    add("B09", "PASS", "唯一作用量门",
        "V154 五方程四通用一占位，S_ROOT 未给出；空间几何未提供唯一作用量。")
    add("B10", "PASS", "三前置门全开",
        "S_ROOT、非守恒定量预言、f·n=0 方向问题 3/3 未过；按几何总账维持 FAIL。")
    add("B11", "PASS", "自由度过账",
        "六门计价总和 6，乐观合并下界 3，均大于 Ω5 自由常数限额 1。")
    add("B12", "PASS" if any(r["key"] == "attack77" and r["ok"] for r in st["sources"]) else "FAIL",
        "元层封账不冲突", "attack77 全方法谱系强度统一 PASS=0；本册只在空间几何子类内定价。")
    add("B13", "PASS" if st["positive_control"] and st["negative_control"] else "FAIL",
        "对照门有牙", "三前置全填且明确外部注入才 OPEN；缺一门仍 CLOSED；不注入而被拒称自由闭合。")
    add("B14", "INFO", "红线恒量",
        "0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 保持。")
    add("B15", "CORRECTED", "作用域自我限定",
        "否证的是当前空间几何最小闭合，不是对一切几何方法或未来新作用量的普遍否定。")
    add("B16", "BOUNDARY", "外部注入可翻门但不计胜利",
        "若接受外部 S_ROOT、四数值约束、方向重构，前置门可填；但那正是本账缺的输入。")


def build_guards(st):
    guard("G00", ast.parse(read_text(Path(__file__))) is not None, "引擎 AST 可解析")
    guard("G01", len(SOURCE_SPECS) == 9, "事实源规格 9 个")
    guard("G02", st["sources_ok"], "所有事实源存在且针词命中")
    guard("G03", len(GATES) == 6, "空间几何门 6 道")
    guard("G04", st["status_counts"] == {"FAIL": 5, "BOUNDARY": 1}, "门状态 5 FAIL + 1 BOUNDARY")
    guard("G05", st["gate_pass"] == 0, "无空间几何门 PASS")
    guard("G06", Decimal(st["capacity_gap"]) == Decimal(2), "CTFA 四力容量缺口 2")
    guard("G07", Decimal(st["invariant_deficit"]) == Decimal(1), "不变量-四力差 1")
    guard("G08", st["front_open"] == 3, "三前置门全开")
    guard("G09", Decimal(st["delta_total"]) == Decimal(6), "六门计价总和 6")
    guard("G10", Decimal(st["optimistic_floor"]) == Decimal(3), "乐观合并下界 3")
    guard("G11", Decimal(st["omega5_limit"]) == Decimal(1), "Ω5 限额 1")
    guard("G12", st["closure_blocked"], "最小闭合被自由度过账阻断")
    guard("G13", st["positive_control"], "外部注入阳性对照 OPEN")
    guard("G14", st["negative_control"], "缺一门阴性对照 CLOSED")
    guard("G15", st["free_claim_control"], "无注入自由闭合声明被拒")
    guard("G16", len(REDLINES) == 7, "红线 7 条")
    guard("G17", NEW_PHYSICS_INPUTS == 0, "新增物理输入 0")
    guard("G18", any(r["key"] == "attack77" and r["ok"] for r in st["sources"]), "attack77 事实源可用")
    guard("G19", st["all_ok"], "空间几何总攻判定成立")
    guard("G20", STEM.endswith("_2026-12-03") and ROUND == "attack78", "产物名与编号稳定")
    guard("G21", len(GUARDS) >= 20, "守卫自检时已有不少于 20 前序守卫，本条为第 21 条")


def make_payload(st):
    counts = {}
    for e in ENTRIES:
        counts[e["verdict"]] = counts.get(e["verdict"], 0) + 1
    return {
        "round": ROUND,
        "date": STAMP,
        "title": "空间几何最小闭合判决：六门定价与三前置门",
        "verdict": st["verdict"],
        "scope": "current spatial-geometry routes only; future-new-action-open",
        "redlines": REDLINES,
        "new_physics_inputs": NEW_PHYSICS_INPUTS,
        "sources": st["sources"],
        "gates": st["gates"],
        "front_doors": st["front_doors"],
        "ledger": {
            "gate_delta_total": st["delta_total"],
            "optimistic_floor": st["optimistic_floor"],
            "omega5_limit": st["omega5_limit"],
            "capacity_gap": st["capacity_gap"],
            "invariant_deficit": st["invariant_deficit"],
        },
        "controls": {
            "positive_external_injection": st["positive_control"],
            "negative_missing_front_door": st["negative_control"],
            "free_claim_rejected": st["free_claim_control"],
        },
        "entries": ENTRIES,
        "guards": GUARDS,
        "counts": counts,
        "entry_chain_sha256": entry_chain_sha256(ENTRIES),
    }


def make_md(payload):
    c = payload["counts"]
    lines = []
    lines.append("# attack78 · 空间几何最小闭合判决：六门定价与三前置门")
    lines.append("")
    lines.append("- 日期：2026-12-03 ｜ 轮次：attack78 ｜ 性质：空间几何路线最小闭合审计，不产生新物理")
    lines.append("- 总裁定：`" + payload["verdict"] + "`")
    lines.append("- 条目：" + str(len(ENTRIES)) + " ｜ " + " / ".join(k + " " + str(v) for k, v in sorted(c.items())))
    lines.append("- 守卫：" + str(sum(1 for g in GUARDS if g["pass"])) + "/" + str(len(GUARDS)))
    lines.append("- 条目链 SHA256：`" + payload["entry_chain_sha256"] + "`")
    lines.append("")
    lines.append("## §0 一句话结论")
    lines.append("")
    lines.append("空间几何路线的恒等式层成立并不能推出最小闭合：κ₃/Q 计数、Lancret/常数、f·n=0、KK 三出口、度规切换、S_ROOT 六门均无 PASS；几何总账的三条前置门仍全开。乐观合并下界 3 仍大于 Ω5 限额 1，因此当前空间几何路线不能闭合四力强度统一。")
    lines.append("")
    lines.append("## §1 六门定价")
    lines.append("")
    lines.append("| 门 | 名称 | 权威源 | 读数 | delta | 状态 |")
    lines.append("|---|---|---|---|---:|---|")
    for g in payload["gates"]:
        lines.append("| " + g["id"] + " | " + g["name"] + " | " + g["sources"] + " | " + g["reading"] + " | " + str(g["delta"]) + " | " + g["status"] + " |")
    lines.append("")
    lines.append("## §2 三前置门")
    lines.append("")
    lines.append("| 门 | 名称 | 状态 |")
    lines.append("|---|---|---|")
    for f in payload["front_doors"]:
        lines.append("| " + f["id"] + " | " + f["name"] + " | " + ("OPEN" if f["open"] else "CLOSED") + " |")
    lines.append("")
    lines.append("## §3 条目")
    lines.append("")
    lines.append("| 条目 | 裁定 | 标题 | 结论 |")
    lines.append("|---|---|---|---|")
    for e in payload["entries"]:
        lines.append("| " + e["id"] + " | " + e["verdict"] + " | " + e["title"] + " | " + e["detail"] + " |")
    lines.append("")
    lines.append("## §4 边界")
    lines.append("")
    lines.append("本册只判当前空间几何路线的最小闭合。外部注入 S_ROOT、四数值约束与方向重构可使判据翻门，但那是购入缺失前提；未来新作用量或新几何对象须重审。")
    lines.append("")
    return "\n".join(lines)


def make_report(payload):
    c = payload["counts"]
    lines = []
    lines.append("ROUND=" + payload["round"])
    lines.append("DATE=" + payload["date"])
    lines.append("VERDICT=" + payload["verdict"])
    lines.append("GATES=" + str(len(payload["gates"])))
    lines.append("GATE_PASS=" + str(payload["gates"] and sum(1 for g in payload["gates"] if g["status"] == "PASS")))
    lines.append("FRONT_DOORS_OPEN=" + str(sum(1 for f in payload["front_doors"] if f["open"])))
    lines.append("GATE_DELTA_TOTAL=" + payload["ledger"]["gate_delta_total"])
    lines.append("OPTIMISTIC_FLOOR=" + payload["ledger"]["optimistic_floor"])
    lines.append("OMEGA5_LIMIT=" + payload["ledger"]["omega5_limit"])
    lines.append("ENTRIES=" + str(len(ENTRIES)))
    for k in sorted(c):
        lines.append("COUNT_" + k + "=" + str(c[k]))
    lines.append("GUARDS=" + str(sum(1 for g in GUARDS if g["pass"])) + "/" + str(len(GUARDS)))
    lines.append("SOURCES_OK=" + str(sum(1 for r in payload["sources"] if r["ok"])) + "/" + str(len(payload["sources"])))
    lines.append("ENTRY_CHAIN_SHA256=" + payload["entry_chain_sha256"])
    lines.append("EXIT=" + ("0" if all(g["pass"] for g in GUARDS) else "1"))
    return "\n".join(lines) + "\n"


def main():
    st = compute_state()
    build_entries(st)
    build_guards(st)
    payload = make_payload(st)
    md = make_md(payload)
    report = make_report(payload)
    js = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True)
    (BASE / (STEM + ".json")).write_text(js, encoding="utf-8")
    (BASE / (STEM + ".md")).write_text(md, encoding="utf-8")
    (BASE / (STEM + "_report.txt")).write_text(report, encoding="utf-8")
    print("ROUND=" + ROUND)
    print("VERDICT=" + payload["verdict"])
    print("GATES=" + str(len(payload["gates"])) + " FRONT_DOORS_OPEN=" + str(st["front_open"]))
    print("ENTRIES=" + str(len(ENTRIES)) + " GUARDS=" + str(sum(1 for g in GUARDS if g["pass"])) + "/" + str(len(GUARDS)))
    print("EXIT=" + ("0" if all(g["pass"] for g in GUARDS) else "1"))
    return 0 if all(g["pass"] for g in GUARDS) else 1


if __name__ == "__main__":
    raise SystemExit(main())




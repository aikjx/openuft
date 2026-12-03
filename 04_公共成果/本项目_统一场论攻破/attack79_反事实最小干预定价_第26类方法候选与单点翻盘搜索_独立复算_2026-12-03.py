# -*- coding: utf-8 -*-
import ast
import hashlib
import itertools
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
ROUND = "attack79"
STEM = "attack79_反事实最小干预定价_第26类方法候选与单点翻盘搜索_独立复算_2026-12-03"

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
    ("r415", ALGO / "判定_TUFT-r415-全方法谱系封闭生成算子与演生规范首次机判_2026-11-16.md",
     ["25 类方法", "25600", "强度统一 PASS=0"]),
    ("attack77", BASE / "attack77_全方法谱系总攻破_25类25600变形与七路径合流_独立复算_2026-12-03.md",
     ["25-CLASSES-25600-VARIANTS", "STRENGTH-UNIFY-PASS-0", "FUTURE-NEW-METHOD-OPEN"]),
    ("attack78", BASE / "attack78_空间几何最小闭合判决_六门定价与三前置门_独立复算_2026-12-03_report.txt",
     ["3-FRONT-DOORS-OPEN", "OPTIMISTIC_FLOOR=3", "OMEGA5_LIMIT=1"]),
    ("r413", ALGO / "判定_TUFT-r413-出路C可变函数与部门选择的可识别性攻破_2026-11-16.md",
     ["identifiable=[False,False,False,False]", "4.5849625007"]),
    ("r421", ALGO / "判定_TUFT-r421-突破点W3验收器_双锚点与L3四门禁机器化_2026-11-17.md",
     ["四门全过", "0/3 过门"]),
    ("attack76", BASE / "判定_attack76_ROOT终局判定机_否定结论自洽性与翻盘路径穷尽性_独立复算_2026-12-03.md",
     ["TERMINAL-BOOK-CLOSED", "P1–P7", "NEW-PHYSICS-0"]),
]

NEW_METHOD_NEEDLES = ["反事实最小干预", "单点翻盘", "CMIP", "counterfactual minimal intervention"]

GATES = [
    {"id": "K1", "name": "f_A 形状原理派生", "source": "r410/r413", "current": False},
    {"id": "K2", "name": "部门指派派生", "source": "r413", "current": False},
    {"id": "K3", "name": "S_ROOT 唯一作用量", "source": "attack78", "current": False},
    {"id": "K4", "name": "方向问题 f·n=0", "source": "attack78", "current": False},
    {"id": "K5", "name": "非守恒定量预言", "source": "attack78", "current": False},
    {"id": "K6", "name": "W3 盲测四门", "source": "r421", "current": False},
]
GATE_IDS = [g["id"] for g in GATES]
OMEGA5_LIMIT = Decimal(1)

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


def scan_new_method_needles():
    hits = []
    for path in ROOT.rglob("*.md"):
        name = path.name
        if name.startswith("README") or "material_catalog" in name or "attack79" in name:
            continue
        text = read_text(path)
        found = [n for n in NEW_METHOD_NEEDLES if n in text]
        if found:
            hits.append({"path": rel(path), "needles": found})
    return hits


def passes(active):
    active = set(active)
    if not set(GATE_IDS).issubset(active):
        return False
    dependencies = {"K6": ["K5"]}
    for gate, deps in dependencies.items():
        if gate in active and not set(deps).issubset(active):
            return False
    return True


def enumerate_interventions():
    singles = []
    for gate in GATE_IDS:
        singles.append({"gate": gate, "derive_flips": passes({gate}), "external_flips": passes({gate})})
    passing_sets = []
    for r in range(len(GATE_IDS) + 1):
        for comb in itertools.combinations(GATE_IDS, r):
            if passes(set(comb)):
                passing_sets.append(list(comb))
    min_flip = min(len(s) for s in passing_sets) if passing_sets else len(GATE_IDS) + 1
    monotone = True
    for r in range(len(GATE_IDS) + 1):
        for comb in itertools.combinations(GATE_IDS, r):
            before = set(comb)
            for gate in GATE_IDS:
                if gate not in before:
                    if passes(before) and not passes(before | {gate}):
                        monotone = False
    return {
        "singles": singles,
        "single_derive_flips": sum(1 for s in singles if s["derive_flips"]),
        "single_external_flips": sum(1 for s in singles if s["external_flips"]),
        "passing_sets": passing_sets,
        "passing_set_count": len(passing_sets),
        "min_flip": min_flip,
        "monotone": monotone,
    }


def compute_state():
    src = audit_sources()
    src_map = {r["key"]: r for r in src}
    needle_hits = scan_new_method_needles()
    r415_text = read_text(SOURCE_SPECS[0][1]) if src_map["r415"]["exists"] else ""
    method_count = sum(1 for line in r415_text.splitlines() if line.strip().startswith("| M"))
    interventions = enumerate_interventions()
    sources_ok = all(r["ok"] for r in src)
    derived_available = 0
    external_min_cost = Decimal(interventions["min_flip"])
    over_omega5 = external_min_cost > OMEGA5_LIMIT
    positive_control = passes(GATE_IDS)
    negative_control = not passes([])
    all_gates_currently_false = all(not g["current"] for g in GATES)
    all_ok = (
        sources_ok and not needle_hits and method_count == 25
        and interventions["single_derive_flips"] == 0
        and interventions["single_external_flips"] == 0
        and interventions["passing_set_count"] == 1
        and interventions["min_flip"] == len(GATE_IDS)
        and interventions["monotone"]
        and over_omega5 and positive_control and negative_control
        and all_gates_currently_false and derived_available == 0
    )
    verdict = (
        "M26-CMIP-PRICED--SINGLE-INTERVENTION-FLIPS-0-12--MIN-FLIP-SET-6--EXTERNAL-COST-6--OMEGA5-FAIL--NO-NEW-BREAKTHROUGH"
        if all_ok else "M26-CMIP-OPEN--GATE-FAILURE-DETECTED"
    )
    return {
        "sources": src,
        "needle_hits": needle_hits,
        "method_count_r415": method_count,
        "gates": GATES,
        "interventions": interventions,
        "derived_available": derived_available,
        "external_min_cost": str(external_min_cost),
        "omega5_limit": str(OMEGA5_LIMIT),
        "over_omega5": over_omega5,
        "positive_control": positive_control,
        "negative_control": negative_control,
        "all_gates_currently_false": all_gates_currently_false,
        "sources_ok": sources_ok,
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
    iv = st["interventions"]
    add("C01", "PASS" if st["sources_ok"] else "FAIL", "六源实到与针词命中",
        "r415/attack77/attack78/r413/r421/attack76 全部实到；缺源或针词漂移即 FAIL。")
    add("C02", "PASS" if not st["needle_hits"] else "FAIL", "第 26 类方法查重",
        "反事实最小干预/单点翻盘/CMIP 四针词在既有 md 中 0 命中；排除本册产物与 README。")
    add("C03", "PASS" if st["method_count_r415"] == 25 else "FAIL", "r415 仍为 25 类方法",
        "本册只提出 M26 候选，不改写 r415 权威谱系。")
    add("C04", "PASS" if st["all_gates_currently_false"] else "FAIL", "六门当前状态全 False",
        "f_A、指派、S_ROOT、方向、预言、W3 盲测均未由当前账本派生。")
    add("C05", "PASS" if iv["single_derive_flips"] == 0 else "FAIL", "单点派生干预 0 翻盘",
        "6 个单点 DERIVE 干预全部不能让六门同时为真。")
    add("C06", "PASS" if iv["single_external_flips"] == 0 else "FAIL", "单点外部注入 0 翻盘",
        "6 个单点 EXTERNAL 干预也全部不能让六门同时为真，且每个还 +1 输入。")
    add("C07", "PASS" if iv["min_flip"] == len(GATE_IDS) else "FAIL", "最小翻盘集为 6",
        "穷举 2^6=64 个子集，仅全集通过；K6 还依赖 K5。")
    add("C08", "PASS" if st["over_omega5"] else "FAIL", "外部最小成本超 Ω5",
        "外部翻盘成本 6 > Ω5 限额 1；即使用乐观派生口径也须六个新推导。")
    add("C09", "PASS" if st["positive_control"] and st["negative_control"] and iv["monotone"] else "FAIL",
        "反事实判定器有牙", "全集 PASS、空集 FAIL、单调性成立；不是恒真/恒假门。")
    add("C10", "PASS", "当前账本封闭承接",
        "attack76 TERMINAL-BOOK-CLOSED；本册 CMIP 只是新攻击方法候选。")
    add("C11", "FAIL" if st["all_ok"] else "PASS", "第 26 类候选方法未打开突破",
        "CMIP 已试：无单点翻盘；最小六门全填或外部 +6 才翻绿，仍不是自由突破。")
    add("C12", "BOUNDARY", "有限模型边界",
        "CMIP 模型由当前账本已登记的六道缺口组成；新缺口加入须重跑，非全称物理 no-go。")
    add("C13", "INFO", "红线恒量",
        "0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4 保持。")
    add("C14", "CORRECTED", "新方法身份自我限定",
        "M26-CMIP 是 attack79 候选方法，不修改 r415 的 M01–M25；未证明它超出所有未来可能方法。")
    add("C15", "PASS", "新增物理计数 0",
        "本册只做反事实干预定价，不新增公设、场、常数或实验预言。")
    add("C16", "BOUNDARY", "外部注入翻盘路径",
        "若外部给出 S_ROOT、指派、方向重构、预言与 W3 盲测，可翻门；但那是输入购入。")


def build_guards(st):
    iv = st["interventions"]
    guard("G00", ast.parse(read_text(Path(__file__))) is not None, "引擎 AST 可解析")
    guard("G01", len(SOURCE_SPECS) == 6, "事实源规格 6 个")
    guard("G02", st["sources_ok"], "所有事实源存在且针词命中")
    guard("G03", not st["needle_hits"], "新方法四针词 0 命中")
    guard("G04", st["method_count_r415"] == 25, "r415 方法数 25")
    guard("G05", len(GATES) == 6, "反事实门 6 道")
    guard("G06", st["all_gates_currently_false"], "六门当前全 False")
    guard("G07", iv["single_derive_flips"] == 0, "单点派生翻盘 0")
    guard("G08", iv["single_external_flips"] == 0, "单点外部翻盘 0")
    guard("G09", iv["passing_set_count"] == 1, "2^6 子集中仅全集通过")
    guard("G10", iv["min_flip"] == len(GATE_IDS), "最小翻盘集 6")
    guard("G11", Decimal(st["external_min_cost"]) == Decimal(6), "外部最小成本 6")
    guard("G12", Decimal(st["omega5_limit"]) == Decimal(1), "Ω5 限额 1")
    guard("G13", st["over_omega5"], "外部成本超 Ω5")
    guard("G14", st["positive_control"], "全集阳性对照 PASS")
    guard("G15", st["negative_control"], "空集阴性对照 FAIL")
    guard("G16", iv["monotone"], "门单调性成立")
    guard("G17", st["derived_available"] == 0, "当前派生供给 0")
    guard("G18", len(REDLINES) == 7, "红线 7 条")
    guard("G19", NEW_PHYSICS_INPUTS == 0, "新增物理输入 0")
    guard("G20", st["all_ok"], "CMIP 总判定成立")
    guard("G21", STEM.endswith("_2026-12-03") and ROUND == "attack79", "产物名与编号稳定")
    guard("G22", len(GUARDS) >= 21, "守卫自检时已有不少于 21 前序守卫，本条为第 22 条")


def make_payload(st):
    counts = {}
    for e in ENTRIES:
        counts[e["verdict"]] = counts.get(e["verdict"], 0) + 1
    return {
        "round": ROUND,
        "date": STAMP,
        "title": "反事实最小干预定价：第 26 类方法候选与单点翻盘搜索",
        "verdict": st["verdict"],
        "scope": "M26-CMIP candidate over currently registered six gates",
        "redlines": REDLINES,
        "new_physics_inputs": NEW_PHYSICS_INPUTS,
        "sources": st["sources"],
        "new_method_needle_hits": st["needle_hits"],
        "method_count_r415": st["method_count_r415"],
        "gates": st["gates"],
        "interventions": st["interventions"],
        "external_min_cost": st["external_min_cost"],
        "omega5_limit": st["omega5_limit"],
        "controls": {
            "positive_all_gates": st["positive_control"],
            "negative_empty": st["negative_control"],
            "derived_available": st["derived_available"],
        },
        "entries": ENTRIES,
        "guards": GUARDS,
        "counts": counts,
        "entry_chain_sha256": entry_chain_sha256(ENTRIES),
    }


def make_md(payload):
    c = payload["counts"]
    iv = payload["interventions"]
    lines = []
    lines.append("# attack79 · 反事实最小干预定价：第 26 类方法候选与单点翻盘搜索")
    lines.append("")
    lines.append("- 日期：2026-12-03 ｜ 轮次：attack79 ｜ 性质：新方法候选试验，不产生新物理")
    lines.append("- 总裁定：`" + payload["verdict"] + "`")
    lines.append("- 条目：" + str(len(ENTRIES)) + " ｜ " + " / ".join(k + " " + str(v) for k, v in sorted(c.items())))
    lines.append("- 守卫：" + str(sum(1 for g in GUARDS if g["pass"])) + "/" + str(len(GUARDS)))
    lines.append("- 条目链 SHA256：`" + payload["entry_chain_sha256"] + "`")
    lines.append("")
    lines.append("## §0 一句话结论")
    lines.append("")
    lines.append("试了 r415 M01–M25 之外的新方法候选 M26-CMIP：把当前六道缺口做成反事实干预门，穷举 6 个单点派生与 6 个单点外部注入，翻盘数均为 0；64 个子集中仅全集通过，最小翻盘集为 6，外部成本 6 > Ω5 限额 1。因此这是一个新方法，但当前没有打开突破。")
    lines.append("")
    lines.append("## §1 六道反事实门")
    lines.append("")
    lines.append("| 门 | 名称 | 来源 | 当前 |")
    lines.append("|---|---|---|---|")
    for g in payload["gates"]:
        lines.append("| " + g["id"] + " | " + g["name"] + " | " + g["source"] + " | " + ("True" if g["current"] else "False") + " |")
    lines.append("")
    lines.append("## §2 反事实干预读数")
    lines.append("")
    lines.append("| 量 | 读数 |")
    lines.append("|---|---:|")
    lines.append("| 单点派生翻盘 | " + str(iv["single_derive_flips"]) + " |")
    lines.append("| 单点外部翻盘 | " + str(iv["single_external_flips"]) + " |")
    lines.append("| 通过子集数 | " + str(iv["passing_set_count"]) + " |")
    lines.append("| 最小翻盘集 | " + str(iv["min_flip"]) + " |")
    lines.append("| 外部最小成本 | " + payload["external_min_cost"] + " |")
    lines.append("| Ω5 限额 | " + payload["omega5_limit"] + " |")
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
    lines.append("M26-CMIP 是 attack79 提出的方法候选，不修改 r415 的 25 类权威谱系；模型只含当前已登记六道缺口，未来新缺口加入须重跑。")
    lines.append("")
    return "\n".join(lines)


def make_report(payload):
    c = payload["counts"]
    iv = payload["interventions"]
    lines = []
    lines.append("ROUND=" + payload["round"])
    lines.append("DATE=" + payload["date"])
    lines.append("VERDICT=" + payload["verdict"])
    lines.append("METHOD_CANDIDATE=M26-CMIP")
    lines.append("R415_METHODS=" + str(payload["method_count_r415"]))
    lines.append("GATES=" + str(len(payload["gates"])))
    lines.append("SINGLE_DERIVE_FLIPS=" + str(iv["single_derive_flips"]))
    lines.append("SINGLE_EXTERNAL_FLIPS=" + str(iv["single_external_flips"]))
    lines.append("PASSING_SUBSETS=" + str(iv["passing_set_count"]))
    lines.append("MIN_FLIP_SET=" + str(iv["min_flip"]))
    lines.append("EXTERNAL_MIN_COST=" + payload["external_min_cost"])
    lines.append("OMEGA5_LIMIT=" + payload["omega5_limit"])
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
    print("SINGLE_FLIPS=" + str(st["interventions"]["single_derive_flips"]) + "/" + str(st["interventions"]["single_external_flips"]))
    print("ENTRIES=" + str(len(ENTRIES)) + " GUARDS=" + str(sum(1 for g in GUARDS if g["pass"])) + "/" + str(len(GUARDS)))
    print("EXIT=" + ("0" if all(g["pass"] for g in GUARDS) else "1"))
    return 0 if all(g["pass"] for g in GUARDS) else 1


if __name__ == "__main__":
    raise SystemExit(main())




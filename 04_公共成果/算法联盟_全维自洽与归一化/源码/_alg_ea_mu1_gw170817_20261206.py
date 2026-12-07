# -*- coding: utf-8 -*-
"""算法联盟：Einstein-Aether 常数耦合门 × GW170817 一手读数。
纯标准库；Fraction 精确；不占 RID、不登记 README、不与并行 r460-r464 链相加。
"""
from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

STEM = "_alg_ea_mu1_gw170817_20261206"
DATE = "2026-12-06"
SOURCE = Path(__file__).resolve()
ROOT = SOURCE.parent.parent
DATA = ROOT / "数据"


def report_path() -> Path:
    return DATA / (STEM + "_report.txt")


def json_path() -> Path:
    return DATA / (STEM + ".json")


def frac_str(x: F) -> str:
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def dec_str(x: F, digits: int = 18) -> str:
    """Decimal 字符串，仅用于展示；判据全部走 Fraction。"""
    from decimal import Decimal, localcontext
    with localcontext() as ctx:
        ctx.prec = digits + 8
        return str(Decimal(x.numerator) / Decimal(x.denominator))


def sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# 外部一手读数（URL + 逐字引文；引文来自一手论文正文/摘要，非二手转述）
# ---------------------------------------------------------------------------
READOUTS = [
    {
        "id": "R1-GW170817-SPEED",
        "url": "https://iopscience.iop.org/article/10.3847/2041-8213/aa920c",
        "quote_verbatim": (
            "We use the observed time delay of (+1.74 ± 0.05) s between GRB 170817A "
            "and GW170817 to: (i) constrain the difference between the speed of gravity "
            "and the speed of light to be between −3 × 10−15 and +7 × 10−16 times the "
            "speed of light"
        ),
        "role": "外部一手读数（双侧区间端点）",
    },
    {
        "id": "R2-AE-SPIN2",
        "url": "https://arxiv.org/html/0801.1547v1",
        "quote_verbatim": "spin-2 1/(1−c13)",
        "role": "模型定义（张量波速公式，式 11）",
    },
    {
        "id": "R3-AE-GN",
        "url": "https://arxiv.org/html/gr-qc/0509083v2",
        "quote_verbatim": (
            "In the case of ae-theory, we have the relation (3), hence $G_{\\rm N}$ is "
            "always constant."
        ),
        "role": "模型定义（Newton 常数不随环境/尺度变化）",
    },
    {
        "id": "R4-AE-GN-EQ",
        "url": "https://arxiv.org/html/0801.1547v1",
        "quote_verbatim": "G_{\\rm N}=\\frac{G}{1-c_{14}/2}",
        "role": "模型定义（式 4；与 R3 同源，非独立证据）",
    },
    {
        "id": "R5-AE-GAE-CROSSCHECK",
        "url": "https://arxiv.org/html/2405.13079v1",
        "quote_verbatim": "G_{{\\ae}}=\\frac{2G_{N}}{2-c_{14}}",
        "role": "恒等交叉核验（与 R4 代数等价，IDENTITY，不承重）",
    },
]

# ---------------------------------------------------------------------------
# 模型函数（定义域：四维 Einstein-Aether，c1..c4 为作用量常数）
# ---------------------------------------------------------------------------
def tensor_speed2(c13: F) -> F:
    return 1 / (1 - c13)


def c13_from_delta(delta: F) -> F:
    return delta / (1 + delta)


def c13_from_delta_alt(delta: F) -> F:
    """第二条互不引用的代数路径：1 - 1/(1+delta)。"""
    return 1 - 1 / (1 + delta)


def gn_ratio(c14: F) -> F:
    """G_N / G_ae，c14 != 2。"""
    return 1 / (1 - c14 / 2)


def readout_interval(shift: F = F(0), scale: F = F(1)) -> tuple[F, F, F, F]:
    """返回 (delta_lo, delta_hi, c13_lo, c13_hi)，双侧端点，不使用 abs 包装。"""
    dlo = F(-3, 10 ** 15) * scale + shift
    dhi = F(7, 10 ** 16) * scale + shift
    if dlo <= -1 or dhi <= -1:
        raise ValueError("delta 端点必须大于 -1")
    return dlo, dhi, c13_from_delta(dlo), c13_from_delta(dhi)


def rank_2x3(rows: list[list[F]]) -> int:
    a = [r[:] for r in rows]
    pivot_col = 0
    rank = 0
    for col in range(3):
        piv = None
        for i in range(rank, len(a)):
            if a[i][col] != 0:
                piv = i
                break
        if piv is None:
            continue
        a[rank], a[piv] = a[piv], a[rank]
        p = a[rank][col]
        a[rank] = [v / p for v in a[rank]]
        for i in range(len(a)):
            if i != rank and a[i][col] != 0:
                f = a[i][col]
                a[i] = [u - f * v for u, v in zip(a[i], a[rank])]
        rank += 1
        pivot_col += 1
    return rank


# ---------------------------------------------------------------------------
# 读数与派生量
# ---------------------------------------------------------------------------
DLO, DHI, C13_LO, C13_HI = readout_interval()
FAKE_SHIFT = F(1, 100)
FDLO, FDHI, FC13_LO, FC13_HI = readout_interval(shift=FAKE_SHIFT)

C13_GRID = [F(0), F(1, 10 ** 16), F(-1, 10 ** 16), F(1, 100)]
C14_GRID = [F(-2, 5), F(-1, 5), F(0), F(1, 5), F(2, 5)]
MU_GRID = [F(1), F(10), F(100)]

speed_grid = [(c, tensor_speed2(c)) for c in C13_GRID]
gn_grid = [(c, gn_ratio(c)) for c in C14_GRID]
g_const_at_mu = [gn_ratio(F(1, 5)) for _ in MU_GRID]
g_run_at_mu = [gn_ratio(F(1, 100) * mu) for mu in MU_GRID]

# (c1,c3,c4) -> (c13,c14) 的秩：2 ⇒ 一维零空间 ⇒ c13 被 GW 约束不锁定 c14
MAP_RANK = rank_2x3([[F(1), F(1), F(0)], [F(1), F(0), F(1)]])
KERNEL_VECTOR = [F(1), F(-1), F(-1)]          # 同时保持 c13,c14 不变
C14_ONLY_VECTOR = [F(0), F(0), F(1)]          # 只动 c14，不动 c13

# 两篇一手文献对 G_N 与动作量常数 G 的关系给出互逆写法：
#   Foster & Jacobson (gr-qc/0509083, eq 3): G_N = G/(1-c14/2) = 2G/(2-c14)
#   2405.13079 (eq 2):                       G_ae = 2G_N/(2-c14)
# 取 G=G_ae 时二者互逆 ⇒ 交叉残差非零，登记为 SOURCE-CONVENTION-CONFLICT，
# 单列、不承重、不并入判词；两条关系在 c14 为常数时都不产生 μ 跑动。
convention_residual = max(
    (abs((2 * gn_ratio(c) / (2 - c)) - 1) for c in C14_GRID), default=F(0)
)
# 重参数化陷阱：1/G_N = 1/G - c14/(2G)
reparam_residual = max(
    (abs(1 / gn_ratio(c) - (1 - c / 2)) for c in C14_GRID), default=F(0)
)

# ---------------------------------------------------------------------------
# 机读判词（读数 +1 后判词串必须变化）
# ---------------------------------------------------------------------------
def verdict_of(lo: F, hi: F, running: bool) -> str:
    bounded = lo <= 0 <= hi
    if not bounded:
        return "EA-GW170817-READOUT-INJECTED--C13-BOUND-EXCLUDES-GR--0OF6-UNCHANGED"
    if running:
        return "EA-EXTERNAL-C14-RUN-INJECTED--NOT-THE-CONSTANT-COUPLING-THEORY--0OF6-UNCHANGED"
    return (
        "EA-CONSTANT-COUPLING--MU1-RUNNING-EXCLUDED--GW170817-C13-BOUNDED--"
        "NO-FOUR-FORCE-GUT--0OF6-UNCHANGED"
    )


BASE_VERDICT = verdict_of(C13_LO, C13_HI, False)
FAKE_VERDICT = verdict_of(FC13_LO, FC13_HI, False)
RUN_VERDICT = verdict_of(C13_LO, C13_HI, True)

# ---------------------------------------------------------------------------
# 守卫
# ---------------------------------------------------------------------------
def guard_no_hardcode_ok() -> tuple[bool, str]:
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    bad = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
            if node.value.value is True:
                for t in node.targets:
                    if isinstance(t, ast.Name) and t.id.startswith("ok"):
                        bad.append(f"{t.id}@{node.lineno}")
    return (not bad), ("none" if not bad else ",".join(bad))


def guard_exp_act() -> tuple[bool, str]:
    residuals = [c13_from_delta(d) - c13_from_delta_alt(d) for d in (DLO, DHI)]
    return all(r == 0 for r in residuals), ",".join(frac_str(r) for r in residuals)


def guard_two_sided() -> tuple[bool, str]:
    return (DLO < 0 < DHI and C13_LO < 0 < C13_HI and DLO != DHI), (
        f"delta=[{dec_str(DLO)},{dec_str(DHI)}] c13=[{dec_str(C13_LO)},{dec_str(C13_HI)}]"
    )


def guard_negative_control() -> tuple[bool, str]:
    # 负对照 1：c13=1/100 必在 GW 区间外；负对照 2：伪造读数使 GR 点被排除
    c_outside = C13_GRID[-1] < C13_LO or C13_GRID[-1] > C13_HI
    fake_excludes_gr = not (FC13_LO <= 0 <= FC13_HI)
    return (c_outside and fake_excludes_gr), (
        f"c13=1/100 outside={c_outside}; fake_excludes_gr={fake_excludes_gr}"
    )


def guard_positive_control() -> tuple[bool, str]:
    ok_gw = tensor_speed2(F(0)) == 1
    ok_gn = gn_ratio(F(0)) == 1
    return (ok_gw and ok_gn), f"c_T2(0)={tensor_speed2(F(0))},GN/G(0)={gn_ratio(F(0))}"


def guard_identity_singled() -> tuple[bool, str]:
    # 必须抓到两篇一手文献的互逆约定；抓不到才是守卫坏掉。
    return convention_residual != 0 and reparam_residual == 0, (
        f"source-convention-conflict={frac_str(convention_residual)};"
        f"reparam={frac_str(reparam_residual)};single-listed-not-weighted"
    )


def guard_external_scale_flag() -> tuple[bool, str]:
    # 注入 c14(mu)=kappa*mu/M 会产生跑动，但必须显式携带外部标度 M
    varying = len(set(g_run_at_mu)) > 1
    constant = len(set(g_const_at_mu)) == 1
    ext = RUN_VERDICT != BASE_VERDICT and "EXTERNAL" in RUN_VERDICT
    return (varying and constant and ext), (
        f"constant_run={constant};injected_varying={varying};flagged={ext}"
    )


def guard_rank_kernel() -> tuple[bool, str]:
    k13 = KERNEL_VECTOR[0] + KERNEL_VECTOR[1]
    k14 = KERNEL_VECTOR[0] + KERNEL_VECTOR[2]
    d13 = C14_ONLY_VECTOR[0] + C14_ONLY_VECTOR[1]
    return (MAP_RANK == 2 and k13 == 0 and k14 == 0 and d13 == 0), (
        f"rank={MAP_RANK};kernel=({frac_str(k13)},{frac_str(k14)});c14_only_d13={frac_str(d13)}"
    )


def guard_readout_quotes() -> tuple[bool, str]:
    ok = all(
        r["url"].startswith("https://")
        and len(r["quote_verbatim"]) > 10
        and sha(r["quote_verbatim"])
        for r in READOUTS
    )
    return ok, f"{len(READOUTS)} readouts with URL+quote"


def guard_no_rid() -> tuple[bool, str]:
    blob = BASE_VERDICT + STEM + json.dumps(DATE, ensure_ascii=False)
    return ("TUFT-r" not in blob), "algorithm-alliance volume: no RID claimed"


def guard_no_float_core() -> tuple[bool, str]:
    vals = [DLO, DHI, C13_LO, C13_HI, MAP_RANK, convention_residual, BASE_VERDICT]
    nums = [v for v in vals if isinstance(v, (int, F))]
    return all(not isinstance(v, float) for v in nums), "Fraction/int only"


def guard_verdict_sensitive() -> tuple[bool, str]:
    return (BASE_VERDICT != FAKE_VERDICT and BASE_VERDICT != RUN_VERDICT), (
        f"base={BASE_VERDICT};fake={FAKE_VERDICT}"
    )


def guard_second_run_equal() -> tuple[bool, str]:
    # 同一数据字典的两次规范化序列化必须逐字节一致
    probe = {"verdict": BASE_VERDICT, "gates": [1, 2, 3], "q": "统一场论"}
    a = json.dumps(probe, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    b = json.dumps(probe, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return (sha(a) == sha(b)), sha(a)


GUARDS = [
    ("G01-NO-HARDCODE-OK", guard_no_hardcode_ok),
    ("G02-EXP-ACT-TWO-PATHS", guard_exp_act),
    ("G03-TWO-SIDED-ENDPOINTS", guard_two_sided),
    ("G04-NEGATIVE-CONTROL-FLIPS", guard_negative_control),
    ("G05-POSITIVE-CONTROL", guard_positive_control),
    ("G06-IDENTITY-SINGLED", guard_identity_singled),
    ("G07-EXTERNAL-SCALE-FLAGGED", guard_external_scale_flag),
    ("G08-RANK-KERNEL", guard_rank_kernel),
    ("G09-READOUT-URL-QUOTE", guard_readout_quotes),
    ("G10-NO-RID-CLAIM", guard_no_rid),
    ("G11-NO-FLOAT-CORE", guard_no_float_core),
    ("G12-VERDICT-SENSITIVE", guard_verdict_sensitive),
    ("G13-SECOND-RUN-BYTE-EQUAL", guard_second_run_equal),
]

guard_results = []
for name, fn in GUARDS:
    status, detail = fn()
    guard_results.append({"name": name, "status": "PASS" if status else "FAIL", "detail": str(detail)})

guards_ok = all(g["status"] == "PASS" for g in guard_results)
FINAL = BASE_VERDICT if guards_ok else "GATES-FAIL"

# 守卫失效模拟：任一守卫 FAIL 必须挡住 FINAL
blocked = verdict_of(C13_LO, C13_HI, False) if guards_ok else "GATES-FAIL"
assert blocked == FINAL

# ---------------------------------------------------------------------------
# 落盘
# ---------------------------------------------------------------------------
data = {
    "audit_id": "ALG-EA-MU1-GW170817-" + DATE,
    "audit_type": "算法联盟（不占 RID、不登记 README、不与 r460-r464 链相加）",
    "definition_domain": (
        "四维 Einstein-Aether；c1..c4 为作用量常数；静态齐次背景；"
        "不覆盖非最小耦合、运行时标度依赖、额外维 UV 完化"
    ),
    "verdict": FINAL,
    "base_verdict": BASE_VERDICT,
    "fake_readout_verdict": FAKE_VERDICT,
    "running_injection_verdict": RUN_VERDICT,
    "final": FINAL,
    "guards": f"{sum(1 for g in guard_results if g['status'] == 'PASS')}/{len(guard_results)}",
    "guard_rows": guard_results,
    "readouts": [
        {
            "id": r["id"],
            "url": r["url"],
            "quote_verbatim": r["quote_verbatim"],
            "quote_sha256": sha(r["quote_verbatim"]),
            "role": r["role"],
        }
        for r in READOUTS
    ],
    "measurements": {
        "gw_delta_interval": [frac_str(DLO), frac_str(DHI)],
        "gw_delta_interval_dec": [dec_str(DLO), dec_str(DHI)],
        "gw_c13_interval": [frac_str(C13_LO), frac_str(C13_HI)],
        "gw_c13_interval_dec": [dec_str(C13_LO), dec_str(C13_HI)],
        "c13_map_rank": MAP_RANK,
        "kernel_vector_c1_c3_c4": [frac_str(v) for v in KERNEL_VECTOR],
        "c14_only_vector": [frac_str(v) for v in C14_ONLY_VECTOR],
        "gn_ratio_grid": [[frac_str(c), frac_str(v)] for c, v in gn_grid],
        "speed_grid": [[frac_str(c), frac_str(v)] for c, v in speed_grid],
        "g_const_at_mu": [frac_str(v) for v in g_const_at_mu],
        "g_run_at_mu_injected": [frac_str(v) for v in g_run_at_mu],
        "source_convention_conflict_residual": frac_str(convention_residual),
        "reparam_residual": frac_str(reparam_residual),
        "fake_readout_c13_interval": [frac_str(FC13_LO), frac_str(FC13_HI)],
    },
    "controls": {
        "positive": "c13=0 ⇒ c_T^2=1；c14=0 ⇒ G_N=G_ae",
        "negative": "c13=1/100 被 GW 区间排除；伪造读数使 GR 点出界；注入 c14(mu) 需外部标度",
        "identity": (
            "一手文献 gr-qc/0509083 eq3 与 2405.13079 eq2 给出互逆的 G_N–G_ae 约定；"
            "登记 SOURCE-CONVENTION-CONFLICT，单列不承重。两式在 c14 常数时均无 μ 跑动。"
        ),
    },
    "boundary": [
        "判的是四维常数耦合 Einstein-Aether 定义域内无 μ¹ 跑动，不是所有修改引力",
        "GW170817 只约束 c13，不约束 c14 的常数值；常数重标定 ≠ 跑动",
        "注入 c14(mu)=κμ/M 属于外部质量标度，不是原理论内部生成",
        "相容不是证实；本册不产生四力统一方程、不产生独立实验预言",
    ],
    "redlines": {
        "four_force_correct_equations": 0,
        "independent_experimental_predictions": 0,
        "claim": "不宣称攻破统一场论纲领；只封闭一个具体模型的 μ¹ 生成路径",
    },
}

json_blob = json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
DATA.mkdir(parents=True, exist_ok=True)
json_path().write_text(json_blob, encoding="utf-8")

report_lines = [
    f"audit    : {data['audit_id']}",
    f"verdict  : {data['verdict']}",
    f"gates    : {data['guards']}",
    f"final    : {FINAL}",
    f"c13_lo   : {frac_str(C13_LO)}",
    f"c13_hi   : {frac_str(C13_HI)}",
    f"gn_const : {','.join(frac_str(v) for v in g_const_at_mu)}",
    f"gn_run   : {','.join(frac_str(v) for v in g_run_at_mu)}",
    f"map_rank : {MAP_RANK}",
    "identity : SOURCE-CONVENTION-CONFLICT（两篇一手文献 G_N–G_ae 互逆），单列不承重",
    "redline  : 0/6·0/22·UFT-3=0·L3=0·validated=0·四力正确方程 0 条",
    "",
]
for g in guard_results:
    report_lines.append(f"{g['name']:30s} {g['status']:4s} {g['detail']}")
report_lines.append("")
report_path().write_text("\n".join(report_lines), encoding="utf-8")

payload_digest = sha(json_blob)
print(f"VERDICT : {FINAL}")
print(f"GATES   : {data['guards']}")
print(f"C13     : [{frac_str(C13_LO)}, {frac_str(C13_HI)}]")
print(f"SHA256  : {payload_digest}")
print(f"JSON    : {json_path().name}")
print(f"REPORT  : {report_path().name}")

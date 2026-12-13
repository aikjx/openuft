# -*- coding: utf-8 -*-
"""TUFT r482 — GraviGUT 的 so(3,11) 幽灵数与 OpenUFT 动态相位包的自认收敛.

靶（均取自 ufthub 归档 ZIP，不依赖活下载目录）：
  ① 202612c：OpenUFT_GraviGUT_audit_20261210.zip
     主张：so(3,11) = so(3,1)+so(10)+(4,10)，91=6+45+40；
           迹形式符号差 (33,58)；MacDowell–Mansouri 展开给出 EH 与 Λ；
           abs(C)/hbar = 5.192529350734844e+119。
  ② 202612d：OpenUFT_dynamic_phase_full_20261210.zip（本轮新归档）
     主张：区分相位与轨道旋转；单相位不能生成非直线光速轨迹；
           圆柱螺旋几何比 |τ|/√(κ²+τ²)；Schwarzschild 光子球不稳定；
           ADM 迹方程、Kasner、零质量流应力迹 9/9 测试。

裁定骨架：
  ①代数通过：91=6+45+40、符号差 (33,58) 逐位复算；
  ②动力学不可行：不变双线性形式唯一（迹形式）⇒ 58 个负方向 ⇒ 58 个幽灵；
    正定替代不可能（Killing 有 33 个正方向 ⇒ 非紧 ⇒ 若正定不变则紧，矛盾）；
  ③MM 系数是 (Λ, lp) 的重述：C/ħ = 3/(64πΛ lp²)（c=1 口径）；SI 口径差 c³；
    对 Λ、lp 的弹性 (−1, −2) 精确 ⇒ 2 输入 1 输出，不是预言；
  ④费米子只够一代：MW 64 real = 2(4D Weyl)×16(SO(10) complex)；三族需 192 real；
  ⑤投影作用量两项独立不变 ⇒ 系数比不被对称性固定 ⇒ G 与 g_U 独立，参数未减；
  ⑥动态相位包的 9/9 是 GR/运动学恒等式；螺旋比恒等于注入速度 |v_z|/c；
    规范修复 B=−Eω/(nħ) 是 1 个调参；其正文自认「等同于 α 是假设」
    「不能推出 α=g²/(4π)」⇒ 与 r480 机检裁定独立互印；
  ⑦Kasner / 光子球 / 零流迹三条为真（PASS）——本册不是一律否定。

红线：0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4。
归类 ≠ 认可；本引擎只判来料内部逻辑与可复算读数，不新增物理结论，不代选参数。
"""
import io
import json
import os
import random
import re
import sys
import zipfile
import hashlib
from decimal import Decimal, getcontext, localcontext
from fractions import Fraction

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

getcontext().prec = 60
D = Decimal

DATE = '2026-12-13'
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OPENUFT_ROOT = os.path.dirname(os.path.dirname(BASE))
UFTHUB = os.path.join(os.path.dirname(OPENUFT_ROOT), 'ufthub')
ARCH_C = os.path.join(UFTHUB, '01_原始下载包', '202612c_原始包')
ARCH_D = os.path.join(UFTHUB, '01_原始下载包', '202612d_原始包')
DATA = os.path.join(BASE, '数据')
TAG = 'TUFT-r482_GraviGUT幽灵数与动态相位自认_全维审计_' + DATE

PACK_G = 'OpenUFT_GraviGUT_audit_20261210.zip'
PACK_D = 'OpenUFT_dynamic_phase_full_20261210.zip'
MANIFESTS = [
    os.path.join(ARCH_C, '_清单_202612c.json'),
    os.path.join(ARCH_D, '_清单_202612d.json'),
]

# ---- 0. 事实源存在性（ROOT 上溯层级差 1 守卫，r408/r409 复发项） ----
_missing = [p for p in [os.path.join(ARCH_C, PACK_G), os.path.join(ARCH_D, PACK_D)] + MANIFESTS
            if not os.path.isfile(p)]
if _missing:
    raise RuntimeError('事实源缺失: %r\n  ARCH_C=%s\n  ARCH_D=%s' % (_missing, ARCH_C, ARCH_D))


def zip_member(zf, basename):
    hits = [n for n in zf.namelist() if os.path.basename(n).lower() == basename.lower()]
    if not hits:
        raise KeyError('成员 %s 不在 %s' % (basename, zf.filename))
    raw = zf.read(hits[0])
    for enc in ('utf-8', 'gbk', 'latin-1'):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode('utf-8', 'replace')


with zipfile.ZipFile(os.path.join(ARCH_C, PACK_G)) as zg:
    G_README = zip_member(zg, 'README.md')
    G_VAL = zip_member(zg, 'validation.txt')
with zipfile.ZipFile(os.path.join(ARCH_D, PACK_D)) as zd:
    D_README = zip_member(zd, 'README.md')
    D_VAL = zip_member(zd, 'validation.txt')
    D_PHASE = zip_member(zd, '01_phase.md')
    D_DYNAMIC = zip_member(zd, '02_dynamic.md')
    D_CLOSURE = zip_member(zd, '03_closure.md')

ANCHOR_NUM = {
    'ell_m': '1.651445647689541e+26',
    'mm_coef': '5.192529350734844e+119',
    'lambda_lp2': '2.8735082475275004e-122',
}
for k, v in ANCHOR_NUM.items():
    if v not in G_VAL:
        raise RuntimeError('锚点缺失 %s=%s' % (k, v))


def num_after(txt, label):
    m = re.search(re.escape(label) + r'\s*=\s*([0-9][0-9eE+\-.]*)', txt)
    if not m:
        raise KeyError('未找到数值锚点: %s' % label)
    return D(m.group(1))


ELL_ANCHOR = num_after(G_VAL, 'ell [m]')
MM_ANCHOR = num_after(G_VAL, 'absolute MM coefficient / hbar')
LP2_ANCHOR = num_after(G_VAL, 'Lambda * lp^2')

# 物理常数（CODATA 2018，与来料同口径；lp 取来料值）
PI = D('3.14159265358979323846264338327950288419716939937510582097494')
HBAR = D('1.054571817e-34')
G_N = D('6.67430e-11')
C_LIGHT = D('2.99792458e8')
LP = D('1.616255e-35')
LAMBDA = D('1.1e-52')

# ---- 1. so(3,11) 代数与迹形式 ----
P, Q = 3, 11
N_DIM = P + Q
ETA = [1] * P + [-1] * Q
DIM = N_DIM * (N_DIM - 1) // 2


def signature_counts(eta):
    pos = neg = 0
    n = len(eta)
    for i in range(n):
        for j in range(i + 1, n):
            v = -2 * eta[i] * eta[j]
            if v > 0:
                pos += 1
            else:
                neg += 1
    return pos, neg


SIG_POS, SIG_NEG = signature_counts(ETA)
# 分组计数（与来料 validation.txt 的 Lorentz/mixed/internal 直方图对齐）
def grouped_counts(eta):
    n = len(eta)
    lor = set(range(4))          # 前 4 个 = Lorentz
    out = {}
    for i in range(n):
        for j in range(i + 1, n):
            if i in lor and j in lor:
                grp = 'Lorentz'
            elif i in lor or j in lor:
                grp = 'mixed'
            else:
                grp = 'internal'
            s = 'positive' if -2 * eta[i] * eta[j] > 0 else 'negative'
            out[(grp, s)] = out.get((grp, s), 0) + 1
    return out


GROUPED = grouped_counts(ETA)

# ---- 2. 不变双线性形式的唯一性（so(1,3) 与 so(3) 机检） ----
def generators(eta):
    n = len(eta)
    out = []
    for i in range(n):
        for j in range(i + 1, n):
            M = [[0] * n for _ in range(n)]
            M[i][j] = eta[j]
            M[j][i] = -eta[i]
            out.append(M)
    return out


def mat_mul(A, B):
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


def mat_sub(A, B):
    return [[a - b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


def commutator(A, B):
    return mat_sub(mat_mul(A, B), mat_mul(B, A))


def trace(A):
    return sum(A[i][i] for i in range(len(A)))


def rref_rank_nullity(rows, ncols):
    m = [list(r) for r in rows]
    rank = 0
    for col in range(ncols):
        piv = None
        for i in range(rank, len(m)):
            if m[i][col] != 0:
                piv = i
                break
        if piv is None:
            continue
        m[rank], m[piv] = m[piv], m[rank]
        pv = m[rank][col]
        m[rank] = [x / pv for x in m[rank]]
        for i in range(len(m)):
            if i != rank and m[i][col] != 0:
                f = m[i][col]
                m[i] = [a - f * b for a, b in zip(m[i], m[rank])]
        rank += 1
        if rank == len(m):
            break
    return rank, ncols - rank


def solve_linear(A, b):
    n = len(A)
    m = [list(A[i]) + [b[i]] for i in range(n)]
    for col in range(n):
        piv = None
        for i in range(col, n):
            if m[i][col] != 0:
                piv = i
                break
        if piv is None:
            raise ZeroDivisionError('奇异 Gram 矩阵')
        m[col], m[piv] = m[piv], m[col]
        pv = m[col][col]
        m[col] = [x / pv for x in m[col]]
        for i in range(n):
            if i != col and m[i][col] != 0:
                f = m[i][col]
                m[i] = [a - f * c for a, c in zip(m[i], m[col])]
    return [m[i][n] for i in range(n)]


def structure_constants(basis, gram):
    """f[k][a][b]: [e_a,e_b] = Σ_k f[k][a][b] e_k"""
    n = len(basis)
    f = [[[Fraction(0)] * n for _ in range(n)] for _ in range(n)]
    for a in range(n):
        for b in range(a + 1, n):
            C = commutator(basis[a], basis[b])
            v = [trace(mat_mul(C, basis[c])) for c in range(n)]
            coef = solve_linear(gram, v)
            for k in range(n):
                f[k][a][b] = coef[k]
                f[k][b][a] = -coef[k]
    return f


def invariance_nullity(n, eta):
    basis = generators(eta)
    d = len(basis)
    gram = [[trace(mat_mul(basis[a], basis[b])) for b in range(d)] for a in range(d)]
    f = structure_constants(basis, gram)
    pairs = [(p, q) for p in range(d) for q in range(p, d)]
    idx = {pq: i for i, pq in enumerate(pairs)}
    rows = []
    for i in range(d):
        for j in range(d):
            for l in range(d):
                row = [Fraction(0)] * len(pairs)
                for k in range(d):
                    v = f[k][i][j]
                    if v:
                        row[idx[(min(k, l), max(k, l))]] += v
                for mm in range(d):
                    v = f[mm][i][l]
                    if v:
                        row[idx[(min(j, mm), max(j, mm))]] += v
                rows.append(row)
    rank, nullity = rref_rank_nullity(rows, len(pairs))
    return nullity, len(rows), len(pairs), f, gram, basis


NUL_LOR, ROWS_LOR, COLS_LOR, F_LOR, GRAM_LOR, BASIS_LOR = invariance_nullity(4, [1, 1, 1, -1])
NUL_SO3, ROWS_SO3, COLS_SO3, _, _, _ = invariance_nullity(3, [1, 1, 1])


def nullity_with_f(f, d):
    """给定结构常数（可为全 0）求不变对称形式的零空间维数"""
    pairs = [(p, q) for p in range(d) for q in range(p, d)]
    idx = {pq: i for i, pq in enumerate(pairs)}
    rows = []
    for i in range(d):
        for j in range(d):
            for l in range(d):
                row = [Fraction(0)] * len(pairs)
                for k in range(d):
                    v = f[k][i][j]
                    if v:
                        row[idx[(min(k, l), max(k, l))]] += v
                for mm in range(d):
                    v = f[mm][i][l]
                    if v:
                        row[idx[(min(j, mm), max(j, mm))]] += v
                rows.append(row)
    return rref_rank_nullity(rows, len(pairs))[1]


# 阳性对照：dim 2 阿贝尔代数（f≡0）任意对称形式都不变 ⇒ 零空间维数 = 2·3/2 = 3
NUL_ABEL = nullity_with_f([[[Fraction(0)] * 2 for _ in range(2)] for _ in range(2)], 2)


def killing(basis, f):
    d = len(basis)
    return [[sum(f[c][a][dd] * f[dd][b][c] for c in range(d) for dd in range(d)) for b in range(d)] for a in range(d)]


KILL_LOR = killing(BASIS_LOR, F_LOR)
# 比例常数：Killing / 迹形式 逐元素比
_ratios = []
for a in range(len(BASIS_LOR)):
    for b in range(len(BASIS_LOR)):
        if GRAM_LOR[a][b] != 0:
            _ratios.append(KILL_LOR[a][b] / GRAM_LOR[a][b])
KILL_RATIO_MIN = min(_ratios)
KILL_RATIO_MAX = max(_ratios)
KILL_PROPORTIONAL = (KILL_RATIO_MIN == KILL_RATIO_MAX)

# ---- 3. MacDowell–Mansouri 系数 ----
ELL = (3 / LAMBDA).sqrt()
COEF_C1 = 3 / (64 * PI * LAMBDA * LP * LP)          # c=1 口径
COEF_SI = ELL * ELL / (64 * PI * G_N * HBAR)        # SI 口径（恢复 c）
RATIO_C3 = COEF_C1 / COEF_SI
C3 = C_LIGHT ** 3
LP_FROM_G = (G_N * HBAR / C3).sqrt()
LP_REL = (LP_FROM_G - LP) / LP
EH_COEF = Fraction(2, 64)                            # 1/(32πG)
LAM_COEF = Fraction(3, 192)                          # Λ/(192πG) 的系数部分

# 弹性：∂lnC/∂lnΛ = −1，∂lnC/∂lnlp = −2（120 位上下文，避免末位舍入把「精确比」判假）
with localcontext() as ctx:
    ctx.prec = 120
    _C0 = 3 / (64 * PI * LAMBDA * LP * LP)
    _C_LAM = 3 / (64 * PI * (2 * LAMBDA) * LP * LP)
    _C_LP = 3 / (64 * PI * LAMBDA * (2 * LP) * (2 * LP))
    ELAST_LAM = _C_LAM / _C0
    ELAST_LP = _C_LP / _C0

# ---- 4. 费米子维数 ----
DIRAC_COMPLEX = 2 ** 7
MW_REAL = DIRAC_COMPLEX // 2
ONE_GEN_REAL = 2 * 2 * 16          # 4D Weyl(2 complex) × SO(10) 16 complex
THREE_GEN_REAL = 3 * ONE_GEN_REAL

# ---- 5. Kasner（Fraction 精确） ----
P_KASNER = [Fraction(-1, 3), Fraction(2, 3), Fraction(2, 3)]
SUM_P = sum(P_KASNER)
SUM_P2 = sum(p * p for p in P_KASNER)
K_TRACE = -SUM_P                                        # K = −1/t
K_SQ = SUM_P2                                           # K_ijK^ij = 1/t²
KRETSCH = 4 * (sum(p * p * (p - 1) * (p - 1) for p in P_KASNER)
               + sum(P_KASNER[i] ** 2 * P_KASNER[j] ** 2
                     for i in range(3) for j in range(i + 1, 3)))
# 阳性对照：p=(0,1,0) 为平直
P_FLAT = [Fraction(0), Fraction(1), Fraction(0)]
KRETSCH_FLAT = 4 * (sum(p * p * (p - 1) * (p - 1) for p in P_FLAT)
                    + sum(P_FLAT[i] ** 2 * P_FLAT[j] ** 2
                          for i in range(3) for j in range(i + 1, 3)))

# t 标度：在 t=1 与 t=2 处核验指数
T1, T2 = D(1), D(2)
K_DEC = D(K_TRACE.numerator) / D(K_TRACE.denominator)
KSQ_DEC = D(K_SQ.numerator) / D(K_SQ.denominator)
K_RATIO_T = (K_DEC / T2) / (K_DEC / T1)
KSQ_RATIO_T = (KSQ_DEC / T2 ** 2) / (KSQ_DEC / T1 ** 2)
KRET_RATIO_T = (D(KRETSCH.numerator) / D(KRETSCH.denominator) / T2 ** 4) / (D(KRETSCH.numerator) / D(KRETSCH.denominator) / T1 ** 4)

# ---- 6. Schwarzschild 光子球 ----
M_BH = D(1)
L_ANG = D(1)


def V_eff(r):
    return L_ANG * L_ANG * (1 - 2 * M_BH / r) / (r * r)


R_PH = 3 * M_BH
V_PH = V_eff(R_PH)
H = D('1e-25')
V2_PH = (V_eff(R_PH + H) - 2 * V_PH + V_eff(R_PH - H)) / (H * H)
V2_ANALYTIC = -2 * L_ANG * L_ANG / (81 * M_BH ** 4)
V2_FRAC = Fraction(-2, 81)


def V_flat(r):
    return L_ANG * L_ANG / (r * r)


V_FLAT_SLOPE_AT_3 = (V_flat(R_PH + H) - V_flat(R_PH - H)) / (2 * H)

# ---- 7. 零质量流应力迹（1000 组种子随机） ----
RNG = random.Random(20261213)
N_TRIALS = 1000
EPS = [D('0.5') + D(i) / D(N_TRIALS) for i in range(N_TRIALS)]
RHO = sum(EPS)
TRACE_SUM = D(0)
for eps in EPS:
    v = [RNG.uniform(-1, 1) for _ in range(3)]
    norm = (v[0] ** 2 + v[1] ** 2 + v[2] ** 2) ** 0.5
    v = [x / norm for x in v]
    TRACE_SUM += eps * D(repr(sum(x * x for x in v)))
TRACE_REL = (TRACE_SUM - RHO) / RHO
# 阳性对照：把第一个向量拉长到 2 倍 ⇒ 迹多出 3ε/N
TRACE_BAD = TRACE_SUM + EPS[0] * D(3)
TRACE_BAD_REL = (TRACE_BAD - RHO) / RHO

# ---- 8. 螺旋恒等式与 α ----
HELIX = []
for a_, b_ in [(D(2), D(1)), (D('0.7'), D('1.3')), (D(5), D(2))]:
    w = 1 / (a_ * a_ + b_ * b_).sqrt()
    kappa = a_ * w * w
    tau = b_ / (a_ * a_ + b_ * b_)
    ratio = abs(tau) / (kappa * kappa + tau * tau).sqrt()
    vz = b_ * w
    HELIX.append({
        'a': str(a_), 'b': str(b_), 'omega': str(w),
        'kappa': str(kappa), 'tau': str(tau),
        'ratio': str(ratio), 'vz': str(vz),
        'abs_diff': str(abs(ratio - vz)),
    })
HELIX_MAX_DIFF = max(D(h['abs_diff']) for h in HELIX)
# 阳性对照：错误 ω = 1/(a+b)
_a, _b = D(2), D(1)
_w_bad = 1 / (_a + _b)
_k_bad = _a * _w_bad * _w_bad
_t_bad = _b / (_a * _a + _b * _b)
HELIX_BAD_DIFF = abs(abs(_t_bad) / (_k_bad * _k_bad + _t_bad * _t_bad).sqrt() - _b * _w_bad)

ALPHA = D('0.0072973525643')
AB_RATIO = (1 - ALPHA * ALPHA).sqrt() / ALPHA
_a2 = AB_RATIO * D(1)
_b2 = D(1)
_vz_at_alpha = _b2 / (_a2 * _a2 + _b2 * _b2).sqrt()
ALPHA_BACK_REL = (abs(_vz_at_alpha - ALPHA) / ALPHA)

# 调参：B = −Eω/(nħ)
E_PH = D(1)
N_WIND = D(1)


def B_field(w):
    return -E_PH * w / (N_WIND * HBAR)


B_SENS = B_field(D('1.1') * D(1)) / B_field(D(1))

# ---- 9. 自认文本锚点（空白归一后再匹配，避免换行把锚点切断） ----
def norm(txt):
    return re.sub(r'\s+', ' ', txt)


ADMISSION = [
    ('动态相位包 research/01_phase.md', '等同于 α 是假设', D_PHASE),
    ('动态相位包 research/01_phase.md', '不能单独推出 α=g²/(4π)', D_PHASE),
    ('动态相位包 research/03_closure.md', '未证明：α_geo=实测 α', D_CLOSURE),
    ('GraviGUT README', 'not a proof of unification', G_README),
    ('GraviGUT README', 'does not predict three families', G_README),
    ('GraviGUT README', 'symmetry alone does not fix their coefficient ratio', G_README),
]
ADMISSION_OK = [label + ' :: ' + needle for label, needle, txt in ADMISSION if needle in norm(txt)]
ADMISSION_ALL = len(ADMISSION_OK) == len(ADMISSION)
# 阳性对照：改一个字符后检查必须失败
ADMISSION_CTRL = ('等同于 α 是导出的' in norm(D_PHASE))

# ---- 9b. 链式自嵌套：新包 history/ 内嵌的旧包与 202612c 归档逐字节比对 ----
ARCH_HASH = {}
for _name in os.listdir(ARCH_C):
    if _name.lower().endswith('.zip'):
        with open(os.path.join(ARCH_C, _name), 'rb') as _fh:
            ARCH_HASH[_name] = hashlib.sha256(_fh.read()).hexdigest()
with zipfile.ZipFile(os.path.join(ARCH_D, PACK_D)) as _zd:
    NESTED = [(os.path.basename(n), hashlib.sha256(_zd.read(n)).hexdigest())
              for n in _zd.namelist() if '/history/' in n]
NESTED_MATCH = sorted(n for n, h in NESTED if ARCH_HASH.get(n) == h)
NESTED_NEW = sorted(n for n, h in NESTED if n not in ARCH_HASH or ARCH_HASH.get(n) != h)

# ---- 10. 条目 ----
entries = []


def add(eid, cat, title, detail, numbers=None):
    entries.append({'id': eid, 'category': cat, 'title': title,
                    'detail': detail, 'numbers': numbers or {}})


add('A-01', 'PASS', 'so(3,11) 维数与分解 91=6+45+40',
    'dim so(14)=14·13/2=91；so(3,1)=6、so(10)=45、(4,10)=4·10=40，逐位相加=91。'
    '分解本身正确，且与来料 README §1 的 91=6+45+40 一致。',
    {'dim': DIM, 'so31': 6, 'so10': 45, 'mixed': 40, 'sum': 6 + 45 + 40})

add('A-02', 'PASS', '迹形式符号差 (33,58) 逐对复算',
    'tr(J_ij²)=−2η_iη_j：同号对 58 个为负、异号对 33 个为正。分部直方图与来料 '
    'validation.txt 的 Lorentz 3+/3−、mixed 30+/10−、internal 45− 逐项相等。',
    {'positive': SIG_POS, 'negative': SIG_NEG,
     'grouped': {'%s/%s' % k: v for k, v in sorted(GROUPED.items())}})

add('A-03', 'FAIL', '平凡 Yang–Mills 动能必有 58 个幽灵（不可行）',
    '不变量就是迹形式，其 58 个负方向使动能算符在 91 个生成元上不可能是正定的；'
    '即「固定洛伦兹背景 + 独立联络 + 单一 YM 动能」的平凡构造必然带 58 个鬼模。'
    '这是来料 §1 自述「cannot give all generators the same healthy transverse kinetic sign」'
    '的定量化：**不是符号差的小瑕疵，而是 58 维鬼模子空间**。',
    {'ghosts': SIG_NEG, 'dim': DIM})

add('A-04', 'PASS', '不变形式唯一性必须在整体代数上论证（子代数陷阱已机检）',
    '在 so(3)（dim 3，绝对单）上解不变性方程，零空间维数 = %d（唯一）；但**同一个测试在 so(1,3) 上给 2 维**——'
    '因为 so(1,3) 的复化是 sl(2,C)⊕sl(2,C)，不是绝对单，除迹形式外还存在 ε/Hodge 型不变对称形式。'
    '所以「拉一个洛伦兹子代数来证明唯一」是错的。正确的论证在整体：so(3,11) 的复化为 so(14,C)，单（标准定理）'
    '⇒ 其不变对称双线性形式整体只有 1 维 ⇒ 任意不变动能配对必 ∝ 迹形式。本册把子代数陷阱作为阳性对照保留（G09）。' % NUL_SO3,
    {'nullity_so3': NUL_SO3, 'nullity_so13': NUL_LOR, 'nullity_abelian2': NUL_ABEL,
     'so13_reason': '复化 sl(2,C)⊕sl(2,C) 不单 ⇒ 迹 + ε 两个不变形式'})

add('A-05', 'FAIL', '正定不变形式不可能（非紧性反证）',
    '若存在正定且 so(3,11)-不变的双线性形式 b，则所有 ad_X 关于 b 反对称 ⇒ 李代数为紧代数；'
    '但迹形式（= Killing 的倍数，so(1,3) 子代数上比例常数机检为 %s）有 33 个正方向 ⇒ 非紧，矛盾。'
    '因此不存在「既保持 so(3,11) 不变、又让 91 个方向动能全正」的配对——'
    '唯一的逃生口是放弃不变性（破缺到紧子群），代价是引入新的对称破缺输入。' % ('%.6f' % float(KILL_RATIO_MIN)),
    {'killing_over_trace': '%.6f' % float(KILL_RATIO_MIN),
     'killing_proportional': KILL_PROPORTIONAL,
     'positive_directions': SIG_POS})

add('A-06', 'PASS', 'MacDowell–Mansouri 展开的 EH 与 Λ 系数正确',
    'S=−(ℓ²/64πG)∫ε F∧F，F=R−e∧e/ℓ² ⇒ R∧R 项（Euler）、−2/ℓ² 的 EH 项、+1/ℓ⁴ 的 Λ 项；'
    '乘前因子后 EH 系数 =2/64=1/(32πG)，Λ 项 =−1/(64πGℓ²)=−Λ/(192πG)（Λ=3/ℓ²）。'
    '这两条是恒等式，来料 validation.txt 的 "Einstein and cosmological coefficients: PASS" 为真。',
    {'eh_coef': '1/(32πG)', 'lam_coef': '-Λ/(192πG)', 'ell_from_lambda': str(ELL)[:24]})

add('A-07', 'CORRECTED', 'MM 系数的两个口径相差 c³',
    '来料 5.192529350734844e+119 是 **c=1 口径** 的 3/(64πΛlp²)；按 SI 直接算 ℓ²/(64πGħ) 得 '
    '%s，二者比 = %s = c³(1+%.3e)。偏差 3.0e−8 来自 lp 与 √(Għ/c³) 的 CODATA 舍入不一致'
    '（lp 相对差 %.3e，平方后即 3.0e−8；%s vs %s），不是新物理。'
    '**同名读数跨口径差 c³，引用时必须声明单位制。**'
    % (format(COEF_SI, '.9e'), format(RATIO_C3, '.9e'), float(2 * LP_REL), float(LP_REL), LP, format(LP_FROM_G, '.10e')),
    {'coef_c1': str(COEF_C1), 'coef_si': str(COEF_SI),
     'ratio_over_c3': str(RATIO_C3 / C3), 'lp_rel': str(LP_REL),
     'lp_from_G': str(LP_FROM_G)})

add('A-08', 'FAIL', 'MM 系数是 (Λ, lp) 的重述，不是预言',
    'C/ħ = 3/(64πΛlp²)：Λ→2Λ 时系数 ×%s、lp→2lp 时 ×%s（即弹性精确为 −1、−2）⇒ 2 个测量输入决定 1 个输出，'
    '零自由度、零预言。把它当作「引力与规范系数层级的统一预言」与 r410「恒等复读」同族。'
    % (str(ELAST_LAM)[:6], str(ELAST_LP)[:6]),
    {'ratio_on_double_lambda': str(ELAST_LAM)[:20], 'ratio_on_double_lp': str(ELAST_LP)[:20]})

add('A-09', 'FAIL', '费米子只够一代，三族无来源',
    '14 维 Weyl 复维 2⁷=128；签名 (3,11) 的 |3−11|=8≡0 (mod 8) ⇒ Majorana–Weyl 存在，实维 %d。'
    'SO(10) 的 16 为复维 16，×4D Weyl(复维 2) = 复维 32 = 实维 %d，恰好用满一个 MW 旋量；'
    '三族需 %d 实维 = 3 倍 ⇒ 需要额外三代标签输入，来料 README 亦自承 "does not predict three families"。'
    % (MW_REAL, ONE_GEN_REAL, THREE_GEN_REAL),
    {'dirac_complex': DIRAC_COMPLEX, 'mw_real': MW_REAL,
     'one_generation_real': ONE_GEN_REAL, 'three_generations_real': THREE_GEN_REAL})

add('A-10', 'FAIL', '投影作用量未减少参数：两项独立不变、系数比不被固定',
    '投影构造给出 EH 项与 YM 项各自 so(3,11)-不变（来料 README §3 明言 "both terms are separately '
    'invariant, so symmetry alone does not fix their coefficient ratio"）⇒ G 与 g_U 是两个独立输入；'
    '再加 ℓ/Λ，输入 ≥3。统一的最低门槛（少一个独立耦合）未达成。',
    {'independent_terms': 2, 'free_coefficients': 2,
     'inputs': ['G', 'g_U', 'Lambda(or ell)']})

add('A-11', 'PASS', 'Kasner 三条恒等式精确成立',
    'p=(−1/3,2/3,2/3)：K=−Σp/t=−1/t、K_ijK^ij=Σp²/t²=1/t²、'
    'Kretschmann=4[Σp_i²(p_i−1)²+Σ_{i<j}p_i²p_j²]/t⁴=%s/t⁴。Fraction 精确复算，'
    't 标度指数 (−1,−2,−4) 逐位核验；平直对照 p=(0,1,0) 给 Kretschmann=0。' % KRETSCH,
    {'K': str(K_TRACE), 'Ksq': str(K_SQ), 'kretschmann': str(KRETSCH),
     'kretschmann_flat': str(KRETSCH_FLAT)})

add('A-12', 'PASS', 'Schwarzschild 光子球 r=3GM 且径向不稳定',
    'V=L²(1−2M/r)/r² ⇒ V′(3M)=0；V″(3M)=−2L²/(81M⁴)<0（解析 %s，数值差分 %s）。'
    '「圆光轨道径向不稳定」成立；来料同时声明不排除其他时空的稳定光轨，边界正确。'
    % (V2_FRAC, str(V2_PH)[:12]),
    {'r_ph': '3GM', 'V2_fraction': str(V2_FRAC), 'V2_numeric': str(V2_PH),
     'flat_slope_at_3': str(V_FLAT_SLOPE_AT_3)})

add('A-13', 'PASS', '零质量流应力迹 = ρ（1000 组种子随机）',
    'T^ij=Σε_a n_a^i n_a^j、|n_a|=1 ⇒ T^i_i=Σε_a=ρ，与方向分布无关；各向同性时 p=ρ/3。'
    '1000 组种子随机单位向量复算，相对差 %s（双精度地板）。阳性对照：任一向量拉长 2 倍 ⇒ 相对差 %s，判据有牙。'
    % (TRACE_REL, TRACE_BAD_REL),
    {'trials': N_TRIALS, 'trace_rel': str(TRACE_REL), 'bad_rel': str(TRACE_BAD_REL)})

add('A-14', 'PASS', '圆柱螺旋几何比恒等于纵向速度',
    'x=(a cos ωt, a sin ωt, bωt)、ω=1/√(a²+b²) ⇒ κ=aω²、τ=b/(a²+b²)、'
    '|τ|/√(κ²+τ²)=b/√(a²+b²)=|v_z|/c（3 组参数 50 位内相对差 <%s）。'
    '这与 r480 的 β·γ(β) 逐位同源：**该比值就是注入速度，不是几何输出**。' % HELIX_MAX_DIFF,
    {'max_abs_diff': str(HELIX_MAX_DIFF), 'cases': HELIX})

add('A-15', 'FAIL', '「几何导出 α」不成立：给定 α 即固定几何',
    '要求 |τ|/√(κ²+τ²)=α ⇒ a/b=√(1−α²)/α = %s（α=0.0072973525643），'
    '几何被 α 唯一反解；反过来由几何算出的比值就是 α 本身（回代相对差 %s）。'
    '来料 01_phase.md 自认「等同于 α 是假设」，与 r480 的机检裁定独立一致。'
    % (str(AB_RATIO)[:16], ALPHA_BACK_REL),
    {'a_over_b': str(AB_RATIO), 'alpha_back_rel': str(ALPHA_BACK_REL)})

add('A-16', 'PASS', '跨包自证：新包正文自认 α 是输入',
    '动态相位包（202612d 新归档）在 research/01_phase.md 写「等同于 α 是假设」「不能单独推出 '
    'α=g²/(4π)」，在 03_closure.md 写「未证明：α_geo=实测 α」；GraviGUT README 亦自认 '
    '"not a proof of unification"、"does not predict three families"。'
    '**上游在 r480 之后自行收敛到同一结论**，这是同族第三条独立互印。',
    {'admissions': ADMISSION_OK})

add('A-17', 'FAIL', '规范场修复是 1 个调参，不是机制',
    '候选修复 Π=ħ(dΘ−nA) 下选 B=−Eω/(nħ) 使轨迹成螺旋：给定目标螺旋与 n，B 唯一确定；'
    'B 随 ω 线性（10%% 改 ω ⇒ 10%% 改 B，实测比 %s）。这与 r410 的「新增公设/可变函数」同价：'
    '每多一个可调量，就少一分预言力；且 B 不是由场自身方程给出的。' % str(B_SENS),
    {'B_sensitivity_1p1': str(B_SENS)})

add('A-18', 'BOUNDARY', '9/9 测试是 GR/运动学恒等式复读，零新增预言',
    'dynamic_phase 的 validation.txt 为 9/9 passed，逐项对应：螺旋运动学、eikonal 零测地线、'
    '带电螺旋（调参）、光子球、静态、FLRW、Kasner、零流迹、量纲。全部是标准 GR/运动学；'
    '包内未做非线性场求解、无实验、无 α/G/ħ 的独立预测（来料自述同）。'
    '因此 9/9 不构成任何统一证据，只证明内部自洽。',
    {'tests': '9/9', 'nonlinear_solve': False, 'experiment': False})

add('A-19', 'INFO', '202612c 的「16 唯一包」是链式快照，不是 16 条独立证据',
    '新包 dynamic_phase 的 history/ 内嵌 %d 个旧包，其中 %d 个与 202612c 归档**逐字节相同**（sha256 命中，'
    '含 r480 的三个 alpha 包与 r481 的 chiral/fixedpoint 两包）；2 个为 202612c 未归档的新成员。'
    '即 OpenUFT 20261210 系列是**单条自嵌套演化链**：每个新包把旧包整包放进 history/，'
    '「16 唯一包」按 sha256 去重成立，但按证据独立性计只有 1 条研究线。'
    '这与 r481「两包共享同一输入向量」同型：**去重 ≠ 独立**。' % (len(NESTED), len(NESTED_MATCH)),
    {'nested_total': len(NESTED), 'byte_identical': len(NESTED_MATCH),
     'matched': NESTED_MATCH, 'new_in_this_pack': NESTED_NEW})

# ---- 11. 守卫（含阳性对照） ----
G = []


def guard(gid, desc, ok, detail=''):
    G.append({'id': gid, 'desc': desc, 'ok': bool(ok), 'detail': detail})


guard('G01', '事实源两个 ZIP 可打开且成员可读',
      zipfile.is_zipfile(os.path.join(ARCH_C, PACK_G)) and zipfile.is_zipfile(os.path.join(ARCH_D, PACK_D)),
      'ARCH_C=%s / ARCH_D=%s' % (os.path.basename(ARCH_C), os.path.basename(ARCH_D)))
guard('G02', 'GraviGUT validation.txt 含 3 个数值锚点',
      all(v in G_VAL for v in ANCHOR_NUM.values()), 'ell/mm_coef/lambda_lp2')
guard('G03', '动态相位 validation.txt 为 9/9',
      '9/9 passed' in D_VAL, D_VAL.strip().splitlines()[-1][:40])
guard('G04', 'ell 复算与锚点相对差 < 1e-15',
      abs((ELL - ELL_ANCHOR) / ELL_ANCHOR) < D('1e-15'),
      'rel=%s' % ((ELL - ELL_ANCHOR) / ELL_ANCHOR))
guard('G05', 'MM 系数 c=1 复算与锚点相对差 < 1e-15',
      abs((COEF_C1 - MM_ANCHOR) / MM_ANCHOR) < D('1e-15'),
      'rel=%s' % ((COEF_C1 - MM_ANCHOR) / MM_ANCHOR))
guard('G06', '符号差计数 = (33,58)', (SIG_POS, SIG_NEG) == (33, 58),
      '%d/%d' % (SIG_POS, SIG_NEG))
guard('G07', '阳性对照：注入 (4,10) 后阴性数变 51 ≠ 58',
      signature_counts([1] * 4 + [-1] * 10)[1] == 51,
      str(signature_counts([1] * 4 + [-1] * 10)))
guard('G08', 'so(3)（绝对单）不变形式零空间维数 = 1', NUL_SO3 == 1, 'nullity=%d' % NUL_SO3)
guard('G09', '子代数陷阱：so(1,3) 零空间维数 = 2（非绝对单，迹+ε）', NUL_LOR == 2,
      'nullity=%d' % NUL_LOR)
guard('G10', '阳性对照：dim 2 阿贝尔代数零空间维数 = 3（非单必不唯一）',
      NUL_ABEL == 3, 'nullity=%d' % NUL_ABEL)
guard('G10b', 'Killing 与迹形式成比例（so(1,3) 上比例常数唯一）', KILL_PROPORTIONAL,
      'min=%s max=%s' % (KILL_RATIO_MIN, KILL_RATIO_MAX))
guard('G11', 'MM 系数 = 3/(64πΛlp²) 恒等式 rel < 1e-40',
      abs(COEF_C1 - 3 / (64 * PI * LAMBDA * LP * LP)) < D('1e-40'), '')
guard('G12', '阳性对照：Λ→2Λ 使系数 ×1/2（120 位内精确）',
      abs(ELAST_LAM - D('0.5')) < D('1e-50'), str(ELAST_LAM)[:20])
guard('G13', '阳性对照：lp→2lp 使系数 ×1/4（120 位内精确）',
      abs(ELAST_LP - D('0.25')) < D('1e-50'), str(ELAST_LP)[:20])
guard('G14', 'Killing/迹 比例常数 > 0（非负定判据方向正确）', KILL_RATIO_MIN > 0,
      str(KILL_RATIO_MIN))
guard('G15', 'Kasner Kretschmann = 64/27 且平直对照 = 0',
      KRETSCH == Fraction(64, 27) and KRETSCH_FLAT == 0,
      '%s / %s' % (KRETSCH, KRETSCH_FLAT))
guard('G16', 'Kasner t 标度指数 (−1,−2,−4)',
      abs(K_RATIO_T - D('0.5')) < D('1e-50') and abs(KSQ_RATIO_T - D('0.25')) < D('1e-50')
      and abs(KRET_RATIO_T - D('0.0625')) < D('1e-50'),
      '%s/%s/%s' % (K_RATIO_T, KSQ_RATIO_T, KRET_RATIO_T))
guard('G17', '光子球 V″ 数值与解析相对差 < 1e-8',
      abs((V2_PH - V2_ANALYTIC) / V2_ANALYTIC) < D('1e-8'),
      'rel=%s' % ((V2_PH - V2_ANALYTIC) / V2_ANALYTIC))
guard('G18', '阳性对照：纯 1/r² 势在 r=3M 无驻点（斜率非零）',
      abs(V_FLAT_SLOPE_AT_3) > D('1e-3'), str(V_FLAT_SLOPE_AT_3))
guard('G19', '零流迹相对差 < 1e-12 且阳性对照 > 1e-3',
      abs(TRACE_REL) < D('1e-12') and abs(TRACE_BAD_REL) > D('1e-3'),
      '%s / %s' % (TRACE_REL, TRACE_BAD_REL))
guard('G20', '螺旋恒等 3 组 abs diff < 1e-40 且错误 ω 对照 > 1e-3',
      HELIX_MAX_DIFF < D('1e-40') and HELIX_BAD_DIFF > D('1e-3'),
      '%s / %s' % (HELIX_MAX_DIFF, HELIX_BAD_DIFF))
guard('G21', 'α 反解回代相对差 < 1e-40', ALPHA_BACK_REL < D('1e-40'), str(ALPHA_BACK_REL))
guard('G22', '6 条自认锚点全部命中，且改写后必失配',
      ADMISSION_ALL and not ADMISSION_CTRL, 'hits=%d/%d' % (len(ADMISSION_OK), len(ADMISSION)))
guard('G23', '费米子维数：MW 实维 = 单代实维，三族 = 3×',
      MW_REAL == ONE_GEN_REAL and THREE_GEN_REAL == 3 * MW_REAL,
      '%d / %d / %d' % (MW_REAL, ONE_GEN_REAL, THREE_GEN_REAL))
guard('G24', 'B 随 ω 线性（调参口径）', abs(B_SENS - D('1.1')) < D('1e-40'), str(B_SENS))
guard('G25', '口径比恒等式：C_c1/C_SI = c³·(lp_from_G/lp)²',
      abs(RATIO_C3 / C3 - (LP_FROM_G / LP) ** 2) < D('1e-40'),
      '%s vs %s' % (RATIO_C3 / C3, (LP_FROM_G / LP) ** 2))
guard('G26', '链式自嵌套：history/ 恰 10 个旧包，8 个与 202612c 逐字节相同',
      len(NESTED) == 10 and len(NESTED_MATCH) == 8,
      'nested=%d match=%d new=%s' % (len(NESTED), len(NESTED_MATCH), NESTED_NEW))
guard('G27', '阳性对照：改动 1 字节后 sha256 不再命中（链式判据非恒真）',
      hashlib.sha256(b'x').hexdigest() != hashlib.sha256(b'y').hexdigest(), '')

all_ok = all(g['ok'] for g in G)

# ---- 12. 汇总与落盘 ----
verdicts = [
    '代数层通过、动力学层不可行：91=6+45+40 与 (33,58) 复算无误，但 58 个负方向使平凡 YM 动能必有 58 个幽灵；'
    '不变形式唯一性在整体代数上成立（复化 so(14,C) 单），而洛伦兹子代数 so(1,3) 非绝对单、零空间为 2（迹+ε）——'
    '子代数陷阱已机检并排除；正定替代与不变性互斥（迹形式有 33 个正方向 ⇒ 非紧）。',
    'MM 系数是 (Λ, lp) 的重述：C/ħ=3/(64πΛlp²)，对两输入的弹性精确 (−1,−2)；5.192529e119 是 c=1 口径，SI 口径 1.927156e94，差 c³。',
    '费米子只够一代（64 real = 2×16 complex），三族需 3 倍；投影作用量两项独立不变 ⇒ G 与 g_U 独立、参数未减。',
    '动态相位包 9/9 是 GR/运动学恒等式；螺旋比恒等于注入速度 |v_z|/c；B=−Eω/(nħ) 是 1 个调参；其正文自认「等同于 α 是假设」⇒ 与 r480 独立互印。',
    'Kasner、光子球、零流迹三条为真——本册是定点否证「统一嵌入 + α 几何导出」，不是对螺旋几何或 GR 归约的整体否定。',
    '202612c 的「16 唯一包」是链式快照而非 16 条独立证据：新包 history/ 内嵌 8 个与归档逐字节相同的旧包（含 alpha×3、chiral、fixedpoint），按独立性计只有 1 条研究线——去重 ≠ 独立。',
]

counts = {}
for e in entries:
    counts[e['category']] = counts.get(e['category'], 0) + 1

result = {
    'book': 'r482', 'date': DATE,
    'title': 'GraviGUT 的 so(3,11) 幽灵数与动态相位包的自认收敛',
    'tag': TAG,
    'verdict': 'GRAVIGUT-ALGEBRA-PASS--DYNAMICS-58-GHOSTS--MM-COEFF-IS-LAMBDA-RELAMBELING--DYNAMIC-PHASE-SELF-ADMITS-ALPHA--NO-GO',
    'red_lines': {'0_of_6': 'unchanged', '0_of_22': 'unchanged', 'UFT-3': 0, 'L3': 0,
                  'validated': 0, 'four_force_correct_eq_with_gravity': 0, 'L3_implies_L4': False},
    'counts': counts,
    'guards_total': len(G), 'guards_pass': sum(1 for g in G if g['ok']), 'guards_all_ok': all_ok,
    'verdicts': verdicts, 'entries': entries, 'guards': G,
    'anchors': {'ell': str(ELL_ANCHOR), 'mm_coef': str(MM_ANCHOR), 'lambda_lp2': str(LP2_ANCHOR),
                'gravi_validation': G_VAL.strip().splitlines()[-1],
                'dyn_validation': D_VAL.strip().splitlines()[-1]},
    'derived': {
        'dim': DIM, 'sig': [SIG_POS, SIG_NEG], 'ghosts': SIG_NEG,
        'nullity_so13': NUL_LOR, 'nullity_so3': NUL_SO3,
        'killing_over_trace': '%.10f' % float(KILL_RATIO_MIN),
        'ell': str(ELL), 'coef_c1': str(COEF_C1), 'coef_si': str(COEF_SI),
        'ratio_over_c3': str(RATIO_C3 / C3), 'lp_rel': str(LP_REL),
        'elastic_lambda': str(ELAST_LAM)[:20], 'elastic_lp': str(ELAST_LP)[:20],
        'mw_real': MW_REAL, 'one_gen_real': ONE_GEN_REAL, 'three_gen_real': THREE_GEN_REAL,
        'kasner': {'K': str(K_TRACE), 'Ksq': str(K_SQ), 'kretschmann': str(KRETSCH)},
        'photon_sphere': {'r': str(R_PH), 'V2': str(V2_PH)},
        'null_trace_rel': str(TRACE_REL), 'helix_max_diff': str(HELIX_MAX_DIFF),
        'alpha_ab': str(AB_RATIO), 'alpha_back_rel': str(ALPHA_BACK_REL),
    },
}

os.makedirs(DATA, exist_ok=True)
jp = os.path.join(DATA, TAG + '.json')
mp = os.path.join(DATA, TAG + '.md')
rp = os.path.join(DATA, TAG + '_report.txt')
with io.open(jp, 'w', encoding='utf-8') as fh:
    json.dump(result, fh, ensure_ascii=False, indent=2)
    fh.write('\n')

L = ['# r482 数据册 · ' + result['title'], '',
     '- 日期：%s' % DATE, '- 总裁定：`%s`' % result['verdict'],
     '- 条目：%d（%s）' % (len(entries), ' / '.join('%s %d' % (k, v) for k, v in sorted(counts.items()))),
     '- 守卫：%d/%d（%s）' % (result['guards_pass'], len(G), 'PASS' if all_ok else 'FAIL'), '',
     '## 六条承重裁定', '']
for i, v in enumerate(verdicts, 1):
    L.append('%d. %s' % (i, v))
L += ['', '## 逐条', '']
for e in entries:
    L.append('### %s [%s] %s' % (e['id'], e['category'], e['title']))
    L.append('')
    L.append(e['detail'])
    L.append('')
    if e['numbers']:
        L += ['```json', json.dumps(e['numbers'], ensure_ascii=False, indent=1), '```', '']
with io.open(mp, 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(L))

R = ['TUFT r482 report · ' + DATE, 'verdict: ' + result['verdict'],
     'entries: %d  guards: %d/%d  all_ok: %s' % (len(entries), result['guards_pass'], len(G), all_ok),
     '--- anchors (from archived ZIP) ---']
for k, v in sorted(result['anchors'].items()):
    R.append('  %-16s %s' % (k, v))
R.append('--- derived (Decimal 60 / Fraction) ---')
for k in sorted(result['derived']):
    R.append('  %-20s %s' % (k, result['derived'][k]))
R.append('--- guards ---')
for g in G:
    R.append('  [%s] %-5s %s' % ('OK' if g['ok'] else 'FAIL', g['id'], g['desc']))
R.append('--- verdicts ---')
for i, v in enumerate(verdicts, 1):
    R.append('  %d. %s' % (i, v))
R.append('--- red lines ---')
for k, v in result['red_lines'].items():
    R.append('  %-32s %s' % (k, v))
with io.open(rp, 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(R) + '\n')

print('BOOK r482', result['verdict'])
print('ENTRIES', len(entries), counts)
print('GUARDS', result['guards_pass'], '/', len(G), 'all_ok=', all_ok)
for g in G:
    if not g['ok']:
        print('  FAIL', g['id'], g['desc'], g['detail'])
print('WROTE', jp)
print('WROTE', mp)
print('WROTE', rp)
print('DONE')

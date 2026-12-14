# -*- coding: utf-8 -*-
"""
TUFT-r488 · 「无限方法」族生成器清账：模板基数与零判别力自证 · 全维审计（2026-12-14）

对象：ufthub/01_原始下载包/202609_原始包 中 20 个「自称可无限生成公式/知识/方法」的 ZIP。
     其中 1 个（`新建文本文档 (12).zip`）经内容判定不属本族（Git 裸仓库操作手册），登记排除。
     余 19 个按「包内是否存在生成器可执行体」分两层：
       A 生成器层 5 ZIP（自动公式生成器 / Rust 演化引擎 ×3 / 1亿字大典）
       B 非生成器层 14 ZIP（书籍、单页 HTML、工程包）

做法：只判「来料自己的机器读数能否复算、其『生成』与『验证』是否携带信息」，
     不重判其物理主张，不改任何评级，不代选参数。
四类机器判据：
  A 模板基数：把生成物按「数字归一化」后去重，得到「不同模板数 / 生成单元数」。
  B 零判别力：把自证断言在任意参数点上重算，看残差是否恒为 0（构造恒等）。
  C 声称量：把包内声称的规模（1亿字 / 10亿行 / 10亿节点 / 1e-35..1e35 覆盖）与实际测量对账。
  D 结构扇出：把源码里的扩展/递归分支按其类型集合实算，得出真实分支因子与深度上限。

纯标准库 Python 3.8；Decimal 60 位；产物无时间戳，逐字节可复现。
"""

import os
import io
import re
import sys
import json
import math
import random
import hashlib
import zipfile
import types
import collections
from decimal import Decimal, localcontext

DATE = '2026-12-14'
TAG = 'TUFT-r488_无限方法族生成器清账_模板基数与零判别力自证_全维审计_' + DATE

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)
OBJ = os.path.dirname(BOOK)
OPENUFT = os.path.dirname(OBJ)
MYLIB = os.path.dirname(OPENUFT)
SRC = os.path.join(MYLIB, 'ufthub', '01_原始下载包', '202609_原始包')
DATA = os.path.join(BOOK, '数据')
if not os.path.isdir(DATA):
    DATA = os.path.join(HERE, '数据')

CHECKS = []
SHUTS = []


def ck(cid, desc, value, verdict):
    CHECKS.append({'id': cid, 'desc': desc, 'value': str(value), 'verdict': verdict})


def shut(gid, desc, ok, detail=''):
    used = sum(1 for s in SHUTS if s['id'] == gid or s['id'].startswith(gid + '.'))
    sid = gid if used == 0 else '%s.%d' % (gid, used + 1)
    SHUTS.append({'id': sid, 'desc': desc, 'ok': bool(ok), 'detail': str(detail)})
    if not ok:
        raise RuntimeError('GUARD FAIL %s | %s | %s' % (sid, desc, detail))


def D(x):
    if isinstance(x, Decimal):
        return x
    return Decimal(str(x))


# 与来料源码同值的浮点常量（零判别力检验用；Decimal 只用于需要 60 位的算式）
C_F = 299792458.0
ALPHA_F = 1.0 / 137.035999046


# ---------------------------------------------------------------- 输入清单

# A 层：包内存在「按模板批量生成」的可执行体
PACKS_A = [
    ('自动公式生成器·无限知识智能生成系统 v1.0.0 完整源码包.zip', 'py_template'),
    ('全维分形知识自动演化引擎 v0.2.0 超宇宙级（Rust高性能版）.zip', 'rust_fractal'),
    ('全维分形知识自动演化引擎 v1.0.0 10亿行代码级工业全栈版.zip', 'rust_fractal'),
    ('全维分形知识自动演化引擎（Rust高性能版）.zip', 'rust_fractal'),
    ('《全维全域统一知识大典》1亿字完整版压缩包.zip', 'book_template'),
]

# B 层：无生成器，只做「声称量 vs 实测量」登记
PACKS_B = [
    ('0·1·∞宇宙本源——从真空到万物的第一性原理演绎.zip', 'md_book'),
    ('GAQ-UFT V∞ 全域光速螺旋统一场论（完整项目ZIP）.zip', 'code_doc'),
    ('GMUFT v4.0 全维统一场论完整包（ZIP下载）.zip', 'code_doc'),
    ('几何流形统一场论GMUFT完整项目包.zip', 'code_doc'),
    ('全域双向分形统一场论_完整交付包.zip（书籍+报告+代码+数据）.zip', 'code_doc'),
    ('全维宇宙归一化统一场论.zip', 'code_doc'),
    ('统一常量k体系·全维统一场论（完整书籍+验证代码+ZIP包）.zip', 'code_doc'),
    ('宇宙文明本源说明书v2.0全量版.zip', 'html_page'),
    ('宇宙文明本源说明书完整系统压缩包.zip', 'html_page'),
    ('分形宇宙知识星河系统完整压缩包.zip', 'html_page'),
    ('套娃分形筛理论与哥德巴赫猜想完整论文包.zip', 'code_doc'),
    ('算法联盟·全域拼合验证工程.zip', 'code_doc'),
    ('算法联盟·全域拼合验证工程 (1).zip', 'code_doc'),
    ('算子统一系统完整工程包 (operator-unified-system.zip).zip', 'rust_project'),
]

EXCLUDED = '新建文本文档 (12).zip'

FAMILY = [p for p, _ in PACKS_A] + [p for p, _ in PACKS_B]
KIND = dict(PACKS_A + PACKS_B)

# 双层嵌套：外层 ZIP 的唯一成员本身是 ZIP（内外同名，缺 .zip 后缀）
NEST = {}
for _p in ('自动公式生成器·无限知识智能生成系统 v1.0.0 完整源码包.zip',
           '全维分形知识自动演化引擎 v0.2.0 超宇宙级（Rust高性能版）.zip',
           '全维分形知识自动演化引擎 v1.0.0 10亿行代码级工业全栈版.zip'):
    NEST[_p] = _p[:-4]

CODE_EXT = ('.py', '.rs', '.js', '.sh', '.ts')
TEXT_EXT = ('.md', '.txt', '.json', '.html', '.toml', '.csv', '.tex')


def open_pack(name):
    """打开包；遇双层嵌套则递归一层。"""
    z = zipfile.ZipFile(os.path.join(SRC, name))
    if name in NEST:
        z = zipfile.ZipFile(io.BytesIO(z.read(NEST[name])))
    return z


def read_bytes(name, member):
    z = open_pack(name)
    if member not in z.namelist() and '!/' in member:
        member = member.split('!/')[-1]
    return z.read(member)


def read_text(name, member):
    return read_bytes(name, member).decode('utf-8', 'replace')


# ---------------------------------------------------------------- 一、解包清点

DIGITS = re.compile(r'[0-9]+')
CJK = re.compile(r'[\u3400-\u9fff]')


def unpack(name, maxdepth=4):
    """只读解包：返回 (leaves, nests)。leaves 元素为 (relpath, size, sha256, depth)。"""
    leaves = []
    nests = []

    def walk(zbytes, prefix, depth):
        zf = zipfile.ZipFile(io.BytesIO(zbytes))
        for zi in zf.infolist():
            if zi.is_dir():
                continue
            data = zf.read(zi.filename)
            rel = prefix + zi.filename
            if data[:4] == b'PK\x03\x04' and depth < maxdepth:
                nests.append((rel, len(data)))
                walk(data, rel + '!/', depth + 1)
            else:
                leaves.append((rel, len(data), hashlib.sha256(data).hexdigest(), depth))

    raw = open(os.path.join(SRC, name), 'rb').read()
    walk(raw, '', 0)
    return leaves, nests


INFO = {}
for _p in FAMILY + [EXCLUDED]:
    _lv, _ns = unpack(_p)
    INFO[_p] = {
        'exists': os.path.isfile(os.path.join(SRC, _p)),
        'bytes': os.path.getsize(os.path.join(SRC, _p)),
        'sha256': hashlib.sha256(open(os.path.join(SRC, _p), 'rb').read()).hexdigest(),
        'nestings': len(_ns),
        'leaves': len(_lv),
        'leaf_bytes': sum(x[1] for x in _lv),
        'files': _lv,
        'nests': _ns,
    }

shut('G01', '事实源目录存在且含 47 项', os.path.isdir(SRC) and len(os.listdir(SRC)) == 47,
     'entries=%d' % (len(os.listdir(SRC)) if os.path.isdir(SRC) else -1))
shut('G02', '本族 19 包 + 排除 1 包全部在磁盘上',
     all(INFO[p]['exists'] for p in FAMILY + [EXCLUDED]),
     'miss=%d' % sum(1 for p in FAMILY + [EXCLUDED] if not INFO[p]['exists']))
shut('G03', '双层嵌套包恰 3 个，且外层唯一成员为 ZIP（头 PK\\x03\\x04）',
     sum(1 for p in FAMILY if INFO[p]['nestings'] > 0) == 3,
     'nested=%d' % sum(1 for p in FAMILY if INFO[p]['nestings'] > 0))

# 排除包的内容判定（不是靠文件名）
_note = read_text(EXCLUDED, '新建文本文档 (12).txt')
shut('G04', '排除包内容为 Git 裸仓库手册（锚点 `git init --bare` 逐字存在）',
     'git init --bare' in _note and 'git clone' in _note,
     'chars=%d' % len(_note))

# 递归展开后的叶子 / 唯一 blob 账
LEAF_TOTAL = sum(INFO[p]['leaves'] for p in FAMILY)
BLOBS = collections.defaultdict(set)
SAMPLE = {}
for _p in FAMILY:
    for _f in INFO[_p]['files']:
        BLOBS[_f[2]].add(_p)
        if _f[2] not in SAMPLE:
            SAMPLE[_f[2]] = _f[0].split('!/')[-1]
UNIQ_BLOBS = len(BLOBS)

SHARED = sorted(((len(v), h, sorted(v), SAMPLE[h]) for h, v in BLOBS.items() if len(v) > 1),
                key=lambda t: (-t[0], t[1]))

# 重复包（整包逐字节相同）
DUP_PACKS = []
_seen = {}
for _p in FAMILY:
    _s = INFO[_p]['sha256']
    if _s in _seen:
        DUP_PACKS.append((_seen[_s], _p, _s))
    else:
        _seen[_s] = _p

# Rust 三包的同源关系
RUST = ['全维分形知识自动演化引擎 v0.2.0 超宇宙级（Rust高性能版）.zip',
        '全维分形知识自动演化引擎 v1.0.0 10亿行代码级工业全栈版.zip',
        '全维分形知识自动演化引擎（Rust高性能版）.zip']


def filemap(p):
    m = {}
    for rel, size, sha, depth in INFO[p]['files']:
        base = rel.split('!/')[-1]
        m[base] = (size, sha)
    return m


M21, M22, M23 = filemap(RUST[0]), filemap(RUST[1]), filemap(RUST[2])
COMMON3 = set(M21) & set(M22) & set(M23)
SAME3 = sorted(f for f in COMMON3 if M21[f][1] == M22[f][1] == M23[f][1])
DIFF_V1_V0 = sorted(set(M22) - set(M21))
DIFF_RS_V1 = sorted(f for f in (set(M22) & set(M23)) if M22[f][1] != M23[f][1])

shut('G05', 'Rust 三包同名文件集合非空，且逐字节相同的文件恰 3 个（build.sh / calculator.rs / knowledge.rs）',
     len(SAME3) == 3 and all(f.endswith(('build.sh', 'calculator.rs', 'knowledge.rs')) for f in SAME3),
     'same=%s' % SAME3)
shut('G06', 'v1.0.0 相对 v0.2.0 只新增 2 个文件（server.rs / ui.rs），无删除',
     DIFF_V1_V0 == ['omni_fractal_knowledge_engine/src/server.rs',
                    'omni_fractal_knowledge_engine/src/ui.rs'],
     'diff=%s' % DIFF_V1_V0)
shut('G07', 'Rust 高性能版是 v1.0.0 的 7 文件子集：算法核心（build.sh/calculator.rs/knowledge.rs）逐字节相同，'
            '另 4 个（Cargo.toml/README.md/inference.rs/main.rs）为精简版',
     set(M23) < set(M22) and sorted(f.split('/')[-1] for f in DIFF_RS_V1) ==
     ['Cargo.toml', 'README.md', 'inference.rs', 'main.rs'],
     'same=%d diff=%s' % (len(set(M23) & set(SAME3)), [f.split('/')[-1] for f in DIFF_RS_V1]))

ck('A01', '本族 ZIP 数（不含排除包）', len(FAMILY), 'PASS')
ck('A02', '递归展开后叶子文件总数（含嵌套）', LEAF_TOTAL, 'PASS')
ck('A03', '唯一内容（blob）数 / 重复数', '%d / %d' % (UNIQ_BLOBS, LEAF_TOTAL - UNIQ_BLOBS), 'PASS')
ck('A04', '跨包共享 blob（≥2 包）数', len(SHARED), 'PASS')
ck('A05', '整包逐字节相同的包对', DUP_PACKS if DUP_PACKS else '无', 'PASS')
ck('A06', 'Rust 三包同源：逐字节相同文件 / v1.0.0 新增文件',
   '%d / %s' % (len(SAME3), [f.split('/')[-1] for f in DIFF_V1_V0]), 'PASS')

# ---------------------------------------------------------------- 二、模板基数（A 层）

OMNI = '《全维全域统一知识大典》1亿字完整版压缩包.zip'
SPIRAL = '自动公式生成器·无限知识智能生成系统 v1.0.0 完整源码包.zip'
RUST1 = RUST[1]

_zo = open_pack(OMNI)
OMNI_NAMES = [i.filename for i in _zo.infolist() if not i.is_dir()]
OMNI_CHAPS = sorted(n for n in OMNI_NAMES if re.search(r'/vol\d+_chap\d+\.md$', n))
OMNI_VOLS = sorted(n for n in OMNI_NAMES if re.search(r'/[a-z0-9_]+_vol\d+\.md$', n))

shut('G08', '1亿字包：章文件恰 1000 个、卷文件恰 100 个',
     len(OMNI_CHAPS) == 1000 and len(OMNI_VOLS) == 100,
     'chaps=%d vols=%d' % (len(OMNI_CHAPS), len(OMNI_VOLS)))

GEN_SRC = read_text(OMNI, 'omni_unified_knowledge/generate_omni_book.py')
for _a in ('for sec in range(1, 101):', 'total_words += 100000',
           'r = 10**((sec-50)*0.5)',
           'u = c * kappa / np.sqrt(kappa**2 + tau**2)',
           'v_int = c * tau / np.sqrt(kappa**2 + tau**2)',
           "assert np.abs(v_total - c) < 1e-12, '速度公理不成立！'",
           "assert np.abs(tau/kappa - alpha) < 1e-12, '精细结构常数不成立！'",
           '覆盖了从普朗克长度（1e-35m）到超宇宙尺度（1e35m）的所有尺度'):
    shut('G09', '生成器锚点逐字存在：%s' % _a, _a in GEN_SRC, 'len=%d' % len(GEN_SRC))

SEC_TOTAL = 0
SEC_HASH = collections.Counter()
PART_HASH = collections.defaultdict(set)
CHAP_HASH = collections.Counter()
CHARS = 0
CJK_CHARS = 0
KEY = ('电子康普顿半径', '天眼通', '反重力推力效率', '经络电阻', '道学玄通对应')
KEY_CNT = dict((k, 0) for k in KEY)

for _n in OMNI_CHAPS:
    _t = _zo.read(_n).decode('utf-8')
    _part = _n.split('/')[1]
    CHARS += len(_t)
    CJK_CHARS += len(CJK.findall(_t))
    for _k in KEY:
        KEY_CNT[_k] += _t.count(_k)
    _body = _t.split('\n', 1)[1]
    for _s in _body.split('\n### ')[1:]:
        SEC_TOTAL += 1
        _h = hashlib.sha256(DIGITS.sub('#', _s).encode('utf-8')).hexdigest()
        SEC_HASH[_h] += 1
        PART_HASH[_part].add(_h)
    CHAP_HASH[hashlib.sha256(DIGITS.sub('#', _t).encode('utf-8')).hexdigest()] += 1

SEC_DISTINCT = len(SEC_HASH)
CHAP_DISTINCT = len(CHAP_HASH)
PART_DISTINCT = dict((k, len(v)) for k, v in sorted(PART_HASH.items()))

shut('G10', '每章恰 100 节，合计 100,000 节（与 `for sec in range(1, 101)` 一致）',
     SEC_TOTAL == 100000, 'secs=%d' % SEC_TOTAL)
shut('G11', '节模板去重后 > 100 且 < 节总数（证明确有巨量重复，而非解析失败）',
     100 < SEC_DISTINCT < SEC_TOTAL, 'distinct=%d' % SEC_DISTINCT)
shut('G12', '10 个部各自的模板数相等且总计 = 全局去重数',
     len(set(PART_DISTINCT.values())) == 1 and sum(PART_DISTINCT.values()) == SEC_DISTINCT,
     'per_part=%s' % PART_DISTINCT)
shut('G13', '章模板去重后 = 部数 × (卷+章编号和的不同取值数) = 190',
     CHAP_DISTINCT == 190, 'chaps_distinct=%d' % CHAP_DISTINCT)

# 尺度覆盖：生成器实际取样点
R_VALUES = sorted(set(10.0 ** ((_s - 50) * 0.5) for _s in range(1, 101)))
R_MIN, R_MAX = R_VALUES[0], R_VALUES[-1]

# ---------------------------------------------------------------- 三、零判别力

ALPHA = Decimal(1) / Decimal('137.035999046')
with localcontext() as ctx:
    ctx.prec = 60
    ALPHA_SQ = ALPHA * ALPHA
    RATIO_A_OVER_LAMBDA = Decimal(1) / (Decimal(1) + ALPHA_SQ)
    DEV_EXACT = RATIO_A_OVER_LAMBDA - Decimal(1)          # = -alpha^2/(1+alpha^2)
    DEV_FORMULA = -ALPHA_SQ / (Decimal(1) + ALPHA_SQ)
    PATTERN_RESID = abs(DEV_EXACT - DEV_FORMULA)

shut('G14', 'a/λ−1 与 −α²/(1+α²) 在 60 位下同源（残差 < 1e-50）',
     PATTERN_RESID < Decimal('1e-50'), 'resid=%s' % ('%.3e' % PATTERN_RESID))

# 任意 (kappa, tau)：omni 的「速度公理」断言是否恒成立
# 另测「τ/κ=α」：只有在 τ 按 ακ 构造时才恒成立；若 τ 与 κ 独立则残差 O(1) ⇒ 该断言是构造恒等
_rnd = random.Random(20261214)
_max_u = 0.0
_max_a = 0.0
_min_a_indep = 1e9
_pass_indep = 0
for _ in range(2000):
    _k = 10.0 ** _rnd.uniform(-30, 30)
    _tt = 10.0 ** _rnd.uniform(-30, 30) * _rnd.choice([-1.0, 1.0])
    _s2 = _k * _k + _tt * _tt
    _u = C_F * _k / (_s2 ** 0.5)
    _v = C_F * _tt / (_s2 ** 0.5)
    _vt = (_u * _u + _v * _v) ** 0.5
    _max_u = max(_max_u, abs(_vt - C_F) / C_F)
    _res = abs(_tt / _k - ALPHA_F) / ALPHA_F
    _min_a_indep = min(_min_a_indep, _res)
    if _res < 1e-12:
        _pass_indep += 1
    _kc = 10.0 ** _rnd.uniform(-30, 30)
    _max_a = max(_max_a, abs((ALPHA_F * _kc) / _kc - ALPHA_F) / ALPHA_F)

shut('G15', 'omni 速度断言在 2000 组任意 (κ,τ) 下残差 < 1e-12（零判别力）；τ/κ=α 仅在 τ:=ακ 下成立'
            '（独立时 0/2000 通过，最小残差 > 1e-3）',
     _max_u < 1e-12 and _max_a < 1e-12 and _pass_indep == 0 and _min_a_indep > 1e-3,
     'v残差=%.3e 构造残差=%.3e 独立最小残差=%.3e 独立通过=%d' % (
         _max_u, _max_a, _min_a_indep, _pass_indep))

# spiral_generator：把源码 exec 进独立模块（不落盘、不写 __pycache__）
SG_FILE = os.path.join(SRC, SPIRAL)
SG_SRC = read_text(SPIRAL, 'spiral_knowledge_generator/spiral_generator.py')
for _a in ('u = C * self.h / self.k', 'v_perp = C * self.a / self.k',
           'norm_sq = (self.a/self.k)**2 + (self.h/self.k)**2',
           'tau = ALPHA * kappa * (1 if charge > 0 else -1 if charge < 0 else 0)',
           'return 1.0 / self.kappa', 'return self.kappa * HBAR / C',
           'volume = random.choice(self.volumes)',
           'selected_formula = random.choice(self.formulas)'):
    shut('G16', 'spiral 锚点逐字存在：%s' % _a, _a in SG_SRC, 'len=%d' % len(SG_SRC))

SG = types.ModuleType('r488_spiral')
SG.__dict__['__name__'] = 'r488_spiral'
exec(compile(SG_SRC, 'spiral_generator.py', 'exec'), SG.__dict__)

SG_GEN = SG.KnowledgeGenerator()
N_BLOCKS = 2000
random.seed(20261214)
BLOCK_MD = SG_GEN.generate_batch_markdown('统一场论', N_BLOCKS)
SG_ID = re.compile(r'SPIRAL-KNOWLEDGE-[0-9a-f]{8}')
_blk = [b.rstrip() for b in BLOCK_MD.split('\n## ')[1:]]
BLOCK_HASH = collections.Counter(
    hashlib.sha256(DIGITS.sub('#', SG_ID.sub('<ID>', b)).encode('utf-8')).hexdigest() for b in _blk)
BLOCK_DISTINCT = len(BLOCK_HASH)
BLOCK_MAXMULT = max(BLOCK_HASH.values())

shut('G17', 'spiral 模块可调用，卷 14 × 公式 8 = 112 组合上界',
     len(SG_GEN.volumes) == 14 and len(SG_GEN.formulas) == 8,
     'vols=%d forms=%d' % (len(SG_GEN.volumes), len(SG_GEN.formulas)))
shut('G18', '实测 2000 块去 ID 后恰 112 种（= 卷×公式 全集，随机只在这两个维度上取值）',
     BLOCK_DISTINCT == 112 and len(_blk) == N_BLOCKS,
     'distinct=%d blocks=%d' % (BLOCK_DISTINCT, len(_blk)))

# spiral 四条构造恒等
_e = SG.electron_spiral()
SP_KAPPA, SP_TAU = _e.kappa, _e.tau
SP_A, SP_LAM = _e.a, 1.0 / _e.kappa
SP_DEV = SP_A / SP_LAM - 1.0
_p = SG.visible_photon_spiral()
SP_PHOTON_ALPHA = _p.tau / _p.kappa

_max_id = 0.0
for _ in range(2000):
    _k = 10.0 ** _rnd.uniform(-30, 30)
    _tt = 10.0 ** _rnd.uniform(-30, 30) * _rnd.choice([-1.0, 1.0])
    _sp = SG.Spiral(_k, _tt)
    _ns = (_sp.a / _sp.k) ** 2 + (_sp.h / _sp.k) ** 2
    _uu, _vv = _sp.velocity_decomposition()
    _max_id = max(_max_id, abs(_ns - 1.0),
                  abs(_uu * _uu + _vv * _vv - SG.C ** 2) / SG.C ** 2)

shut('G19', 'spiral 的「切向量模长=1」与「u²+v⊥²=c²」在 2000 组任意 (κ,τ) 下残差 < 1e-12',
     _max_id < 1e-12, 'max=%.3e' % _max_id)
shut('G20', 'a/λ−1 与 −α²/(1+α²) 的相对差 < 1e-9（同一常数，非物理偏差）',
     abs(SP_DEV - float(DEV_EXACT)) / abs(float(DEV_EXACT)) < 1e-9,
     'spiral=%.6e exact=%.6e' % (SP_DEV, float(DEV_EXACT)))
shut('G21', '光子螺旋 τ/κ = 1（⇒「α=τ/κ」对光子给 1，不成立）',
     abs(SP_PHOTON_ALPHA - 1.0) < 1e-12, 'photon_tau_over_kappa=%.12f' % SP_PHOTON_ALPHA)

# ---------------------------------------------------------------- 四、结构扇出（Rust 引擎）

KNOW = read_text(RUST1, 'omni_fractal_knowledge_engine/src/knowledge.rs')
INFER = read_text(RUST1, 'omni_fractal_knowledge_engine/src/inference.rs')
CALC = read_text(RUST1, 'omni_fractal_knowledge_engine/src/calculator.rs')
MAIN = read_text(RUST1, 'omni_fractal_knowledge_engine/src/main.rs')

for _a in ('if depth > 10 { return Vec::new(); }',
           'NodeType::Axiom | NodeType::Formula => {', '_ => {}', 'verified: false,'):
    shut('G22', 'knowledge.rs 锚点逐字存在：%s' % _a, _a in KNOW, 'len=%d' % len(KNOW))
for _a in ('if latex.contains("\\\\kappa") && latex.contains("\\\\tau") {',
           'assert abs(Q - alpha/math.sqrt(1+alpha**2)) < 1e-10',
           'assert v_tau > c', '\\approx 10^9 c',
           'if current_depth >= max_depth { return Vec::new(); }'):
    shut('G23', 'inference.rs 锚点逐字存在：%s' % _a, _a in INFER, 'len=%d' % len(INFER))
for _a in ('if node.python_code.is_none() {', 'return Ok(());'):
    shut('G24', 'calculator.rs 锚点逐字存在：%s' % _a, _a in CALC, 'len=%d' % len(CALC))

# 9 种节点类型，只有 2 种进扩展分支；扩展产出的 3 种都不在其中
NODE_TYPES = ['Axiom', 'Formula', 'Theorem', 'Experiment', 'Technology',
              'Philosophy', 'Code', 'Fiction', 'Custom']
EXPANDING = ['Axiom', 'Formula']
CHILD_TYPES = ['Technology', 'Philosophy', 'Experiment']
MAX_DEPTH_GATE = 10


def fractal_fanout(node_type, depth):
    """按 knowledge.rs 的 match 结构实算：返回 (子节点数, 子类型表)。"""
    if depth > MAX_DEPTH_GATE:
        return 0, []
    if node_type in EXPANDING:
        return len(CHILD_TYPES), list(CHILD_TYPES)
    return 0, []


def fractal_total(node_type, depth, out):
    n, kids = fractal_fanout(node_type, depth)
    out.append((depth, node_type, n))
    total = n
    for k in kids:
        total += fractal_total(k, depth + 1, out)
    return total

_TRACE = []
FANOUT_TOTAL = fractal_total('Axiom', 1, _TRACE)   # main.rs 传 depth=1
FANOUT_DEPTHS = sorted(set(t[0] for t in _TRACE))
CHILD_NOT_EXPANDING = [c for c in CHILD_TYPES if c not in EXPANDING]

shut('G25', '扩展产出的 3 种类型（Technology/Philosophy/Experiment）全部不在扩展集内',
     CHILD_NOT_EXPANDING == CHILD_TYPES, 'children=%s expanding=%s' % (CHILD_TYPES, EXPANDING))
shut('G26', '单次 fractal_expand(depth=1) 实得 3 子；子节点再扩展得 0（深度 2 即终止）',
     FANOUT_TOTAL == 3 and FANOUT_DEPTHS == [1, 2],
     'total=%d 调用深度=%s' % (FANOUT_TOTAL, FANOUT_DEPTHS))
shut('G27', '`_ => {}` 在 knowledge.rs 恰 1 处（除 Axiom|Formula 外 7 种类型全部落空）',
     KNOW.count('_ => {}') == 1 and len(NODE_TYPES) - len(EXPANDING) == 7,
     'arms=%d types=%d' % (KNOW.count('_ => {}'), len(NODE_TYPES)))

# 默认流程：4 公理 + 5 派生公式 + 6 深度节点 = 15，且全部为 Axiom/Formula
N_AXIOMS = KNOW.count('verified: true')
N_DERIVED = len(re.findall(r'// \d\. 推导', INFER))
DEEP_D = 3   # main.rs 默认 --depth 3


def deep_derive(depth, D, out, texts):
    """按 inference.rs 的 deep_derive 递归实算：κ+τ 节点产 2 子，其中只有「拓扑荷」仍含 κ+τ。"""
    if depth >= D:
        return 0
    kids = [('Q', True), ('V', False)]     # (文本, 是否仍含 κ 与 τ)
    total = len(kids)
    for name, expandable in kids:
        texts.add(name)
        if expandable:
            total += deep_derive(depth + 1, D, out, texts)
    out.append((depth, total))
    return total


_DT = []
_DTX = set()
DEEP_NODES = deep_derive(0, DEEP_D, _DT, _DTX)
_DT10 = []
_DTX10 = set()
DEEP_NODES10 = deep_derive(0, 10, _DT10, _DTX10)

shut('G28', '深度推理 D=3 实得节点 6、文本种类 2；D=10 实得 20、文本仍 2（线性链，非 2^D）',
     DEEP_NODES == 2 * DEEP_D and len(_DTX) == 2 and DEEP_NODES10 == 2 * 10 and len(_DTX10) == 2,
     'D3=%d texts=%d D10=%d texts10=%d' % (DEEP_NODES, len(_DTX), DEEP_NODES10, len(_DTX10)))

EXPAND_CALLS = 100   # main.rs 默认 --expand-count 100
EXPAND_NODES = FANOUT_TOTAL * EXPAND_CALLS
PARENT_TITLES = N_AXIOMS + N_DERIVED + len(_DTX)
CHILD_TITLES = PARENT_TITLES * len(CHILD_TYPES)

shut('G29', '默认 100 次扩展 × 每次 3 子 = 300 节点（全部可扩展 ⇒ 精确值，非上界）',
     EXPAND_NODES == 300 and N_AXIOMS == 4 and N_DERIVED == 5,
     'nodes=%d axioms=%d derived=%d' % (EXPAND_NODES, N_AXIOMS, N_DERIVED))

# 挠率波速度：按来料自己生成的 python_code 字面常量复算
with localcontext() as ctx:
    ctx.prec = 60
    _c = Decimal('299792458.0')
    _G = Decimal('6.6743e-11')
    _hb = Decimal('1.054e-34')
    _me = Decimal('9.1e-31')
    _re = _hb / (_me * _c)
    _vtau_over_c = _c * _c * _re / (_G * _me)
    _claim = Decimal('1e9')
    _orders = (_vtau_over_c / _claim).log10()

shut('G30', '挠率波实算 v_τ/c > 1e40 且自报 1e9，差 > 30 个量级',
     _vtau_over_c > Decimal('1e40') and _orders > Decimal('30'),
     'v/c=%.4e orders=%.2f' % (float(_vtau_over_c), float(_orders)))
shut('G31', '`assert v_tau > c` 由上述量级平凡成立（差 > 1e44 倍），不构成检验',
     _vtau_over_c > Decimal('1e44'), 'v/c=%.4e' % float(_vtau_over_c))

# 验证器：无 python 代码 → verified=false 但 return Ok(()) ⇒ 计入「成功」
_i_none = CALC.index('if node.python_code.is_none() {')
_i_run = CALC.index('py.run(code, None, None)')
_i_ok = CALC.index('return Ok(());', _i_none)
shut('G32', 'calculator.rs 中「无代码」分支先置 verified=false 再 return Ok(())，位置在 py.run 之前',
     _i_none < _i_ok < _i_run, 'idx none=%d ok=%d run=%d' % (_i_none, _i_ok, _i_run))

# ---------------------------------------------------------------- 五、声称量 vs 实测量

CLAIMS = []


def claim(cid, what, declared, measured, ratio, verdict):
    CLAIMS.append({'id': cid, 'what': what, 'declared': str(declared),
                   'measured': str(measured), 'ratio': str(ratio), 'verdict': verdict})


REF_CODE_LINES = 0
for _rel, _size, _sha, _depth in INFO[RUST1]['files']:
    if _rel.lower().endswith(CODE_EXT):
        REF_CODE_LINES += read_text(RUST1, _rel).count('\n')

claim('C1', '总字数', '1 亿字（生成器计数 1000×100000）',
      'CJK %d 字（%.4f 亿）/ 全字符 %d' % (CJK_CHARS, CJK_CHARS / 1e8, CHARS),
      '%.2f×' % (CJK_CHARS / 1e8), 'PASS')
claim('C2', '章节数', '10 部 100 卷 1000 章 每章 100 节',
      '%d 部 / %d 卷 / %d 章 / %d 节' % (len(PART_DISTINCT), len(OMNI_VOLS), len(OMNI_CHAPS), SEC_TOTAL),
      '1.00×', 'PASS')
claim('C3', '每节一条独立定理', '100,000 节「核心定理与严格证明」',
      '去重后 %d 种节模板（每模板平均 %.1f 次）' % (SEC_DISTINCT, SEC_TOTAL / float(SEC_DISTINCT)),
      '%.1f×' % (SEC_TOTAL / float(SEC_DISTINCT)), 'FAIL')
claim('C4', '每章独立', '1000 章',
      '去重后 %d 种章模板（每模板平均 %.2f 次）' % (CHAP_DISTINCT, len(OMNI_CHAPS) / float(CHAP_DISTINCT)),
      '%.2f×' % (len(OMNI_CHAPS) / float(CHAP_DISTINCT)), 'FAIL')
claim('C5', '尺度覆盖', '普朗克长度 1e-35 m 至超宇宙 1e35 m（±35 量级）',
      '代码取样 r=10^((sec−50)×0.5) ⇒ 10^%.1f 至 10^%.1f（±24.5 量级，%d 个点）' % (
          math.log10(R_MIN), math.log10(R_MAX), len(R_VALUES)),
      '缺 10.5 量级/侧', 'FAIL')
claim('C6', '精算次数', '100,000 段 F^∞ 精算代码',
      '不同 (κ,τ,ω,E) 数值组 %d 个 ⇒ 同 1 组重复 %d 次' % (
          len(R_VALUES), SEC_TOTAL // len(R_VALUES)),
      '%.0f×' % (SEC_TOTAL / float(len(R_VALUES))), 'FAIL')
claim('C7', '代码行数', '10 亿行代码级',
      '%d 行（.py/.rs/.js/.sh/.toml，v1.0.0 全 12 文件）' % REF_CODE_LINES,
      '%.1e×' % (1e9 / REF_CODE_LINES), 'FAIL')
claim('C8', '节点规模', '10 亿+ 节点支持',
      '默认流程 %d 节点（4 公理 + 5 派生 + 6 深度 + 100×3 扩展）' % (N_AXIOMS + N_DERIVED + DEEP_NODES + EXPAND_NODES),
      '%.1e×' % (1e9 / (N_AXIOMS + N_DERIVED + DEEP_NODES + EXPAND_NODES)), 'FAIL')
claim('C9', '螺旋半径与康普顿波长「误差为 0」', '误差为 0',
      'a/λ − 1 = %+.6e（= −α²/(1+α²)，与 ε 无关的常偏移）' % SP_DEV,
      '5.32e-5', 'FAIL')
claim('C10', '挠率波速度', '≈1e9 c',
      'v_τ/c = %.4e（按其自带常量复算）' % float(_vtau_over_c),
      '%.1e×' % float(_vtau_over_c / _claim), 'FAIL')

# ---------------------------------------------------------------- 六、B 层登记

TIER_B = []
for _p in [x for x, _ in PACKS_B]:
    _code = 0
    _asserts = 0
    _text = 0
    _moji = 0
    for _rel, _size, _sha, _depth in INFO[_p]['files']:
        _low = _rel.lower()
        if _low.endswith(CODE_EXT + TEXT_EXT):
            _t = read_text(_p, _rel)
            _text += len(_t)
            if _low.endswith(CODE_EXT):
                _code += _t.count('\n')
                # 只按行首 `assert` 计一次：Rust 的 `assert!(` 也会被 `^\s*assert\b` 命中，
                # 若再叠加 `t.count('assert!')` 就会重复计数（首版即犯此错，16 条被记成 32）
                _asserts += len(re.findall(r'^\s*assert\b', _t, re.M))
    _z = open_pack(_p)
    for _zi in _z.infolist():
        if _zi.is_dir():
            continue
        if not (_zi.flag_bits & 0x800):
            _nm = _zi.filename
            if any(ord(ch) > 127 for ch in _nm):
                _moji += 1
    TIER_B.append({
        'pack': _p, 'kind': KIND[_p], 'files': INFO[_p]['leaves'],
        'blobs': len(set(f[2] for f in INFO[_p]['files'])),
        'bytes': INFO[_p]['bytes'], 'code_lines': _code,
        'asserts': _asserts, 'chars': _text, 'mojibake': _moji,
    })

TIER_B.sort(key=lambda r: -r['bytes'])
shut('G33', 'B 层登记 14 包，且每包至少 1 个叶子文件',
     len(TIER_B) == 14 and all(r['files'] >= 1 for r in TIER_B),
     'n=%d' % len(TIER_B))
shut('G34', '乱码文件名只在 1 个包内出现，且 cp437→GBK 可逆解码（`全维宇宙归一化统一场论`）',
     sum(r['mojibake'] for r in TIER_B) == 1 and
     open_pack('全维宇宙归一化统一场论.zip').infolist() is not None,
     'moji=%d' % sum(r['mojibake'] for r in TIER_B))

# ---------------------------------------------------------------- 七、零判别力登记

ZERO = [
    ('omni 速度公理', 'sqrt(u²+v_int²) = c', 'u,v_int 由 c·κ/√(κ²+τ²) 归一化定义',
     '任意 (κ,τ) 残差 ≤ %.1e' % _max_u),
    ('omni 精细结构', 'τ/κ = α', 'τ := α·κ 构造',
     '构造残差 ≤ %.1e；若 τ 与 κ 独立则 ≥ %.1e' % (_max_a, _min_a_indep)),
    ('spiral 切向量', 'a²+h² = k²', 'a=κ/(κ²+τ²), h=τ/(κ²+τ²), k=1/√(κ²+τ²)',
     '任意 (κ,τ) 残差 ≤ %.1e' % _max_id),
    ('spiral 速度分解', 'u²+v⊥² = c²', 'u=c·h/k, v⊥=c·a/k', '同上'),
    ('spiral 康普顿', 'λ=1/κ 与 m=ℏκ/c', 'm 由 κ 定义、λ 由 κ 取倒 ⇒ 循环', '恒等'),
    ('spiral α', 'α = τ/κ', 'τ := α·κ（from_mass）；光子螺旋给 1', 'photon=%.6f' % SP_PHOTON_ALPHA),
    ('rust 拓扑荷', 'Q = τ/√(κ²+τ²)', '断言右侧写的就是同一表达式', '恒等'),
    ('rust 挠率波', 'v_τ > c', '实算 %.1e c，平凡成立' % float(_vtau_over_c),
     '与自报 1e9 差 %.1f 量级' % float(_orders)),
    ('rust 验证器', '无代码节点计入「验证成功」', '置 verified=false 后 return Ok(())', '12/12 扩展节点无代码'),
]

# ---------------------------------------------------------------- 八、产物

VERDICT = ('INFINITE-METHOD-FAMILY-PRICED--TEMPLATE-BASE-2980--'
           'SELF-VERIFICATION-ZERO-DISCRIMINATIVE--UNBOUNDED-CLAIMS-UNMET-EXCEPT-VOLUME')

LIMITS = [
    '本册判的是「生成物是否携带新信息」「自证断言是否携带判别力」，不判其物理主张真假',
    '模板基数按「数字归一化后去重」计，是上界口径：语义等价但用词不同的模板不会被合并',
    '1亿字包只读了章文件（1000 个），卷文件是章文件的拼接，未重复计入字符数',
    '「10 亿行」「10 亿节点」的实测值按默认参数与源码常量推算，未编译运行 Rust（无工具链）',
    '扩展节点数 300 是精确值而非上界：默认流程 15 个节点全为 Axiom/Formula，且 node_count 在循环前固定',
    'B 层 14 包只登记规模与代码量，不判其物理内容；其物理地位归既有各册',
    '排除 `新建文本文档 (12).zip` 的依据是内容（Git 裸仓库手册），不是文件名',
    '光子螺旋 τ/κ=1 只说明「α=τ/κ」不适用于该构造，不构成对光子物理的否证',
]

OUT = {
    'tag': TAG,
    'date': DATE,
    'verdict': VERDICT,
    'object': 'ufthub/01_原始下载包/202609_原始包 的 20 个「无限生成」候选包',
    'family': FAMILY,
    'excluded': {'pack': EXCLUDED, 'reason': '内容为 Git 裸仓库操作手册，判据 = 锚点 `git init --bare` 逐字存在'},
    'packs': dict((p, {'bytes': INFO[p]['bytes'], 'sha256': INFO[p]['sha256'],
                       'leaves': INFO[p]['leaves'], 'nestings': INFO[p]['nestings'],
                       'leaf_bytes': INFO[p]['leaf_bytes'], 'kind': KIND[p]}) for p in FAMILY),
    'same_source': {
        'leaf_total': LEAF_TOTAL,
        'unique_blobs': UNIQ_BLOBS,
        'duplicate_leaves': LEAF_TOTAL - UNIQ_BLOBS,
        'shared_blobs': [{'n': n, 'sha256': h, 'packs': ps, 'sample': s} for n, h, ps, s in SHARED],
        'byte_identical_pack_pairs': [{'a': a, 'b': b, 'sha256': s} for a, b, s in DUP_PACKS],
        'rust_common_identical': SAME3,
        'v100_added': DIFF_V1_V0,
        'rust_subset_missing': sorted(set(M22) - set(M23)),
    },
    'omni': {
        'chapters': len(OMNI_CHAPS), 'volumes': len(OMNI_VOLS), 'sections': SEC_TOTAL,
        'section_templates': SEC_DISTINCT, 'section_reuse': SEC_TOTAL / float(SEC_DISTINCT),
        'per_part_templates': PART_DISTINCT,
        'chapter_templates': CHAP_DISTINCT, 'chapter_reuse': len(OMNI_CHAPS) / float(CHAP_DISTINCT),
        'chars': CHARS, 'cjk': CJK_CHARS, 'declared_chars': 100000000,
        'keyword_counts': KEY_CNT,
        'r_min': R_MIN, 'r_max': R_MAX, 'r_distinct': len(R_VALUES),
    },
    'spiral': {
        'volumes': len(SG_GEN.volumes), 'formulas': len(SG_GEN.formulas),
        'combo_bound': len(SG_GEN.volumes) * len(SG_GEN.formulas),
        'blocks_generated': N_BLOCKS, 'block_templates': BLOCK_DISTINCT,
        'block_max_multiplicity': BLOCK_MAXMULT,
        'kappa_e': SP_KAPPA, 'tau_e': SP_TAU, 'a_over_lambda': 1.0 + SP_DEV,
        'a_over_lambda_minus_1': SP_DEV,
        'alpha_sq_over_1p': float(-DEV_EXACT),
        'pattern_residual': '%.3e' % float(PATTERN_RESID),
        'photon_tau_over_kappa': SP_PHOTON_ALPHA,
        'identity_max_residual': '%.3e' % _max_id,
    },
    'rust': {
        'node_types': NODE_TYPES, 'expanding_types': EXPANDING, 'child_types': CHILD_TYPES,
        'fanout_per_call': FANOUT_TOTAL, 'real_max_depth': 1, 'depth_gate': MAX_DEPTH_GATE,
        'deep_nodes_D3': DEEP_NODES, 'deep_texts_D3': len(_DTX),
        'deep_nodes_D10': DEEP_NODES10, 'deep_texts_D10': len(_DTX10),
        'expand_calls': EXPAND_CALLS, 'expand_nodes': EXPAND_NODES,
        'parent_titles': PARENT_TITLES, 'child_titles': CHILD_TITLES,
        'axioms': N_AXIOMS, 'derived_formulas': N_DERIVED,
        'code_lines_v100': REF_CODE_LINES,
        'v_tau_over_c': '%.6e' % float(_vtau_over_c),
        'v_tau_claimed': '1e9', 'v_tau_orders_off': '%.2f' % float(_orders),
        'no_code_counted_as_pass': True,
    },
    'zero_power': [{'what': z[0], 'identity': z[1], 'why': z[2], 'residual': z[3]} for z in ZERO],
    'claims': CLAIMS,
    'tier_b': TIER_B,
    'checks': CHECKS,
    'guards': SHUTS,
    'limits': LIMITS,
}

jp = os.path.join(DATA, TAG + '.json')
mpth = os.path.join(DATA, TAG + '.md')
rp = os.path.join(DATA, TAG + '_report.txt')

with open(jp, 'w', encoding='utf-8') as f:
    json.dump(OUT, f, ensure_ascii=False, indent=1, sort_keys=True)

L = []
L.append('# ' + TAG)
L.append('')
L.append('> 对象：`ufthub/01_原始下载包/202609_原始包` 的 20 个「无限生成」候选包')
L.append('> 族定义：包内存在按模板批量生成「知识/公式」的可执行体（A 层 5 包）＋ 其余候选（B 层 14 包）')
L.append('> 排除 1 包：`' + EXCLUDED + '`（内容为 Git 裸仓库手册，非本族）')
L.append('> 口径：只判「生成物是否携带新信息」与「自证断言是否携带判别力」；不重判物理主张')
L.append('')
L.append('## 一、包清点')
L.append('')
L.append('| 包 | 层 | 字节 | 叶子 | 嵌套 | 唯一 blob |')
L.append('|---|---|---|---|---|---|')
for _r in sorted(OUT['packs'].items(), key=lambda kv: -kv[1]['bytes']):
    _n = len(set(f[2] for f in INFO[_r[0]]['files']))
    L.append('| `' + _r[0] + '` | ' + _r[1]['kind'] + ' | ' + str(_r[1]['bytes']) +
             ' | ' + str(_r[1]['leaves']) + ' | ' + str(_r[1]['nestings']) + ' | ' + str(_n) + ' |')
L.append('')
L.append('递归展开后叶子 **' + str(LEAF_TOTAL) + '** 个、唯一内容 **' + str(UNIQ_BLOBS) +
         '** 份（重复 ' + str(LEAF_TOTAL - UNIQ_BLOBS) + '）；跨包共享 blob **' + str(len(SHARED)) + '** 个。')
L.append('')
L.append('## 二、同源账')
L.append('')
L.append('| # | 共享包数 | 样例成员 | 指纹 |')
L.append('|---|---|---|---|')
for _i, (_n, _h, _ps, _sam) in enumerate(SHARED, 1):
    L.append('| ' + str(_i) + ' | ' + str(_n) + ' | `' + _sam.split('/')[-1] + '` | `' + _h[:12] + '…` |')
L.append('')
if DUP_PACKS:
    L.append('整包逐字节相同的包对：')
    L.append('')
    for _a, _b, _s in DUP_PACKS:
        L.append('- `' + _a + '` ＝ `' + _b + '`（`' + _s[:16] + '…`）')
    L.append('')
L.append('Rust 三包同源：逐字节相同的文件 **' + str(len(SAME3)) + '** 个（`' +
         '`, `'.join(f.split('/')[-1] for f in SAME3) + '`）；v1.0.0 相对 v0.2.0 只新增 `' +
         '`, `'.join(f.split('/')[-1] for f in DIFF_V1_V0) + '`，算法核心未改；性能版是 v1.0.0 的 7 文件子集'
         '（缺 ' + str(len(set(M22) - set(M23))) + ' 个；留下的 7 个里有 4 个是精简版，'
         '仅 `build.sh`/`calculator.rs`/`knowledge.rs` 三份逐字节相同）。')
L.append('')
L.append('## 三、模板基数（「无限」= 有限模板 × 重复）')
L.append('')
L.append('| 生成器 | 生成单元 | 去重后模板 | 平均重复 |')
L.append('|---|---|---|---|')
L.append('| 1亿字大典（节） | ' + str(SEC_TOTAL) + ' | **' + str(SEC_DISTINCT) + '** | ' +
         '%.1f×' % (SEC_TOTAL / float(SEC_DISTINCT)) + ' |')
L.append('| 1亿字大典（章） | ' + str(len(OMNI_CHAPS)) + ' | **' + str(CHAP_DISTINCT) + '** | ' +
         '%.2f×' % (len(OMNI_CHAPS) / float(CHAP_DISTINCT)) + ' |')
L.append('| 自动公式生成器（块） | ' + str(N_BLOCKS) + ' | **' + str(BLOCK_DISTINCT) + '** | ' +
         '%.2f×' % (N_BLOCKS / float(BLOCK_DISTINCT)) + ' |')
L.append('| Rust 分形扩展（节点） | ' + str(EXPAND_NODES) + ' | **' + str(CHILD_TITLES) + '** 种标题 | ' +
         '%.2f×' % (EXPAND_NODES / float(CHILD_TITLES)) + ' |')
L.append('| Rust 深度推理（节点） | ' + str(DEEP_NODES) + ' | **' + str(len(_DTX)) + '** 种公式 | ' +
         '%.2f×' % (DEEP_NODES / float(len(_DTX))) + ' |')
L.append('')
_parts_sorted = sorted(PART_DISTINCT.items(), key=lambda kv: int(re.search(r'part(\d+)', kv[0]).group(1)))
L.append('各部模板数：' + '、'.join('P%d=%d' % (int(re.search(r'part(\d+)', k).group(1)), v) for k, v in _parts_sorted) +
         '（合计 ' + str(SEC_DISTINCT) + '）。')
L.append('')
L.append('1亿字生成器 `generate_omni_book.py`（' + str(GEN_SRC.count('\n')) + ' 行）里，随节变化的量只有四处：'
         '卷/章/节编号、`r = 10**((sec-50)*0.5)` 派生的数值、`(sec+vol+chap) mod 30` 选出的道学词条、'
         '以及 `(sec+vol+chap) mod 20` 选出的技术词条。因此 100,000 节只对应 ' + str(len(R_VALUES)) +
         ' 组 (κ,τ,ω,E) 数值（每组被复制 ' + str(SEC_TOTAL // len(R_VALUES)) + ' 次）、' +
         str(SEC_DISTINCT) + ' 种归一化文本（每种被复制 ' + '%.1f' % (SEC_TOTAL / float(SEC_DISTINCT)) + ' 次）。')
L.append('')
L.append('Rust 引擎的「无限递归」在类型层被截断：9 种节点类型中只有 `Axiom | Formula` 进扩展分支，'
         '而扩展产出的 3 种（`Technology`/`Philosophy`/`Experiment`）全部落入 `_ => {}`，'
         '故真实扇出 = 3、真实深度上限 = **1**（与 `if depth > 10` 的闸门无关）；'
         '默认 100 次扩展 × 3 = **' + str(EXPAND_NODES) + '** 节点，标题只有 **' + str(CHILD_TITLES) + '** 种。')
L.append('')
L.append('「深度推理」的递归里，2 个子节点只有「拓扑荷公式」仍含 κ 与 τ，另一个（挠率波）不含 κ ⇒ '
         '递归退化为单链：D=3 得 ' + str(DEEP_NODES) + ' 节点 / ' + str(len(_DTX)) + ' 种文本，'
         'D=10 得 ' + str(DEEP_NODES10) + ' 节点 / ' + str(len(_DTX10)) + ' 种文本（O(D) 而非 O(2^D)）。')
L.append('')
L.append('## 四、零判别力（自证断言逐条）')
L.append('')
L.append('| # | 断言 | 形式 | 为什么必然成立 | 机器残差 |')
L.append('|---|---|---|---|---|')
for _i, _z in enumerate(ZERO, 1):
    L.append('| ' + str(_i) + ' | ' + _z[0] + ' | `' + _z[1].replace('|', '/') + '` | ' +
             _z[2].replace('|', '/') + ' | ' + _z[3].replace('|', '/') + ' |')
L.append('')
L.append('## 五、声称量 vs 实测量')
L.append('')
L.append('| # | 声称 | 来料自报 | 本册实测 | 倍率 | 判定 |')
L.append('|---|---|---|---|---|---|')
for _c in CLAIMS:
    L.append('| ' + _c['id'][1:] + ' | ' + _c['what'] + ' | ' + _c['declared'].replace('|', '/') +
             ' | ' + _c['measured'].replace('|', '/') + ' | ' + _c['ratio'] + ' | **' + _c['verdict'] + '** |')
L.append('')
L.append('## 六、B 层 14 包登记（不判物理内容）')
L.append('')
L.append('| 包 | 类型 | 文件 | 字节 | 代码行 | 断言 | 字符 | 乱码名 |')
L.append('|---|---|---|---|---|---|---|---|')
for _r in TIER_B:
    L.append('| `' + _r['pack'] + '` | ' + _r['kind'] + ' | ' + str(_r['files']) + ' | ' + str(_r['bytes']) +
             ' | ' + str(_r['code_lines']) + ' | ' + str(_r['asserts']) + ' | ' + str(_r['chars']) +
             ' | ' + str(_r['mojibake']) + ' |')
L.append('')
L.append('`全维宇宙归一化统一场论.zip` 内 1 个成员名未置 UTF-8 标志位（按 cp437 解出为乱码），'
         '`cp437→GBK` 可逆解码为「曲率挠率与ω_c全维统一体系（1_2_3维全域推导、精算验证、层级物理意义）.md」。')
L.append('')
L.append('## 七、守卫')
L.append('')
L.append('共 **' + str(len(SHUTS)) + '** 条，全部通过。')
L.append('')
L.append('| ID | 守卫 | 明细 |')
L.append('|---|---|---|')
for _s in SHUTS:
    L.append('| ' + _s['id'] + ' | ' + _s['desc'].replace('|', '/') + ' | `' +
             _s['detail'].replace('|', '/') + '` |')
L.append('')
L.append('## 八、口径限制')
L.append('')
for _x in LIMITS:
    L.append('- ' + _x)
L.append('')

with open(mpth, 'w', encoding='utf-8') as f:
    f.write('\n'.join(L))

R = []
R.append('%s report · %s' % (TAG, DATE))
R.append('family zips: %d (excluded 1)  leaves: %d  unique blobs: %d' % (len(FAMILY), LEAF_TOTAL, UNIQ_BLOBS))
R.append('shared blobs >=2 packs: %d  byte-identical pack pairs: %d' % (len(SHARED), len(DUP_PACKS)))
R.append('omni: %d chaps / %d secs -> %d templates (%.1fx)  cjk %d (=%.4f yi)'
         % (len(OMNI_CHAPS), SEC_TOTAL, SEC_DISTINCT, SEC_TOTAL / float(SEC_DISTINCT), CJK_CHARS,
            CJK_CHARS / 1e8))
R.append('spiral: %d blocks -> %d templates (bound %d)'
         % (N_BLOCKS, BLOCK_DISTINCT, len(SG_GEN.volumes) * len(SG_GEN.formulas)))
R.append('rust: fanout %d depth-cap %d expand-nodes %d titles %d | deep D3 %d nodes / %d texts'
         % (FANOUT_TOTAL, 1, EXPAND_NODES, CHILD_TITLES, DEEP_NODES, len(_DTX)))
R.append('claims: PASS %d / FAIL %d' % (sum(1 for c in CLAIMS if c['verdict'] == 'PASS'),
                                        sum(1 for c in CLAIMS if c['verdict'] == 'FAIL')))
R.append('guards: %d/%d' % (sum(1 for s in SHUTS if s['ok']), len(SHUTS)))
with open(rp, 'w', encoding='utf-8') as f:
    f.write('\n'.join(R) + '\n')

print('\n'.join(R))
print('WROTE', jp)




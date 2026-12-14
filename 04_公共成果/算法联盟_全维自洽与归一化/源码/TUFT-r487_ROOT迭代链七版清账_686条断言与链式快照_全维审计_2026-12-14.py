# -*- coding: utf-8 -*-
"""
TUFT-r487 · ROOT 迭代链七版清账：686 条断言与链式快照 · 全维审计（2026-12-14）

对象：ufthub/01_原始下载包/202612b_原始包 的 11 个 ZIP（覆盖账上 11/11 全 NONE）
      = ROOT R12–R18 七版迭代包 + 两个 research 小包。
做法：只判「来料自己的机器读数能否复算」，不重判其物理主张，不改任何评级，不代选参数。
四类机器判据：
  A 链式快照：7 版互相嵌套，磁盘上 6 跳可逐字节对照（R11 无独立归档）。
  B 发行自洽：SHA256SUMS.txt 逐条重算（不是只做 CRC）。
  C 断言分档：受控表 + 锚点机检（每条断言名必须在源文件里逐字出现）。
  D 扰动法：同一断言在「声明参数点」与「邻域扰动点」下的残差，用来区分
      「零判别力恒等」（任何参数都成立）与「有判别力读数」（只在声明点成立）。

纯标准库 Python 3.8；Decimal 60 位；pi / gamma / zeta / E1 / Legendre 节点全部机器生成，
不手抄任何高精度常量（r429 A06 纪律）。产物无时间戳，逐字节可复现。
"""

import os
import json
import io
import hashlib
import zipfile
from decimal import Decimal, localcontext, ROUND_HALF_EVEN
from fractions import Fraction

DATE = '2026-12-14'
TAG = 'TUFT-r487_ROOT迭代链七版清账_686条断言与链式快照_全维审计_' + DATE

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)
OBJ = os.path.dirname(BOOK)
OPENUFT = os.path.dirname(OBJ)
MYLIB = os.path.dirname(OPENUFT)
SRC = os.path.join(MYLIB, 'ufthub', '01_原始下载包')
BATCH = os.path.join(SRC, '202612b_原始包')
DATA = os.path.join(BOOK, '数据')
if not os.path.isdir(DATA):
    DATA = os.path.join(HERE, '数据')

TOL_HARD = Decimal('1e-25')   # 复算 vs 来料打印值的门（来料打印 30–55 位）
TOL_IDENT = Decimal('1e-28')  # 恒等判定门（相对）
BIG = Decimal('1e-6')         # 扰动后「显著非零」门

CHECKS = []
SHUTS = []


def ck(cid, desc, value, verdict):
    CHECKS.append({'id': cid, 'desc': desc, 'value': str(value), 'verdict': verdict})


def shut(gid, desc, ok, detail=''):
    SHUTS.append({'id': gid, 'desc': desc, 'ok': bool(ok), 'detail': str(detail)})
    if not ok:
        raise RuntimeError('GUARD FAIL %s | %s | %s' % (gid, desc, detail))


def D(x):
    if isinstance(x, Decimal):
        return x
    if isinstance(x, Fraction):
        return Decimal(x.numerator) / Decimal(x.denominator)
    return Decimal(str(x))


# ---------------------------------------------------------------- 机器常量

def _pi():
    with localcontext() as ctx:
        ctx.prec = 100

        def atan_inv(n):
            n = Decimal(n)
            n2 = n * n
            term = Decimal(1) / n
            total = term
            k = 1
            while True:
                term = -term / n2
                k += 2
                add = term / k
                if abs(add) < Decimal('1e-98'):
                    break
                total += add
            return total

        return +(16 * atan_inv(5) - 4 * atan_inv(239))


DPI = _pi()


def dsin(x):
    with localcontext() as ctx:
        ctx.prec = 90
        x = D(x)
        two_pi = 2 * DPI
        k = int((x / two_pi).to_integral_value(rounding=ROUND_HALF_EVEN))
        x = x - k * two_pi
        term = x
        total = x
        n = 1
        while True:
            term = -term * x * x / ((2 * n) * (2 * n + 1))
            n += 1
            term2 = term
            if abs(term2) < Decimal('1e-92'):
                break
            total += term2
        return +total


def dcos(x):
    with localcontext() as ctx:
        ctx.prec = 90
        return dsin(D(x) + DPI / 2)


def dtanh(x):
    with localcontext() as ctx:
        ctx.prec = 90
        e = (2 * D(x)).exp()
        return +((e - 1) / (e + 1))


def dsinh(x):
    with localcontext() as ctx:
        ctx.prec = 90
        e = D(x).exp()
        return +((e - 1 / e) / 2)


def dcosh(x):
    with localcontext() as ctx:
        ctx.prec = 90
        e = D(x).exp()
        return +((e + 1 / e) / 2)


def dln(x):
    with localcontext() as ctx:
        ctx.prec = 90
        return D(x).ln()


def dgamma():
    with localcontext() as ctx:
        ctx.prec = 90
        N = 20000
        H = Decimal(0)
        for k in range(1, N + 1):
            H += Decimal(1) / Decimal(k)
        Nn = Decimal(N)
        g = (H - Nn.ln() - 1 / (2 * Nn) + 1 / (12 * Nn ** 2) - 1 / (120 * Nn ** 4)
             + 1 / (252 * Nn ** 6) - 1 / (240 * Nn ** 8) + 1 / (132 * Nn ** 10))
        return +g


DGAMMA = dgamma()

_BERN = {1: Fraction(1, 6), 2: Fraction(-1, 30), 3: Fraction(1, 42),
         4: Fraction(-1, 30), 5: Fraction(5, 66)}


def _fact(n):
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r


def dzeta(s, N=20000, kmax=5):
    with localcontext() as ctx:
        ctx.prec = 90
        Nn = Decimal(N)
        total = Decimal(0)
        for k in range(1, N):
            total += Decimal(1) / (Decimal(k) ** s)
        total += Nn ** (1 - s) / Decimal(s - 1)
        total += 1 / (2 * Nn ** s)
        for k in range(1, kmax + 1):
            num = Fraction(1)
            for j in range(2 * k - 1):
                num *= (s + j)
            coef = _BERN[k] * num / _fact(2 * k)
            total += (Decimal(coef.numerator) / Decimal(coef.denominator)) * Nn ** (-s - 2 * k + 1)
        return +total


def dbeta5_sum(nterms=50000):
    with localcontext() as ctx:
        ctx.prec = 90
        total = Decimal(0)
        for k in range(nterms):
            d = Decimal(2 * k + 1)
            total += (Decimal(1) if k % 2 == 0 else Decimal(-1)) / (d ** 5)
        return +total


def de1_small(x):
    """E1(x) = -gamma - ln x - sum_{k>=1} (-x)^k/(k k!)，x << 1。"""
    with localcontext() as ctx:
        ctx.prec = 90
        x = D(x)
        total = -DGAMMA - x.ln()
        term = Decimal(1)
        k = 1
        while k <= 4000:
            term = -term * x / k
            add = term / k
            if abs(add) < Decimal('1e-75'):
                break
            total += add
            k += 1
        return +total


_GL = None


def legendre_nodes(n):
    global _GL
    if _GL is not None:
        return _GL
    with localcontext() as ctx:
        ctx.prec = 95
        nodes = []
        for i in range(1, n + 1):
            x = dcos(DPI * (Decimal(i) - Decimal('0.25')) / (Decimal(n) + Decimal('0.5')))
            for _ in range(40):
                p0, p1 = Decimal(1), x
                for k in range(2, n + 1):
                    p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
                dp = Decimal(n) * (x * p1 - p0) / (x * x - 1)
                if dp == 0:
                    break
                dx = p1 / dp
                x -= dx
                if abs(dx) < Decimal('1e-88'):
                    break
            p0, p1 = Decimal(1), x
            for k in range(2, n + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = Decimal(n) * (x * p1 - p0) / (x * x - 1)
            nodes.append((+x, +(2 / ((1 - x * x) * dp * dp))))
        _GL = nodes
        return nodes


def integ(f, a, b, n=48, segs=8):
    with localcontext() as ctx:
        ctx.prec = 60
        a, b = D(a), D(b)
        nodes = legendre_nodes(n)
        total = Decimal(0)
        span = b - a
        h = span / (2 * Decimal(segs))
        for s in range(segs):
            c = a + span * (Decimal(2 * s + 1) / Decimal(2 * segs))
            for x, w in nodes:
                total += w * f(c + h * x)
        return +(total * h)


def det_mat(m):
    with localcontext() as ctx:
        ctx.prec = 70
        n = len(m)
        a = [[+v for v in row] for row in m]
        det = Decimal(1)
        for c in range(n):
            p = max(range(c, n), key=lambda r: abs(a[r][c]))
            if a[p][c] == 0:
                return Decimal(0)
            if p != c:
                a[c], a[p] = a[p], a[c]
                det = -det
            det *= a[c][c]
            inv = Decimal(1) / a[c][c]
            for r in range(c + 1, n):
                if a[r][c] == 0:
                    continue
                f = a[r][c] * inv
                for cc in range(c, n):
                    a[r][cc] -= f * a[c][cc]
        return +det


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def nsig(x, n=32):
    with localcontext() as ctx:
        ctx.prec = n
        return str(+D(x))


def rel(a, b):
    with localcontext() as ctx:
        ctx.prec = 60
        a, b = D(a), D(b)
        den = max(abs(a), abs(b), Decimal(1))
        return +abs(a - b) / den


def member(blob, suffix):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        for nm in z.namelist():
            if nm.endswith(suffix):
                return z.read(nm)
    return None


# ---------------------------------------------------------------- PART 0 事实源

PACKS = ['ROOT_R12_2026-12-03.zip', 'ROOT_R13_2026-12-03.zip',
         'ROOT_R13_2026-12-03 (1).zip', 'ROOT_R13_2026-12-03 (2).zip',
         'ROOT_R14_2026-12-04.zip', 'ROOT_R15_2026-12-04.zip',
         'ROOT_R16_2026-12-04.zip', 'ROOT_R17_2026-12-04.zip',
         'ROOT_R18_2026-12-04.zip', 'ROOT_Hopf_research.zip',
         'ROOT_multi_geometry_research.zip']
# 七版必须显式列出：PACKS 里含 R13 的三个副本，切片会取到副本而非后继版本（G15 抓过）
SEVEN = ['ROOT_R12_2026-12-03.zip', 'ROOT_R13_2026-12-03.zip', 'ROOT_R14_2026-12-04.zip',
         'ROOT_R15_2026-12-04.zip', 'ROOT_R16_2026-12-04.zip', 'ROOT_R17_2026-12-04.zip',
         'ROOT_R18_2026-12-04.zip']

shut('G01', '批次目录存在', os.path.isdir(BATCH), BATCH)
shut('G02', '11 个 ZIP 全部在盘',
     all(os.path.isfile(os.path.join(BATCH, p)) for p in PACKS),
     '%d/11' % sum(os.path.isfile(os.path.join(BATCH, p)) for p in PACKS))
onfile = [f for f in os.listdir(BATCH) if f.lower().endswith('.zip')]
shut('G03', '磁盘 ZIP 数恰为 11（无未登记包）', len(onfile) == 11, len(onfile))

INFO = {}
RAW = {}
for name in PACKS:
    blob = open(os.path.join(BATCH, name), 'rb').read()
    RAW[name] = blob
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        bad = z.testzip()
        nm = z.namelist()
    INFO[name] = {'bytes': len(blob), 'sha256': sha256_bytes(blob),
                  'entries': len(nm), 'crc_ok': bad is None, 'names': nm}
    shut('G04:' + name, 'CRC 全通过 ' + name, INFO[name]['crc_ok'],
         'entries=%d' % INFO[name]['entries'])

shut('G05', '七版都含 code/verify.py 与 results/verification.json',
     all(any(n.endswith('code/verify.py') for n in INFO[p]['names']) and
         any(n.endswith('results/verification.json') for n in INFO[p]['names']) for p in SEVEN))
shut('G06', '七版各有且仅有一个 archive/*.zip',
     all(len([n for n in INFO[p]['names'] if '/archive/' in n and n.endswith('.zip')]) == 1
         for p in SEVEN))

UNIQ = {}
for p in PACKS:
    UNIQ.setdefault(INFO[p]['sha256'], []).append(p)

ck('A01', '11 个 ZIP 总字节', sum(INFO[p]['bytes'] for p in PACKS), 'INFO')
ck('A02', '唯一内容数', len(UNIQ), 'INFO')
r13h = set(INFO[p]['sha256'] for p in PACKS if p.startswith('ROOT_R13'))
shut('G07', 'R13 三副本逐字节相同', len(r13h) == 1,
     ' | '.join(h[:12] for h in r13h))
shut('G08', '唯一内容数 = 9（2 个是 R13 冗余）', len(UNIQ) == 9, len(UNIQ))
ck('A03', 'R13 冗余副本数', 2, 'INFO')

# ---------------------------------------------------------------- PART A 链式快照

CHAIN = [('ROOT_R13_2026-12-03.zip', 'ROOT_R12_2026-12-03.zip'),
         ('ROOT_R14_2026-12-04.zip', 'ROOT_R13_2026-12-03.zip'),
         ('ROOT_R15_2026-12-04.zip', 'ROOT_R14_2026-12-04.zip'),
         ('ROOT_R16_2026-12-04.zip', 'ROOT_R15_2026-12-04.zip'),
         ('ROOT_R17_2026-12-04.zip', 'ROOT_R16_2026-12-04.zip'),
         ('ROOT_R18_2026-12-04.zip', 'ROOT_R17_2026-12-04.zip')]

chain_rows = []
chain_ok = 0
for outer, inner in CHAIN:
    nested = member(RAW[outer], '/archive/' + inner)
    shut('G09:' + outer, '嵌套归档存在 %s -> %s' % (outer, inner), nested is not None)
    hn = sha256_bytes(nested)
    hd = INFO[inner]['sha256']
    same = (hn == hd)
    chain_ok += 1 if same else 0
    chain_rows.append({'outer': outer, 'inner': inner, 'nested_sha': hn,
                       'disk_sha': hd, 'same': same})
    ck('A04:' + outer[:8], '链式快照 %s 内嵌 %s' % (outer[:8], inner[:8]),
       hn[:16] + ' vs ' + hd[:16], 'PASS' if same else 'FAIL')
shut('G10', '6 跳链式快照全部逐字节相同', chain_ok == 6, '%d/6' % chain_ok)

r11 = member(RAW['ROOT_R12_2026-12-03.zip'], 'ROOT_R11_2026-12-03.zip')
ck('A05', 'R12 内嵌 R11 字节数（磁盘无 R11，该跳不可对照）', len(r11) if r11 else 0, 'INFO')
shut('G11', 'R11 缺口如实登记（内嵌存在 / 磁盘缺）',
     r11 is not None and not os.path.isfile(os.path.join(BATCH, 'ROOT_R11_2026-12-03.zip')))

# 第 7 跳：支线 multi_geometry 内嵌 Hopf_research（不在 R12–R18 主链上）
hopf_in_multi = member(RAW['ROOT_multi_geometry_research.zip'], 'history/ROOT_Hopf_research.zip')
shut('G37a', 'multi_geometry 内嵌 Hopf 存在', hopf_in_multi is not None)
h7 = sha256_bytes(hopf_in_multi) if hopf_in_multi else ''
same7 = (h7 == INFO['ROOT_Hopf_research.zip']['sha256'])
chain_rows.append({'outer': 'ROOT_multi_geometry_research.zip',
                   'inner': 'ROOT_Hopf_research.zip', 'nested_sha': h7,
                   'disk_sha': INFO['ROOT_Hopf_research.zip']['sha256'], 'same': same7})
ck('A06', '支线链式快照 multi_geometry 内嵌 Hopf 与磁盘',
   h7[:16] + ' vs ' + INFO['ROOT_Hopf_research.zip']['sha256'][:16],
   'PASS' if same7 else 'FAIL')
shut('G37', '支线第 7 跳同样逐字节相同', same7, h7[:16])

# ---------------------------------------------------------------- PART B 发行自洽

sums_rows = []
sums_ok = 0
sums_total = 0
for p in SEVEN:
    txt = member(RAW[p], 'SHA256SUMS.txt')
    shut('G12:' + p, 'SHA256SUMS.txt 存在 ' + p, txt is not None)
    body = txt.decode('utf-8', 'replace')
    with zipfile.ZipFile(io.BytesIO(RAW[p])) as z:
        blobmap = {n: z.read(n) for n in z.namelist()}
    idx = {}
    for n in blobmap:
        idx[n] = n
        if '/' in n:
            idx[n.split('/', 1)[1]] = n
    listed = matched = selfref = 0
    for line in body.splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.replace('*', ' ').split()
        if len(parts) < 2:
            continue
        h = parts[0].lower()
        relp = parts[1].replace('\\', '/')
        while relp.startswith('./'):
            relp = relp[2:]
        listed += 1
        full = idx.get(relp)
        if full is None:
            for k, v in idx.items():
                if k.endswith(relp) or relp.endswith(k):
                    full = v
                    break
        if full is None:
            continue
        if sha256_bytes(blobmap[full]) == h:
            matched += 1
        elif relp.endswith('SHA256SUMS.txt'):
            selfref += 1
    sums_total += listed
    sums_ok += matched
    sums_rows.append({'pack': p, 'listed': listed, 'matched': matched, 'selfref': selfref})
    ck('B01:' + p[:8], 'SHA256SUMS 逐条重算 %s' % p[:8],
       '%d/%d' % (matched, listed), 'PASS' if matched + selfref == listed else 'FAIL')

shut('G13', 'SHA256SUMS 解析器有效性（共列出 >=30 条）', sums_total >= 30, sums_total)
shut('G14', 'SHA256SUMS 除自指外全部逐条匹配',
     sums_ok + sum(r['selfref'] for r in sums_rows) == sums_total,
     '%d/%d' % (sums_ok, sums_total))

# ---------------------------------------------------------------- PART C 断言账

def load_json(pack, suffix):
    b = member(RAW[pack], suffix)
    return json.loads(b.decode('utf-8')) if b else None


ASSERT_ROWS = []
total_asserts = 0
for p in SEVEN:
    j = load_json(p, 'results/verification.json')
    txt = (member(RAW[p], 'results/verification.txt') or b'').decode('utf-8', 'replace')
    digits = None
    if isinstance(j, list):
        n = len(j)
        passed = sum(1 for x in j if x.get('passed'))
        shape = 'list'
    else:
        ch = j.get('checks')
        if isinstance(ch, int):
            n = ch
        elif isinstance(ch, list):
            n = len(ch)
        elif 'details' in j:
            n = len(j['details'])
        else:
            n = j.get('total', 0)
        passed = j.get('passed', 0)
        shape = 'dict:' + ','.join(sorted(j.keys()))
        digits = (j.get('mpmath_dps') or j.get('working_precision_mpmath')
                  or j.get('working_digits'))
    total_asserts += n
    ASSERT_ROWS.append({'pack': p, 'n': n, 'passed': passed, 'shape': shape,
                        'digits': digits, 'txt_total': len(txt)})
    ck('C01:' + p[:8], '自报断言数 %s' % p[:8], '%d/%d' % (passed, n),
       'PASS' if passed == n else 'FAIL')

ck('C02', '七版断言总数', total_asserts, 'INFO')
shut('G15', '七版断言总数恰为 686', total_asserts == 686, total_asserts)
shut('G16', '七版自报全通过', all(r['passed'] == r['n'] for r in ASSERT_ROWS),
     ' | '.join('%s:%d/%d' % (r['pack'][5:8], r['passed'], r['n']) for r in ASSERT_ROWS))
shape_kinds = set('list' if r['shape'] == 'list' else 'dict' for r in ASSERT_ROWS)
key_kinds = set(r['shape'] for r in ASSERT_ROWS)
ck('C03', 'verification.json 结构形态数', len(key_kinds), 'INFO')
shut('G17', '结构不统一已登记（>=4 种不同键组合）', len(key_kinds) >= 4,
     ' | '.join(sorted(key_kinds)))

# 两支线小包：自带 verify.py + results.txt（无 verification.json）
BRANCH = [('ROOT_Hopf_research.zip', 'root_hopf_round/verify.py', 'root_hopf_round/test_results.txt'),
          ('ROOT_multi_geometry_research.zip', 'ROOT_multi_geometry/tests/verify.py',
           'ROOT_multi_geometry/tests/results.txt')]
BRANCH_ROWS = []
for p, py, res in BRANCH:
    src = (member(RAW[p], py) or b'').decode('utf-8', 'replace')
    txt = (member(RAW[p], res) or b'').decode('utf-8', 'replace')
    n_assert = src.count('assert ')
    # 减去 `def check(...)` 定义行，否则把函数定义算成一次断言
    n_check = src.count('check(') - (1 if 'def check(' in src else 0)
    npass = sum(1 for ln in txt.splitlines() if ln.strip().startswith('PASS'))
    nfail = sum(1 for ln in txt.splitlines() if ln.strip().startswith('FAIL'))
    BRANCH_ROWS.append({'pack': p, 'asserts': n_assert, 'checks': n_check,
                        'pass_lines': npass, 'fail_lines': nfail})
    ck('C04:' + p[:8], '支线断言条数与结果行 %s' % p[:8],
       'assert %d / check %d / PASS %d / FAIL %d' % (n_assert, n_check, npass, nfail),
       'PASS' if nfail == 0 else 'FAIL')
shut('G38', '两支线结果文件无 FAIL 行且断言数 > 0',
     all(r['fail_lines'] == 0 and (r['asserts'] + r['checks']) > 0 for r in BRANCH_ROWS),
     ' | '.join('%s:%d+%d' % (r['pack'][5:12], r['asserts'], r['checks']) for r in BRANCH_ROWS))

# ---------------------------------------------------------------- PART D 断言分档

ASSERTIONS = [
    ('ROOT_R12_2026-12-03.zip', "check('projected curvature zero at epsilon=0'", 'CON',
     'epsilon=0 代入自身定义，f(0)=0 由构造给出'),
    ('ROOT_R12_2026-12-03.zip', "check('linear curvature zero'", 'CON',
     '一次项为 0 由 f=eps^2(...) 的构造给出'),
    ('ROOT_R12_2026-12-03.zip', "check('quadratic curvature nonzero generically'", 'THM',
     '二阶 Taylor 系数 = 4(ux vy - uy vx)，真代数'),
    ('ROOT_R12_2026-12-03.zip', "check(f'CP^{n} quadratic scaling", 'CON',
     'cur 按 eps^2 构造 ⇒ 4:1 是齐次性，不检验任何物理'),
    ('ROOT_R12_2026-12-03.zip', "check('50 unit scalar species insufficient'", 'NUM',
     '真数值界 50*E1 < 12*pi/alpha'),
    ('ROOT_R12_2026-12-03.zip', "check('51 species can meet reference bound'", 'NUM',
     '真数值界 51*E1 >= 12*pi/alpha'),
    ('ROOT_R12_2026-12-03.zip', "check(f'sphere form factor integral x=", 'NUM',
     '数值积分 vs 闭式 S(x)，有判别力'),
    ('ROOT_R12_2026-12-03.zip', "check(f'form factor positive x=", 'CON',
     'S(x)>=1 对 x>0 恒真（cosh 主导），不构成证据'),
    ('ROOT_R12_2026-12-03.zip', "check(f'rank one minor", 'CON',
     'rank-one 外积的任意 2x2 子式恒 0'),
    ('ROOT_R12_2026-12-03.zip', "check(f'Hankel two-mode identity", 'LIT',
     'H(n)=ab(pq)^n(p-q)^2 是两指数族代数恒等式（r429 同族）'),
    ('ROOT_R12_2026-12-03.zip', "check('helix normalization'", 'LIT',
     'sin^2+cos^2=1，纯定义复读'),
    ('ROOT_R12_2026-12-03.zip', "check('signed clock acceleration closure'", 'CON',
     'X=-zeta*chi 代回后化简为 0，是定义替换'),
    ('ROOT_R12_2026-12-03.zip', "check(f'positive Laplace moment bound", 'THM',
     'f0*f4>=f2^2 是加权 Cauchy-Schwarz，对任意正数成立'),
    ('ROOT_R13_2026-12-03.zip', "check('pure stationarity'", 'CON',
     'A0 就是驻点定义值，代入即 0'),
    ('ROOT_R13_2026-12-03.zip', "check('pure radion Hessian identity'", 'CON',
     '由 W 与 A0 的构造直接化简'),
    ('ROOT_R13_2026-12-03.zip', "check(f'flux window n=", 'NUM',
     '有理数窗口 lo<r<hi 与 a,w,h 的符号，有判别力'),
    ('ROOT_R13_2026-12-03.zip', "'sphere mass ratio'", 'NUM',
     "V''(0)/(4V(0))=2，真数值"),
    ('ROOT_R13_2026-12-03.zip', "check(f'gauge matching n=", 'CON',
     'alpha 由 Z 定义再代回，同一式子的两种写法'),
    ('ROOT_R13_2026-12-03.zip', "check(f'canonical slope n=", 'CON',
     'sqrt 归一化的代数代换'),
    ('ROOT_R14_2026-12-04.zip', "check(f'R9 overlap", 'NUM',
     '与上一版历史 CSV 比对（跨版本一致性，非外部检验）'),
    ('ROOT_R14_2026-12-04.zip', "check(f'symmetry", 'LIT',
     'i<->j 两侧是同一表达式，条件 (i+j-k)%3 本身对称'),
    ('ROOT_R14_2026-12-04.zip', "check('strict theta determinant bound'", 'NUM',
     '构造下界 lo>0，真不等式但为自造界'),
    ('ROOT_R14_2026-12-04.zip', "check('rank 6'", 'NUM',
     '6x6 矩阵秩，真数值'),
    ('ROOT_R14_2026-12-04.zip', "check(f'inverse reconstruction", 'CON',
     'solve(A, A@v)=v 是线性代数恒等'),
    ('ROOT_R14_2026-12-04.zip', "check('CKM illustrative matrix unitary'", 'THM',
     '标准 PMNS 参数化按构造幺正'),
    ('ROOT_R14_2026-12-04.zip', "check(f'seesaw same matrix", 'CON',
     'Casas-Ibarra 公式代入后恒等'),
    ('ROOT_R14_2026-12-04.zip', "check('gravity beta exact'", 'CON',
     'beta 就是对该 g 求导得到的式子，代回恒 0'),
    ('ROOT_R14_2026-12-04.zip', "check('EFT scaling '", 'CON',
     'm_P^2=hbar*c/G 的单位换算恒等'),
    ('ROOT_R15_2026-12-04.zip', "eq('PG outgoing null'", 'LIT',
     '-1+(u+1-u)^2 中 u 被加减抵消，实际算的是 -1+1=0'),
    ('ROOT_R15_2026-12-04.zip', "eq('PG ingoing null'", 'LIT',
     '-1+(u-1-u)^2 同样抵消，实际是 -1+1=0'),
    ('ROOT_R15_2026-12-04.zip', "eq('PG horizon outgoing coordinate speed'", 'NUM',
     '(u+1) 在 r=2a 处为 0，u 有真实判别力'),
    ('ROOT_R15_2026-12-04.zip', "eq('PG flow acceleration'", 'THM',
     "u=-sqrt(2a/r) 时 u u' = -a/r^2，真微积分"),
    ('ROOT_R15_2026-12-04.zip', "eq('photon sphere stationary'", 'THM',
     "V'=0 在 r=3a，真代数"),
    ('ROOT_R15_2026-12-04.zip', "eq('null coordinate rest tangent norm'", 'CON',
     '度规取 g_tt=0 后验证静止切矢模为 0，循环'),
    ('ROOT_R15_2026-12-04.zip', "eq('two-photon invariant mass squared'", 'THM',
     'M^2=2E1E2(1-cos theta)，真代数'),
    ('ROOT_R15_2026-12-04.zip', "eq('isotropic radiation stress trace'", 'LIT',
     '-U+3U/3 字面相加为 0'),
    ('ROOT_R15_2026-12-04.zip', "eq('null beam stress trace'", 'LIT',
     '-U+U 字面相消'),
    ('ROOT_R15_2026-12-04.zip', "check('PG null numeric r/rs='", 'LIT',
     'vo=1-1/sqrt(x) 后代回，字面抵消'),
    ('ROOT_R15_2026-12-04.zip', "eq('helix speed norm'", 'CON',
     'rad 按 R*sqrt(1-beta^2) 定义，速度模 1 是定义后果'),
    ('ROOT_R16_2026-12-04.zip', "check('unit stereographic spinor'", 'THM',
     '|u|=1 对立体投影参数化成立'),
    ('ROOT_R16_2026-12-04.zip', "check('curvature Frobenius norm'", 'THM',
     'F 的 Frobenius 范数 = 8 Omega^4，真代数'),
    ('ROOT_R16_2026-12-04.zip', "check(f'symbolic radial integral", 'THM',
     '4*pi*int r^2 Omega^p = 4pi^2 R / 2pi^2 / 2pi^2/R，真积分'),
    ('ROOT_R16_2026-12-04.zip', "check(f'numeric radial integral", 'NUM',
     '数值积分复现同一组闭式，有判别力'),
    ('ROOT_R16_2026-12-04.zip', "check('contraction derivative identity'", 'CON',
     'd(E_t)/dw 与显式求导逐项相同'),
    ('ROOT_R16_2026-12-04.zip', "check('contraction ends vacuum'", 'CON',
     'E_t 在 w=0 处按构造为 0'),
    ('ROOT_R17_2026-12-04.zip', "eq('determinant'", 'THM',
     'det B[[1+e,1-e],[1-e,1+e]] = 4B^2 e，真行列式'),
    ('ROOT_R17_2026-12-04.zip', "eq('Sobolev interpolation exponents'", 'LIT',
     '2/3+1/3=1 是算术恒等'),
    ('ROOT_R17_2026-12-04.zip', "eq('Lp interpolation'", 'LIT',
     '2/3+1/6=5/6 是算术恒等'),
    ('ROOT_R17_2026-12-04.zip', "eq('sphere Darboux coefficient'", 'LIT',
     'd/dtheta[(1-cos theta)/2] = sin theta/2 是求导恒等'),
    ('ROOT_R17_2026-12-04.zip', "eq('antipodal curvature'", 'LIT',
     '(-n).((-a)x(-b)) = -n.(axb) 是三积符号恒等'),
    ('ROOT_R17_2026-12-04.zip', "eq('complete square Schur complement'", 'LIT',
     '配方式恒等，对任意 Z,b,v,C 成立'),
    ('ROOT_R17_2026-12-04.zip', "check('pure square residual zero'", 'CON',
     '把 C 定义成 b b^T/Z 再验证残差为 0，循环'),
    ('ROOT_R18_2026-12-04.zip', "ck('capacitance derivative'", 'LIT',
     'd(x-tanh x)/dx = tanh^2 x 是求导恒等'),
    ('ROOT_R18_2026-12-04.zip', "ck('Schur field shift'", 'LIT',
     '配方恒等'),
    ('ROOT_R18_2026-12-04.zip', "ck('interior Helmholtz'", 'THM',
     'sinh(kr)/(kr) 型解满足算子方程，真'),
    ('ROOT_R18_2026-12-04.zip', "ck('surface continuity'", 'CON',
     'ue 是按 r=R 处衔接构造的'),
    ('ROOT_R18_2026-12-04.zip', "ck('charge integral x='", 'NUM',
     '4pi int r^2 U dr = 4pi(X-tanh X)，有判别力'),
    ('ROOT_R18_2026-12-04.zip', "ck('energy integral x='", 'NUM',
     '能量积分 = cap/2，有判别力'),
    ('ROOT_R18_2026-12-04.zip', "ck('Coulomb lower bound N='", 'THM',
     'E >= 2 sqrt(1+N^2/8pi)，真不等式'),
    ('ROOT_R18_2026-12-04.zip', "ck(f'FR character", 'GRP',
     'Z2xZ2 的 (±1) 特征同态恒等，两元素群必真'),
    ('ROOT_R18_2026-12-04.zip', "ck('inertia divergence coefficient'", 'THM',
     'int sin^3 * 2pi = 8pi/3，乘 16R^2 得 128 pi R^2/3'),
    # 支线一：Hopf_research（约 15 条，assert + print）
    ('ROOT_Hopf_research.zip', "assert max(errn,err2,err4)<1e-7", 'NUM',
     '300 组随机采样的归一化/梯度/曲率误差，真数值'),
    ('ROOT_Hopf_research.zip', "assert abs(E2/E4-1)<1e-10", 'CON',
     'R=sqrt(b/a) 就是使 E2=E4 的构造值 ⇒ 比值为 1 非检验'),
    ('ROOT_Hopf_research.zip', 'expected=32*math.pi**2*math.sqrt(a*b)', 'CON',
     'E/hbar 期望值由 (a,b) 直接代入，与数值同源'),
    # 支线二：multi_geometry_research（20 条 check）
    ('ROOT_multi_geometry_research.zip', "check('rank-two counterexample nonzero Maxwell residual'", 'NUM',
     '构造 closed 且 pf=0 但 Maxwell 残差 J.J=1 的反例，真判别力'),
    ('ROOT_multi_geometry_research.zip', "check('200 Grassmannian curvature identity samples'", 'NUM',
     '200 组 Grassmannian 曲率恒等与规范协变，真数值（误差 4.4e-14）'),
    ('ROOT_multi_geometry_research.zip', "check('Hopf trial energy mass-radius relation'", 'CON',
     'M(R0)R0=32 pi^2 h b 是把 R0=sqrt(b/a) 代入后的恒等'),
]

anchor_miss = []
tier_count = {}
PY = {}
for p in PACKS:
    b = member(RAW[p], 'code/verify.py')
    if b is None:
        b = member(RAW[p], 'verify.py')   # 支线包的脚本不在 code/ 下
    PY[p] = (b or b'').decode('utf-8', 'replace')
for pack, anchor, tier, note in ASSERTIONS:
    if anchor not in PY[pack]:
        anchor_miss.append((pack[:8], anchor))
    tier_count[tier] = tier_count.get(tier, 0) + 1

shut('G18', '受控表每条锚点在对应 verify.py 中逐字命中', not anchor_miss,
     '%d 条 / %d miss %s' % (len(ASSERTIONS), len(anchor_miss), anchor_miss[:3]))
shut('G19', '受控表覆盖 9 个包（7 版 + 2 支线）且 >=55 条',
     len(ASSERTIONS) >= 55 and len(set(a[0] for a in ASSERTIONS)) == 9, len(ASSERTIONS))

zero_power = tier_count.get('LIT', 0) + tier_count.get('CON', 0) + tier_count.get('GRP', 0)
discriminative = tier_count.get('NUM', 0) + tier_count.get('THM', 0)
ck('D01', '受控表 / 零判别力 / 有判别力',
   '%d / %d / %d' % (len(ASSERTIONS), zero_power, discriminative), 'INFO')
ck('D02', '零判别力占受控表比例', '%.1f%%' % (100.0 * zero_power / len(ASSERTIONS)), 'INFO')
shut('G20', 'ZERO + DISC = 受控表总数', zero_power + discriminative == len(ASSERTIONS))

# ---------------------------------------------------------------- PART E 扰动检验

def probe(pid, label, f_base, f_pert, expect):
    with localcontext() as ctx:
        ctx.prec = 55
        base = abs(D(f_base()))
        perts = [abs(D(v)) for v in f_pert()]
        maxp = max(perts) if perts else Decimal(0)
        if base <= TOL_IDENT and maxp <= TOL_IDENT:
            got = 'ZERO_POWER'
        elif base <= TOL_IDENT and maxp > BIG:
            got = 'DISCRIMINATIVE'
        else:
            got = 'UNRESOLVED'
        ck(pid, label, 'base=%s max_pert=%s' % (nsig(base, 6), nsig(maxp, 6)), got)
        shut('G21:' + pid, '扰动判据可判定 ' + label, got != 'UNRESOLVED',
             'base=%s pert=%s' % (nsig(base, 6), nsig(maxp, 6)))
        return got == expect


def _u(a, r):
    return -(2 * D(a) / D(r)).sqrt()


probe('E01', 'R15「PG outgoing null」-1+(u+1-u)^2',
      lambda: -1 + (_u('1', '2.3') + 1 - _u('1', '2.3')) ** 2,
      lambda: [-1 + (_u(a, r) + 1 - _u(a, r)) ** 2
               for a, r in (('3.7', '0.4'), ('0.01', '99'), ('5', '5'))],
      'ZERO_POWER')

probe('E02', 'R15「PG horizon outgoing speed」(u+1)@r=2a',
      lambda: _u('1.7', 2 * D('1.7')) + 1,
      lambda: [_u(a, r) + 1 for a, r in (('1.7', '3.0'), ('1.7', '2.05'), ('2.2', '4'))],
      'DISCRIMINATIVE')

probe('E03', 'R15「isotropic radiation stress trace」-U+3U/3',
      lambda: -D('13.7') + 3 * D('13.7') / 3,
      lambda: [-D(u) + 3 * D(u) / 3 for u in ('0.001', '1e9', '42')],
      'ZERO_POWER')

probe('E04', 'R15「null beam stress trace」-U+U',
      lambda: -D('7.1') + D('7.1'),
      lambda: [-D(u) + D(u) for u in ('1e-9', '5', '1e7')],
      'ZERO_POWER')


def _pg(x):
    v = 1 - 1 / D(x).sqrt()
    return (v + 1 / D(x).sqrt()) ** 2 - 1


probe('E05', 'R15「PG null numeric」((1-1/sqrt x)+1/sqrt x)^2-1',
      lambda: _pg('0.25'),
      lambda: [_pg(x) for x in ('0.5', '1.5', '10', '1000')],
      'ZERO_POWER')


def _vprime(a, r):
    J = D('2.5')
    return J * J * (-2 / D(r) ** 3 + 6 * D(a) / D(r) ** 4)


probe('E06', 'R15「photon sphere stationary」V\'=J^2(-2/r^3+6a/r^4)@3a',
      lambda: _vprime('1', 3),
      lambda: [_vprime('1', r) for r in ('2', '2.5', '3.5', '5')],
      'DISCRIMINATIVE')

probe('E07', 'R17「Sobolev interpolation exponents」2/3+1/3-1',
      lambda: Decimal(2) / Decimal(3) + Decimal(1) / Decimal(3) - 1,
      lambda: [Decimal(2) / Decimal(3) + Decimal(1) / Decimal(3) - 1],
      'ZERO_POWER')


def _schur(Z, b1, b2, c11, c12, c22, t, f1, f2):
    orig = D(Z) * D(t) ** 2 + 2 * D(t) * (D(b1) * D(f1) + D(b2) * D(f2)) + \
        (D(c11) * D(f1) ** 2 + 2 * D(c12) * D(f1) * D(f2) + D(c22) * D(f2) ** 2)
    shifted = D(Z) * (D(t) + (D(b1) * D(f1) + D(b2) * D(f2)) / D(Z)) ** 2 + \
        (D(c11) - D(b1) ** 2 / D(Z)) * D(f1) ** 2 + \
        2 * (D(c12) - D(b1) * D(b2) / D(Z)) * D(f1) * D(f2) + \
        (D(c22) - D(b2) ** 2 / D(Z)) * D(f2) ** 2
    return orig - shifted


probe('E08', 'R17「complete square Schur complement」配方恒等',
      lambda: _schur('2.3', '0.7', '-1.1', '3.1', '0.4', '2.2', '5', '1.3', '-0.6'),
      lambda: [_schur('0.4', '9', '0.1', '1e3', '-7', '0.2', '-3', '2', '8'),
               _schur('1e6', '-0.3', '0.3', '-1', '0.9', '4', '0.1', '-2', '0.5')],
      'ZERO_POWER')


def _tri(n, a, b):
    cr = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    return n[0] * cr[0] + n[1] * cr[1] + n[2] * cr[2]


def _antipodal_res():
    n, a, b = (-1, -2, -3), (-1, 0, 2), (4, -1, 1)
    neg = lambda v: tuple(-x for x in v)
    # LHS = (-n).((-a)x(-b))；RHS = -n.(axb) ⇒ 残差 = LHS + n.(axb)
    return _tri(neg(n), neg(a), neg(b)) + _tri(n, a, b)


probe('E09', 'R17「antipodal curvature」(-n).((-a)x(-b)) - (-n.(axb))',
      lambda: _antipodal_res(),
      lambda: [_antipodal_res()],
      'ZERO_POWER')


def _theta(m):
    with localcontext() as ctx:
        ctx.prec = 50
        total = Decimal(0)
        for l in range(-10, 11):
            arg = DPI * (D(m) + 6 * l) ** 2 / 6
            total += (-arg).exp()
        return +total


def _sym(i, j, k):
    if (i + j - k) % 3 != 0:
        return Decimal(0)
    c = D(4) ** (Decimal(1) / 3)
    return c * _theta(2 * i - k) - c * _theta(2 * j - k)


probe('E10', 'R14「symmetry」i<->j 两侧同式',
      lambda: _sym(2, 1, 3),
      lambda: [_sym(i, j, k) for i, j, k in ((1, 2, 0), (0, 0, 3), (2, 2, 1))],
      'ZERO_POWER')


def _inv_resid(seed):
    with localcontext() as ctx:
        ctx.prec = 55
        A = [[D('4.1'), D('0.9'), D('-0.3')], [D('0.9'), D('3.2'), D('0.5')],
             [D('-0.3'), D('0.5'), D('2.7')]]
        v = [D(seed), D(seed) * 2 - 1, D(3) - D(seed)]

        def mul(m, x):
            return [sum(m[i][k] * x[k] for k in range(3)) for i in range(3)]

        a = [[+x for x in A[i]] + [mul(A, v)[i]] for i in range(3)]
        for c in range(3):
            p = max(range(c, 3), key=lambda r: abs(a[r][c]))
            a[c], a[p] = a[p], a[c]
            for r in range(3):
                if r != c and a[c][c] != 0:
                    f = a[r][c] / a[c][c]
                    for cc in range(c, 4):
                        a[r][cc] -= f * a[c][cc]
        back = [a[i][3] / a[i][i] for i in range(3)]
        return max(abs(back[i] - v[i]) for i in range(3))


probe('E11', 'R14「inverse reconstruction」solve(A,A@v)-v',
      lambda: _inv_resid('1.7'),
      lambda: [_inv_resid(s) for s in ('0.1', '2.5', '9')],
      'ZERO_POWER')


def _char(a, b, q):
    return (-1) ** (a * q[0] + b * q[1])


probe('E12', 'R18「FR character」char(q+p)-char(q)char(p)',
      lambda: _char(1, 1, (1, 1)) - _char(1, 1, (1, 0)) * _char(1, 1, (0, 1)),
      lambda: [_char(a, b, ((q[0] + p[0]) % 2, (q[1] + p[1]) % 2)) - _char(a, b, q) * _char(a, b, p)
               for a, b, q, p in ((1, 0, (1, 1), (1, 0)), (0, 1, (0, 1), (1, 1)))],
      'ZERO_POWER')


def _pure_stat(A, n='2.4', B='1.3'):
    return -D(n) * D(A) + (D(n) + 2) * D(B)


probe('E13', 'R13「pure stationarity」dW/dx@A=A0',
      lambda: _pure_stat((D('2.4') + 2) * D('1.3') / D('2.4')),
      lambda: [_pure_stat(v) for v in ('1.0', '2.0', '3.0')],
      'DISCRIMINATIVE')


def _contraction_d(w, E2='1.0', E4='0.4'):
    w = D(w)
    h = D('1e-20')
    Et = lambda u: D(E2) * (3 * u - u * u) / 2 + D(E4) * u * u
    num = (Et(w + h) - Et(w - h)) / (2 * h)
    ana = D(E2) * (3 - 2 * w) / 2 + 2 * D(E4) * w
    return num - ana


probe('E14', 'R16「contraction derivative identity」数值导数 vs 解析导数',
      lambda: _contraction_d('0.5'),
      lambda: [_contraction_d(w) for w in ('0.1', '0.9', '0.33')],
      'ZERO_POWER')

probe('E15', 'R12「helix normalization」sin^2+cos^2-1',
      lambda: dsin('0.31') ** 2 + dcos('0.31') ** 2 - 1,
      lambda: [dsin(t) ** 2 + dcos(t) ** 2 - 1 for t in ('1.2', '2.7', '-0.4')],
      'ZERO_POWER')


def _quad(a):
    """cur(eps)=2 eps^2 * a：二次齐次 ⇒ 比值 4 与 a 无关。"""
    with localcontext() as ctx:
        ctx.prec = 50
        aa = D(a)
        c1 = 2 * (D('1e-3')) ** 2 * aa
        c2 = 2 * (D('2e-3')) ** 2 * aa
        return c2 - 4 * c1


probe('E16', 'R12「quadratic scaling」c(2eps)-4c(eps)（齐次性）',
      lambda: _quad('1'),
      lambda: [_quad(a) for a in ('0.001', '7', '1e6')],
      'ZERO_POWER')


def _sf(x):
    x = D(x)
    return 3 * (x * dcosh(x) - dsinh(x)) / x ** 3


probe('E17', 'R12「form factor positive」max(0, 1-S(x))',
      lambda: max(Decimal(0), 1 - _sf('1')),
      lambda: [max(Decimal(0), 1 - _sf(x)) for x in ('0.01', '3', '10')],
      'ZERO_POWER')


def _hank(n):
    a, b, p, q = D('0.7'), D('1.3'), D('0.4'), D('2.1')
    f = lambda m: a * p ** m + b * q ** m
    return (f(n) * f(n + 2) - f(n + 1) ** 2) - a * b * (p * q) ** n * (p - q) ** 2


probe('E18', 'R12「Hankel two-mode identity」H(n)-ab(pq)^n(p-q)^2',
      lambda: _hank(1),
      lambda: [_hank(n) for n in (0, 3, 7)],
      'ZERO_POWER')

PROBES = [c for c in CHECKS if c['id'].startswith('E') and c['id'] != 'E00']
zp = sum(1 for c in PROBES if c['verdict'] == 'ZERO_POWER')
dc = sum(1 for c in PROBES if c['verdict'] == 'DISCRIMINATIVE')
ck('E00', '扰动检验 零判别力/有判别力/总组数', '%d / %d / %d' % (zp, dc, len(PROBES)), 'INFO')
shut('G22', '扰动检验两类齐全', zp >= 12 and dc >= 3, '%d zero / %d disc' % (zp, dc))

# ---------------------------------------------------------------- PART F 独立复算

RECALC = []


def rec(rid, label, ours, theirs=None, tol=TOL_HARD, note=''):
    o = D(ours) if ours is not None else None
    t = D(theirs) if theirs is not None else None
    if t is None:
        r = None
        ok = True
    else:
        r = rel(o, t)
        ok = (r <= tol)
    RECALC.append({'id': rid, 'label': label,
                   'ours': nsig(o, 32) if o is not None else '-',
                   'theirs': nsig(t, 32) if t is not None else '-',
                   'rel': nsig(r, 6) if r is not None else '-',
                   'note': note, 'ok': ok})
    ck('F' + rid, label, (nsig(r, 6) if r is not None else nsig(o, 16)),
       ('PASS' if ok else 'FAIL') if t is not None else 'INFO')
    if t is not None:
        shut('G23:' + rid, '复算通过 ' + label, ok, 'rel=%s' % (nsig(r, 4) if r is not None else '-'))
    return o


ALPHA = D('0.0072973525643')
GG = D('6.67430e-11')
HH = D('6.62607015e-34')
HBAR = HH / (2 * DPI)
CC = D('299792458')
ME = D('9.1093837139e-31')
MP = (HBAR * CC / GG).sqrt()
RATIO = MP / ME
XX = 1 / (RATIO * RATIO)
E1V = de1_small(XX)
REQUIRED = 12 * DPI / ALPHA
NMIN = REQUIRED / E1V
R12V = (load_json('ROOT_R12_2026-12-03.zip', 'results/verification.json').get('values') or {})

rec('01', 'R12 E1(m_P/m_e 的倒平方) vs 来料 E1_max', E1V, R12V.get('E1_max'))
rec('02', 'R12 12*pi/alpha vs 来料 sum_required', REQUIRED, R12V.get('sum_required'))
rec('03', 'R12 N_eff_min(连续) vs 来料', NMIN, R12V.get('N_eff_min_continuous'))
NCEIL = int(NMIN.to_integral_value(rounding='ROUND_CEILING'))
ck('F04', 'R12 N_min 整数上界', NCEIL, 'PASS' if NCEIL == 51 else 'FAIL')
shut('G24', 'R12 整数上界 51 且 50 不足 / 51 满足',
     NCEIL == 51 and 50 * E1V < REQUIRED <= 51 * E1V,
     'nmin=%s 50E1=%s req=%s 51E1=%s' % (nsig(NMIN, 10), nsig(50 * E1V, 10),
                                         nsig(REQUIRED, 10), nsig(51 * E1V, 10)))
rec('05', 'R12 普朗克/电子质量比 vs 来料', RATIO, R12V.get('planck_to_electron_mass_ratio'))
rec('25', 'R12 N_unit_charge_min_integer vs 来料', NCEIL,
    R12V.get('N_unit_charge_min_integer'), tol=Decimal('1e-40'))

with localcontext() as ctx:
    ctx.prec = 60
    # x = u^2 代换：被积 2 e^{-u^2}(1-e^{-u^2})^2/u^3 在 u->0 处 -> 2u，无 0/0
    def _ln2716_kernel(u):
        if u == 0:
            return Decimal(0)
        eu2 = (-(u * u)).exp()
        return 2 * eu2 * (1 - eu2) ** 2 / u ** 3

    vi = integ(_ln2716_kernel, Decimal(0), Decimal(8), n=48, segs=32)
    # 来料键名是 mp.mpf(0) 的字符串形态 'a0.0'，不是 'a0'（本册自抓）
rec('06', 'R12 ln(27/16) 数值积分 vs 来料 finite_gravity_spectrum', vi,
    R12V.get('finite_gravity_spectrum'), tol=Decimal('1e-20'))

Z5 = dzeta(5)
B5 = dbeta5_sum()
B5F = 5 * DPI ** 5 / 1536
rec('07', 'R12 beta(5) 级数 vs 5*pi^5/1536', B5, B5F, tol=Decimal('1e-20'))
rec('08', 'R12 Wilson a=0（乘 1e4）vs 来料', -3 * Z5 / (32 * DPI ** 6) * 10000,
    R12V.get('R8_V_times1e4_a0.0'))
rec('09', 'R12 Wilson a=1/4（乘 1e4）vs 来料', 45 * Z5 / (16384 * DPI ** 6) * 10000,
    R12V.get('R8_V_times1e4_a0.25'))
rec('10', 'R12 Wilson a=1/2（乘 1e4）vs 来料', 45 * Z5 / (512 * DPI ** 6) * 10000,
    R12V.get('R8_V_times1e4_a0.5'))

hopf = []
for power, coef, expo in ((2, 4, 1), (3, 2, 0), (4, 2, -1)):
    for Rv in ('0.1', '1', '3'):
        Rr = D(Rv)
        # u=tan(theta)：u^2/(1+u^2)^p du = sin^2 cos^(2p-4) dtheta（含 du 的 sec^2）
        got = 4 * DPI * Rr ** (3 - power) * (2 ** power) * integ(
            lambda th, p=power: dsin(th) ** 2 * dcos(th) ** (2 * p - 4),
            Decimal(0), DPI / 2, n=64, segs=8)
        want = D(coef) * DPI ** 2 * Rr ** expo
        rr = rel(got, want)
        hopf.append({'p': power, 'R': Rv, 'rel': nsig(rr, 6)})
        shut('G25:%d:%s' % (power, Rv), 'Hopf 积分 p=%d R=%s 解析-数值' % (power, Rv),
             rr <= Decimal('1e-25'), nsig(rr, 4))
rec('11', 'Hopf 积分 9 组解析-数值最大相对差', max(D(h['rel']) for h in hopf), None,
    note='|'.join('p%d/R%s:%s' % (h['p'], h['R'], h['rel']) for h in hopf))

# 来料写 c=mp.root(3,4)：mpmath 签名是 root(x,n)=x^(1/n) ⇒ c=3^(1/4)，不是 4^(1/3)。
# 若误读成 4^(1/3)，det 会差 3.08 倍（本册自抓，见判定册）。
c13 = D(3) ** (Decimal(1) / 4)
th4 = [_theta(m) for m in range(4)]
pairs = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]
T = []
for (i, j) in pairs:
    row = []
    for k in range(6):
        row.append(c13 * _theta(2 * i - k) if (i + j - k) % 3 == 0 else Decimal(0))
    T.append(row)
detT = det_mat(T)
det_closed = (c13 ** 2 * (th4[0] * th4[1] - th4[2] * th4[3])) ** 3
R14V = (load_json('ROOT_R14_2026-12-04.zip', 'results/verification.json').get('values') or {})
rec('12', 'R14 det(T) 独立复算 vs 来料 T_det', detT, R14V.get('T_det'))
rec('13', 'R14 |det(T)| vs 闭式 (c^2(th0th1-th2th3))^3（来料用 abs）', abs(detT), det_closed)

sf_rows = []
for x in ('0.0001', '0.1', '1', '3', '10'):
    X = D(x)
    S = 3 * (X * dcosh(X) - dsinh(X)) / X ** 3
    num = 3 * integ(lambda t, X=X: (t * t * dsinh(X * t) / (X * t)) if t != 0 else Decimal(0),
                    Decimal(0), Decimal(1), n=64, segs=8)
    rr = rel(S, num)
    sf_rows.append({'x': x, 'S': nsig(S, 20), 'rel': nsig(rr, 6)})
    shut('G26:' + x, '形状因子 x=%s 闭式 vs 数值' % x, rr <= Decimal('1e-18'), nsig(rr, 4))
S10 = 3 * (D(10) * dcosh(D(10)) - dsinh(D(10))) / 1000
ck('F14', 'S(10) 量级（名义 form factor 却指数增长）', nsig(S10, 12), 'INFO')
shut('G27', 'S(10) >> 1（与 form factor 命名不符，机器登记）', S10 > 100, nsig(S10, 6))

cap_rows = []
for x in ('.0001', '.01', '.1', '.5', '1', '2', '5', '10', '100'):
    X = D(x)
    cap = 4 * DPI * (X - dtanh(X))
    chx = dcosh(X)
    with localcontext() as ctx:
        ctx.prec = 50

        def U(r, X=X, chx=chx):
            return (1 / chx) if r == 0 else (dsinh(r) / (r * chx))

        def DU(r, X=X, chx=chx):
            return Decimal(0) if r == 0 else ((r * dcosh(r) - dsinh(r)) / (r * r * chx))

        # 被积函数在 [0,X] 上指数增长，分段数随 X 增加，否则长区间上 Gauss 精度失控
        sg = 8 if X <= 2 else min(64, int(X * 2))
        q = 4 * DPI * integ(lambda r: r * r * U(r), Decimal(0), X, n=48, segs=sg)
        en = 2 * DPI * (integ(lambda r: r * r * (U(r) ** 2 + DU(r) ** 2),
                              Decimal(0), X, n=48, segs=sg)
                        + (X - dtanh(X)) ** 2 / X)
    rq, re_ = rel(q, cap), rel(en, cap / 2)
    cap_rows.append({'X': x, 'rel_charge': nsig(rq, 6), 'rel_energy': nsig(re_, 6)})
    shut('G28:' + x, 'R18 电荷积分 X=%s' % x, rq <= Decimal('1e-22'), nsig(rq, 4))
    shut('G29:' + x, 'R18 能量积分 X=%s' % x, re_ <= Decimal('1e-22'), nsig(re_, 4))
rec('15', 'R18 电荷积分 9 组最大相对差', max(D(r['rel_charge']) for r in cap_rows), None,
    note='|'.join('X%s:%s' % (r['X'], r['rel_charge']) for r in cap_rows))
rec('16', 'R18 能量积分 9 组最大相对差', max(D(r['rel_energy']) for r in cap_rows), None)


def _cap(R):
    return 4 * DPI * (D(R) - dtanh(D(R)))


def _cp(R):
    return 4 * DPI * dtanh(D(R)) ** 2


def _energy(R, N):
    return D(R) + 1 / D(R) + D(N) ** 2 / (2 * _cap(R))


def _de(R, N):
    return 1 - 1 / D(R) ** 2 - D(N) ** 2 * _cp(R) / (2 * _cap(R) ** 2)


coul = []
for N in (0, 1, 2, 5, 10, 20, 50, 100):
    with localcontext() as ctx:
        ctx.prec = 50
        lo, hi = Decimal('0.5'), Decimal('2')
        while _de(hi, N) < 0:
            hi *= 2
        for _ in range(240):
            mid = (lo + hi) / 2
            if _de(mid, N) < 0:
                lo = mid
            else:
                hi = mid
        R = (lo + hi) / 2
        E = _energy(R, N)
        bound = 2 * (1 + D(N) ** 2 / (8 * DPI)).sqrt()
    coul.append({'N': N, 'R': nsig(R, 20), 'E_minus_bound': nsig(E - bound, 8),
                 'ok': bool(E >= bound)})
    shut('G30:%d' % N, 'R18 Coulomb 下界 N=%d' % N, E >= bound,
         'E-bound=%s' % nsig(E - bound, 4))
rec('17', 'R18 Coulomb 下界 8 个 N 最小裕量', min(D(c['E_minus_bound']) for c in coul), None,
    note='|'.join('N%d:%s' % (c['N'], c['E_minus_bound']) for c in coul))

inertia = 16 * integ(lambda t: dsin(t) ** 3, Decimal(0), DPI, n=64, segs=4) * 2 * DPI
rec('18', 'R18 惯性系数 2pi*int sin^3*16 vs 128pi/3', inertia, 128 * DPI / 3)

ps = []
with localcontext() as ctx:
    ctx.prec = 60
    for a in ('1', '2.5'):
        A = D(a)
        J = D('3.3')
        v1 = J * J * (-2 / (27 * A ** 3) + 6 * A / (81 * A ** 4))
        v2 = J * J * (6 / (81 * A ** 4) - 24 * A / (243 * A ** 5))
        w2 = (1 - 2 * A / (3 * A)) / ((3 * A) ** 2)
        r_vpp = rel(v2, -2 * J * J / (81 * A ** 4))
        r_w2 = rel(w2, 1 / (27 * A ** 2))
        ps.append({'a': a, 'Vp': nsig(v1, 6), 'Vpp_rel': nsig(r_vpp, 6),
                   'w2_rel': nsig(r_w2, 6)})
        shut('G31:' + a, "R15 光子球 V'@3a=0 (a=%s)" % a, abs(v1) < Decimal('1e-45'),
             nsig(v1, 4))
        shut('G32:' + a, "R15 光子球 V'' 与 -2J^2/(81a^4) (a=%s)" % a,
             r_vpp < Decimal('1e-45'), nsig(r_vpp, 4))
        shut('G33:' + a, 'R15 角频率^2=1/(27a^2) (a=%s)' % a,
             r_w2 < Decimal('1e-45'), nsig(r_w2, 4))
ck('F19', 'R15 光子球三式', ' | '.join('a=%s:%s/%s/%s' % (r['a'], r['Vp'], r['Vpp_rel'], r['w2_rel'])
                                      for r in ps), 'PASS')

ALPHAG = GG * ME ** 2 / (HBAR * CC)
rec('20', 'alphaG=G m_e^2/(hbar c) 独立复算', ALPHAG, None)
cross = []
for p, key in (('ROOT_R12_2026-12-03.zip', 'alphaG_electron'),
               ('ROOT_R14_2026-12-04.zip', 'electron_alphaG')):
    v = (load_json(p, 'results/verification.json').get('values') or {}).get(key)
    if v is not None:
        cross.append({'pack': p[:8], 'value': nsig(D(v), 25), 'rel': nsig(rel(D(v), ALPHAG), 6)})
for p, key in (('ROOT_R15_2026-12-04.zip', 'electron_alpha_G'),
               ('ROOT_R16_2026-12-04.zip', 'electron_alphaG')):
    j = load_json(p, 'results/numbers.json') or {}
    if j.get(key) is not None:
        cross.append({'pack': p[:8], 'value': nsig(D(j[key]), 25),
                      'rel': nsig(rel(D(j[key]), ALPHAG), 6)})
shut('G34', '跨版本 alphaG 一致（>=3 包同一常数）',
     len(cross) >= 3 and all(D(c['rel']) < Decimal('1e-20') for c in cross),
     '|'.join('%s:%s' % (c['pack'], c['rel']) for c in cross))
ck('F21', '跨版本 alphaG 报告点 / 最大相对差',
   '%d / %s' % (len(cross), max(D(c['rel']) for c in cross) if cross else '-'), 'INFO')

with localcontext() as ctx:
    ctx.prec = 50
    Aa, Bb = D('0.8'), D('1.4')
    Rs16 = (Bb / Aa).sqrt() / 2
    E16 = 16 * DPI ** 2 * Aa * Rs16 + 4 * DPI ** 2 * Bb / Rs16
    MR16 = E16 * Rs16
    eta = D('0.16')
    Rs17 = (Bb * eta / (2 * Aa)).sqrt()
    M17 = 32 * (2 ** D('0.5')) * DPI ** 2 * (Aa * Bb * eta).sqrt()
    E17 = 32 * DPI ** 2 * Aa * Rs17 + 16 * DPI ** 2 * Bb * eta / Rs17
with localcontext() as ctx:
    ctx.prec = 60
    rhs22 = 8 * DPI ** 2 * Bb
rec('22', 'R16 尺度平衡 M*R* vs 8 pi^2 B', MR16, rhs22, tol=Decimal('1e-40'))
rec('23', 'R17 尺度平衡 E(R*) vs M*', E17, M17, tol=Decimal('1e-40'))
ck('F24', '尺度平衡族输入/输出计数（与 r486 V160 同族，只登记）',
   'R*(A,B)、M*(A,B)：2 输入 2 输出，参数未减', 'INFO')

# ---------------------------------------------------------------- PART G 跨版本

ck('H01', '七版各自新增的结果文件',
   'R12 finite_source | R13 flux_windows | R14 r9_reference+scales | R15 horizon | '
   'R16 contraction+archive_check | R17 scales+archive_check | R18 charged_scales', 'INFO')
ck('H02', '七版共用同一套 CODATA 输入',
   'alpha=0.0072973525643 G=6.67430e-11 h=6.62607015e-34 me=9.1093837139e-31', 'INFO')
shut('G35', '七版都设 mpmath 工作精度',
     all('mp.dps' in PY[p] for p in SEVEN))
shut('G36', '七版都用 sympy 化简自身定义（结构性自证模式）',
     all('sympy' in PY[p] for p in SEVEN))

# ---------------------------------------------------------------- 产物

OUT = {
    'tag': TAG, 'date': DATE,
    'subject': 'ufthub/01_原始下载包/202612b_原始包 的 11 个 ZIP（覆盖账 11/11 NONE）',
    'packs': {p: {'bytes': INFO[p]['bytes'], 'sha256': INFO[p]['sha256'],
                  'entries': INFO[p]['entries'], 'crc_ok': INFO[p]['crc_ok']} for p in PACKS},
    'unique_contents': len(UNIQ),
    'chain': chain_rows,
    'r11_nested_bytes': len(r11) if r11 else 0,
    'sha256sums': sums_rows,
    'assertions': ASSERT_ROWS,
    'assert_total': total_asserts,
    'tiers': tier_count,
    'zero_power': zero_power,
    'discriminative': discriminative,
    'controlled_table': [{'pack': a[0], 'anchor': a[1], 'tier': a[2], 'note': a[3]}
                         for a in ASSERTIONS],
    'probes': PROBES,
    'recalc': RECALC,
    'hopf': hopf,
    'shape_factor': sf_rows,
    'charged': cap_rows,
    'coulomb': coul,
    'photon_sphere': ps,
    'cross_version_alphaG': cross,
    'checks': CHECKS,
    'guards': SHUTS,
    'guard_count': len(SHUTS),
    'limits': [
        '按 ZIP 计：11 个 ZIP 中 R13 有 3 个逐字节相同的副本，唯一内容 9 份',
        'R11 无独立归档，链式快照只可核 6 跳（R12 内嵌 R11 无对照）',
        '断言分档是「受控表 %d 条」口径，不外推为 686 条逐条已分类' % len(ASSERTIONS),
        '扰动检验判「零判别力」只否定该条的证明力，不否定其数学内容',
        '本册判的是「验证输出能否当证据」，不否证来料的数学工作',
        '尺度平衡族与 r486 V160 / r410 定理族同构，本册只登记不重判',
    ],
}

jp = os.path.join(DATA, TAG + '.json')
mpth = os.path.join(DATA, TAG + '.md')
rp = os.path.join(DATA, TAG + '_report.txt')

with open(jp, 'w', encoding='utf-8') as f:
    json.dump(OUT, f, ensure_ascii=False, indent=1, sort_keys=True)

L = []
L.append('# ' + TAG)
L.append('')
L.append('> 对象：`ufthub/01_原始下载包/202612b_原始包` 的 11 个 ZIP（覆盖账 11/11 NONE）')
L.append('> 内容：ROOT R12–R18 七版迭代包 + `ROOT_Hopf_research` + `ROOT_multi_geometry_research`')
L.append('> 口径：只判「来料的机器读数能否复算」；不重判物理主张、不改评级、不代选参数')
L.append('')
L.append('## 一、包清点')
L.append('')
L.append('| 包 | 字节 | 成员 | CRC | SHA256 |')
L.append('|---|---|---|---|---|')
for p in PACKS:
    L.append('| `%s` | %d | %d | %s | `%s…` |' % (
        p, INFO[p]['bytes'], INFO[p]['entries'],
        'OK' if INFO[p]['crc_ok'] else 'FAIL', INFO[p]['sha256'][:16]))
L.append('')
L.append('唯一内容 **%d** 份（R13 三个副本同一哈希 `%s…`）。' % (
    len(UNIQ), INFO['ROOT_R13_2026-12-03.zip']['sha256'][:16]))
L.append('')
L.append('## 二、链式快照（主链 6 跳 + 支线 1 跳）')
L.append('')
L.append('| 外层 | 内嵌 | 内嵌 SHA256 | 磁盘 SHA256 | 一致 |')
L.append('|---|---|---|---|---|')
for r in chain_rows:
    L.append('| `%s` | `%s` | `%s…` | `%s…` | %s |' % (
        r['outer'], r['inner'], r['nested_sha'][:16], r['disk_sha'][:16],
        'YES' if r['same'] else 'NO'))
L.append('')
L.append('R12 内嵌 `ROOT_R11_2026-12-03.zip`（%d 字节）；磁盘无 R11，该跳不可对照。' %
         (len(r11) if r11 else 0))
L.append('支线第 7 跳：`ROOT_multi_geometry_research.zip` 内嵌 `ROOT_Hopf_research.zip`，与磁盘同名包逐字节相同。' if same7
         else '支线第 7 跳不一致。')
L.append('')
L.append('## 三、发行自洽（SHA256SUMS 逐条重算）')
L.append('')
L.append('| 包 | 列出 | 匹配 | 自指跳过 |')
L.append('|---|---|---|---|')
for r in sums_rows:
    L.append('| `%s` | %d | %d | %d |' % (r['pack'], r['listed'], r['matched'], r['selfref']))
L.append('')
L.append('## 四、断言账（七版 %d 条，全部自报 PASS）' % total_asserts)
L.append('')
L.append('| 包 | 断言 | 自报通过 | json 形态 | 工作精度 |')
L.append('|---|---|---|---|---|')
for r in ASSERT_ROWS:
    L.append('| `%s` | %d | %d | `%s` | %s |' % (
        r['pack'], r['n'], r['passed'], r['shape'], r['digits']))
L.append('')
L.append('两支线小包（无 verification.json，用 `assert` / `check(` + results.txt）：')
L.append('')
L.append('| 包 | assert | check( | PASS 行 | FAIL 行 |')
L.append('|---|---|---|---|---|')
for r in BRANCH_ROWS:
    L.append('| `%s` | %d | %d | %d | %d |' % (
        r['pack'], r['asserts'], r['checks'], r['pass_lines'], r['fail_lines']))
L.append('')
L.append('## 五、断言分档（受控表 %d 条，锚点逐条机检）' % len(ASSERTIONS))
L.append('')
L.append('| 档 | 含义 | 条数 |')
L.append('|---|---|---|')
tier_meaning = {'LIT': '字面/算术恒等（`-U+U`、`u+1-u`、`2/3+1/3`）',
                'CON': '构造恒等（解回来、定义代回、循环）',
                'GRP': '群论恒等（有限群特征同态）',
                'NUM': '真数值（可复算且扰动会破坏）',
                'THM': '真代数/解析定理'}
for t in ('LIT', 'CON', 'GRP', 'NUM', 'THM'):
    if t in tier_count:
        L.append('| %s | %s | %d |' % (t, tier_meaning[t], tier_count[t]))
L.append('')
L.append('零判别力（LIT+CON+GRP）= **%d**，有判别力（NUM+THM）= **%d**；占受控表 **%.1f%% / %.1f%%**。' % (
    zero_power, discriminative, 100.0 * zero_power / len(ASSERTIONS),
    100.0 * discriminative / len(ASSERTIONS)))
L.append('')
L.append('| # | 包 | 锚点 | 档 | 说明 |')
L.append('|---|---|---|---|---|')
for i, a in enumerate(ASSERTIONS, 1):
    L.append('| %d | `%s` | `%s` | %s | %s |' % (
        i, a[0].replace('ROOT_', '').replace('.zip', ''), a[1].replace('|', '/'), a[2], a[3]))
L.append('')
L.append('## 六、扰动检验（同一条断言：声明点 vs 邻域扰动）')
L.append('')
L.append('| 组 | 断言 | 残差读数 | 判定 |')
L.append('|---|---|---|---|')
for c in PROBES:
    L.append('| %s | %s | `%s` | **%s** |' % (
        c['id'], c['desc'].replace('|', '/'), c['value'], c['verdict']))
L.append('')
L.append('零判别力 **%d** 组 / 有判别力 **%d** 组。' % (zp, dc))
L.append('')
L.append('## 七、独立复算')
L.append('')
L.append('| # | 项 | 本册 | 来料/闭式 | 相对差 |')
L.append('|---|---|---|---|---|')
for i, r in enumerate(RECALC, 1):
    L.append('| %d | %s | `%s` | `%s` | %s |' % (
        i, r['label'], r['ours'], r['theirs'], r['rel']))
L.append('')
L.append('Hopf：' + '；'.join('p%d/R%s→%s' % (h['p'], h['R'], h['rel']) for h in hopf))
L.append('')
L.append('| X | 电荷积分相对差 | 能量积分相对差 |')
L.append('|---|---|---|')
for r in cap_rows:
    L.append('| %s | %s | %s |' % (r['X'], r['rel_charge'], r['rel_energy']))
L.append('')
L.append('| N | R* | E−下界 | 满足 |')
L.append('|---|---|---|---|')
for c in coul:
    L.append('| %d | %s | %s | %s |' % (c['N'], c['R'], c['E_minus_bound'], 'YES' if c['ok'] else 'NO'))
L.append('')
L.append('## 八、守卫')
L.append('')
L.append('共 **%d** 条，全部通过。' % len(SHUTS))
L.append('')
L.append('| ID | 守卫 | 明细 |')
L.append('|---|---|---|')
for s in SHUTS:
    L.append('| %s | %s | `%s` |' % (s['id'], s['desc'].replace('|', '/'), s['detail'].replace('|', '/')))
L.append('')
L.append('## 九、口径限制')
L.append('')
for x in OUT['limits']:
    L.append('- ' + x)
L.append('')

with open(mpth, 'w', encoding='utf-8') as f:
    f.write('\n'.join(L))

R = []
R.append('%s report · %s' % (TAG, DATE))
R.append('zips: 11  unique contents: %d' % len(UNIQ))
R.append('chain byte-identical: %d/6 main + %d/1 branch' % (chain_ok, 1 if same7 else 0))
R.append('sha256sums: %d/%d (selfref %d)' % (sums_ok, sums_total,
                                             sum(r['selfref'] for r in sums_rows)))
R.append('assertions: %d  self-reported PASS: %d' % (
    total_asserts, sum(r['passed'] for r in ASSERT_ROWS)))
R.append('tiers: ' + ' '.join('%s %d' % (k, tier_count[k])
                              for k in ('LIT', 'CON', 'GRP', 'NUM', 'THM') if k in tier_count))
R.append('probes: zero %d / disc %d' % (zp, dc))
R.append('guards: %d/%d' % (sum(1 for s in SHUTS if s['ok']), len(SHUTS)))
with open(rp, 'w', encoding='utf-8') as f:
    f.write('\n'.join(R) + '\n')

print('\n'.join(R))
print('WROTE', jp)

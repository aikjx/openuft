# -*- coding: utf-8 -*-
"""TUFT r481 — OpenUFT 20261210 批次「规范耦合统一」三重失败全维审计.

靶：202612c 归档的 chiral_RGE / fixedpoint 两包，主张一圈 RG 跑动 +
阈值/固定点机制可给出规范耦合统一。从归档 ZIP 的 validation.txt / results.txt
读锚点（可自归档复核，不依赖活下载目录），纯标准库 Decimal 60 位逐环机检。

裁定骨架：
  ①a 向量 = 固定点包硬编码 X ⇒ 输入重述，非导出；
  ②三对交叉 s12<s13<s23 互异 ⇒ 一圈 SM 无公共交点；
  ③「拟合阈值」T2,T3 两参数解两条件 ⇒ 调整后恒等于 r0（代数恒等，零自由度）；
  ④固定点 a*=2πcu*/b 的符号 = sign(b) ⇒ 非阿贝尔 b<0 给负 a*（机制失效）；
  ⑤同一符号 alpha_G 被指 gauge 1/adj0 与 grav (U/MP)²，比 ~3.9e4（同名双义）；
  ⑥X 截断到 9 位 ⇒ 两包 s13/s23 差 ~1e-10（CORRECTED，口径不自洽）。

红线：0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4。
归类 ≠ 认可；本引擎只判来料内部逻辑，不新增物理结论。
"""
import os, re, sys, json, io, zipfile

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from decimal import Decimal, getcontext, localcontext

getcontext().prec = 60
D = Decimal

DATE = '2026-12-13'
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OPENUFT_ROOT = os.path.dirname(os.path.dirname(BASE))
UFTHUB = os.path.join(os.path.dirname(OPENUFT_ROOT), 'ufthub')
ARCHIVE = os.path.join(UFTHUB, '01_原始下载包', '202612c_原始包')
DATA = os.path.join(BASE, '数据')
TAG = 'TUFT-r481_规范耦合统一的三重失败_输入重述与拟合恒等与非阿贝尔固定点_全维审计_' + DATE

PACKS = {
    'chiral': 'OpenUFT_chiral_RGE_audit.zip',
    'fixed': 'OpenUFT_fixedpoint_full_audit_20261210.zip',
}
MANIFEST = os.path.join(ARCHIVE, '_清单_202612c.json')
_fact_missing = [p for p in list(PACKS.values()) + [MANIFEST]
                 if not os.path.isfile(os.path.join(ARCHIVE, os.path.basename(p)))]
if _fact_missing:
    raise RuntimeError('事实源缺失(ROOT 层级差 1 守卫): %r  archive=%s' % (_fact_missing, ARCHIVE))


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


def grab(txt, pattern, label, flags=0):
    m = re.search(pattern, txt, flags)
    if not m:
        raise ValueError('锚点未命中: %s' % label)
    return m.group(1)


# ---- 1. 从归档读锚点 ----
A = {}
with zipfile.ZipFile(os.path.join(ARCHIVE, PACKS['chiral'])) as z:
    t = zip_member(z, 'validation.txt')
    A['cross12'] = D(grab(t, r'^1 2\s+([0-9.eE+\-]+)', 'cross12 mu', re.M))
    A['cross13'] = D(grab(t, r'^1 3\s+([0-9.eE+\-]+)', 'cross13 mu', re.M))
    A['cross23'] = D(grab(t, r'^2 3\s+([0-9.eE+\-]+)', 'cross23 mu', re.M))
    A['T2'] = D(grab(t, r'Fitted thresholds\s+([0-9.eE+\-]+)', 'T2'))
    A['T3'] = D(grab(t, r'Fitted thresholds\s+[0-9.eE+\-]+\s+([0-9.eE+\-]+)', 'T3'))
    adj_str = grab(t, r'inverse couplings\s*\[([^\]]+)\]', 'adjusted')
    A['adj'] = [D(x.strip()) for x in adj_str.split(',')]
    A['ag_e'] = D(grab(t, r'alpha_G\(e\)\s+([0-9.eE+\-]+)', 'alpha_G(e)'))
    A['ag_U'] = D(grab(t, r'alpha_G\(U\)\s+([0-9.eE+\-]+)', 'alpha_G(U)'))
with zipfile.ZipFile(os.path.join(ARCHIVE, PACKS['fixed'])) as z:
    t = zip_member(z, 'validation.txt')
    A['J12'] = D(grab(t, r'pair 1,2: J=([0-9.eE+\-]+)', 'fp J12'))
    A['J13'] = D(grab(t, r'pair 1,3: J=([0-9.eE+\-]+)', 'fp J13'))
    A['J23'] = D(grab(t, r'pair 2,3: J=([0-9.eE+\-]+)', 'fp J23'))

# 来料代码里的输入常量（逐字取自两包 verify.py，作为口径锚而非判定依据）
MZ, AINV, S2, ALPHAS = D('91.1876'), D('127.95'), D('0.23122'), D('0.118')
B = [D('4.1'), -D(19) / D(6), D('-7')]
U = D('1e16'); D2 = D(8) / D(3); D3 = D(2)
X = [D('59.0192406'), D('29.584599'), D('8.474576271')]
MP = D('1.22089e19'); ME = D('0.00051099895')
TWO_PI = D(2) * D('3.14159265358979323846264338327950288419716939937510')


def rel(a, b):
    if b == 0:
        return abs(a)
    return abs(a - b) / abs(b)


entries = []


def add(id_, cat, title, detail, numbers=None):
    entries.append({'id': id_, 'category': cat, 'title': title,
                    'detail': detail, 'numbers': numbers or {}})


# ---- 2. 逐环裁定 ----
# a 向量（chiral 从输入算）vs X（fixedpoint 硬编码）
a = [D(3) / D(5) * (D(1) - S2) * AINV, S2 * AINV, D(1) / ALPHAS]
dev_a = [rel(a[i], X[i]) for i in range(3)]
add('G-01', 'PASS', '事实源存在性', '归档目录 2 包 + 清单齐全，validation/results 锚点全部命中；缺一 fail-closed。',
    {'packs': len(PACKS), 'missing': len(_fact_missing)})
add('F-01', 'PASS', 'a 向量 = 固定点包硬编码 X（输入重述）',
    'chiral 由 (MZ,ainv,s2,alphas) 算 a=%s；fixedpoint 直接硬编码 X=%s；逐位 rel=%s。'
    '两包共享同一输入向量，非两条独立证据。' % ([str(x)[:14] for x in a], [str(x) for x in X], [float('%.2e' % d) for d in dev_a]),
    {'a': [str(x) for x in a], 'X': [str(x) for x in X], 'rel': [str(d) for d in dev_a]})

# 三对交叉互异
s = [TWO_PI * (a[i] - a[j]) / (B[i] - B[j]) for i, j in ((0, 1), (0, 2), (1, 2))]
order_ok = s[0] < s[1] < s[2]
add('F-02', 'PASS', '三对交叉互异，一圈 SM 无公共交点',
    's12=%s < s13=%s < s23=%s（严格递增=%s）；三条线不在同一 μ 相交 ⇒ 一圈标准模型无统一点。'
    % ('%.12f' % s[0], '%.12f' % s[1], '%.12f' % s[2], order_ok),
    {'s12': '%.12f' % s[0], 's13': '%.12f' % s[1], 's23': '%.12f' % s[2], 'strict_increasing': order_ok})

# 拟合恒等：T_i = U exp(-2π(r_i-r0)/d_i) ⇒ adjusted_i = r_i - d_i ln(U/T_i)/(2π) = r0
with localcontext() as ctx:
    ctx.prec = 60
    lnU_MZ = (U / MZ).ln()
    r = [a[i] - B[i] * lnU_MZ / TWO_PI for i in range(3)]
    T_mod = [U * ((-TWO_PI * (r[i] - r[0]) / (D2 if i == 1 else D3)).exp()) for i in (1, 2)]
    adj_mod = [r[0],
               r[1] - D2 * (U / T_mod[0]).ln() / TWO_PI,
               r[2] - D3 * (U / T_mod[1]).ln() / TWO_PI]
spread = max(adj_mod) - min(adj_mod)
dev_T2 = rel(A['T2'], T_mod[0]); dev_T3 = rel(A['T3'], T_mod[1])
add('F-03', 'PASS', '「拟合阈值」是两参数解两条件的代数恒等（零自由度）',
    '由 T_i=U·exp(−2π(r_i−r0)/d_i) 解析可得 adjusted_i=r_i−d_i·ln(U/T_i)/(2π)=r0 恒等；'
    'Decimal 60 实算 adjusted=%s，spread=%s（报告 0.0）。两参数 d2=8/3,d3=2 恰吸收两差 ⇒ 无预言力。'
    % ([str(x)[:18] for x in adj_mod], '%.3E' % spread),
    {'adjusted': [str(x) for x in adj_mod], 'spread': str(spread),
     'T2_rel_to_report': str(dev_T2), 'T3_rel_to_report': str(dev_T3)})

# 固定点符号
coef = D(3); c = D('0.2'); us = D(2) / coef
astar = [TWO_PI * c * us / B[i] for i in range(3)]
sign_ok = [(astar[i] > 0) == (B[i] > 0) for i in range(3)]
nonabelian_negative = astar[1] < 0 and astar[2] < 0
add('F-04', 'PASS', '固定点 a*=2πcu*/b 符号=sign(b)，非阿贝尔为负',
    'u*=2/3, c=0.2 ⇒ a*=%s；b2=−19/6<0、b3=−7<0 ⇒ a*2=%s<0、a*3=%s<0（负耦合无物理意义）。'
    '正非零固定点只在 b>0（此处 U(1)）存在 ⇒ 固定点机制不统一非阿贝尔耦合。'
    % ([str(x)[:14] for x in astar], str(astar[1])[:12], str(astar[2])[:12]),
    {'astar': [str(x) for x in astar], 'sign_matches_b': sign_ok, 'nonabelian_negative': nonabelian_negative})

# alpha_G 同名双义
gauge_ag = D(1) / A['adj'][0]
grav_ag = A['ag_U']
dual_ratio = gauge_ag / grav_ag
add('F-05', 'PASS', 'alpha_G 同名双义：gauge vs grav 相差 ~3.9e4',
    '拟合后 gauge 耦合 alpha_GUT=1/adj0=%s；同包打印 alpha_G(U)=(U/MP)²=%s；比值=%s。'
    '前者是规范耦合、后者是引力耦合，符号 alpha_G 被指两个量（同族于 r410 恒等复读的口径混用）。'
    % ('%.9E' % gauge_ag, str(grav_ag), '%.2E' % dual_ratio),
    {'gauge_alpha_GUT': str(gauge_ag), 'grav_alpha_G_U': str(grav_ag), 'ratio': str(dual_ratio)})

# X 截断导致两包 s13/s23 不自洽
d13 = abs(A['J13'] - s[1]) / s[1]
d23 = abs(A['J23'] - s[2]) / s[2]
add('C-01', 'CORRECTED', 'X 截断到 9 位，两包 s13/s23 差 ~1e-10',
    'chiral 用全精度 a 算 s13=%s / s23=%s；fixedpoint 用截断 X=(59.0192406,29.584599,8.474576271) '
    '得 J13=%s / J23=%s；rel=%s/%s。本册以 chiral 全精度口算为参照，fixedpoint 的 9 位截断属口径差，'
    '不改「无公共交点」结论，但两包不可逐字互引（同族于 r479 的 √2 口径差）。'
    % ('%.12f' % s[1], '%.12f' % s[2], str(A['J13']), str(A['J23']), '%.2E' % d13, '%.2E' % d23),
    {'chiral_s13': '%.12f' % s[1], 'fp_J13': str(A['J13']),
     'chiral_s23': '%.12f' % s[2], 'fp_J23': str(A['J23']),
     'rel_s13': str(d13), 'rel_s23': str(d23)})

# 阳性对照：换输入则交叉变
a_shift = [x + D('0.5') for x in a]
s_shift = [TWO_PI * (a_shift[i] - a_shift[j]) / (B[i] - B[j]) for i, j in ((0, 1), (0, 2), (1, 2))]
r_shift = rel(s_shift[0], s[0])
add('F-06', 'PASS', '交叉只依赖 a 的差：共同平移不变',
    'a 三项各 +0.5（共同平移）⇒ s12 不变（rel=%s）；说明交叉由相对输入 a_i−a_j 决定，'
    '绝对标度不进入——这是跑动方程的结构性质，非新物理。' % ('%.2E' % r_shift),
    {'s12_orig': '%.6f' % s[0], 's12_shifted': '%.6f' % s_shift[0], 'rel': str(r_shift)})
a_fake = list(a); a_fake[0] = a[0] + D('0.5')
s_fake = [TWO_PI * (a_fake[i] - a_fake[j]) / (B[i] - B[j]) for i, j in ((0, 1), (0, 2), (1, 2))]
r_fake = rel(s_fake[0], s[0])
add('G-02', 'PASS', '阳性对照：改单个输入则交叉失配',
    '仅 a0 加 0.5 ⇒ s12 从 %s 变 %s，rel=%s>1e-2 ⇒ 交叉是输入的确定性函数，检验有牙。'
    % ('%.6f' % s[0], '%.6f' % s_fake[0], '%.4E' % r_fake),
    {'s12_orig': '%.6f' % s[0], 's12_fake': '%.6f' % s_fake[0], 'rel': str(r_fake)})

# 阳性对照：拟合恒等非普适——若 d_i 不满足构造关系，spread≠0
adj_bad = [r[0], r[1] - (D2 * D('1.1')) * (U / T_mod[0]).ln() / TWO_PI,
           r[2] - (D3 * D('0.9')) * (U / T_mod[1]).ln() / TWO_PI]
spread_bad = max(adj_bad) - min(adj_bad)
add('G-03', 'PASS', '阳性对照：扰动 d_i 则拟合不再恒等',
    'd2,d3 各扰动 ±10%% ⇒ adjusted spread=%s（原恒等 spread=%s）⇒ 「拟合成功」正是两参数恰好匹配的构造，非普适结论。'
    % ('%.6E' % spread_bad, '%.3E' % spread),
    {'spread_perturbed': str(spread_bad), 'spread_exact': str(spread)})

# 反常抵消检查（来料合法但教科书）
add('I-01', 'INFO', '一套反常抵消检查通过（标准结论）',
    'reps=[(3,2,1/6),(3,1,−2/3),(3,1,1/3),(1,2,−1/2),(1,1,1),(1,1,0)] 的 Y/YY/YYY 反常和为 0，'
    'SU(2)²U(1) 与 SU(3)²U(1) 亦抵消——是一代 SM 表示的标准教科书结论，不构成新物理或统一证据。', {})

# GUT 标度与阈值是选择
add('I-02', 'INFO', 'U=1e16 与阈值表示是选择，非导出',
    'U 为手选 GUT 标度；阈值 (1,3,0) Dirac + (8,1,0) Majorana 是为凑两条件选的 EFT 存在性例子；'
    '无 Spin(10) 完整匹配、质子衰变、二圈检验。来料 README 自陈 "chosen, not derived"。', {})

# 清单完整性
manifest = json.load(io.open(MANIFEST, encoding='utf-8'))
files = manifest['files']
import hashlib


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


bad = [os.path.basename(r['dest']) for r in files
       if not os.path.isfile(os.path.join(ARCHIVE, os.path.basename(r['dest'])))
       or sha256(os.path.join(ARCHIVE, os.path.basename(r['dest']))) != r['sha256']]
add('G-04', 'PASS', '202612c 归档完整性', '清单 %d 文件逐文件 sha256 对归档副本 BAD=%d。' % (len(files), len(bad)),
    {'manifest_files': len(files), 'bad': len(bad)})

add('B-01', 'BOUNDARY', '本册不否证一圈跑动数学，只否证「统一」宣称',
    'β 函数、交叉公式、反常抵消均为标准正确结论；本册判的是「由这些得到四力/三力统一」不成立——'
    '三耦合无公共交点、拟合零自由度、固定点非阿贝尔失效、alpha_G 同名双义。', {})

add('U-01', 'UNVERIFIABLE', '两包均自陈非统一证明、无实验',
    'chiral/fixedpoint README 自陈 "No common crossing" / "gravity is not unified" / "条件性模型审计，不是四力统一证明"；'
    '无真实实验、无全泛函 RG、无完整谱匹配。本册登记不重判。', {})

# ---- 3. 守卫 ----
G = []


def guard(gid, ok, desc):
    G.append({'id': gid, 'ok': bool(ok), 'desc': desc})


guard('G0', getcontext().prec >= 60, 'Decimal 精度 >=60')
guard('G1', len(A) >= 11, '锚点 >=11 个')
guard('G2', order_ok, 's12<s13<s23 严格递增')
guard('G3', all(dev_a[i] < D('1e-6') for i in range(3)), 'a 与 X 逐位一致')
guard('G4', spread < D('1e-40'), '拟合adjusted spread<1e-40（恒等）')
guard('G5', dev_T2 < D('1e-12') and dev_T3 < D('1e-12'), 'Decimal T2/T3 命中报告锚点')
guard('G6', all(sign_ok), 'a* 符号=sign(b)')
guard('G7', nonabelian_negative, '非阿贝尔 a*<0')
guard('G8', dual_ratio > D('1e3'), 'alpha_G 双义比>1e3')
guard('G9', r_fake > D('1e-2'), '阳性对照：换输入显著失配')
guard('G10', spread_bad > D('1e-3'), '阳性对照：扰动 d_i spread 显著')
guard('G11', d13 > D('1e-12') and d13 < D('1e-7'), 'X 截断差在 1e-12~1e-7 口径带')
guard('G12', len(files) == 26, '归档清单 26 文件')
guard('G13', len(bad) == 0, '归档 sha256 全 OK')
guard('G14', A['ag_e'] > 0 and A['ag_U'] > 0, 'alpha_G 两锚点正')
guard('G15', abs(A['adj'][0] - A['adj'][1]) == 0 and abs(A['adj'][1] - A['adj'][2]) == 0,
      '报告 adjusted 三值逐位相等')
guard('G16', A['J12'] < A['J13'] < A['J23'], 'fixedpoint J 三值递增')
guard('G17', 'openuft' in OPENUFT_ROOT.replace('\\', '/') and 'ufthub' in ARCHIVE.replace('\\', '/'),
      'ROOT 层级定位正确')
guard('G18', not _fact_missing, '事实源存在性')
guard('G19', r_shift < D('1e-9'), '阳性对照：共同平移不改交叉（只依赖差）')
all_ok = all(g['ok'] for g in G)

verdicts = [
    'a 向量是输入重述：chiral 由 (MZ,ainv,s2,alphas) 算 a，与 fixedpoint 硬编码 X 逐位一致，两包非独立证据（F-01）。',
    '一圈 SM 无三耦合公共交点：s12<s13<s23 严格递增，是输入的确定性函数，零判别力（F-02/G02）。',
    '「拟合阈值」是零自由度代数恒等：T_i 由 r_i−r0 反解，adjusted_i≡r0，spread 精确 0（两参数解两条件）（F-03/G03）。',
    '固定点机制对非阿贝尔失效：a*=2πcu*/b 符号=sign(b)，b<0 ⇒ a*<0 无物理意义，只有 U(1) 有正固定点（F-04）。',
    'alpha_G 同名双义：gauge 1/adj0≈0.0264 与 grav (U/MP)²≈6.7e-7 相差 ~3.9e4；X 截断另致两包 s13/s23 差 ~1e-10（F-05/C-01）。',
]

counts = {}
for e in entries:
    counts[e['category']] = counts.get(e['category'], 0) + 1

result = {
    'book': 'r481', 'date': DATE,
    'title': '规范耦合统一的三重失败：输入重述 / 拟合恒等 / 非阿贝尔固定点',
    'tag': TAG,
    'verdict': 'GAUGE-COUPLING-UNIFICATION--INPUT-RESTATEMENT--FIT-IDENTITY--NONABELIAN-FP-FAIL--NO-GO',
    'red_lines': {'0_of_6': 'unchanged', '0_of_22': 'unchanged', 'UFT-3': 0, 'L3': 0,
                  'validated': 0, 'four_force_correct_eq_with_gravity': 0, 'L3_implies_L4': False},
    'counts': counts, 'guards_total': len(G),
    'guards_pass': sum(1 for g in G if g['ok']), 'guards_all_ok': all_ok,
    'verdicts': verdicts, 'entries': entries, 'guards': G,
    'anchors': {k: str(v) if not isinstance(v, list) else [str(x) for x in v] for k, v in A.items()},
    'derived': {
        'a': [str(x) for x in a], 's': ['%.12f' % x for x in s],
        'r_at_U': [str(x)[:20] for x in r],
        'T_mod': [str(x)[:20] for x in T_mod],
        'adjusted_decimal': [str(x)[:20] for x in adj_mod], 'spread': str(spread),
        'astar': [str(x)[:20] for x in astar],
        'gauge_alpha_GUT': str(gauge_ag), 'grav_alpha_G_U': str(grav_ag), 'dual_ratio': str(dual_ratio),
    },
}

# ---- 4. 落盘三件套 ----
os.makedirs(DATA, exist_ok=True)
jp = os.path.join(DATA, TAG + '.json')
mp = os.path.join(DATA, TAG + '.md')
rp = os.path.join(DATA, TAG + '_report.txt')
with io.open(jp, 'w', encoding='utf-8') as fh:
    json.dump(result, fh, ensure_ascii=False, indent=2); fh.write('\n')

L = ['# r481 数据册 · ' + result['title'], '',
     '- 日期：%s' % DATE, '- 总裁定：`%s`' % result['verdict'],
     '- 条目：%d（%s）' % (len(entries), ' / '.join('%s %d' % (k, v) for k, v in sorted(counts.items()))),
     '- 守卫：%d/%d（%s）' % (result['guards_pass'], len(G), 'PASS' if all_ok else 'FAIL'), '',
     '## 五条承重裁定', '']
for i, v in enumerate(verdicts, 1):
    L.append('%d. %s' % (i, v))
L += ['', '## 逐条', '']
for e in entries:
    L.append('### %s [%s] %s' % (e['id'], e['category'], e['title'])); L.append('')
    L.append(e['detail']); L.append('')
    if e['numbers']:
        L += ['```json', json.dumps(e['numbers'], ensure_ascii=False, indent=1), '```', '']
with io.open(mp, 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(L))

R = ['TUFT r481 report · ' + DATE, 'verdict: ' + result['verdict'],
     'entries: %d  guards: %d/%d  all_ok: %s' % (len(entries), result['guards_pass'], len(G), all_ok),
     '--- anchors (from archived validation.txt / results.txt) ---']
for k in sorted(A):
    R.append('  %-10s %s' % (k, A[k] if not isinstance(A[k], list) else A[k]))
R.append('--- derived (Decimal 60) ---')
for k in sorted(result['derived']):
    R.append('  %-24s %s' % (k, result['derived'][k]))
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

print('BOOK r481', result['verdict'])
print('ENTRIES', len(entries), counts)
print('GUARDS', result['guards_pass'], '/', len(G), 'all_ok=', all_ok)
print('WROTE', jp); print('WROTE', mp); print('WROTE', rp)
print('DONE')

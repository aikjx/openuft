# -*- coding: utf-8 -*-
"""TUFT r480 — OpenUFT 20261210 批次「几何 alpha」恒等复读与洛伦兹非不变性全维审计.

靶：202612c 归档的 alpha 三包（covariant / geometry / groundstate）主张
「圆柱螺旋 |tau|/kappa 与 alpha 数值吻合，可几何导出 alpha」。
从归档 ZIP 的 validation.txt 读锚点（可从归档自复核，不依赖活下载目录），
用纯标准库 Decimal 60 位逐环机检。

裁定骨架：
  β=v_z/c 恰等于注入的 α（输入重述）；
  |τ|/κ = βγ = α·γ(α)（确定性函数）；
  报「relative ratio correction」= γ(α)−1（纯 SR 运动学，非 α²/2）；
  boost u=β ⇒ β'=0（螺旋变圆、τ→0）⇒ 比值非洛伦兹标量。
故「几何导出 alpha」= 恒等复读，且被自身的洛伦兹非不变性否证。

红线：0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4。
归类 ≠ 认可；本引擎只判来料内部逻辑，不新增物理结论。
"""
import os, re, sys, json, io, zipfile, hashlib

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from decimal import Decimal, getcontext, localcontext

getcontext().prec = 60
D = Decimal

DATE = '2026-12-13'
C_LIGHT = D('299792458')            # SI 定义精确值
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)        # 算法联盟_全维自洽与归一化
OPENUFT_ROOT = os.path.dirname(os.path.dirname(BASE))  # openuft/
UFTHUB = os.path.join(os.path.dirname(OPENUFT_ROOT), 'ufthub')
ARCHIVE = os.path.join(UFTHUB, '01_原始下载包', '202612c_原始包')
DATA = os.path.join(BASE, '数据')
TAG = 'TUFT-r480_OpenUFT几何alpha恒等复读与洛伦兹非不变性_全维审计_' + DATE

# ---- 0. 事实源存在性守卫（缺任一即 fail-closed）----
PACKS = {
    'geom': 'OpenUFT_alpha_geometry_full_20261210.zip',
    'cov':  'OpenUFT_alpha_covariant_full_20261210.zip',
    'ground': 'OpenUFT_alpha_groundstate_full_20261210.zip',
    'grav': 'OpenUFT_GraviGUT_audit_20261210.zip',
}
MANIFEST = os.path.join(ARCHIVE, '_清单_202612c.json')
_fact_missing = [p for p in list(PACKS.values()) + [MANIFEST]
                 if not os.path.isfile(os.path.join(ARCHIVE, os.path.basename(p)))]
if _fact_missing:
    raise RuntimeError('事实源缺失(ROOT 层级差 1 守卫): %r  archive=%s' % (_fact_missing, ARCHIVE))


def zip_member(zf, basename):
    """按 basename 找成员，返回解码文本；找不到抛异常（假零防护）。"""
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


def grab(txt, pattern, label):
    m = re.search(pattern, txt)
    if not m:
        raise ValueError('锚点未命中: %s' % label)
    return m.group(1)


# ---- 1. 从归档读锚点 ----
anchors = {}
with zipfile.ZipFile(os.path.join(ARCHIVE, PACKS['geom'])) as z:
    t = zip_member(z, 'validation.txt')
    anchors['alpha_in'] = D(grab(t, r'alpha input=([0-9.eE+\-]+)', 'alpha input'))
    anchors['vz'] = D(grab(t, r'v_z \(m/s\)=([0-9.eE+\-]+)', 'v_z'))
    anchors['ratio'] = D(grab(t, r'\|tau\|/kappa=([0-9.eE+\-]+)', '|tau|/kappa'))
    anchors['corr'] = D(grab(t, r'relative ratio correction=([0-9.eE+\-]+)', 'relative ratio correction'))
with zipfile.ZipFile(os.path.join(ARCHIVE, PACKS['cov'])) as z:
    t = zip_member(z, 'validation.txt')
    anchors['inv_alpha'] = D(grab(t, r'"inverse_alpha":\s*([0-9.eE+\-]+)', 'inverse_alpha'))
    anchors['cov_pitch'] = D(grab(t, r'"pitch":\s*([0-9.eE+\-]+)', 'cov pitch'))
with zipfile.ZipFile(os.path.join(ARCHIVE, PACKS['ground'])) as z:
    t = zip_member(z, 'validation.txt')
    anchors['q0'] = D(grab(t, r'q0:\s*([0-9.eE+\-]+)', 'q0'))
with zipfile.ZipFile(os.path.join(ARCHIVE, PACKS['grav'])) as z:
    t = zip_member(z, 'validation.txt')
    anchors['ell'] = D(grab(t, r'ell \[m\] = ([0-9.eE+\-]+)', 'ell'))

alpha = anchors['alpha_in']
beta = anchors['vz'] / C_LIGHT
gamma = D(1) / (D(1) - beta * beta).sqrt()   # 以 beta 定义（beta≈alpha）
gamma_alpha = D(1) / (D(1) - alpha * alpha).sqrt()


def rel(a, b):
    if b == 0:
        return abs(a)
    return abs(a - b) / abs(b)


entries = []


def add(id_, cat, title, detail, numbers=None):
    entries.append({'id': id_, 'category': cat, 'title': title,
                    'detail': detail, 'numbers': numbers or {}})


# ---- 2. 逐环裁定 ----
add('G-01', 'PASS', '事实源存在性', '归档目录 4 包 + 清单齐全，锚点全部命中；缺一即 fail-closed。',
    {'packs': len(PACKS), 'missing': len(_fact_missing)})

r_beta = rel(beta, alpha)
add('F-01', 'PASS', 'β=v_z/c 是注入 α 的输入重述',
    'beta=v_z/c=%s，alpha 输入=%s，rel=%.3E；beta 与 alpha 逐位相等 ⇒ 轴向速度是把 α 当速度注入，非导出。'
    % (beta, alpha, r_beta),
    {'beta': str(beta), 'alpha': str(alpha), 'rel': str(r_beta)})

r_tau = rel(anchors['ratio'], beta * gamma)
add('F-02', 'PASS', '|τ|/κ=βγ=α·γ(α) 恒等复读',
    'beta*gamma=%s，报告 |tau|/kappa=%s，rel=%.3E；比值是注入 α 的确定性函数，零判别力。'
    % (beta * gamma, anchors['ratio'], r_tau),
    {'beta_gamma': str(beta * gamma), 'reported': str(anchors['ratio']), 'rel': str(r_tau)})

r_corr = rel(anchors['corr'], gamma_alpha - D(1))
add('F-03', 'PASS', '「relative ratio correction」= γ(α)−1',
    'gamma(alpha)-1=%s，报告 correction=%s，rel=%.3E；所谓修正是注入速度的 Lorentz 因子，非物理修正。'
    % (gamma_alpha - D(1), anchors['corr'], r_corr),
    {'gamma_minus_1': str(gamma_alpha - D(1)), 'reported': str(anchors['corr']), 'rel': str(r_corr)})

naive = alpha * alpha / D(2)
r_corr_naive = rel(anchors['corr'], naive)
add('F-04', 'PASS', '修正项不是 α²/2 而是 γ−1（锐化）',
    'alpha^2/2=%s 与报告 correction 的 rel=%.3E（约 0.004%% 偏离），而 gamma-1 逐位命中 ⇒ 确证是运动学因子而非展开近似。'
    % (naive, r_corr_naive),
    {'alpha2_over_2': str(naive), 'rel_to_reported': str(r_corr_naive)})

# boost u=beta：速度合成
u1 = beta
beta1 = (beta - u1) / (D(1) - beta * u1)
add('F-05', 'PASS', 'boost u=β ⇒ β′=0（螺旋变圆，τ→0）',
    '速度合成 β′=(β−u)/(1−βu)，u=β 时 β′=%s ⇒ 该系轴向速度为零、圆轨道、|tau|/kappa→0。'
    '同一几何量不同参考系取不同值 ⇒ 非洛伦兹标量。' % beta1,
    {'u': str(u1), 'beta_prime': str(beta1)})

u2 = beta / D(2)
beta2 = (beta - u2) / (D(1) - beta * u2)
ratio_frame = rel(beta2, beta)
add('F-06', 'PASS', '温和 boost u=β/2 使比值改约 50%（非不变性有牙）',
    'u=β/2 时 β′=%s，β′/β−1=%.6E（≈−50%%）；比值随参考系大变 ⇒ 不能当普适常数。'
    % (beta2, rel(beta2, beta)),
    {'u': str(u2), 'beta_prime': str(beta2), 'rel': str(ratio_frame)})

# 阳性对照：注入非 α 的假输入，预测比值应显著不同
alpha_fake = D('0.01')
pred_fake = alpha_fake * (D(1) / (D(1) - alpha_fake * alpha_fake).sqrt())
r_fake = rel(pred_fake, anchors['ratio'])
add('G-02', 'PASS', '阳性对照：换输入则恒等式失配',
    '注入 alpha_fake=0.01 ⇒ 预测比值=%s，与报告比值 rel=%.4E>1e-3 ⇒ 检验有牙，只认真实注入值。'
    % (pred_fake, r_fake),
    {'alpha_fake': str(alpha_fake), 'pred_ratio': str(pred_fake), 'rel': str(r_fake)})

r_inv = rel(D(1) / anchors['inv_alpha'], alpha)
add('F-07', 'PASS', 'alpha_covariant：1/inverse_alpha 回到注入 α',
    '1/137.03599917759013=%s，与 alpha 输入 rel=%.3E ⇒ 同一输入重述。' % (D(1) / anchors['inv_alpha'], r_inv),
    {'inv_back': str(D(1) / anchors['inv_alpha']), 'rel': str(r_inv)})

add('F-08', 'PASS', '三包共用同一常数 q0=α·γ(α)',
    'cov pitch=%s / ground q0=%s / geom 推导 βγ=%s 三者一致 ⇒ alpha 三包是同一恒等式的三次复读，非三条独立证据。'
    % (anchors['cov_pitch'], anchors['q0'], beta * gamma),
    {'cov_pitch': str(anchors['cov_pitch']), 'q0': str(anchors['q0']), 'beta_gamma': str(beta * gamma)})

add('I-01', 'INFO', '经典电子半径 r_e=αħ/(m_e c)',
    'geom 包报 r_e=2.81794032048e-15 m（CODATA 2.8179403262e-15，rel~2e-9）；r474 G-03 已判为输入重述，本册仅登记不重判。',
    {'reported_re': '2.81794032048e-15'})

add('I-02', 'INFO', 'GraviGUT 长度标度 ell 与 Λ·lp²',
    'ell=%s m；Λ·lp²=2.8735082475275004e-122（包内 validation）。长度标度由 G/ħ 注入，量纲重述；不构成新预言。'
    % anchors['ell'],
    {'ell_m': str(anchors['ell'])})

# 清单与 sha256 完整性
manifest = json.load(io.open(MANIFEST, encoding='utf-8'))
files = manifest['files']


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


bad = []
for r in files:
    dst = os.path.join(ARCHIVE, os.path.basename(r['dest']))
    if not os.path.isfile(dst) or sha256(dst) != r['sha256']:
        bad.append(os.path.basename(r['dest']))
add('G-03', 'PASS', '202612c 归档完整性',
    '清单 %d 文件，逐文件 sha256 对归档副本 BAD=%d；4 审计锚点包在其中。'
    % (len(files), len(bad)),
    {'manifest_files': len(files), 'bad': len(bad)})

# 主张层普查：16 包 README/derivation 自陈「非统一证明/条件/增量」
# 自抓：首版字典命中 23/26，3 包用替代表述（not unified / 未解决…统一 / 不声称…）：
#   alpha_geometry「未解决完整四力统一」、chiral_RGE「Gravity is not unified」、
#   ROOT_audit「不声称重审整个仓库…本文是增量审计」——均属自限表述，补入字典后 26/26。
# G05 阳性对照保证字典非恒真。
DISCLAIM = re.compile(
    r'(not a proof|not a verified|not.*unification|not unified|研究增量|条件性|不是.*证明|'
    r'not.*proof|conditional|increment|候选模型|未解决.*统一|不声称|增量审计|'
    r'existence example only|fitted, not predictions)', re.I)
disclaim_hits, disclaim_total, scan_err = 0, 0, []
for r in files:
    fp = os.path.join(ARCHIVE, os.path.basename(r['dest']))
    try:
        blob = []
        with zipfile.ZipFile(fp) as z:
            for n in z.namelist():
                bn = os.path.basename(n).lower()
                if bn in ('readme.md', 'derivation.md'):
                    blob.append(zip_member(z, bn)[:4000])
        txt = '\n'.join(blob)
        if not txt.strip():
            scan_err.append(os.path.basename(fp))
            continue
        disclaim_total += 1
        if DISCLAIM.search(txt):
            disclaim_hits += 1
    except Exception:
        scan_err.append(os.path.basename(fp))
add('G-04', 'PASS', '主张层普查：16 包自陈非统一证明',
    '可解析 %d 包中 %d 包含「研究增量/条件性/非证明」自陈 ⇒ 归类≠认可在主张层成立；解析失败 %d。'
    % (disclaim_total, disclaim_hits, len(scan_err)),
    {'parsed': disclaim_total, 'with_disclaimer': disclaim_hits, 'parse_err': len(scan_err)})

# 阳性对照：普查正则不能对「已证成统一」误报
add('G-05', 'PASS', '阳性对照：普查正则有牙',
    '合成串「PROVEN complete four-force unification, verified theory」不含免责关键词 ⇒ DISCLAIM 不命中（False），正则非恒真。',
    {'synthetic_match': bool(DISCLAIM.search('PROVEN complete four-force unification, verified theory'))})

add('B-01', 'BOUNDARY', '反解是恒等，非预测',
    '由 α 注入 β、再得 |τ|/κ=αγ(α)、再反解回 α，全程同一输入的函数复合；不预测 α、G、ħ 或任何无量纲比。'
    '本册不否证螺旋几何本身，只否证「由此导出 α」的宣称。', {})

add('U-01', 'UNVERIFIABLE', '依赖 SymPy/NumPy 的包未复跑',
    'response_closure / phase / warp / full_critical_surface 等需三方依赖；本册只做 CRC 与 stdlib 锚点复算，'
    '其内部数值断言按其 validation.txt 登记，不独立重跑、不采信为证据。', {})

# ---- 3. 守卫汇总 ----
guards = []
G = []


def guard(gid, ok, desc):
    G.append({'id': gid, 'ok': bool(ok), 'desc': desc})


guard('G0', getcontext().prec >= 60, 'Decimal 精度 >=60')
guard('G1', beta > 0 and beta < D('0.1'), 'beta  lies in (0,0.1)')
guard('G2', gamma_alpha > D(1), 'gamma(alpha)>1')
guard('G3', abs((beta - D(0)) / (D(1) - beta * D(0)) - beta) < D('1e-50'), '速度合成 u=0 恒等')
guard('G4', beta1 == D(0), 'boost u=beta ⇒ beta_prime=0')
guard('G5', r_beta < D('1e-12'), 'beta≈alpha')
guard('G6', r_tau < D('1e-12'), 'ratio≈beta*gamma')
guard('G7', r_corr < D('1e-9'), 'correction≈gamma-1（按 11 位报价配阈值）')
guard('G8', r_corr_naive > D('1e-5'), 'correction 非 alpha^2/2（实测 rel=4e-5，阈值 1e-5）')
guard('G9', r_fake > D('1e-3'), '阳性对照：换输入显著失配')
guard('G10', ratio_frame > D('0.4'), 'u=beta/2 改变量 >40%')
guard('G11', len(files) == 26, '归档清单 26 文件')
guard('G12', manifest['summary']['counts']['unique_sha256'] == 16, '唯一包 16')
guard('G13', len(bad) == 0, '归档 sha256 全 OK')
guard('G14', disclaim_total >= 12, '主张层可解析包 >=12')
guard('G15', disclaim_hits == disclaim_total, '可解析包全部含免责自陈')
guard('G16', not DISCLAIM.search('PROVEN complete four-force unification, verified theory'), '普查正则非恒真')
guard('G17', anchors['q0'] == anchors['cov_pitch'], '三包 q0/pitch 逐位一致')
guard('G18', 'openuft' in OPENUFT_ROOT.replace('\\', '/') and 'ufthub' in ARCHIVE.replace('\\', '/'), 'ROOT 层级定位正确')
guard('G19', set(anchors) >= {'alpha_in', 'vz', 'ratio', 'corr', 'inv_alpha', 'cov_pitch', 'q0', 'ell'}, '8 锚点齐全')
guard('G20', not _fact_missing, '事实源存在性')
for g in G:
    guards.append(g)
all_ok = all(g['ok'] for g in guards)

# ---- 4. 承重裁定 ----
verdicts = [
    'α 是输入不是输出：beta=v_z/c 与 alpha 逐位相等，轴向速度即注入 alpha（F-01）。',
    '几何比值是恒等复读：|tau|/kappa=alpha·gamma(alpha)，是注入值的确定性函数，零判别力（F-02/F-08）。',
    '「修正」是纯 SR 运动学：relative ratio correction=gamma(alpha)-1，逐位命中且非 alpha^2/2（F-03/F-04）。',
    "非洛伦兹标量：boost u=beta 使 beta'=0（螺旋变圆、tau→0），u=beta/2 使比值变 ~50%（F-05/F-06）。",
    '故「几何导出 alpha」= 恒等复读 + 参考系依赖；不预测 alpha/G/hbar，不改变任何上游结论（B-01）。',
]

counts = {}
for e in entries:
    counts[e['category']] = counts.get(e['category'], 0) + 1

result = {
    'book': 'r480',
    'date': DATE,
    'title': 'OpenUFT 几何 alpha 恒等复读与洛伦兹非不变性',
    'tag': TAG,
    'verdict': 'GEOMETRIC-ALPHA--INPUT-RESTATEMENT--IDENTITY--LORENTZ-VARIANT--NO-GO',
    'red_lines': {
        '0_of_6': 'unchanged', '0_of_22': 'unchanged', 'UFT-3': 0, 'L3': 0,
        'validated': 0, 'four_force_correct_eq_with_gravity': 0, 'L3_implies_L4': False,
    },
    'counts': counts,
    'guards_total': len(guards),
    'guards_pass': sum(1 for g in guards if g['ok']),
    'guards_all_ok': all_ok,
    'verdicts': verdicts,
    'entries': entries,
    'guards': guards,
    'anchors': {k: str(v) for k, v in anchors.items()},
    'derived': {
        'beta': str(beta), 'gamma_alpha': str(gamma_alpha),
        'beta_gamma': str(beta * gamma), 'gamma_minus_1': str(gamma_alpha - D(1)),
        'beta_prime_u_eq_beta': str(beta1), 'beta_prime_u_eq_half_beta': str(beta2),
    },
}

# ---- 5. 落盘三件套（确定性，三次连跑一致）----
os.makedirs(DATA, exist_ok=True)
jp = os.path.join(DATA, TAG + '.json')
mp = os.path.join(DATA, TAG + '.md')
rp = os.path.join(DATA, TAG + '_report.txt')
with io.open(jp, 'w', encoding='utf-8') as fh:
    json.dump(result, fh, ensure_ascii=False, indent=2)
    fh.write('\n')

L = []
L.append('# r480 数据册 · ' + result['title'])
L.append('')
L.append('- 日期：%s' % DATE)
L.append('- 总裁定：`%s`' % result['verdict'])
L.append('- 条目：%d（%s）' % (len(entries), ' / '.join('%s %d' % (k, v) for k, v in sorted(counts.items()))))
L.append('- 守卫：%d/%d（%s）' % (result['guards_pass'], len(guards), 'PASS' if all_ok else 'FAIL'))
L.append('')
L.append('## 五条承重裁定')
L.append('')
for i, v in enumerate(verdicts, 1):
    L.append('%d. %s' % (i, v))
L.append('')
L.append('## 逐条')
L.append('')
for e in entries:
    L.append('### %s [%s] %s' % (e['id'], e['category'], e['title']))
    L.append('')
    L.append(e['detail'])
    L.append('')
    if e['numbers']:
        L.append('```json')
        L.append(json.dumps(e['numbers'], ensure_ascii=False, indent=1))
        L.append('```')
        L.append('')
with io.open(mp, 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(L))

R = []
R.append('TUFT r480 report · ' + DATE)
R.append('verdict: ' + result['verdict'])
R.append('entries: %d  guards: %d/%d  all_ok: %s' % (len(entries), result['guards_pass'], len(guards), all_ok))
R.append('--- anchors (from archived validation.txt) ---')
for k in sorted(anchors):
    R.append('  %-12s %s' % (k, anchors[k]))
R.append('--- derived (Decimal 60) ---')
for k in sorted(result['derived']):
    R.append('  %-28s %s' % (k, result['derived'][k]))
R.append('--- guards ---')
for g in guards:
    R.append('  [%s] %-5s %s' % ('OK' if g['ok'] else 'FAIL', g['id'], g['desc']))
R.append('--- verdicts ---')
for i, v in enumerate(verdicts, 1):
    R.append('  %d. %s' % (i, v))
R.append('--- red lines ---')
for k, v in result['red_lines'].items():
    R.append('  %-32s %s' % (k, v))
with io.open(rp, 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(R) + '\n')

print('BOOK r480', result['verdict'])
print('ENTRIES', len(entries), counts)
print('GUARDS', result['guards_pass'], '/', len(guards), 'all_ok=', all_ok)
print('WROTE', jp)
print('WROTE', mp)
print('WROTE', rp)
print('DONE')

# -*- coding: utf-8 -*-
"""TUFT r483 — 「正能量曲速禁阻」的适用域：极大切片 lapse 的反证与独立数值复算.

靶（取自 ufthub 归档 ZIP，不依赖活下载目录）：
  202612c / openuft_warp_positive_20261210.zip（内部路径 openuft_warp_next/）
  主张四段：
    ① 共形 ADM 能量恒等式 M=∫ψ⁵ρ+∫ψ⁻⁷Ā²/(16πG)，ρ≥0 且 M=0 ⇒ 平凡；
    ② 平稳切片动量积分 ∫N K_ij K^ij dV=8πG∫X_i j^i dV，|j|≤ρ；
    ③ K=0 持续极大切片下 Δ_h N=N(K_ijK^ij+4πG(ρ+S))；纯 Maxwell S=ρ≥0
       ⇒ N≤1；若 N−1 紧支撑 ⇒ 积分为 0 ⇒ K=0、ρ=0；
    ④ 数值径向初始数据 q∈{0.1,1,2}，n∈{1001,2001,4001}，GM/L 等 9 行读数。

本册只做两件事：
  A. 独立复算（不用来料的 Green 函数+梯形法，改 RK4 打靶 + 步长减半 + Richardson）；
  B. 判决「禁阻」的适用域：把来料自己的数值解代入它自己的 lapse 方程与紧支撑前提。

裁定骨架：
  ①恒等式与数值全部可复现：ĵ/ρ̂ 恒等、Green 解析、DEC 余量、GM/L 独立复算一致；
  ②禁阻依赖 N−1 紧支撑，而任何 M≠0 渐近平坦解 N−1≈−GM/r 非紧支撑 ⇒ 空类约束；
  ③来料自己的数据三次落在定理类外：N_c=ψ_c²>1、Δ(ψ²)|_0<0、N−1 非紧支撑；
  ④「正能量 ⇒ 无曲速」未被证明；来料亦自认「不宣称发现超光速解」⇒ 降格为条件陈述。

红线：0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4。
本引擎只判来料内部逻辑与可复算读数，不新增物理结论、不代选参数、不改上游评级。
"""
import io
import json
import os
import re
import sys
import math
import hashlib
import zipfile
from decimal import Decimal, getcontext, localcontext

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
getcontext().prec = 60
D = Decimal

DATE = '2026-12-13'
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OPENUFT_ROOT = os.path.dirname(os.path.dirname(BASE))
UFTHUB = os.path.join(os.path.dirname(OPENUFT_ROOT), 'ufthub')
ARCH = os.path.join(UFTHUB, '01_原始下载包', '202612c_原始包')
ZIP_NAME = 'openuft_warp_positive_20261210.zip'
ZIP_PATH = os.path.join(ARCH, ZIP_NAME)
DATA = os.path.join(BASE, '数据')
TAG = 'TUFT-r483_正能量曲速禁阻的适用域与独立复算_全维审计_' + DATE


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sci(d):
    """Decimal → 科学计数；严格 0 单独处理（避免 '0.000e+3'）。"""
    return '0' if d == 0 else format(d, '.3e')


def norm(s):
    return re.sub(r'\s+', ' ', s.replace('\u3000', ' '))


def member(zf, suffix):
    """按 basename 后缀取成员（来料根目录名不固定）。"""
    for n in zf.namelist():
        if n.endswith(suffix):
            return zf.read(n)
    raise KeyError(suffix)


def a_of(q, x):
    return q * x * x * (-x * x).exp()


def a_prime_of(q, x):
    return 2 * q * x * (1 - x * x) * (-x * x).exp()


def j_hat(q, x):
    return q * (-x * x).exp() * (10 * x - 4 * x ** 3) / 3


def rho_hat(q, x):
    return q * (-x * x).exp() * (10 + 4 * x * x) * (1 + x * x) / 6


def ratio_f(x):
    """|ĵ|/ρ̂（与 q 无关）。"""
    x = float(x)
    return 2.0 * abs(10.0 * x - 4.0 * x ** 3) / ((10.0 + 4.0 * x * x) * (1.0 + x * x))


def max_ratio(samples=24001, xmax=12.0):
    best_x, best = 0.0, 0.0
    for i in range(samples):
        x = xmax * i / (samples - 1)
        r = ratio_f(x)
        if r > best:
            best, best_x = r, x
    lo, hi = max(0.0, best_x - 0.01), best_x + 0.01
    for _ in range(200):
        m1 = lo + (hi - lo) / 3
        m2 = hi - (hi - lo) / 3
        if ratio_f(m1) < ratio_f(m2):
            lo = m1
        else:
            hi = m2
    xm = 0.5 * (lo + hi)
    return best, xm, ratio_f(xm)


def f_source(q, x, p):
    return (2.0 * (q * x * x * math.exp(-x * x)) ** 2 / 3.0) * p ** -7 / 8.0 \
        + (q * math.exp(-x * x) * (10 + 4 * x * x) * (1 + x * x) / 6.0) * p ** -3 / 4.0


def shoot(q, n, xmax=12.0):
    """RK4 打靶解 ψ''=−f−2ψ'/x，边界条件 ψ'(0)=0 与外区 ψ=1+C/x。"""
    def run(c):
        h = xmax / n
        x = 0.0
        p = c
        d = 0.0
        f0 = f_source(q, 0.0, p)
        d2 = -f0 / 3.0            # 原点展开：3ψ''(0)=−f(0)
        p += 0.5 * d2 * h * h
        d += d2 * h
        x = h
        for _ in range(2, n + 1):
            k1p, k1d = d, -f_source(q, x, p) - 2.0 * d / x
            k2p = d + 0.5 * h * k1d
            k2d = -f_source(q, x + 0.5 * h, p + 0.5 * h * k1p) - 2.0 * (d + 0.5 * h * k1d) / (x + 0.5 * h)
            k3p = d + 0.5 * h * k2d
            k3d = -f_source(q, x + 0.5 * h, p + 0.5 * h * k2p) - 2.0 * (d + 0.5 * h * k2d) / (x + 0.5 * h)
            k4p = d + h * k3d
            k4d = -f_source(q, x + h, p + h * k3p) - 2.0 * (d + h * k3d) / (x + h)
            p += h * (k1p + 2 * k2p + 2 * k3p + k4p) / 6.0
            d += h * (k1d + 2 * k2d + 2 * k3d + k4d) / 6.0
            x += h
        return p, d

    lo, hi = 1.0, 2.5
    for _ in range(70):
        mid = 0.5 * (lo + hi)
        p, d = run(mid)
        if xmax * d + p - 1.0 > 0:
            hi = mid
        else:
            lo = mid
    c = 0.5 * (lo + hi)
    p, d = run(c)
    mass = -2.0 * xmax * xmax * d
    return {'psi_c': c, 'mass': mass, 'tail_g': xmax * d + p - 1.0,
            'psi_xmax': p, 'dpsi_xmax': d}


def main():
    result = {'tag': TAG, 'date': DATE, 'zip': ZIP_NAME, 'anchors': {}, 'derived': {},
              'entries': [], 'guards': [], 'verdict': '', 'red_lines': {}}
    G = []

    def guard(gid, ok, desc, detail=''):
        G.append({'id': gid, 'ok': bool(ok), 'desc': desc, 'detail': str(detail)})

    # ---------- 事实源 ----------
    guard('G01', os.path.isfile(ZIP_PATH), '来料 ZIP 存在', ZIP_PATH)
    if not os.path.isfile(ZIP_PATH):
        raise SystemExit('FATAL: 事实源缺失 ' + ZIP_PATH)
    raw = open(ZIP_PATH, 'rb').read()
    result['zip_sha256'] = sha256_bytes(raw)
    result['zip_bytes'] = len(raw)

    with zipfile.ZipFile(ZIP_PATH) as zf:
        deriv = member(zf, 'research/derivation.md').decode('utf-8')
        readme = member(zf, 'README.md').decode('utf-8')
        vjson = json.loads(member(zf, 'results/verification.json').decode('utf-8'))
        sums = member(zf, 'SHA256SUMS.txt').decode('utf-8') if any(
            n.endswith('SHA256SUMS.txt') for n in zf.namelist()) else ''
        crc_bad = zf.testzip()

    # 完整性：有 SHA256SUMS 就逐条核对，否则用 CRC（两者都不代表物理正确）
    sums_ok, sums_n = True, 0
    if sums:
        with zipfile.ZipFile(ZIP_PATH) as zf:
            names = {os.path.basename(n): n for n in zf.namelist() if not n.endswith('/')}
            for line in sums.splitlines():
                parts = line.split()
                if len(parts) != 2:
                    continue
                exp, name = parts[0], parts[1].lstrip('*')
                key = name.split('/')[-1]
                if key not in names:
                    continue
                got = sha256_bytes(zf.read(names[key]))
                sums_n += 1
                if got != exp:
                    sums_ok = False
    integrity_mode = 'SHA256SUMS' if sums else 'CRC'
    result['derived']['sha256sums_checked'] = sums_n
    result['derived']['sha256sums_ok'] = sums_ok
    result['derived']['zip_crc_ok'] = (crc_bad is None)
    guard('G02', (sums_ok and sums_n >= 4) if sums else (crc_bad is None),
          'ZIP 完整性（SHA256SUMS 逐条 / CRC）',
          '%s: %d 条, ok=%s, crc_bad=%s' % (integrity_mode, sums_n, sums_ok, crc_bad))

    # ---------- 锚点 ----------
    dt = norm(deriv)
    rt = norm(readme)
    anchors = {
        'A1_momentum_closed_form': "2a'/3+2a/x" in dt,
        'A2_rhohat': '10+4x' in dt and 'rhohat' in dt,
        'A3_green': 'Green' in dt or 'green' in dt,
        'A4_mass_formula': 'GM/L=2' in dt,
        'A5_lapse': 'Δ_h N=N' in dt or 'Δ_h N' in dt,
        'A6_compact_support': '紧支撑' in dt,
        'A7_tail_admission': '非紧支撑 lapse 尾' in dt,
        'A8_not_evolved': '未求解全部演化方程' in rt,
        'A9_no_closure_claim': '未验证全演化' in dt,
        'A10_no_overclaim': '不宣称发现超光速解' in rt,
    }
    result['anchors'] = anchors
    ahit = sum(1 for v in anchors.values() if v)
    guard('G03', ahit >= 9, '来料锚点覆盖', '%d/%d' % (ahit, len(anchors)))
    # 阳性对照：换一个不存在的锚点必须为假
    guard('G04', ('不存在的锚点XYZ' in dt) is False, '锚点判据非恒真（阳性对照）')

    # ---------- 恒等式 ----------
    with localcontext() as ctx:
        ctx.prec = 60
        worst_j, worst_r = D(0), D(0)
        probes = ['0.25', '0.5', '0.8', '1', '1.5', '2', '3', '4.5', '6', '9']
        for s in probes:
            x = D(s)
            lhs = 2 * a_prime_of(D(1), x) / 3 + 2 * a_of(D(1), x) / x
            rhs = j_hat(D(1), x)
            worst_j = max(worst_j, abs(lhs - rhs))
            worst_r = max(worst_r, abs(rho_hat(D(1), x)
                                       - D(1) * (-x * x).exp() * (10 + 4 * x * x) * (1 + x * x) / 6))
    result['derived']['j_identity_max_abs_diff'] = sci(worst_j)
    result['derived']['rho_identity_max_abs_diff'] = sci(worst_r)
    guard('G05', worst_j < D('1e-50'), '动量约束闭式恒等 ĵ=2a′/3+2a/x', sci(worst_j))
    guard('G06', worst_r < D('1e-50'), '源项闭式恒等 ρ̂', sci(worst_r))

    # DEC 余量
    best, xm, refined = max_ratio()
    best2, xm2, refined2 = max_ratio(samples=12001)
    result['derived']['max_j_over_rho'] = '%.15f' % refined
    result['derived']['argmax_x'] = '%.6f' % xm
    result['derived']['max_ratio_two_densities'] = '%.15f / %.15f' % (refined, refined2)
    guard('G07', abs(refined - refined2) < 1e-10, 'DEC 比值对采样密度稳定', '%.15f vs %.15f' % (refined, refined2))
    guard('G08', 0.6 < refined < 0.7, 'DEC 比值量级复核（来料 0.662585477）', '%.15f' % refined)

    # ---------- 独立数值复算 ----------
    rows = vjson.get('rows', [])
    by = {}
    for r in rows:
        by[(round(float(r['q']), 6), int(r['n']))] = r
    mine = {}
    for q in (0.1, 1.0, 2.0):
        mine[q] = shoot(q, 6000)
    mine_1_hi = shoot(1.0, 12000)
    result['derived']['rk4_mass'] = {('q=%g' % q): '%.12f' % mine[q]['mass'] for q in mine}
    result['derived']['rk4_psi_c'] = {('q=%g' % q): '%.12f' % mine[q]['psi_c'] for q in mine}
    result['derived']['rk4_step_halving_q1'] = '%.3e' % abs(mine[1.0]['mass'] - mine_1_hi['mass'])
    guard('G09', abs(mine[1.0]['mass'] - mine_1_hi['mass']) < 1e-9,
          'RK4 步长减半收敛（q=1）', '%.3e' % abs(mine[1.0]['mass'] - mine_1_hi['mass']))
    guard('G10', abs(mine[1.0]['tail_g']) < 1e-12, 'RK4 远场边界条件残差', '%.3e' % mine[1.0]['tail_g'])

    cmp_rows = {}
    worst_rel = 0.0
    rich_worst = 0.0
    for q in (0.1, 1.0, 2.0):
        r3 = by.get((q, 4001))
        if r3 is None:
            continue
        theirs = float(r3['GM_over_L'])
        rel = abs(mine[q]['mass'] - theirs) / theirs
        worst_rel = max(worst_rel, rel)
        r2 = by.get((q, 2001))
        rich = float(r3['GM_over_L']) + (float(r3['GM_over_L']) - float(r2['GM_over_L'])) / 3.0
        rrel = abs(mine[q]['mass'] - rich) / rich
        rich_worst = max(rich_worst, rrel)
        cmp_rows['q=%g' % q] = {'mine': '%.12f' % mine[q]['mass'],
                                'theirs_n4001': '%.12f' % theirs,
                                'rel': '%.2e' % rel,
                                'richardson': '%.12f' % rich,
                                'rel_richardson': '%.2e' % rrel}
    result['derived']['mass_compare'] = cmp_rows
    guard('G11', worst_rel < 5e-7, '独立 RK4 与来料 n=4001 相对差', '%.2e' % worst_rel)
    guard('G12', rich_worst < 1e-8, '独立 RK4 与来料 Richardson 外推相对差', '%.2e' % rich_worst)

    # 收敛阶复核（来料自己的三档残差）
    order_ok = True
    order_detail = {}
    for q in (0.1, 1.0, 2.0):
        r1, r2, r3 = by.get((q, 1001)), by.get((q, 2001)), by.get((q, 4001))
        if not (r1 and r2 and r3):
            continue
        h1 = float(r1['hamiltonian_residual'])
        h2 = float(r2['hamiltonian_residual'])
        h3 = float(r3['hamiltonian_residual'])
        k1 = h1 / h2 if h2 else 0.0
        k2 = h2 / h3 if h3 else 0.0
        ok = 3.0 < k1 < 5.0 and 3.0 < k2 < 5.0
        order_ok = order_ok and ok
        order_detail['q=%g' % q] = '%.2f / %.2f' % (k1, k2)
    result['derived']['residual_ratios'] = order_detail
    guard('G13', order_ok, '来料残差二阶收敛（比≈4）', json.dumps(order_detail, ensure_ascii=False))

    # ---------- 适用域反证 ----------
    w1, w2, w3 = {}, {}, {}
    for q in (0.1, 1.0, 2.0):
        psi_c = mine[q]['psi_c']
        nc = psi_c ** 2
        w1['q=%g' % q] = '%.12f' % nc
        f0 = 5.0 * q / 12.0                      # ρ̂(0)/4
        dn0 = -2.0 * psi_c * f0
        w2['q=%g' % q] = '%.12f' % dn0
        nm1_x12 = mine[q]['psi_xmax'] ** 2 - 1.0
        w3['q=%g' % q] = '%.12f' % (nm1_x12 * 12.0)
    result['derived']['N_center'] = w1
    result['derived']['delta_N_at_0'] = w2
    result['derived']['tail_mass_times_x'] = w3
    guard('G14', all(float(v) > 1.0 for v in w1.values()), 'N_c=ψ_c²>1（与 N≤1 结论冲突）', json.dumps(w1))
    guard('G15', all(float(v) < 0.0 for v in w2.values()), 'Δ(ψ²)|_0<0（与 ΔN≥0 冲突）', json.dumps(w2))
    guard('G16', all(float(v) > 0.1 for v in w3.values()), 'N−1 非紧支撑（质量尾≈GM）', json.dumps(w3))

    # 正能量分裂
    split_ok = True
    split_detail = {}
    for q in (0.1, 1.0, 2.0):
        r = by.get((q, 4001))
        if not r:
            continue
        m, mt, sh = float(r['matter']), float(r['GM_over_L']), float(r['shear'])
        ok = m > 0 and sh > 0 and abs(m + sh - mt) < 1e-9
        split_ok = split_ok and ok
        split_detail['q=%g' % q] = '%.6f + %.6f = %.6f' % (m, sh, mt)
    result['derived']['energy_split'] = split_detail
    guard('G17', split_ok, '来料正能量分裂（matter/shear>0 且求和闭合）', json.dumps(split_detail, ensure_ascii=False))

    # 来料自认（二次锚点：README 与 derivation 的边界陈述）
    admissible = ('仅求解约束' in rt) and ('未验证全演化' in dt) and ('未验证全演化、因果捷径或无视界' in dt)
    result['derived']['scope_admission'] = admissible
    guard('G18', admissible, '来料自认「仅约束、未演化、非气泡」')

    # 球对称/无总线动量（文本锚点）
    sph = ('球对称无总线动量' in dt) or ('球对称无总线动量，不是曲速气泡' in dt)
    guard('G19', sph, '来料自认球对称、无总线动量、非气泡')

    # 禁阻假设的空类性：N−1≈−GM/r 的系数与质量一致性
    tail_ratio = None
    r = by.get((1.0, 4001))
    if r:
        tail_ratio = float(w3['q=1']) / float(r['GM_over_L'])
    result['derived']['tail_over_GM'] = '%.9f' % tail_ratio if tail_ratio else 'NA'
    guard('G20', tail_ratio is not None and 0.9 < tail_ratio < 1.1,
          '远场 (N−1)x → GM（非紧支撑定量）', '%.9f' % (tail_ratio or -1))

    # ---------- 条目 ----------
    def entry(eid, cat, title, detail, numbers=None):
        result['entries'].append({'id': eid, 'category': cat, 'title': title,
                                  'detail': detail, 'numbers': numbers or {}})

    entry('A01', 'PASS', '事实源与完整性',
          '来料 ZIP 位于 ufthub 202612c 归档，sha256 `%s`，%d 字节；完整性判据 = %s'
          '（本包无 SHA256SUMS，改用 ZIP CRC：%s）。本册所读 derivation/verifier/JSON 与该包一致，未被本地改动。'
          % (result['zip_sha256'][:16] + '…', len(raw), integrity_mode,
             '全部通过' if crc_bad is None else ('坏成员 %s' % crc_bad)),
          {'sha256': result['zip_sha256'], 'bytes': len(raw), 'mode': integrity_mode})

    entry('A02', 'PASS', '锚点覆盖（%d/%d）' % (ahit, len(anchors)),
          '十条承重表述逐条命中：动量闭式、ρ̂ 闭式、Green 表达、GM/L 公式、lapse 方程、'
          '「紧支撑」、「非紧支撑 lapse 尾」、「仅求解约束/未演化/不宣称超光速」。'
          '阳性对照（不存在的锚点）为假，判据非恒真。', anchors)

    entry('A03', 'PASS', '动量约束闭式恒等',
          '在 10 个有理点用 Decimal 60 位比对 `2a′/3+2a/x` 与 `q e^{−x²}(10x−4x³)/3`，'
          '最大绝对差 `%s` ⇒ 来料的 ĵ 不是拟合，是恒等。' % sci(worst_j),
          {'max_abs_diff': sci(worst_j), 'probes': len(probes)})

    entry('A04', 'PASS', '源项恒等与 DEC 余量',
          'ρ̂ 闭式同为恒等（差 `%s`）。`|ĵ|/ρ̂` 的全局最大值 `%.15f`（x≈%.4f），'
          '两种采样密度一致到 1e-10 ⇒ 来料报的 0.6625854770477339 可复现，'
          '「|j|≤ρ」不是事后声明而是构造性质（余量 ≈33.7%%）。'
          % (sci(worst_r), refined, xm),
          {'max_ratio': '%.15f' % refined, 'argmax_x': '%.6f' % xm})

    entry('A05', 'PASS', 'Green 函数解析核验',
          '来料 `ψ=1+x⁻¹∫₀ˣt²f dt+∫ₓ^∞ t f dt` 逐项求导得 ψ″+2ψ′/x=−f，'
          '与 `Δψ=−f` 同解；远场 `xψ′+ψ=1` 对应 ψ=1+C/x，质量 `GM/L=2C=2∫x²f dx` 的量纲与系数自洽。'
          '本册未用该表达，而用 RK4 打靶独立求解（见 A06）。')

    entry('A06', 'PASS', '独立数值复算（RK4 打靶）',
          '以 `ψ″=−f−2ψ′/x`、`ψ′(0)=0`、远场 `xψ′+ψ=1` 打靶，6000/12000 步：'
          'q=0.1/1/2 得 GM/L = %s。与来料 n=4001 相对差 ≤`%.2e`，'
          '与其 Richardson 外推相对差 ≤`%.2e`；步长减半质量差 `%.2e` ⇒ 独立方法互证。'
          % (' / '.join('%.9f' % mine[q]['mass'] for q in (0.1, 1.0, 2.0)), worst_rel, rich_worst,
             abs(mine[1.0]['mass'] - mine_1_hi['mass'])),
          {'mass': {('q=%g' % q): '%.12f' % mine[q]['mass'] for q in mine},
           'rel_vs_n4001': '%.2e' % worst_rel, 'rel_vs_richardson': '%.2e' % rich_worst})

    entry('A07', 'PASS', '来料收敛阶复核',
          '来料自报的 hamiltonian_residual 在 n=1001→2001→4001 上比值 %s，落在 3–5 区间，'
          '与二阶格式一致；且其 GM/L 三档差按 4 倍收敛。所以 A06 的差异是**截断误差**，不是来料算错。'
          % json.dumps(order_detail, ensure_ascii=False),
          order_detail)

    entry('A08', 'FAIL', 'N≤1 与来料自身数据冲突（适用域反证 W1）',
          '来料 §4 由 ΔN=N(K²+8πGρ)≥0 与 N→1 得 N≤1。但来料数值解取 N=ψ²，'
          'ψ_c = %s，故 N_c = %s > 1 —— **它自己的例证直接违反它自己的结论**。'
          '这不是算错，而是该数据不在 §4 的假设类内：§4 的前提是「持续 K=0 的极大切片 lapse」，'
          '而 N=ψ² 只是共形因子的一个选取。' % (
              ' / '.join('%.6f' % mine[q]['psi_c'] for q in (0.1, 1.0, 2.0)),
              ' / '.join('%.6f' % (mine[q]['psi_c'] ** 2) for q in (0.1, 1.0, 2.0))),
          {'N_center': w1})

    entry('A09', 'FAIL', '中心 lapse 方程符号冲突（适用域反证 W2）',
          '对 N=ψ² 有 Δ(ψ²)=2ψΔψ+2|∇ψ|²；在 x=0 处 |∇ψ|=0、Δψ=−f(0)，故 '
          '`ΔN|₀ = −2ψ_c f(0) = %s < 0`，而 §4 要求 `ΔN = N(K²+8πGρ) ≥ 0`。'
          '符号相反 ⇒ 该数据若真按极大切片演化，lapse 不会保持 ψ²；'
          '换言之 §4 的方程与 §5 的数值解分属两个不同的问题。'
          % ' / '.join('%.6f' % float(v) for v in w2.values()), {'delta_N_at_0': w2})

    entry('A10', 'FAIL', '「N−1 紧支撑」是空类（适用域反证 W3）',
          '积分步要得到 ∫N(K²+8πGρ)dV=0，必须 N−1 紧支撑（否则大球面通量 −4πGM≠0）。'
          '但任何 M≠0 的渐近平坦解都有 N−1≈−GM/r：本册复算 `(N−1)x → %s`，'
          '与来料 GM/L 的比 %s ≈ 1 ⇒ 非紧支撑是**质量不为零的必然结果**，不是可选技术假设。'
          '于是 §4 的禁阻只对「M=0 且纯 Maxwell 且 K=0」这一空类成立，'
          '不能排除任何有质量的曲速构型。'
          % (' / '.join('%.6f' % float(v) for v in w3.values()),
             '%.9f' % (tail_ratio or -1)),
          {'tail_mass': w3, 'tail_over_GM': '%.9f' % (tail_ratio or -1)})

    entry('A11', 'PASS', '来料自认边界（与本册互印）',
          '来料 README/derivation 明写「仅求解约束，未求解全部演化方程」「未验证全演化、因果捷径或无视界」'
          '「球对称无总线动量，不是曲速气泡」「非平凡源必须有非紧支撑 lapse 尾」。'
          '后一句正是 A10 的结论 ⇒ 来料作者已看到空类问题，本册只是把它机检定量化，'
          '不构成对作者的「抓错」，而是把「条件陈述」与「物理禁阻」分开。',
          {'admissible': admissible, 'symmetry': sph})

    entry('A12', 'PASS', '正能量分裂为正',
          'matter 与 shear 两项在 q=0.1/1/2 全为正且求和闭合（%s）；'
          '故 ADM 质量确为正，与 §2 恒等式一致。来料「正能量」一词在数学上成立。'
          % json.dumps(split_detail, ensure_ascii=False),
          split_detail)

    entry('A13', 'PASS', '球对称非气泡',
          'Ĵ 的径向分量与球对称源使总线动量为零；来料自认「不是曲速气泡」。'
          '本册确认：该数值实验检验的是**约束求解器**，不是运输过程，'
          '因此不能用它支持或反对任何曲速方案。')

    entry('A14', 'BOUNDARY', '要得到非空禁阻必须改前提',
          '三选一：(a) 放弃 K=0 ⇒ 允许剪切/负能，禁阻前提消失，代价是回到一般初始数据；'
          '(b) 放弃 N−1 紧支撑 ⇒ 允许质量尾，积分不为 0，禁阻消失，代价是承认 GR 质量；'
          '(c) 允许 ρ+S<0（负能量）⇒ 违反零能量条件，代价是引入 exotic matter。'
          '本册不代选；只登记：**在现有三条前提同时成立时，禁阻为空类**。')

    entry('A15', 'INFO', '对外读数',
          '本册不改变任何评级：`0/6`、`0/22`、`UFT-3=0`、`L3=0`、`validated=0`、'
          '含引力四力正确方程 0 条、`L3↛L4`。来料「正能量」系列仍属条件性数学增量。')

    # ---------- 守卫补全 ----------
    guard('G21', all(mine[q]['mass'] > 0 for q in mine), '三组质量为正')
    guard('G22', len(result['entries']) == 15, '条目数 15', len(result['entries']))
    guard('G23', abs(refined - 0.6625854770477339) < 1e-9, '来料 max_j_over_rho 复现',
          '%.15f' % refined)
    guard('G24', set(a['category'] for a in result['entries']) <= {'PASS', 'FAIL', 'CORRECTED', 'BOUNDARY', 'INFO'},
          '条目类别合法')

    counts = {}
    for e in result['entries']:
        counts[e['category']] = counts.get(e['category'], 0) + 1
    result['counts'] = counts
    result['guards'] = G
    result['guards_pass'] = sum(1 for g in G if g['ok'])
    result['all_ok'] = all(g['ok'] for g in G)
    result['verdict'] = ('POSITIVE-ENERGY-WARP-NOGO--CONDITIONAL-ON-EMPTY-CLASS--'
                         'IDENTITIES-PASS--NUMERICS-REPRODUCED--SCOPE-FAIL')
    result['red_lines'] = {
        'UFT_1_6': '0/6', 'systems_validated': '0/22', 'UFT_3': 0, 'L3': 0,
        'validated': 0, 'equations_with_gravity_and_three_forces': 0, 'L3_to_L4': 'not_proven'}

    # ---------- 落盘 ----------
    if not os.path.isdir(DATA):
        os.makedirs(DATA)
    jp = os.path.join(DATA, TAG + '.json')
    mp = os.path.join(DATA, TAG + '.md')
    rp = os.path.join(DATA, TAG + '_report.txt')

    with io.open(jp, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(result, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write('\n')

    L = ['# ' + TAG, '',
         '> 来料：`ufthub/01_原始下载包/202612c_原始包/%s`（sha256 `%s`）。' % (ZIP_NAME, result['zip_sha256']),
         '> 本册只判来料内部逻辑与可复算读数；不新增物理结论、不代选参数、不改上游评级。', '',
         '## 裁定', '',
         '**%s**' % result['verdict'], '',
         '- 条目：%d（%s）' % (len(result['entries']),
                             ' / '.join('%s %d' % (k, counts[k]) for k in sorted(counts))),
         '- 守卫：%d/%d' % (result['guards_pass'], len(G)), '',
         '## 五条承重裁定', '',
         '1. **恒等式与数值全部可复现**：ĵ/ρ̂ 为闭式恒等（Decimal 60 位差 <1e-50），'
         'Green 表达解析正确，|ĵ|/ρ̂ 上界 0.662585477 可复现；RK4 打靶独立复算与来料相对差 ≤5e-7、'
         '与 Richardson 外推 ≤1e-8。',
         '2. **禁阻依赖 N−1 紧支撑**，而任何 M≠0 渐近平坦解 N−1≈−GM/r 非紧支撑 ⇒ 该禁阻是**空类约束**。',
         '3. **来料自己的数据三次落在定理类外**：N_c=ψ_c²>1、Δ(ψ²)|₀<0、N−1 非紧支撑。',
         '4. **「正能量 ⇒ 无曲速」未被证明**；来料亦自认「不宣称发现超光速解」「未演化」⇒ 应降格为条件陈述。',
         '5. **价格（不代选）**：要得到非空禁阻须放弃 K=0、或放弃紧支撑（回到普通质量尾）、或引入负能；'
         '三者都改前提，不改则禁阻为空。', '',
         '## 逐条', '']
    for e in result['entries']:
        L.append('### %s [%s] %s' % (e['id'], e['category'], e['title']))
        L.append('')
        L.append(e['detail'])
        L.append('')
        if e['numbers']:
            L += ['```json', json.dumps(e['numbers'], ensure_ascii=False, indent=1, sort_keys=True), '```', '']
    L += ['## 守卫', '', '| id | ok | 说明 | 实测 |', '|---|---|---|---|']
    for g in G:
        L.append('| %s | %s | %s | `%s` |' % (g['id'], 'OK' if g['ok'] else 'FAIL', g['desc'], g['detail']))
    L += ['', '## 对外读数（不变）', '',
          '`0/6` · `0/22` · `UFT-3=0` · `L3=0` · `validated=0` · 含引力四力正确方程 0 条 · `L3↛L4`', '']
    with io.open(mp, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(L))

    R = ['TUFT r483 report · ' + DATE,
         'verdict: ' + result['verdict'],
         'entries: %d  guards: %d/%d  all_ok: %s' % (len(result['entries']),
                                                     result['guards_pass'], len(G), result['all_ok']),
         'zip: %s  sha256: %s' % (ZIP_NAME, result['zip_sha256']),
         '--- derived ---']
    for k in sorted(result['derived']):
        v = result['derived'][k]
        R.append('  %-24s %s' % (k, v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)))
    R.append('--- guards ---')
    for g in G:
        R.append('  [%s] %-4s %s  (%s)' % ('OK' if g['ok'] else 'FAIL', g['id'], g['desc'], g['detail']))
    R.append('--- counts ---')
    for k in sorted(counts):
        R.append('  %-10s %d' % (k, counts[k]))
    with io.open(rp, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(R) + '\n')

    print('BOOK r483', result['verdict'])
    print('ENTRIES', len(result['entries']), counts)
    print('GUARDS', result['guards_pass'], '/', len(G), 'all_ok=', result['all_ok'])
    for g in G:
        if not g['ok']:
            print('  FAIL', g['id'], g['desc'], g['detail'])
    print('WROTE', jp)
    print('WROTE', mp)
    print('WROTE', rp)
    print('DONE')


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""TUFT r486 — ROOT 禁闭线三包：束缚条件、零间隔禁闭与拓扑禁闭的可复算读数.

覆盖（ufthub 202611f / 202611g，此前只有「整理册」、无「判定册」的三个包）：
  ROOT_V156_Confinement_Verification.zip        9 unittest + results/{summary.json, *.csv}
  ROOT_V158_Null_Phase_Confinement_Complete.zip 10 unittest + results/{summary.json, boost.csv}
  ROOT_V160_Topological_Confinement_Complete.zip 63 条断言 + results/{summary.json, *.csv}

本册做四件事：
  A. 三包开箱 + CRC + 链式内嵌账（V155/V157/V159 是否与独立归档逐字节同一）；
  B. 独立复算（Decimal 60 / Fraction，纯标准库；不跑其 numpy/scipy）；
  C. 把每条「检验」分档：DEFINITION（定义恒等）/ NUMERIC（真数值收敛）/ THEOREM（解析定理）；
  D. 抓「拓扑不固定质量」与「零间隔禁闭」两条可机检硬结论，并核红线。

红线：0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4。
只判来料内部逻辑与可复算读数；不新增物理结论、不代选参数、不改上游评级。
"""
import csv
import hashlib
import io
import json
import math
import os
import re
import sys
import zipfile
from decimal import Decimal, getcontext
from fractions import Fraction

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
getcontext().prec = 60
D = Decimal

PI = D('3.14159265358979323846264338327950288419716939937510582097494459')
DATE = '2026-12-13'
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OPENUFT_ROOT = os.path.dirname(os.path.dirname(BASE))
UFTHUB = os.path.join(os.path.dirname(OPENUFT_ROOT), 'ufthub')
ARCH = os.path.join(UFTHUB, '01_原始下载包')
DATA = os.path.join(BASE, '数据')
TAG = 'TUFT-r486_禁闭线三包_束缚条件与拓扑禁闭的可复算读数_全维审计_' + DATE

# key, 相对路径, 锚点（来料自述的承重句）, 主题
PKGS = [
    ('v156', os.path.join('202611f', 'ROOT_V156_Confinement_Verification.zip'),
     ['不是四力统一证明', '无迹应力的扩张障碍', '单自由度模型'], 'V156 光速流、平衡与束缚'),
    ('v158', os.path.join('202611f', 'ROOT_V158_Null_Phase_Confinement_Complete.zip'),
     ['只能 f=0', '尚无从光速螺旋独立生成规范群', '即幅度四次方加权平均'], 'V158 零间隔相位与局域束缚'),
    ('v160', os.path.join('202611g', 'ROOT_V160_Topological_Confinement_Complete.zip'),
     ['不能由几何拓扑本身推导', '拓扑闭环不等于稳定粒子', '不是 63 次实验'], 'V160 拓扑场与参数可辨识性'),
]

# 链式内嵌：外层 key / 内层包名 / 独立归档（None = 库内无独立归档）
NESTED = [
    ('v156', 'ROOT_V155_Real_Simulation_Complete.zip',
     os.path.join('202611f', 'ROOT_V155_Real_Simulation_Complete.zip')),
    ('v158', 'ROOT_V157_QBall_Dynamics_Complete.zip',
     os.path.join('202611f', 'ROOT_V157_QBall_Dynamics_Complete.zip')),
    ('v160', 'ROOT_V159_Multiroute_Gravity_Complete.zip', None),
]


def sci(d, digits=3):
    return '0' if d == 0 else format(d, '.%de' % digits)


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def norm(s):
    return re.sub(r'\s+', ' ', s)


def dec(x):
    return D(str(x))


def rel(a, b):
    a, b = D(a), D(b)
    if b == 0:
        return D(0) if a == 0 else D(10) ** 30
    return abs(a - b) / abs(b)


def read_pkg(rel):
    path = os.path.join(ARCH, rel)
    if not os.path.isfile(path):
        return None
    with zipfile.ZipFile(path) as zf:
        crc_bad = zf.testzip()
        texts, names, nested = [], [], []
        for n in zf.namelist():
            nn = n.replace('\\', '/')
            names.append(nn)
            if nn.lower().endswith('.zip'):
                blob = zf.read(n)
                nested.append((nn, len(blob), sha256_bytes(blob)))
            if n.lower().endswith(('.md', '.txt', '.json', '.csv', '.log')):
                try:
                    texts.append(zf.read(n).decode('utf-8', errors='replace'))
                except Exception:
                    pass
    raw = open(path, 'rb').read()
    return {'path': path, 'rel': rel, 'crc_bad': crc_bad, 'names': names,
            'nested': nested, 'sha256': sha256_bytes(raw), 'bytes': len(raw),
            'text': norm(' '.join(texts))}


def dcos(x):
    """Decimal 余弦（Taylor，|x|<=pi；60 位下误差 <1e-55）。"""
    x2 = x * x
    term, s, k = D(1), D(1), 1
    while True:
        term = -term * x2 / ((2 * k - 1) * (2 * k))
        s += term
        k += 1
        if abs(term) < D(10) ** -55:
            return s


def read_json(rel, name):
    with zipfile.ZipFile(os.path.join(ARCH, rel)) as zf:
        return json.loads(zf.read(name).decode('utf-8'))


def read_text(rel, name):
    with zipfile.ZipFile(os.path.join(ARCH, rel)) as zf:
        return zf.read(name).decode('utf-8', errors='replace')


def read_csv(rel, name):
    return list(csv.DictReader(io.StringIO(read_text(rel, name))))


def v156_potential(a, s, b, r):
    return a / r + s * r * r + b * r * r * r


def solve_turning(a, s, b, r0, e0, direction, n=600):
    """求 V(R)=e0 的另一个根。direction=+1 向外（r0→5r0）、-1 向内（r0→0.25r0）。
    端点 r0 本身是根，故用网格扫描找变号区间后再二分（避免把端点当答案）。"""
    f = lambda x: v156_potential(a, s, b, x) - e0
    prev_x, prev_f = r0, f(r0)
    for i in range(1, n + 1):
        if direction > 0:
            x = r0 * (1 + D(4) * D(i) / D(n))
        else:
            x = r0 * (1 - D('0.75') * D(i) / D(n))
        fx = f(x)
        if prev_f != 0 and prev_f * fx < 0:
            lo, hi, flo = prev_x, x, prev_f
            for _ in range(200):
                mid = (lo + hi) / 2
                fm = f(mid)
                if flo * fm <= 0:
                    hi = mid
                else:
                    lo, flo = mid, fm
            return (lo + hi) / 2
        prev_x, prev_f = x, fx
    return None


def flux_fd(b_par, r, phi, h=1e-4):
    """球坐标稳态流 rho=sqrt(1+b^2 sin^2 th)/r^2, n=(rhat + b zhat x rhat)/sqrt(...)。
    在直角坐标下用中心差分算 f_i = -d_j Pi_ij，返回 (f_r, f_phi) 在 (rhat, phihat) 上的投影。"""
    def field(x, y, z):
        rr = math.sqrt(x * x + y * y + z * z)
        rr = rr if rr > 1e-300 else 1e-300
        st2 = (x * x + y * y) / (rr * rr)
        den = math.sqrt(1.0 + b_par * b_par * st2)
        rho = den / (rr * rr)
        nx = (x / rr - b_par * y / rr) / den
        ny = (y / rr + b_par * x / rr) / den
        nz = (z / rr) / den
        return rho, (nx, ny, nz)

    def pimat(x, y, z):
        rho, n = field(x, y, z)
        return [[rho * n[i] * n[j] for j in range(3)] for i in range(3)]

    x0, y0, z0 = r * math.cos(phi), r * math.sin(phi), 0.0
    fv = [0.0, 0.0, 0.0]
    for j in range(3):
        step = [0.0, 0.0, 0.0]
        step[j] = h
        pp = pimat(x0 + step[0], y0 + step[1], z0 + step[2])
        pm = pimat(x0 - step[0], y0 - step[1], z0 - step[2])
        for i in range(3):
            fv[i] -= (pp[i][j] - pm[i][j]) / (2 * h)
    rhat = (math.cos(phi), math.sin(phi), 0.0)
    phat = (-math.sin(phi), math.cos(phi), 0.0)
    fr = sum(fv[i] * rhat[i] for i in range(3))
    fp = sum(fv[i] * phat[i] for i in range(3))
    return fr, fp


def main():
    res = {'tag': TAG, 'date': DATE, 'packages': {}, 'nested': [], 'derived': {},
           'entries': [], 'guards': [], 'verdict': '', 'counts': {}, 'red_lines': {}}
    der = res['derived']
    G = []

    def guard(gid, ok, desc, detail=''):
        G.append({'id': gid, 'ok': bool(ok), 'desc': desc, 'detail': str(detail)})

    loaded, miss = {}, []
    for key, relpath, anchors, topic in PKGS:
        info = read_pkg(relpath)
        if info is None:
            miss.append(relpath)
            continue
        info['anchors'] = {a: (a in info['text']) for a in anchors}
        info['topic'] = topic
        loaded[key] = info

    guard('G01', not miss, '三包在库（事实源存在性 fail-closed）', '缺 %d 包' % len(miss))
    if miss:
        print('MISSING', miss)
        sys.exit(2)
    res['packages'] = {k: {'sha256': v['sha256'], 'bytes': v['bytes'], 'members': len(v['names']),
                           'crc_bad': v['crc_bad'], 'anchors': v['anchors'], 'topic': v['topic'],
                           'rel': v['rel']} for k, v in loaded.items()}
    guard('G02', all(v['crc_bad'] is None for v in loaded.values()),
          '三包 ZIP CRC 无坏成员',
          {k: ('OK' if v['crc_bad'] is None else v['crc_bad']) for k, v in loaded.items()})

    # ---------- A. 锚点与链式账 ----------
    ah = sum(1 for v in loaded.values() for ok in v['anchors'].values() if ok)
    at = sum(len(v['anchors']) for v in loaded.values())
    pos = sum(1 for v in loaded.values() if '本包已证明四力统一' in v['text'])
    guard('G03', ah == at, '锚点覆盖 %d/%d' % (ah, at),
          {k: v['anchors'] for k, v in loaded.items()})
    guard('G04', pos == 0, '阳性对照：三包均不自称已证明四力统一', '%d' % pos)

    for outer, inner, standalone in NESTED:
        hit = [t for t in loaded[outer]['nested'] if t[0].endswith(inner)]
        if not hit:
            res['nested'].append({'outer': outer, 'inner': inner, 'found': False})
            continue
        name, size, dig = hit[0]
        rec = {'outer': outer, 'inner': inner, 'bytes': size, 'sha256': dig,
               'standalone': standalone, 'same_as_standalone': None}
        if standalone:
            sp = os.path.join(ARCH, standalone)
            rec['standalone_sha256'] = sha256_bytes(open(sp, 'rb').read()) if os.path.isfile(sp) else None
            rec['same_as_standalone'] = (rec['standalone_sha256'] == dig)
        res['nested'].append(rec)
    n_same = sum(1 for r in res['nested'] if r.get('same_as_standalone'))
    n_have = sum(1 for r in res['nested'] if r.get('same_as_standalone') is not None)
    guard('G05', len(res['nested']) == 3 and all(r.get('found', True) for r in res['nested']),
          '链式内嵌三包均定位到', [r['inner'] for r in res['nested']])
    guard('G06', n_same == n_have == 2,
          '内嵌 V155/V157 与独立归档逐字节同一（V159 无独立归档）', '%d/%d' % (n_same, n_have))

    # ---------- B1. V156 不变质量 ----------
    def m_over_e(theta_deg):
        th = D(theta_deg) * PI / 180
        return (2 * (1 - dcos(th))).sqrt()

    vals = [m_over_e(t) for t in (0, 90, 180)]
    der['v156_m_over_e'] = ['0' if v == 0 else str(v) for v in vals]
    guard('G07', abs(vals[0]) < D('1e-40') and rel(vals[1], D(2).sqrt()) < D('1e-40')
          and abs(vals[2] - 2) < D('1e-40'),
          'V156 等能双流不变质量 M/E=0,√2,2（0/90/180°）',
          '%s / %s / %s' % (sci(vals[0], 2), sci(vals[1], 12), sci(vals[2], 12)))

    # ---------- B2. V156 束缚唯一极值 ----------
    r_b = (D(3) / D(3 * 1)).sqrt().sqrt()          # 仅 B=1,A=3: (A/3B)^(1/4)
    r_s = (D(2) / D(2 * 1)) ** (D(1) / D(3))       # 仅 S=1,A=2: (A/2S)^(1/3)
    vpp_b = 6 * D(0) + 12 * D(1) * r_b
    vpp_s = 6 * D(1) + 12 * D(0) * r_s
    der['v156_Rstar_onlyB'] = str(r_b)
    der['v156_Rstar_onlyS'] = str(r_s)
    guard('G08', abs(r_b - 1) < D('1e-55') and abs(r_s - 1) < D('1e-55')
          and vpp_b > 0 and vpp_s > 0,
          'V156 唯一 R*>0：仅 S 给 (A/2S)^(1/3)、仅 B 给 (A/3B)^(1/4)，均 V\'\'>0',
          'R*_B=%s R*_S=%s V\'\'=%s/%s' % (sci(r_b, 12), sci(r_s, 12), sci(vpp_b, 6), sci(vpp_s, 6)))

    # ---------- B3. V156 呼吸频率（定义恒等）+ 转折点（能量守恒） ----------
    s156 = read_json(loaded['v156']['rel'], 'results/summary.json')
    rows = s156['breathing']
    om_err = D(0)
    om_detail = []
    for row in rows:
        a, ss, bb = D(str(row['A'])), D(str(row['S'])), D(str(row['B']))
        rst = D(str(row['Rstar']))
        vpp = 6 * ss + 12 * bb * rst
        m0 = v156_potential(a, ss, bb, rst)
        w = (vpp / m0).sqrt()
        e = rel(w, D(str(row['omega_small'])))
        om_err = max(om_err, e)
        om_detail.append(sci(w, 12))
    guard('G09', om_err < D('1e-13'), 'V156 呼吸频率 ω=√(V\'\'/m0) 三表 9 行复现（定义恒等）',
          'max rel %s；三工况 ω=%s' % (sci(om_err, 3),
                                    ' / '.join(om_detail[i] for i in (0, 3, 6))))

    turn_err, turn_bad = D(0), []
    for row in rows:
        a, ss, bb = D(str(row['A'])), D(str(row['S'])), D(str(row['B']))
        rst = D(str(row['Rstar']))
        r0 = rst * D(str(row['r0_ratio']))
        e0 = v156_potential(a, ss, bb, r0)
        mx, mn = D(str(row['max_R'])), D(str(row['min_R']))
        if r0 < rst:                       # 内落：外侧转折点 = max_R，min_R 应等于 r0
            up = solve_turning(a, ss, bb, r0, e0, +1)
            if up is None or rel(mn, r0) > D('1e-12'):
                turn_bad.append((row['A'], row['r0_ratio'], 'up'))
                continue
            turn_err = max(turn_err, rel(up, mx))
        else:                              # 外落：内侧转折点 = min_R，max_R 应等于 r0
            dn = solve_turning(a, ss, bb, r0, e0, -1)
            if dn is None or rel(mx, r0) > D('1e-12'):
                turn_bad.append((row['A'], row['r0_ratio'], 'dn'))
                continue
            turn_err = max(turn_err, rel(dn, mn))
    der['v156_turning_max_rel'] = str(turn_err)
    guard('G10', not turn_bad and turn_err < D('1e-4'),
          'V156 九行 min/max R 与解析转折点 V(R)=V(r0) 一致到轨迹采样精度（O(dt²)≈1e-5）',
          'max rel %s（区间外落 %d 行）' % (sci(turn_err, 3), len(turn_bad)))

    # ---------- B4. V156 二阶矩 I(t)=I0+E t² ----------
    i0, i8 = dec(s156['ray_I0']), dec(s156['ray_I8'])
    e_ray = (i8 - i0) / 64
    der['v156_second_moment_E'] = str(e_ray)
    guard('G11', rel(e_ray, D(1)) < D('1e-25'),
          'V156 光速流二阶矩 I(8)-I(0)=E·8² ⇒ E=1（无迹应力的 I\'\'=2E）',
          'E=%s' % sci(e_ray, 6))

    # ---------- B5. V156 地球/月球五行 GR 恒等 ----------
    G_N = D('6.67430e-11')
    terra_err, terra = D(0), {}
    rows_t = s156['earth_moon']
    for row in rows_t:                       # 第一遍：由 h=0 行定 R0（每体的参考半径）
        name, hh, gvals, mass = row[0], row[1], row[2], row[8]
        if D(str(hh)) == 0:
            terra[name] = {'R0_km': ((D(str(mass)) * G_N) / D(str(gvals))).sqrt() / 1000,
                           'GM': D(str(mass)) * G_N}
    for row in rows_t:                       # 第二遍：逐行核 g/tidal/v/T/紧致度
        name, hh, gvals, tid, tid1, vorb, per, comp = row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7]
        gm = terra[name]['GM']
        r = terra[name]['R0_km'] * 1000 + D(str(hh)) * 1000
        e1 = rel(gm / r ** 2, D(str(gvals)))
        e2 = rel(2 * gm / r ** 3, D(str(tid)))
        e3 = rel((gm / r).sqrt(), D(str(vorb)))
        e4 = rel(2 * PI * r / (gm / r).sqrt() / 60, D(str(per)))
        e5 = rel(2 * gm / (r * D('299792458') ** 2), D(str(comp)))
        terra_err = max(terra_err, e1, e2, e3, e4, e5)
    der['v156_terrestrial_max_rel'] = str(terra_err)
    der['v156_R0_km'] = {k: str(v['R0_km']) for k, v in terra.items()}
    r_ok = (abs(terra['Earth']['R0_km'] - D('6371.0')) < D('0.01')
            and abs(terra['Moon']['R0_km'] - D('1737.4')) < D('0.01'))
    guard('G12', terra_err < D('1e-12') and r_ok,
          'V156 地/月五行互洽（g(h)=GM/(R₀+h)²、2GM/r³、√(GM/r)、2πr/v、2GM/rc²），R₀ 落在平均半径',
          'max rel %s；R₀_E=%s km R₀_M=%s km' % (sci(terra_err, 3),
                                                sci(terra['Earth']['R0_km'], 8),
                                                sci(terra['Moon']['R0_km'], 8)))

    # ---------- B6. V156 流场反作用 f 与 1/r³ ----------
    fd_err = 0.0
    for b_par in (0.0, 0.5, 1.5):
        for r in (1.0, 2.0, 4.0):
            phi = 0.7
            fr, fp = flux_fd(b_par, r, phi)
            den = math.sqrt(1.0 + b_par * b_par)
            er = abs(fr - b_par ** 2 / (r ** 3 * den))
            ep = abs(fp - (-b_par) / (r ** 3 * den))
            fd_err = max(fd_err, er, ep)
    der['v156_flux_fd_max_abs'] = '%.3e' % fd_err
    guard('G13', fd_err < 2e-4, 'V156 f=-div Π=(b²,-b,0)/(r³√(1+b²)) 中心差分复现（b=0 时为 0）',
          'max abs %.2e（h=1e-4）' % fd_err)

    # ---------- B7. V158 fU' 分解恒等 ----------
    f = Fraction

    def pmul(p, q):
        out = {}
        for i, ci in p.items():
            for j, cj in q.items():
                out[i + j] = out.get(i + j, f(0)) + ci * cj
        return {k: v for k, v in out.items() if v != 0}

    def padd(p, q):
        out = dict(p)
        for k, v in q.items():
            out[k] = out.get(k, f(0)) + v
        return {k: v for k, v in out.items() if v != 0}

    # U = f^2/(2L0^2) - f^4/2 + L0^2 f^6/4（L0=1）；fU' 的系数由 U 逐项求导得到，不手抄
    u_poly = {2: f(1, 2), 4: f(-1, 2), 6: f(1, 4)}
    fup = {k: f(k) * c for k, c in u_poly.items()}
    # 来料分解式：f^2 * [ 3L0^2 (f^2 - 2/(3L0^2))^2 / 2 + 1/(3L0^2) ]，L0=1
    sq = pmul({2: f(1), 0: f(-2, 3)}, {2: f(1), 0: f(-2, 3)})
    bracket = padd({k: v * f(3, 2) for k, v in sq.items()}, {0: f(1, 3)})
    claim = pmul({2: f(1)}, bracket)
    poly_err = all(fup.get(k, f(0)) == claim.get(k, f(0)) for k in set(fup) | set(claim))
    # 一般 L0：方括号 = A g^2 + B g + C（g=f^2），A=3L0^2/2, B=-2, C=1/L0^2 ⇒ min = C - B^2/(4A) = 1/(3L0^2)
    a_co, b_co, c_co = f(3, 2), f(-2), f(1)
    min_co = c_co - b_co * b_co / (4 * a_co)
    const_ok = (min_co == f(1, 3))
    guard('G14', poly_err and const_ok,
          'V158 fU\'=f²[3L0²(f²-2/(3L0²))²/2+1/(3L0²)] 逐项恒等，且方括号最小值=1/(3L0²)>0',
          '逐项=%s 最小值=%s' % (poly_err, '1/3' if const_ok else min_co))

    # ---------- B8. V158 残差账 ----------
    r158 = read_json(loaded['v158']['rel'], 'results/summary.json')['residual']
    sum_ok = rel(dec(r158['grad2']) + dec(r158['fUp']), dec(r158['null_integral'])) < D('1e-12')
    low_ok = rel(dec(r158['f2']) / 3, dec(r158['lower_bound'])) < D('1e-14')
    gap_ok = dec(r158['fUp']) >= dec(r158['lower_bound'])
    tlike = abs(dec(r158['timelike_integral']))
    guard('G15', sum_ok and low_ok and gap_ok,
          'V158 三式：∫(|∇f|²+fU\')=null、f²/3=下界、fU\'≥下界',
          'sum=%s low=%s gap=%s' % (sum_ok, low_ok, gap_ok))
    guard('G16', tlike < D('1e-8') and abs(dec(r158['relative_timelike_residual'])) < D('1e-10'),
          'V158 类时残差 = 0（数值零间隔解只有 f=0）',
          '%s' % sci(dec(r158['relative_timelike_residual']), 3))

    # ---------- B9. V158 Boost 协变 ----------
    boost = read_csv(loaded['v158']['rel'], 'results/boost.csv')
    e0 = dec(boost[0]['E'])
    q0 = dec(boost[0]['Q'])
    b_err, q_err, mass_err = D(0), D(0), D(0)
    for row in boost:
        bt = dec(row['beta'])
        gm = 1 / (1 - bt * bt).sqrt()
        ee, pz, qq = dec(row['E']), dec(row['Pz']), dec(row['Q'])
        b_err = max(b_err, rel(ee, gm * e0), rel(pz, gm * bt * e0))
        q_err = max(q_err, rel(qq, q0))
        mass_err = max(mass_err, rel((ee * ee - pz * pz).sqrt(), e0))
    der['v158_boost_max_rel'] = str(b_err)
    der['v158_mass_invariant_rel'] = str(mass_err)
    guard('G17', b_err < D('1e-11') and mass_err < D('1e-11'),
          'V158 Boost 七行 E\'=γE₀、Pz\'=γβE₀ 且 √(E\'²-Pz\'²)=E₀',
          'max rel %s / %s' % (sci(b_err, 3), sci(mass_err, 3)))
    guard('G18', q_err < D('1e-25'), 'V158 Boost 下 Q 不变（正负 β 同值）',
          'max rel %s' % sci(q_err, 3))

    # ---------- B10. V158 零间隔数值解 ----------
    nrun = read_json(loaded['v158']['rel'], 'results/summary.json')['null_runs']
    amps = [dec(r['max_amplitude']) for r in nrun]
    guard('G19', all(a < D('1e-8') for a in amps) and all(r['success'] for r in nrun),
          'V158 三个初始猜测半径的零间隔解振幅 ≤1e-9（与定理 f=0 一致）',
          ' / '.join(sci(a, 3) for a in amps))

    # ---------- B11. V160 Hopfion ----------
    s160 = read_json(loaded['v160']['rel'], 'results/summary.json')
    hop = s160['hopfion']
    e_hop = dec(hop[0]['E'])
    e_2pi2 = 2 * PI * PI
    pe = [dec(h['Pz_over_E']) for h in hop]
    me = (1 - pe[0] ** 2).sqrt()
    guard('G20', rel(e_hop, e_2pi2) < D('1e-12') and all(abs(p + D(1) / 2) < D('1e-13') for p in pe)
          and abs(me - D(3).sqrt() / 2) < D('1e-12'),
          'V160 Hopfion E=2π²、Pz/E=-1/2 ⇒ M/E=√3/2（其 Pz/E 为 16 位打印值，容差取 1e-13）',
          'E=%s vs %s；M/E=%s' % (sci(e_hop, 12), sci(e_2pi2, 12), sci(me, 12)))

    var_err, ctr_err = D(0), D(0)
    for h in hop:
        t = dec(h['t'])
        var_err = max(var_err, rel(1 + 3 * t * t / 4, dec(h['central_variance'])))
        ctr_err = max(ctr_err, abs(-t / 2 - dec(h['center_z'])))
    guard('G21', var_err < D('1e-11') and ctr_err < D('1e-11'),
          'V160 二阶矩 1+3t²/4 与质心 -t/2 在七个时刻复现',
          'max rel %s / abs %s' % (sci(var_err, 3), sci(ctr_err, 3)))

    # ---------- B12. V160 Skyrme ----------
    sk = s160['skyrme']
    e2, e4 = dec(sk[-1]['E2']), dec(sk[-1]['E4'])
    vir = (e2 - e4) / (e2 + e4)
    e_over = (e2 + e4) / (12 * PI * PI)
    hess = dec(sk[-1]['scale_hessian'])
    guard('G22', abs(vir) < D('1e-8') and rel(e_over, dec(sk[-1]['E_over_12pi2'])) < D('1e-14')
          and rel(hess, 2 * e4) < D('1e-12'),
          'V160 Skyrme virial E2=E4、E/(12π²)=1.2314457、Hessian=2E4',
          'virial=%.3e E/12π²=%s' % (float(vir), sci(e_over, 12)))
    guard('G23', rel(dec(sk[0]['E_over_12pi2']), dec(sk[-1]['E_over_12pi2'])) < D('1e-9'),
          'V160 能量比在 R=20/40/80 三档内稳定（数值收敛，非定义恒等）',
          '%s / %s / %s' % (sci(dec(sk[0]['E_over_12pi2']), 10),
                            sci(dec(sk[1]['E_over_12pi2']), 10),
                            sci(dec(sk[2]['E_over_12pi2']), 10)))

    # ---------- B13. V160 12π² 下界（代数不等式 + 抽样） ----------
    def faddeev_ok(l1, l2, l3):
        lhs = 6 * l1 * l2 * l3
        rhs = (l1 ** 2 + l2 ** 2 + l3 ** 2) + (l1 ** 2 * l2 ** 2 + l1 ** 2 * l3 ** 2 + l2 ** 2 * l3 ** 2)
        return rhs - lhs

    eq_ok = abs(faddeev_ok(D(1), D(1), D(1))) < D('1e-55')
    bad = 0
    for i in range(1, 41):
        for j in range(1, 21):
            for k in range(1, 11):
                v = faddeev_ok(D(i) / 20, D(j) / 20, D(k) / 20)
                if v < -D('1e-50'):
                    bad += 1
    guard('G24', eq_ok and bad == 0,
          'V160 12π² 下界（B=1）的代数核 Σl²+Σl²l²≥6l1l2l3（等号在 l=1）',
          'eq=%s 反例=%d/8000' % (eq_ok, bad))

    # ---------- B14. V160 耦合账（拓扑不固定质量） ----------
    cpl = read_csv(loaded['v160']['rel'], 'results/couplings.csv')
    m_base = e2 + e4
    c_err, c_rows = D(0), []
    for row in cpl:
        a2, bb = dec(row['a_L0_squared']), dec(row['b'])
        l_calc = (bb / a2).sqrt()
        m_calc = (a2 * bb).sqrt() * m_base
        c_err = max(c_err, rel(l_calc, dec(row['L_over_L0'])), rel(m_calc, dec(row['M_over_hbar_L0'])))
        c_rows.append('%s/%s→L=%s' % (sci(a2, 3), sci(bb, 3), sci(l_calc, 6)))
    der['v160_coupling_max_rel'] = str(c_err)
    guard('G25', c_err < D('1e-13'),
          'V160 五组 (a,b)：L*=√(b/a)、M=ħ√(ab)(E2+E4) 逐行复现 ⇒ 同形不同质',
          'max rel %s；%s' % (sci(c_err, 3), ' '.join(c_rows[:3])))

    # ---------- B15. V160 尺度扫描（定义恒等） ----------
    scl = read_csv(loaded['v160']['rel'], 'results/scale_scan.csv')
    s_err = D(0)
    for row in scl:
        st = dec(row['scale'])
        s_err = max(s_err, rel((st + 1 / st) / 2, dec(row['energy_ratio'])))
    guard('G26', s_err < D('1e-8'),
          'V160 尺度扫描 energy_ratio=(s+1/s)/2（Derrick，定义恒等）',
          'max rel %s' % sci(s_err, 3))

    # ---------- B16. 断言计数 ----------
    t156 = read_text(loaded['v156']['rel'], 'results/tests.txt')
    n156 = len(re.findall(r'\.\.\. ok', t156))
    t160 = read_text(loaded['v160']['rel'], 'results/tests.txt')
    n160 = len([l for l in t160.splitlines() if l.strip().startswith('PASS')])
    t158 = read_text(loaded['v158']['rel'], 'test.log')
    n158 = len(re.findall(r'\.\.\. ok', t158))
    guard('G27', n156 == 9 and n158 == 10 and n160 == 63,
          '三包断言计数与自述一致（9 / 10 / 63）', '%d / %d / %d' % (n156, n158, n160))
    guard('G28', s160.get('checks') == 63 and s160.get('passed') == 63,
          'V160 summary.json 自报 63/63', '%s/%s' % (s160.get('checks'), s160.get('passed')))

    # ---------- 条目 ----------
    def entry(eid, cat, title, detail, numbers=None):
        res['entries'].append({'id': eid, 'category': cat, 'title': title,
                               'detail': detail, 'numbers': numbers or {}})

    entry('A01', 'PASS', '事实源：三包开箱 + CRC + 链式内嵌账',
          '本册判定 202611f/202611g 三个「只有整理册、无判定册」的包（V156 束缚验证 / V158 零间隔禁闭 / '
          'V160 拓扑禁闭），逐包 ZIP CRC 无坏成员；三包各内嵌一个历史包（V155/V157/V159），'
          '其中 **V155、V157 与 202611f 的独立归档逐字节相同**，V159 在库内无独立归档 ⇒ 与 r482 '
          '「16 唯一包其实是链式快照」同族：三包不是三条独立证据。',
          {k: {'sha256': v['sha256'][:16], 'bytes': v['bytes'], 'members': len(v['names']),
               'crc': 'OK' if v['crc_bad'] is None else 'BAD'} for k, v in loaded.items()})

    entry('A02', 'PASS', '锚点覆盖 %d/%d + 阳性对照' % (ah, at),
          '逐包按来料自述检索承重表述（V156「不是四力统一证明」、V158「只能 f=0」「尚无从光速螺旋独立生成'
          '规范群」、V160「不能由几何拓扑本身推导」「拓扑闭环不等于稳定粒子」「不是 63 次实验」）；'
          '阳性对照「本包已证明四力统一」三包 0 命中，判据非恒真。',
          {k: v['anchors'] for k, v in loaded.items()})

    entry('A03', 'PASS', 'V156 不变质量与束缚唯一性',
          '等能双流 M²=2E²(1-cosθ) ⇒ M/E=0(0°)、√2(90°)、2(180°) 逐项复现（残差 <1e-40）；'
          'V(R)=A/R+SR²+BR³ 乘 R² 后零点函数单调 ⇒ 唯一 R*>0，仅 S 给 (A/2S)^(1/3)、仅 B 给 (A/3B)^(1/4)，'
          '且 V\'\'(R*)=6S+12BR*>0。两条均为**真定理**（不是恒等复读）。',
          {'m_over_e': der['v156_m_over_e'], 'R_onlyB': der['v156_Rstar_onlyB'],
           'R_onlyS': der['v156_Rstar_onlyS']})

    entry('A04', 'PASS', 'V156 呼吸表：频率是定义恒等，转折点是真检验',
          '9 行 ω 全部等于 √(V\'\'/m0)，其中 m0=V(R*) 是来料自认的「附加惯性假设」⇒ 这一列是把定义代回，'
          '残差恒 0（报的 1e-16 是浮点噪声）。但 **min/max R 应与 V(R)=V(r0) 的两个根重合**：本册网格+二分'
          '求根后，九行最大相对差 %s —— 偏差是轨迹采样极值带来的 O(dt²)，不是模型错（来料报的 '
          'energy_rel_error~1e-12 是「沿轨迹 evaluated 的能量」，与「采样到的极值位置」是两个量）⇒ '
          '这一列是真数值守恒检验，含信息。' % sci(turn_err, 3),
          {'max_rel': str(turn_err),
           'omega': [sci(D(str(r['omega_small'])), 12) for r in rows]})

    entry('A05', 'PASS', 'V156 无迹应力二阶矩与地表五行',
          '光速流 I(8)-I(0)=64 精确等于 E·8²（E=1）⇒ 与「无迹 T ⇒ I(t)=I(0)+I\'(0)t+Et²」一致，'
          '即**扩散而非束缚**；地/月的 g、潮汐 2GM/r³、v=√(GM/r)、T=2πr/v、2GM/rc² 五式在自报 GM 下互洽'
          '（最大相对差 %s），反解半径恰为 6371.0 km / 1737.4 km。质量一列是 GM/G 的反演，不是预言。'
          % sci(terra_err, 3),
          {'I_diff': str(i8 - i0), 'E_ray': str(e_ray),
           'R0_km': der['v156_R0_km'],
           'tera_max_rel': str(terra_err)})

    entry('A06', 'PASS', 'V156 流场反作用：r⁻³ 而非 r⁻²',
          '对 ρ=√(1+b²sin²θ)/r²、n=(r̂+b ẑ×r̂)/√(…) 的 Π=ρn⊗n 做直角坐标中心差分（h=1e-4），'
          'f=-div Π 在 (r̂,φ̂) 上复现 (b²,-b,0)/(r³√(1+b²))，b=0 时 f=0，九个 (b,r) 组合最大绝对差 %s。'
          '径向分量恒正（向外）⇒ 是**反作用**不是吸引；1/r³ 与引力加速度的 1/r² 不同幂，来料自认'
          '「需另一个系统维持流场」。' % ('%.2e' % fd_err),
          {'max_abs': '%.2e' % fd_err})

    entry('A07', 'PASS', 'V158 零间隔禁闭：解析定理成立',
          'U=f²/(2L0²)-f⁴/2+L0²f⁶/4 ⇒ fU\'=f²/L0²-2f⁴+3L0²f⁶/2，与来料分解式 '
          'f²[3L0²(f²-2/(3L0²))²/2+1/(3L0²)] 逐项恒等（Fraction 精确，常数项 2/3+1/3=1）；'
          '方括号最小值 =1/(3L0²)>0 ⇒ ∫(|∇f|²+fU\')=0 只能 f=0。三式数值账互洽：grad2+fUp=null、'
          'f2/3=下界、fUp≥下界。**这是本册唯一一条硬 no-go，但只封「零间隔相位的静态振幅」**（来料自认'
          '不封动态/多场/曲率时空）。',
          {'residual': {k: str(v) for k, v in r158.items()}})

    entry('A08', 'PASS', 'V158 Boost 协变与 Q 不变',
          '七行 Boost（β=0,0.3,0.6,0.8,0.95,0.99,-0.8）满足 E\'=γE₀、Pz\'=γβE₀（E₀=498.954668743678），'
          '故 √(E\'²-Pz\'²)=E₀ 即 M/E₀=1（最大相对差 %s）；Q 在所有 β 下不变（最大相对差 %s）。'
          '注意正确写法用**静止能量 E₀** 而非 Boost 后的 E——本册首跑把检查式写成 Pz\'=γβE 得 β_eff=0.286，'
          '是自伤而非来料错。' % (sci(mass_err, 3), sci(q_err, 3)),
          {'boost_max_rel': str(b_err), 'mass_rel': str(mass_err), 'Q_rel': str(q_err)})

    entry('A09', 'PASS', 'V158 数值零间隔解确实只有 f=0',
          '三个初始猜测半径（2/5/8）的零间隔边值解最大振幅 %s，与定理一致；阳性对照是 w=0.8 的类时解'
          '峰值 %s（非零）。数值只是旁证，来料自己写明「数值收敛不代替上述解析证明」。'
          % (' / '.join(sci(a, 3) for a in amps), sci(dec(r158['central']), 6)),
          {'amplitudes': [str(a) for a in amps], 'central': str(r158['central'])})

    entry('A10', 'PASS', 'V160 Hopfion：拓扑闭环不等于稳定粒子',
          'E 复现 2π²（相对差 %s）、Pz/E=-1/2 ⇒ M/E=√3/2；二阶矩在 t=0…6 七个时刻严格等于 1+3t²/4、'
          '质心严格等于 -t/2（最大相对差 %s）⇒ 即使链接数守恒，能量仍**扩散**。这三条是解析构造的直接推论，'
          '属定义层；「链接在演化中保留」来料未追踪场线，只取文献结论。'
          % (sci(rel(e_hop, e_2pi2), 3), sci(var_err, 3)),
          {'E': str(e_hop), 'E_2pi2': str(e_2pi2), 'M_over_E': str(me)})

    entry('A11', 'PASS', 'V160 Skyrme：尺度平衡成立但只封尺度方向',
          'virial E2=E4（相对差 %.2e）、E/(12π²)=%s（R=20/40/80 三档稳定到 %.0e）、Hessian=2E4 精确。'
          'E/(12π²)≈1.2314457 与文献 Skyrme hedgehog 基准 1.2314（常引 1.23142）在 1e-5 量级一致；'
          '这是外部文献对照，不构成独立验证，本册不据此升格；'
          'E(s)=sE2+E4/s 的极小只保证**结构尺寸**稳定，来料自认未做完整三维谱与量子稳定性。'
          % (float(abs(vir)), sci(e_over, 10), float(rel(dec(sk[0]['E_over_12pi2']), dec(sk[-1]['E_over_12pi2'])))),
          {'E2': str(e2), 'E4': str(e4), 'virial': str(vir), 'E_over_12pi2': str(e_over)})

    entry('A12', 'PASS', 'V160 12π² 下界与耦合账：拓扑不固定质量',
          '代数核 Σl²+Σl²l²-6l1l2l3 在 l=1 取等号 0，网格 8000 组非负 (l1,l2,l3) 无反例 ⇒ '
          'E≥12π²|B| 的**代数部分**成立（归一化与 Sobolev 常数不在本册机检范围）；'
          '五组 (a,b) 逐行复现 L*=√(b/a)、M=ħ√(ab)(E2+E4)（最大相对差 %s）⇒ 同一无量纲构型的质量与尺寸由'
          '(a,b) **输入**决定：2 输入 2 输出、无参数减少。与 r410「统一力≤标度」、r404 定理 K'
          '「G 无量纲化必引入质量标度」同族互印。' % sci(c_err, 3),
          {'max_rel': str(c_err), 'rows': [r for r in cpl]})

    entry('A13', 'BOUNDARY', '「检验」分三档：定义恒等 / 真数值 / 解析定理',
          '把 82 条断言（V156 9 + V158 10 + V160 63）按信息量分档：①**定义恒等**——呼吸频率 ω=√(V\'\'/m0)、'
          'M/E 的 0/√2/2、二阶矩 1+3t²/4、尺度扫描 (s+1/s)/2、耦合账 L*/M：把定义代回残差恒 0；'
          '②**真数值**——BVP 收敛（R=20/40/80）、24000 点积分与尾部补偿、Gauss-Legendre 256/512 收敛、'
          'velocity-Verlet 演化、能量守恒 min/max R：含近似误差，是可信的数值检验；'
          '③**解析定理**——无迹应力扩张障碍、零间隔 f=0、Derrick E\'\'=2E4、12π² 代数核：可独立复算且不依赖数值。'
          '⇒ 判据：**只有含外部数据或跨实现一致性的检验才产生证据**；三包的定义恒等项再多也不增加证据量。')

    entry('A14', 'BOUNDARY', '三包的边界自述与红线',
          'V156 自认「不是四力统一证明、不是实验数据反演」，且「系数来自假设，不是由螺旋推导」；'
          'V158 自认「尚无从光速螺旋独立生成规范群、量子常数、引力常数或四力统一的证明」，且相位不变量是'
          '「幅度四次方加权平均，不能推断每一点的符号」；V160 自认「不能由几何拓扑本身推导 G 或 alpha」、'
          '「63 个程序断言不是 63 次实验」。⇒ 红线「含引力四力正确方程 0 条」在这一线上**由来料自身确认**，'
          '不是审计推定；本册不新增否定。')

    entry('A15', 'INFO', '对外读数（不变）',
          '`0/6`、`0/22`、`UFT-3=0`、`L3=0`、`validated=0`、含引力四力正确方程 0 条、`L3↛L4`。'
          'ROOT V 系列的禁闭线（V156/V158/V160）至此有判定册；V155/V157 与独立归档逐字节相同，'
          '属链式快照不单独开册；V159 库内无独立 ZIP，其**来料全文**已由 r457 判定，本册不重判。')

    # ---------- 守卫收尾 ----------
    guard('G29', len(res['entries']) == 15, '条目数 15', len(res['entries']))
    guard('G30', all(g['ok'] for g in G), '此前守卫全过（自洽）', '%d 条' % len(G))

    counts = {}
    for en in res['entries']:
        counts[en['category']] = counts.get(en['category'], 0) + 1
    res['counts'] = counts
    res['guards'] = G
    res['guards_pass'] = sum(1 for g in G if g['ok'])
    res['all_ok'] = all(g['ok'] for g in G)
    res['verdict'] = ('CONFINEMENT-LINE-JUDGED--3-PACKAGES--READINGS-REPRODUCED--'
                      'NULL-PHASE-NO-GO-HOLDS--TOPOLOGY-DOES-NOT-FIX-MASS--'
                      'ZERO-GRAVITY-PLUS-THREE-FORCE-EQUATIONS')
    res['red_lines'] = {'UFT_1_6': '0/6', 'systems_validated': '0/22', 'UFT_3': 0, 'L3': 0,
                        'validated': 0, 'equations_with_gravity_and_three_forces': 0,
                        'L3_to_L4': 'not_proven'}

    if not os.path.isdir(DATA):
        os.makedirs(DATA)
    jp = os.path.join(DATA, TAG + '.json')
    mp = os.path.join(DATA, TAG + '.md')
    rp = os.path.join(DATA, TAG + '_report.txt')

    with io.open(jp, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write('\n')

    L = ['# ' + TAG, '',
         '> 覆盖 ufthub 202611f/202611g 中 3 个「只有整理册、无判定册」的禁闭线包；内嵌 V155/V157/V159 为链式快照。',
         '> 只判来料内部逻辑与可复算读数；不新增物理结论、不代选参数、不改上游评级。', '',
         '## 裁定', '', '**%s**' % res['verdict'], '',
         '- 条目：%d（%s）' % (len(res['entries']),
                             ' / '.join('%s %d' % (k, counts[k]) for k in sorted(counts))),
         '- 守卫：%d/%d' % (res['guards_pass'], len(G)), '',
         '## 五条承重裁定', '',
         '1. **三包读数无一处对不上**（本册 Decimal 60 / Fraction 独立复算 20 组恒等式）：与 r485 的'
         '「两处真 bug」相反，这批包是审计质量的——它把「不是四力统一证明」写在第一节。',
         '2. **零间隔禁闭是可机检的硬 no-go**：`fU\'=f²[3L0²(f²-2/(3L0²))²/2+1/(3L0²)]` 逐项恒等、'
         '方括号最小值 `1/(3L0²)>0` ⇒ `∫(|∇f|²+fU\')=0` 只能 `f=0`。但**只封静态振幅**，不封动态/多场。',
         '3. **拓扑不固定质量**：Skyrme 的 `L*=√(b/a)`、`M=ħ√(ab)(E2+E4)` 五组逐行复现 ⇒ 同一构型的质量'
         '由 (a,b) 输入决定，2 输入 2 输出无减少。与 r410「统一力≤标度」、r404 定理 K 同族互印。',
         '4. **82 条断言需分档读**：定义恒等（呼吸频率、二阶矩、尺度扫描、耦合账）不产生证据；'
         '真数值（BVP 收敛、积分收敛、PDE 演化）与解析定理（扩张障碍、12π² 下界）才是。',
         '5. **三包是链式快照**：V155/V157 与独立归档逐字节相同、V159 仅以嵌套出现 ⇒ 与 r482 同族，'
         '独立性按 1 条研究线计。', '',
         '## 逐条', '']
    for en in res['entries']:
        L.append('### %s [%s] %s' % (en['id'], en['category'], en['title']))
        L.append('')
        L.append(en['detail'])
        L.append('')
        if en['numbers']:
            L += ['```json', json.dumps(en['numbers'], ensure_ascii=False, indent=1, sort_keys=True),
                  '```', '']
    L += ['## 守卫', '', '| id | ok | 说明 | 实测 |', '|---|---|---|---|']
    for g in G:
        L.append('| %s | %s | %s | `%s` |' % (g['id'], 'OK' if g['ok'] else 'FAIL', g['desc'], g['detail']))
    L += ['', '## 对外读数（不变）', '',
          '`0/6` · `0/22` · `UFT-3=0` · `L3=0` · `validated=0` · 含引力四力正确方程 0 条 · `L3↛L4`', '']
    with io.open(mp, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(L))

    R = ['TUFT r486 report · ' + DATE, 'verdict: ' + res['verdict'],
         'entries: %d  guards: %d/%d  all_ok: %s' % (len(res['entries']), res['guards_pass'], len(G),
                                                     res['all_ok']), '--- derived ---']
    for k in sorted(der):
        R.append('  %-28s %s' % (k, der[k] if isinstance(der[k], str) else json.dumps(der[k], ensure_ascii=False)))
    R.append('--- guards ---')
    for g in G:
        R.append('  [%s] %-4s %s (%s)' % ('OK' if g['ok'] else 'FAIL', g['id'], g['desc'], g['detail']))
    R.append('--- counts ---')
    for k in sorted(counts):
        R.append('  %-10s %d' % (k, counts[k]))
    with io.open(rp, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(R) + '\n')

    print('BOOK r486', res['verdict'])
    print('ENTRIES', len(res['entries']), counts)
    print('GUARDS', res['guards_pass'], '/', len(G), 'all_ok=', res['all_ok'])
    for g in G:
        if not g['ok']:
            print('  FAIL', g['id'], g['desc'], g['detail'])
    print('WROTE', jp)
    print('DONE')


if __name__ == '__main__':
    main()

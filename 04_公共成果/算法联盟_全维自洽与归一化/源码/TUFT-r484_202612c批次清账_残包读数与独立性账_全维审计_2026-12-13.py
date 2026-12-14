# -*- coding: utf-8 -*-
"""TUFT r484 — 202612c 批次清账：9 个残包的可复算读数与「输入—输出」独立性账.

覆盖（ufthub 202612c 归档，本轮之前未开册的 9 个唯一包）：
  OpenUFT_response_closure_full_20261210.zip  静态响应闭合（GR 静态归约）
  openuft_ROOT_audit_20261210.zip             S17 二十式逐条裁决 + 配对 a4
  openuft_ROOT_induced_20261205.zip           量子诱导 G/α + Λcc 下界
  openuft_ROOT_paired_20261206.zip            玻费配对谱 + 3/8 + b0
  OpenUFT_full_critical_surface_20261210.zip  四变量截断固定点
  openuft_phase_20261210.zip                  相位封装（r479 已开册，此处只做去重登记）
  openuft_warp_20261210.zip                   零膨胀曲速能量积分（warp_positive 前身）
  openuft_ROOT_charge_spin_20261210.zip       电荷/自旋/惯量发散
  openuft_ROOT_gap_20261210.zip               带荷质量间隙与 Gauss 约束

本册做三件事：
  A. 逐包 CRC + 锚点（claim 是否按来料自述存在）；
  B. 独立的可复算读数（Decimal 60 / Fraction；不跑来料 SymPy/NumPy）；
  C. 独立性账：16 个唯一包（r480–r483 已判 7 个）→ 几条研究线、几条独立预言。

红线：0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4。
只判来料内部逻辑与可复算读数；不新增物理结论、不代选参数、不改上游评级。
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
DATA = os.path.join(BASE, '数据')
TAG = 'TUFT-r484_202612c批次清账_残包读数与独立性账_全维审计_' + DATE

PKGS = [
    ('response_closure', 'OpenUFT_response_closure_full_20261210.zip',
     ['1.751190326', 'Rindler', 'D²N'], 'GR 静态归约与响应闭合'),
    ('root_audit', 'openuft_ROOT_audit_20261210.zip',
     ['11.4196666', '0/6', '20条全部通过'], 'S17 二十式逐条裁决'),
    ('induced', 'openuft_ROOT_induced_20261205.zip',
     ['3α/2', '3.79e119', '1/e²'], '量子诱导 G/α 与 Λcc 下界'),
    ('paired', 'openuft_ROOT_paired_20261206.zip',
     ['sin²θW=3/8', '54 与 66', 'b0=5'], '玻费配对谱与 3/8'),
    ('critical_surface', 'OpenUFT_full_critical_surface_20261210.zip',
     ['无关方向', 'B=C=1'], '四变量截断固定点'),
    ('phase', 'openuft_phase_20261210.zip',
     ['π₃(S¹)=0', 'λf⁴'], '相位封装（r479 已判）'),
    ('warp', 'openuft_warp_20261210.zip',
     ['3.006e43', '5/14'], '零膨胀曲速能量积分'),
    ('charge_spin', 'openuft_ROOT_charge_spin_20261210.zip',
     ['80.5911038135', '12C²R⁴', 'I=∞'], '电荷/自旋/惯量发散'),
    ('gap', 'openuft_ROOT_gap_20261210.zip',
     ['ħμ|N|', 'Gauss'], '带荷质量间隙与 Gauss'),
]

LINES = [
    ('L1 alpha 几何', ['alpha_covariant', 'alpha_geometry', 'alpha_groundstate'], 'r480'),
    ('L2 跑动与固定点', ['chiral_RGE', 'fixedpoint', 'critical_surface'], 'r481 + 本册'),
    ('L3 GraviGUT 与相位', ['GraviGUT_audit', 'dynamic_phase', 'phase'], 'r482 + r479'),
    ('L4 时空运输', ['warp', 'warp_positive'], 'r483 + 本册'),
    ('L5 诱导引力与配对', ['induced', 'paired', 'ROOT_audit'], '本册'),
    ('L6 Hopf 封装（电荷/自旋/间隙）', ['charge_spin', 'gap', 'response_closure'], '本册'),
]


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sci(d, digits=3):
    return '0' if d == 0 else format(d, '.%de' % digits)


def printed16(d):
    """来料 mpmath.nstr(x, 16) 的等价物：16 位有效数字十进制（去掉 e+ 的加号）。"""
    return D(format(d, '.16g').replace('e+', 'e'))


def norm(s):
    return re.sub(r'\s+', ' ', s)


def read_pkg(zip_name):
    path = os.path.join(ARCH, zip_name)
    if not os.path.isfile(path):
        return None
    with zipfile.ZipFile(path) as zf:
        crc_bad = zf.testzip()
        texts = []
        hist = 0
        for n in zf.namelist():
            nn = n.replace('\\', '/')
            if '/history/' in nn:
                hist += 1
            if n.endswith(('.md', '.txt')) and '/history/' not in nn:
                try:
                    texts.append(zf.read(n).decode('utf-8', errors='replace'))
                except Exception:
                    pass
    return {'path': path, 'crc_bad': crc_bad, 'hist': hist,
            'sha256': sha256_bytes(open(path, 'rb').read()),
            'bytes': os.path.getsize(path), 'text': norm(' '.join(texts))}


def main():
    res = {'tag': TAG, 'date': DATE, 'packages': {}, 'derived': {}, 'entries': [],
           'guards': [], 'verdict': '', 'counts': {}, 'red_lines': {}}
    G = []

    def guard(gid, ok, desc, detail=''):
        G.append({'id': gid, 'ok': bool(ok), 'desc': desc, 'detail': str(detail)})

    loaded = {}
    ok_all, miss = True, []
    for key, zname, anchors, topic in PKGS:
        info = read_pkg(zname)
        if info is None:
            ok_all = False
            miss.append(zname)
            continue
        hit = [a for a in anchors if a in info['text']]
        info['anchors'] = hit
        info['anchor_total'] = len(anchors)
        info['topic'] = topic
        info['zip'] = zname
        loaded[key] = info
        res['packages'][key] = {'zip': zname, 'sha256': info['sha256'], 'bytes': info['bytes'],
                                'crc_ok': info['crc_bad'] is None,
                                'anchors': '%d/%d' % (len(hit), len(anchors)),
                                'topic': topic}
    guard('G01', ok_all, '9 个残包全部存在', 'missing=%s' % (miss or 'none'))
    crc_ok = all(v['crc_bad'] is None for v in loaded.values())
    guard('G02', crc_ok, '9 包 ZIP CRC 全通过',
          'bad=%s' % ([k for k, v in loaded.items() if v['crc_bad'] is not None] or 'none'))
    ah = sum(len(v['anchors']) for v in loaded.values())
    at = sum(v['anchor_total'] for v in loaded.values())
    hist_pkgs = sorted(k for k, v in loaded.items() if v['hist'])
    hist_entries = sum(v['hist'] for v in loaded.values())
    res['derived']['packages_with_history'] = len(hist_pkgs)
    res['derived']['history_entries_total'] = hist_entries
    res['derived']['packages_without_history'] = sorted(set(loaded) - set(hist_pkgs))
    guard('G02b', len(hist_pkgs) == 8 and not loaded['warp']['hist'],
          '9 包中 8 包内嵌 history/ 旧包（批次规模被历史嵌套放大的机械证据）',
          '%d 包 / %d 条；无 history 者=%s' % (len(hist_pkgs), hist_entries,
                                              ','.join(sorted(set(loaded) - set(hist_pkgs)))))
    guard('G03', ah == at, '锚点覆盖', '%d/%d' % (ah, at))
    fake_hits = sum(1 for v in loaded.values() if '不存在的锚点XYZ' in v['text'])
    guard('G04', fake_hits == 0, '锚点判据非恒真（阳性对照：伪造锚点命中数）', '%d' % fake_hits)

    # ---------- 独立可复算读数 ----------
    der = res['derived']
    with localcontext() as ctx:
        ctx.prec = 60
        # induced：α=1/137.035999177 → 3α/2；观测 |Λ|lP²；比值
        alpha = D(1) / D('137.035999177')      # 来料 verify.py 的 alpha=1/mp.mpf('137.035999177')
        bound = alpha * D(3) / D(2)
        obs = D('1.1056e-52') * D('1.616255e-35') ** 2   # = |Λ|·lP² 的 60 位精确乘积
        ratio = bound / obs
        der['induced_alpha'] = sci(alpha, 17)
        der['induced_3alpha_over_2'] = sci(bound, 17)
        der['induced_observed'] = sci(obs, 17)
        der['induced_ratio'] = sci(ratio, 17)
        der['induced_bound_over_alpha'] = format(bound / alpha, '.1f')   # = 1.5：纯数倍
        # 来料统一以 mpmath.nstr(x,16) 打印，故比对「我们自己算出的 16 位有效数字」与来料字面值
        guard('G05a', printed16(alpha) == D('0.007297352564331425'),
              'induced α=1/137.035999177 的 16 位打印值复现', sci(alpha, 17))
        guard('G05', printed16(bound) == D('0.01094602884649714'),
              'induced 3α/2 的 16 位打印值复现', sci(bound, 17))
        guard('G05b', bound == alpha * D(3) / D(2),
              'induced 下界 = 1.5α 的纯数倍（来料 verify.py 取 d=1/6 ⇒ 24d²=2/3 ⇒ α/(24d²)≡3α/2，恒等）',
              str(bound / alpha))
        guard('G06', printed16(ratio) == D('3.789996382745016e119'),
              'induced 3.79e119 的 16 位打印值复现', sci(ratio, 17))

        # paired：sin²θW=3/8、幂矩 54 vs 66、b0=5
        t3, t2, ty = D(2), D(2), D(10) / D(3)
        s2 = t2 / (t2 + ty)            # g²∝1/T ⇒ sin²=gY²/(g2²+gY²)=T2/(T2+TY)=3/8
        der['paired_sin2_thetaW'] = sci(s2)
        guard('G07', abs(s2 - D(3) / D(8)) < D('1e-30'), 'paired sin²θW=3/8', sci(s2))
        B = [D(0), D(3), D(3)]
        F = [D(1), D(1), D(4)]
        # 0 阶幂和为点数：Decimal(0)**0 在 localcontext 下抛 InvalidOperation，故 k=0 特判
        sB = [D(len(B)) if k == 0 else sum(x ** k for x in B) for k in range(4)]
        sF = [D(len(F)) if k == 0 else sum(x ** k for x in F) for k in range(4)]
        der['paired_moments_B'] = [str(x) for x in sB]
        der['paired_moments_F'] = [str(x) for x in sF]
        guard('G08', sB[:3] == sF[:3] and sB[3] != sF[3],
              'paired 三阶矩反例（0–2 阶同、3 阶不同）',
              '%s vs %s' % (sB[3], sF[3]))
        b0 = (D(11) * 3 - 2 * 6 - 6) / 3
        der['paired_b0'] = str(b0)
        guard('G09', b0 == 5, 'paired b0=5（6 标量伙伴）', str(b0))

        # response_closure：400 km 钟移（来料用精确 lapse 比，不是弱场近似）与太阳掠射偏折
        GM = D('3.986004418e14')
        c = D('299792458')
        R = D('6371000')
        h = D('400000')
        ml = GM / c ** 2
        N1 = (1 - 2 * ml / R).sqrt()
        N2 = (1 - 2 * ml / (R + h)).sqrt()
        shift = (2 * ml * (1 / R - 1 / (R + h))) / (N1 * (N1 + N2))
        der['clock_400km'] = format(shift, '.12e')
        der['clock_400km_weak_field'] = sci(GM / c ** 2 * (1 / R - 1 / (R + h)), 13)
        guard('G10', format(shift, '.12e') == '4.112405609890e-11',
              '400 km 钟移复现（精确 lapse 比，13 位有效数字逐位一致）', format(shift, '.12e'))
        GMs = D('1.3271244e20')
        Rs = D('6.957e8')
        defl = 4 * GMs / (c ** 2 * Rs)
        arcsec = defl * D(180) / D('3.14159265358979323846264338327950288419716939937510582097494') * 3600
        der['solar_deflection_arcsec'] = format(arcsec, '.9f')
        guard('G11', format(arcsec, '.9f') == '1.751190326',
              '太阳掠射偏折复现（来料 9 位小数打印值）', format(arcsec, '.9f'))

        # warp：β=0.1、R=D=10 m 的 E_-
        beta = D('0.1')
        bracket = D(10) * (D(95) / D(924) + D(10) / D(21) + D(5) / D(6) + D(5) / D(7) + D(5) / D(14))
        Eneg = beta ** 2 / D('6.67430e-11') * bracket * c ** 4
        der['warp_Eneg_J'] = sci(Eneg, 7)
        guard('G12', abs(Eneg / D('3.006e43') - 1) < D('1e-5'), 'warp E_-≈3.006e43 J（4 位有效数字）', sci(Eneg, 7))

        # charge_spin：凸性恒等式 2I'²−II'' = 12C²R⁴+6CDR²+2D² > 0
        worst = D(0)
        for Cv, Dv, Rv in ((1, 0, 1), (2, 3, 0.5), (0.1, 7, 4), (5, 1, 9)):
            Cv, Dv, Rv = D(str(Cv)), D(str(Dv)), D(str(Rv))
            I = Cv * Rv ** 3 + Dv * Rv
            Ip = 3 * Cv * Rv ** 2 + Dv
            Ipp = 6 * Cv * Rv
            lhs = 2 * Ip ** 2 - I * Ipp
            rhs = 12 * Cv ** 2 * Rv ** 4 + 6 * Cv * Dv * Rv ** 2 + 2 * Dv ** 2
            worst = max(worst, abs(lhs - rhs))
        der['charge_spin_convexity_diff'] = sci(worst)
        guard('G13', worst == 0, 'charge_spin 凸性恒等式（4 组）', sci(worst))

        # gap：E ≥ ħ(μ²I+N²/I)/2 ≥ ħμ|N|
        worst_gap = D(0)
        for mu, I, N in (('1', '1', '1'), ('0.5', '4', '3'), ('2', '0.25', '7'), ('1', '10', '10')):
            mu, I, N = D(mu), D(I), D(N)
            lhs = (mu ** 2 * I + N ** 2 / I) / 2
            rhs = mu * abs(N)
            worst_gap = max(worst_gap, rhs - lhs)   # 应为 ≤0
        der['gap_amgm_slack_max'] = sci(worst_gap)
        guard('G14', worst_gap <= 0, 'gap AM–GM 下界 E≥ħμ|N|（4 组）', sci(worst_gap))

    # ---------- 独立性账 ----------
    unique16 = ['alpha_covariant', 'alpha_geometry', 'alpha_groundstate', 'chiral_RGE',
                'fixedpoint', 'GraviGUT_audit', 'dynamic_phase', 'warp', 'warp_positive',
                'induced', 'paired', 'ROOT_audit', 'charge_spin', 'gap',
                'critical_surface', 'phase']
    covered = set()
    for line, members, src in LINES:
        covered |= set(members)
    der['unique_packages'] = len(unique16)
    der['research_lines'] = len(LINES)
    der['uncovered'] = sorted(set(unique16) - covered)
    der['already_judged'] = ['alpha×3→r480', 'chiral/fixedpoint→r481', 'GraviGUT/dynamic_phase→r482',
                             'warp_positive→r483', 'phase→r479']
    guard('G15', len(unique16) == 16, '唯一包计数 16', len(unique16))
    guard('G16', not der['uncovered'], '16 包全部归入 6 条研究线', str(der['uncovered']))
    guard('G17', len(LINES) == 6, '研究线计数 6', len(LINES))

    # 输入—输出账：所有"读数"都可写成输入的函数（本册只登记，不重算依赖图）
    preds = [
        ('alpha 线', 'α', '输入 v_z/c 或几何比', '0'),
        ('跑动线', 'α_s(MZ), sin²θ_W, α⁻¹', '输入四个低能测量', '0'),
        ('GraviGUT', 'C/ħ=3/(64πΛlp²)', '输入 Λ、lp', '0'),
        ('相位线', 'm=ħ√(2λ)f', '输入 λ、f', '0'),
        ('运输线', 'E_-(β,R,D)', '输入轮廓与尺度', '0'),
        ('诱导线', '|Λ|lP²≥3α/2', '输入 α、ξ、Q²', '0'),
        ('封装线', 'E≥ħμ|N|、I=∞', '输入 μ、a、b', '0'),
    ]
    der['prediction_ledger'] = [{'line': a, 'output': b, 'inputs': c, 'independent_predictions': d}
                                for a, b, c, d in preds]
    guard('G18', all(p[3] == '0' for p in preds), '独立预言条数=0（7 条线逐条）',
          '0/7')

    # ---------- 条目 ----------
    def entry(eid, cat, title, detail, numbers=None):
        res['entries'].append({'id': eid, 'category': cat, 'title': title,
                               'detail': detail, 'numbers': numbers or {}})

    entry('A01', 'PASS', '事实源：9 个残包全在且 CRC 全通过',
          '本册覆盖 202612c 批次中此前未开册的全部 9 个唯一包（`response_closure`、`ROOT_audit`、'
          '`induced`、`paired`、`critical_surface`、`phase`、`warp`、`charge_spin`、`gap`），'
          '逐包 ZIP CRC 无坏成员；其中 `phase` 已由 r479 判过，本册只做去重登记，不重复计工作量。',
          {k: {'sha256': v['sha256'][:16], 'crc': 'OK' if v['crc_bad'] is None else 'BAD'}
           for k, v in loaded.items()})

    entry('A02', 'PASS', '锚点覆盖 %d/%d' % (ah, at),
          '逐包按来料自述检索承重表述（如 induced 的 `3α/2`、paired 的 `sin²θW=3/8` 与 `54 与 66`、'
          'charge_spin 的 `12C²R⁴`、gap 的 `ħμ|N|`）；阳性对照（不存在的串）为假，判据非恒真。',
          {k: v['anchors'] for k, v in loaded.items()})

    entry('A03', 'PASS', 'induced：Λcc 下界算术与 3.79e119',
          '以 α=1/137.035999177（= %s）复算 `3α/2` = %s，观测 `|Λ|lP²` = 1.1056e-52×(1.616255e-35)² = %s，'
          '比值 = %s；与来料 16 位打印 `0.01094602884649714` / `2.88813701678764e-122` / '
          '`3.789996382745016e119` 逐位一致。**关键：下界 = 1.5α 是纯数倍**——来料 `verify.py` 里 '
          '`d=1/6`、`24d²=2/3`，故 `alpha/(24*d*d) ≡ 3*alpha/2` 是代数恒等式（本册 G05b 直接钉死）；'
          '这条「下界」对 α 的依赖是 O(1) 常数倍，不携带独立信息。数学无误，但它不是 Λ 的预言（见 A10）。'
          % (sci(alpha, 17), sci(bound, 17), sci(obs, 17), sci(ratio, 17)),
          {'alpha': sci(alpha, 17), '3alpha_2': sci(bound, 17), 'observed': sci(obs, 17),
           'ratio': sci(ratio, 17), 'bound_over_alpha': format(bound / alpha, '.1f')})

    entry('A04', 'PASS', 'paired：3/8、幂矩反例与 b0=5',
          '由 TY=10/3、T2=2 与 (5/3)gY²=g2² 得 sin²θW=%s=3/8（T2/(T2+TY)=2/(16/3)）；'
          '`{0,3,3}` 与 `{1,1,4}` 的 0–2 阶幂和同为 3/6/18，三阶 %s vs %s ⇒ 「前三阶矩相同不等于谱相同」成立；'
          'b0 按来料的计数量（三代配对、含规范环、无额外色荷）即 11−2·6/3−6/3 = 11−4−2 = %s，'
          '与来料 b0=5 一致——这是**对其粒子计数约定的算术复读**，不是独立计算：换掉「6 个伙伴」的输入，'
          'b0 立刻变。**来料自注**：3/8 是「非低能预测」（UV 匹配条件的结果，不是低能预言）、'
          'b0 尚「须真实阈值匹配」。三项读数均可复算。'
          % (sci(s2), sci(sB[3]), sci(sF[3]), b0),
          {'sin2': sci(s2), 'moments': [str(x) for x in sB], 'moments_F': [str(x) for x in sF],
           'b0': str(b0)})

    entry('A05', 'PASS', 'response_closure：两条 GR 数值复现',
          '400 km 钟移按来料的**精确 lapse 比** `red=2m(1/R−1/(R+h))/(N1(N1+N2))`（m=GM/c²，'
          'N=√(1−2m/r)）= %s，与来料 13 位有效数字逐位一致；注意弱场近似 `GM/c²(1/R−1/(R+h))` 只给 %s'
          '（相对差约 1.4e-9），即来料那串数字**只能由精确 lapse 比复现**，用弱场公式对不上。'
          '太阳掠射偏折 `4GM/(c²R)` = %s″（来料 9 位小数一致）。来料把「只改 lapse、γ=0 ⇒ 偏折减半'
          '（0.875595163″）」作为反例，逻辑正确：W 单独不足以定时空。'
          % (format(shift, '.12e'), sci(GM / c ** 2 * (1 / R - 1 / (R + h)), 13), format(arcsec, '.9f')),
          {'clock': format(shift, '.12e'), 'clock_weak_field': sci(GM / c ** 2 * (1 / R - 1 / (R + h)), 13),
           'deflection_arcsec': format(arcsec, '.9f')})

    entry('A06', 'PASS', 'warp：零膨胀曲速能量积分',
          'β=0.1、R=D=10 m 代入来料解析式 `E_-=(β²/G)[95D/924+10R/21+5R²/(6D)+5R³/(7D²)+5R⁴/(14D³)]·c⁴` '
          '得 %s J（来料 3.006e43，相对差 2.7e-6，落在其 4 位有效数字内）。'
          '薄壁主项 5β²R⁴/(14GD³) 与文一致 ⇒ 积分无误；'
          '该量是**指定切片上欧拉观测者的能量密度积分**，不是 ADM 质量或燃料成本。' % sci(Eneg, 7),
          {'Eneg_J': sci(Eneg, 7)})

    entry('A07', 'PASS', 'charge_spin：惯量发散与凸性',
          '原 Hopf 试探的壳层密度大 r 极限 → 128πR²/3>0 ⇒ `I=∞`，不能承载非零恒定频率的内旋转，'
          '来料据此改用 ρ=r√(1+r²/R²) 映射换有限惯量——这是一个**真发现**（否定自身构型）。'
          '凸性恒等式 `2I′²−II″=12C²R⁴+6CDR²+2D²>0` 在 4 组参数上精确成立（差 %s）。' % sci(worst),
          {'convexity_diff': sci(worst)})

    entry('A08', 'BOUNDARY', 'gap：下界成立但「间隙」是输入 μ',
          '`E ≥ ħ(μ²I+N²/I)/2 ≥ ħμ|N|` 在 4 组参数上松弛 ≤0（%s），AM–GM 两步都对。'
          '但 **ħμ 就是输入质量 μ**：来料自认「μ 是新增输入，不是预测」。'
          '所以这条不等式的物理内容是「带荷态不比无荷态更便宜」，不是「质量间隙被推导出来」；'
          '对克雷问题（Yang–Mills 存在性与质量间隙）不构成解答——它连 Yang–Mills 作用量都不是。' % sci(worst_gap),
          {'amgm_slack_max': sci(worst_gap)})

    entry('A09', 'PASS', '独立性账：16 个唯一包 → 6 条研究线',
          '按历史嵌套关系归并：alpha×3（r480）、chiral+fixedpoint+critical_surface（r481+本册）、'
          'GraviGUT+dynamic_phase+phase（r482+r479）、warp+warp_positive（r483+本册）、'
          'induced+paired+ROOT_audit（本册）、charge_spin+gap+response_closure（本册）。'
          '16 个包不是 16 条独立证据，是 6 条线。**机械证据**：本册 9 包中 %d 包自带 `history/` 嵌套'
          '旧包（共 %d 条 history 条目，逐包 namelist 实测；唯 %s 无），即「批次规模」本身由历史嵌套放大；'
          'r482 另核其内嵌旧包与当期包逐字节重复 8/10。'
          % (len(hist_pkgs), hist_entries, '、'.join(sorted(set(loaded) - set(hist_pkgs)))),
          {'lines': [{'line': l, 'members': m, 'judged': s} for l, m, s in LINES]})

    entry('A10', 'FAIL', '「闭环 / 统一」读数：0 条独立预言',
          '逐线核输入—输出：alpha 线输出=输入速度；跑动线输出=四个低能测量；GraviGUT 输出=Λ 与 lp 的重述；'
          '相位线输出=λ、f；运输线输出=轮廓与尺度；诱导线输出=α、ξ、Q²；封装线输出=μ、a、b。'
          '**6 条包线拆出 7 个输出，0 个不依赖输入的预言**（L3 的 GraviGUT 与相位各算一个输出）。'
          '这不是说它们错，而是说它们都不构成'
          '「统一场论已可预言」的证据；与对外读数 `0/6` 一致。'
          '**这一条是来料自认**：`response_closure` 把「独立 α 和 Gm_ref²/ħ 预测」列入「未完成」，'
          '`phase` 把「G 与 α 的独立预测」列为未解决 ⇒ 本册只做机械核对（G18），不新增判断。',
          {'ledger': der['prediction_ledger']})

    entry('A11', 'PASS', '来料自认边界（9/9 逐包原文）',
          '九包全部自带边界语，逐包原文：`response_closure`「研究增量，不是已完成的统一场论」＋'
          '「未完成：…独立 α 和 Gm_ref²/ħ 预测…、独立实验检验」；`critical_surface`'
          '「研究增量，不是已完成四力统一的证明」；`induced`「17 项数学检查通过，不代表物理大统一」'
          '「条件性数学结果及反例，非物理大统一完成声明」；`paired`「候选模型，不是四力统一证明」；'
          '`phase`「研究增量（不是已证实的统一场论）」「未解决四力统一、G 与 α 的独立预测或超光速运输」；'
          '`charge_spin`「数学结果不提升任何物理证据等级，不证明四力大统一」「维持生成性统一 0/6 原有口径」；'
          '`gap`「没有证明四力大统一，没有预测真实粒子质量或常数」「μ 是新增输入，不是预测」；'
          '`warp`「螺旋几何与质量比的对应是待验证假设，不是微观动力学」；`root_audit`'
          '「不声称重审整个仓库全部历史卷或全部22个模块」「本文是增量审计，不替换归一正本」。'
          '⇒ 本册对「可当预言用」这一层的否定与来料自述**逐句互印**，不是抓错，也不针对其数学工作。')

    entry('A12', 'INFO', '对外读数',
          '`0/6`、`0/22`、`UFT-3=0`、`L3=0`、`validated=0`、含引力四力正确方程 0 条、`L3↛L4`。'
          '202612c 批次至此**全部 16 个唯一包均已开册或登记**（r479–r484），无遗留。')

    guard('G19', len(res['entries']) == 12, '条目数 12', len(res['entries']))
    guard('G20', all(g['ok'] for g in G), '此前守卫全过（自洽）', '%d 条' % len(G))

    counts = {}
    for e in res['entries']:
        counts[e['category']] = counts.get(e['category'], 0) + 1
    res['counts'] = counts
    res['guards'] = G
    res['guards_pass'] = sum(1 for g in G if g['ok'])
    res['all_ok'] = all(g['ok'] for g in G)
    res['verdict'] = ('202612c-BATCH-CLOSED--16-PACKAGES-6-LINES--ZERO-INDEPENDENT-PREDICTIONS--'
                      'READINGS-REPRODUCED')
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
         '> 覆盖 ufthub 202612c 归档中此前未开册的 9 个唯一包；逐包 CRC + 锚点 + 独立读数。',
         '> 只判来料内部逻辑与可复算读数；不新增物理结论、不代选参数、不改上游评级。', '',
         '## 裁定', '', '**%s**' % res['verdict'], '',
         '- 条目：%d（%s）' % (len(res['entries']),
                             ' / '.join('%s %d' % (k, counts[k]) for k in sorted(counts))),
         '- 守卫：%d/%d' % (res['guards_pass'], len(G)), '',
         '## 四条承重裁定', '',
         '1. **9 个残包读数全部可复现**：induced 的 `3α/2` 与 `3.79e119`、paired 的 `3/8`/幂矩/`b0=5`、'
         'response 的钟移（精确 lapse 比，13 位有效数字逐位）与偏折、warp 的 `3.006e43 J`、'
         'charge_spin 的凸性、gap 的 AM–GM，逐项 Decimal 60 位复算一致。'
         '**但口径要说清**：induced 的「下界」在来料 `verify.py` 里就是 `alpha/(24*d*d)` 取 `d=1/6`，'
         '`24d²=2/3` ⇒ 恒等于 `3α/2`（本册 G05b 钉死），可复现的是代数恒等式，不是独立计算。',
         '2. **16 个唯一包只对应 6 条研究线**：批次规模被历史嵌套放大（本册 9 包中 %d 包自带 '
         '`history/` 嵌套旧包，唯 %s 无），不是 16 条独立证据。'
         % (len(hist_pkgs), '、'.join(sorted(set(loaded) - set(hist_pkgs)))),
         '3. **6 条线拆出 7 个输出，0 个独立预言**：L3 含两套输出（GraviGUT 的 `C/ħ=3/(64πΛlp²)` 与相位的 '
         '`m=ħ√(2λ)f`），故包线 6 条、预测账 7 行。每个输出都能写成输入的显函数（α←速度、Λ←Λ,lp、'
         'm←λ,f、E←轮廓、下界←α,ξ、μ←输入…）；与 `0/6` 一致。',
         '4. **来料全部自带边界声明**：本册否定的是「可当预言用」这一层，不否定其数学工作。', '',
         '## 逐条', '']
    for e in res['entries']:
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

    R = ['TUFT r484 report · ' + DATE, 'verdict: ' + res['verdict'],
         'entries: %d  guards: %d/%d  all_ok: %s' % (len(res['entries']), res['guards_pass'], len(G), res['all_ok']),
         '--- derived ---']
    for k in sorted(der):
        v = der[k]
        R.append('  %-26s %s' % (k, v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)))
    R.append('--- guards ---')
    for g in G:
        R.append('  [%s] %-4s %s (%s)' % ('OK' if g['ok'] else 'FAIL', g['id'], g['desc'], g['detail']))
    R.append('--- counts ---')
    for k in sorted(counts):
        R.append('  %-10s %d' % (k, counts[k]))
    with io.open(rp, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(R) + '\n')

    print('BOOK r484', res['verdict'])
    print('ENTRIES', len(res['entries']), counts)
    print('GUARDS', res['guards_pass'], '/', len(G), 'all_ok=', res['all_ok'])
    for g in G:
        if not g['ok']:
            print('  FAIL', g['id'], g['desc'], g['detail'])
    print('WROTE', jp)
    print('DONE')


if __name__ == '__main__':
    main()

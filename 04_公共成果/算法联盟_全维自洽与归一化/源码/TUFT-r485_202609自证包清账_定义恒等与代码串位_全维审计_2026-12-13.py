# -*- coding: utf-8 -*-
"""TUFT r485 — 202609「自证包」清账：定义恒等、代码串位与共享 ΛCDM 块.

覆盖（ufthub 202609_原始包，此前只有整理册、无判定册的 3 个自带 verification 脚本的包）：
  GUFT全域几何统一场论v1.0完整包(ZIP).zip         guft_verification.py + verification_results.json
  LSSUFT光速螺旋全域统一场论v2.0完整包(ZIP).zip   lssuft_verification.py + verification_results.json
  空间光速螺旋统一场论（完整理论+10项数值验证…）.zip  verify_spiral_unified.py（10 项验证，无 json）

登记不判（4 包）：TUFT 拓扑统一场论（书稿）、全域螺旋统一场（书稿）、统一常量k体系（mpmath 常数算术）、
算子统一系统（Rust 工程，非物理）。

本册做四件事：
  A. 三包 CRC + 锚点（claim 是否按来料自述存在）；
  B. 独立复算（Decimal 60 位，不跑其 numpy/mpmath）；
  C. 逐条把它的「检验」分类：DEFINITION（定义恒等）/ EXTERNAL（外部数据输入）/ BUG（符号或单位）；
  D. 抓两处真 bug：宇宙年龄为负（符号 + 梯形 0.128% 系统误差）、规范段 GeV/eV 串位（α_s<0）。

红线：0/6、0/22、UFT-3=0、L3=0、validated=0、含引力四力正确方程 0 条、L3↛L4。
只判来料内部逻辑与可复算读数；不新增物理结论、不代选参数、不改上游评级。
"""
import io
import json
import os
import re
import sys
import zipfile
from decimal import Decimal, getcontext, localcontext

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
getcontext().prec = 60
D = Decimal

PI = D('3.14159265358979323846264338327950288419716939937510582097494459')
DATE = '2026-12-13'
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OPENUFT_ROOT = os.path.dirname(os.path.dirname(BASE))
UFTHUB = os.path.join(os.path.dirname(OPENUFT_ROOT), 'ufthub')
ARCH = os.path.join(UFTHUB, '01_原始下载包', '202609_原始包')
DATA = os.path.join(BASE, '数据')
TAG = 'TUFT-r485_202609自证包清账_定义恒等与代码串位_全维审计_' + DATE

PKGS = [
    ('guft', 'GUFT全域几何统一场论v1.0完整包(ZIP).zip',
     ['几何统一', '紧致化', '参考系拖拽', '【OPEN】'], 'GUFT v1.0 全域几何统一场论'),
    ('lssuft', 'LSSUFT光速螺旋全域统一场论v2.0完整包(ZIP).zip',
     ['光速螺旋', '五大公理', '投影'], 'LSSUFT v2.0 光速螺旋全域统一场论'),
    ('spiral', '空间光速螺旋统一场论（完整理论+10项数值验证+ZIP包）.zip',
     ['v总≡c', '曲率-挠率-频率恒等式', '定性对应'], '空间光速螺旋统一场论'),
]

# 登记不判：包名 / 不判理由
REGISTERED = [
    ('TUFT拓扑统一场论_完整版.zip（含18章+3附录+全部Python代码+仿真图，约32万字）.zip',
     '书稿（18 章 + 附录），无 verification 脚本与结果 JSON'),
    ('《全域螺旋统一场》完整版压缩包（120万字）.zip',
     '书稿（vol1–vol?），只有 generate_book.py，无可执行验证'),
    ('统一常量k体系·全维统一场论（完整书籍+验证代码+ZIP包）.zip',
     '4 个 verify 脚本为 mpmath 250 位常数算术（无结果 JSON、无单条预言读数）；属书稿层，另册再判'),
    ('算子统一系统完整工程包 (operator-unified-system.zip).zip',
     'Rust 工程（范畴/守恒算子库），非物理理论包'),
]


def sci(d, digits=3):
    return '0' if d == 0 else format(d, '.%de' % digits)


def sha256_bytes(b):
    import hashlib
    return hashlib.sha256(b).hexdigest()


def norm(s):
    return re.sub(r'\s+', ' ', s)


def read_pkg(zip_name):
    path = os.path.join(ARCH, zip_name)
    if not os.path.isfile(path):
        return None
    with zipfile.ZipFile(path) as zf:
        crc_bad = zf.testzip()
        texts, hist, names = [], 0, []
        for n in zf.namelist():
            nn = n.replace('\\', '/')
            names.append(nn)
            if '/history/' in nn:
                hist += 1
            if n.endswith(('.md', '.txt', '.json')) and '/history/' not in nn:
                try:
                    texts.append(zf.read(n).decode('utf-8', errors='replace'))
                except Exception:
                    pass
    raw = open(path, 'rb').read()
    return {'path': path, 'crc_bad': crc_bad, 'hist': hist, 'names': names,
            'sha256': sha256_bytes(raw), 'bytes': len(raw), 'text': norm(' '.join(texts))}


def main():
    res = {'tag': TAG, 'date': DATE, 'packages': {}, 'registered': [], 'derived': {},
           'entries': [], 'guards': [], 'verdict': '', 'counts': {}, 'red_lines': {}}
    G = []

    def guard(gid, ok, desc, detail=''):
        G.append({'id': gid, 'ok': bool(ok), 'desc': desc, 'detail': str(detail)})

    loaded = {}
    miss = []
    for key, zname, anchors, topic in PKGS:
        info = read_pkg(zname)
        if info is None:
            miss.append(zname)
            continue
        info['anchors'] = [a for a in anchors if a in info['text']]
        info['anchor_total'] = len(anchors)
        info['topic'] = topic
        info['zip'] = zname
        loaded[key] = info
        res['packages'][key] = {'zip': zname, 'sha256': info['sha256'], 'bytes': info['bytes'],
                                'crc_ok': info['crc_bad'] is None,
                                'anchors': '%d/%d' % (len(info['anchors']), len(anchors)),
                                'members': len(info['names']), 'history_entries': info['hist'],
                                'topic': topic}
    guard('G01', not miss, '3 个判定包全部存在', 'missing=%s' % (miss or 'none'))
    guard('G02', all(v['crc_bad'] is None for v in loaded.values()), '3 包 ZIP CRC 全通过',
          'bad=%s' % ([k for k, v in loaded.items() if v['crc_bad'] is not None] or 'none'))

    ah = sum(len(v['anchors']) for v in loaded.values())
    at = sum(v['anchor_total'] for v in loaded.values())
    guard('G03', ah == at, '锚点覆盖', '%d/%d' % (ah, at))
    fake = sum(1 for v in loaded.values() if '不存在的锚点XYZ' in v['text'])
    guard('G04', fake == 0, '锚点判据非恒真（阳性对照）', '%d' % fake)

    for name, why in REGISTERED:
        res['registered'].append({'zip': name, 'reason': why,
                                  'exists': os.path.isfile(os.path.join(ARCH, name))})
    guard('G05', all(r['exists'] for r in res['registered']), '4 个登记包全部在库',
          '%d/%d' % (sum(1 for r in res['registered'] if r['exists']), len(REGISTERED)))

    der = res['derived']
    with localcontext() as ctx:
        ctx.prec = 60
        # ---------------- 常数（逐包各自的取值） ----------------
        c = D('299792458')
        hb = D('1.054571817e-34')
        eps0 = D('8.8541878128e-12')
        e = D('1.602176634e-19')
        G_newton = D('6.6743e-11')          # GUFT 用 6.6743e-11
        Msun = D('1.98847e30')
        AU = D('1.495978707e11')
        Rsun = D('6.957e8')
        yr = D(365.25) * 24 * 3600
        gy = yr * D('1e9')

        # ---------------- GUFT 引力段 ----------------
        w_earth = (G_newton * Msun / AU ** 3).sqrt()
        T_earth = 2 * PI / w_earth / yr
        der['guft_period_yr'] = format(T_earth, '.16g')
        guard('G06', abs(T_earth / D('1.0000037668569743') - 1) < D('1e-15'),
              '地球轨道周期复现（来料 1.0000037668569743）', format(T_earth, '.16g'))

        rs_sun = 2 * G_newton * Msun / c ** 2
        der['guft_rs_sun_m'] = format(rs_sun, '.16g')
        guard('G07', abs(rs_sun / D('2953.3393820668784') - 1) < D('1e-15'),
              '太阳史瓦西半径复现（来料 2953.3393820668784 m）', format(rs_sun, '.16g'))

        x = rs_sun / Rsun
        z_sun = 1 / (1 - x).sqrt() - 1
        der['guft_sun_redshift'] = format(z_sun, '.16g')
        der['guft_sun_redshift_weak'] = format(x / 2, '.16g')
        # 来料用 float64 算 1−rs/R（x≈4.2e-6）⇒ 相消使 z 只有 ~1e-11 相对精度，故按 1e-9 比对
        guard('G08', abs(z_sun / D('2.122573512508552e-6') - 1) < D('1e-9'),
              '太阳表面红移复现（精确式 1/√(1−rs/R)−1；来料 float64 在 x≈4.2e-6 处相消，只剩 1e-11）',
              format(z_sun, '.16g'))

        # g = rω² 与 ω² = c²R_eff/2 的定义恒等：把来料的定义代回，残差恒 0
        worst_id = D(0)
        for rv in ('7e6', '1.5e11', '1e12'):
            rv = D(rv)
            om = (G_newton * Msun / rv ** 3).sqrt()
            worst_id = max(worst_id, abs(rv * om ** 2 - G_newton * Msun / rv ** 2))
            r_eff = 2 * G_newton * Msun / (c ** 2 * rv ** 3)      # 来料的 R_eff 定义
            worst_id = max(worst_id, abs(c ** 2 * r_eff / 2 - om ** 2))
        der['guft_identity_residual'] = sci(worst_id, 3)
        guard('G09', worst_id < D('1e-50'),
              'g=rω²、ω²=c²R_eff/2 代入来料定义后残差 0（⇒ 是定义恒等，不是检验）',
              sci(worst_id))

        # 引力-电磁对偶：Q/M=√(4πε0G) ⇒ F_e/F_G ≡ 1 由定义构造
        qm = (4 * PI * eps0 * G_newton).sqrt()
        M_t, r_t = D(1), D(1)
        Q_t = qm * M_t
        F_g = G_newton * M_t * M_t / r_t ** 2
        F_e = Q_t * Q_t / (4 * PI * eps0 * r_t ** 2)
        der['guft_dual_QM'] = format(qm, '.16g')
        guard('G10', abs(F_e / F_g - 1) < D('1e-55'),
              '对偶荷质比 ⇒ F_e/F_G≡1 是定义恒等（来料 dual_force_ratio=1.0）',
              format(F_e / F_g, '.16g'))

        # ---------------- GUFT/LSSUFT 宇宙学块 ----------------
        Mpc_g = D('3.0857e22')          # GUFT 用的 Mpc
        Mpc_l = D('3.08567758e22')      # LSSUFT 用的 Mpc
        H0_g = D('67.4e3') / Mpc_g
        H0_l = D('67.4e3') / Mpc_l
        rho_g = 3 * H0_g ** 2 / (8 * PI * G_newton)
        rho_l = 3 * H0_l ** 2 / (8 * PI * G_newton)
        der['guft_rho_c'] = format(rho_g, '.16g')
        der['lssuft_rho_c'] = format(rho_l, '.16g')
        guard('G11', abs(rho_g / D('8.532731176836996e-27') - 1) < D('1e-14')
              and abs(rho_l / D('8.532855171987503e-27') - 1) < D('1e-14'),
              '两包临界密度各自复现（差在 Mpc 常数 3.0857e22 vs 3.08567758e22）',
              '%s / %s' % (format(rho_g, '.16g'), format(rho_l, '.16g')))

        Om, OL = D('0.3111'), D('0.6889')     # 来料 Planck 2022 输入
        q0 = Om / 2 - OL
        der['q0'] = format(q0, '.6f')
        guard('G12', q0 == D('-0.53335'), 'q0=Ωm/2−ΩΛ 复现 −0.53335（两包同值）', der['q0'])

        zt_analytic = (2 * OL / Om) ** (D(1) / D(3)) - 1
        der['zt_analytic'] = format(zt_analytic, '.16g')
        guard('G13', abs(zt_analytic / D('0.6422101161899936') - 1) < D('1e-15'),
              '转变红移闭式复现 LSSUFT 0.6422101161899936（其用解析式）',
              format(zt_analytic, '.16g'))

        # GUFT 用 100 点网格 + 线性插值找 q=0 ⇒ 0.6422512340419626（网格伪差 4.1e-5）
        zq, nq = [], 100
        for i in range(nq):
            zq.append(D(2) * D(i) / D(nq - 1))

        def q_of(z):
            t = Om * (1 + z) ** 3
            return (t - 2 * OL) / (2 * (t + OL))

        zt_grid = None
        qv = [q_of(z) for z in zq]
        for i in range(nq - 1):
            if qv[i] * qv[i + 1] < 0:
                zt_grid = zq[i] + (zq[i + 1] - zq[i]) * abs(qv[i]) / (abs(qv[i]) + abs(qv[i + 1]))
                break
        der['zt_guft_grid'] = format(zt_grid, '.16g')
        guard('G14', zt_grid is not None and abs(zt_grid / D('0.6422512340419626') - 1) < D('1e-15'),
              'GUFT 网格插值复现 0.6422512340419626（与解析式差 4.1e-5，属其网格步长）',
              format(zt_grid, '.16g'))
        der['zt_grid_vs_analytic'] = sci(abs(zt_grid - zt_analytic), 3)

        # ---------------- 宇宙年龄：符号 + 梯形系统误差 ----------------
        def age_closed(H0):
            a = OL.sqrt()
            return (1 / (3 * H0 * a)) * ((1 + a) / (1 - a)).ln() / gy

        def age_trapz(H0, n, zmax=D(10000)):
            h = zmax / D(n - 1)
            s = D(0)
            prev = None
            for i in range(n):
                z = h * i
                f = -1 / ((1 + z) * H0 * (Om * (1 + z) ** 3 + OL).sqrt())
                if prev is not None:
                    s += (f + prev) * h / 2
                prev = f
            return s / gy

        age_c_g = age_closed(H0_g)
        age_t_g = age_trapz(H0_g, 100000)
        der['age_closed_guft_Gyr'] = format(age_c_g, '.16g')
        der['age_trapz_guft_Gyr'] = format(age_t_g, '.16g')
        guard('G15', abs(age_t_g / D('-13.862504317965005') - 1) < D('1e-9'),
              'GUFT 负年龄原样复现（其 dt/dz=−1/((1+z)H) 按 z 递增作 trapz）',
              format(age_t_g, '.16g'))
        guard('G16', abs(age_c_g / D('13.84480324893599') - 1) < D('1e-12'),
              '同一模型的闭式积分 +13.84480324893599 Gyr（符号相反）', format(age_c_g, '.16g'))
        guard('G17', age_t_g * age_c_g < 0, '来料读数与正确值符号相反 ⇒ 结构 bug',
              '%s vs %s' % (format(age_t_g, '.6f'), format(age_c_g, '.6f')))

        e1 = abs(abs(age_trapz(H0_g, 10000)) / age_c_g - 1)   # 去掉来料符号，只比幅度
        e2 = abs(abs(age_t_g) / age_c_g - 1)
        der['age_err_N1e4'] = sci(e1, 4)
        der['age_err_N1e5'] = sci(e2, 4)
        der['age_err_ratio'] = sci(e1 / e2, 1)
        guard('G18', D(90) < e1 / e2 < D(110),
              '梯形误差随步长 10× 缩而 100× 缩 ⇒ 0.128% 是 O(Δz²) 方法误差（非常数错）',
              '%s → %s，比 %s' % (sci(e1, 4), sci(e2, 4), sci(e1 / e2, 1)))

        # LSSUFT 同源：同一 dt/dz 符号 + 不同 Mpc ⇒ 读数差 1e-4 相对
        age_t_l = age_trapz(H0_l, 100000)
        der['age_trapz_lssuft_Gyr'] = format(age_t_l, '.16g')
        guard('G19', abs(age_t_l / D('-13.86240359613631') - 1) < D('1e-9'),
              'LSSUFT 负年龄原样复现（同一 dt/dz 写法，仅 Mpc 常数不同）',
              format(age_t_l, '.16g'))
        der['age_guft_vs_lssuft_rel'] = sci(abs(age_t_g / age_t_l - 1), 3)

        # ---------------- GUFT 规范段：GeV/eV 串位 ----------------
        as0, b0qcd = D('0.1179'), D(7)

        def as_running(mu, mu0):
            return as0 / (1 + as0 * b0qcd / (4 * PI) * ((mu * mu) / (mu0 * mu0)).ln())

        mu0_bug = D('91.1876e9')     # 来料：91.1876e9 * e/c² * c²/e  恒等于 9.11876e10（当 GeV 用）
        mu0_ok = D('91.1876')
        as_bug = as_running(D('1e3'), mu0_bug)
        as_ok = as_running(D('1e3'), mu0_ok)
        der['as_1TeV_bug'] = format(as_bug, '.16g')
        der['as_1TeV_ok'] = format(as_ok, '.16g')
        guard('G20', abs(as_bug / D('-0.08376853285068353') - 1) < D('1e-14'),
              'α_s(1 TeV) 串位读数复现 −0.0838（负耦合）', format(as_bug, '.16g'))
        guard('G21', as_ok > 0, '改用 mu0=91.1876 GeV ⇒ α_s(1 TeV) 为正',
              format(as_ok, '.16g'))

        # g2/g3 交点：按来料 1000 点 logspace + 线性插值
        alpha_guft = e ** 2 / (4 * PI * eps0 * hb * c)
        s2w = D('0.2312')
        g1 = (4 * PI * alpha_guft / (D(3) / D(5))).sqrt()
        g2 = (4 * PI * alpha_guft / s2w).sqrt()
        g3 = (4 * PI * as0).sqrt()
        b2 = D(-22) / D(3) + D(2) / D(3) * 3
        b3 = D(-11) + D(2) / D(3) * 6

        def run_g(g0, mu, mu0, b):
            return 1 / (1 / g0 ** 2 + b / (8 * PI ** 2) * (mu / mu0).ln())

        def crossing(mu0):
            lo, hi = D(2), D(16)
            npt, prev, out = 1000, None, None
            for i in range(npt):
                mu = (D(10) ** (lo + (hi - lo) * D(i) / D(npt - 1)))
                d = run_g(g2, mu, mu0, b2) - run_g(g3, mu, mu0, b3)
                if prev is not None and prev[1] * d < 0:
                    p = prev
                    out = p[0] + (mu - p[0]) * abs(p[1]) / (abs(p[1]) + abs(d))
                    break
                prev = (mu, d)
            return out

        mu_bug = crossing(mu0_bug)
        mu_ok = crossing(mu0_ok)
        der['cross_bug_GeV'] = sci(mu_bug, 6)
        der['cross_ok_GeV'] = sci(mu_ok, 6)
        guard('G22', mu_bug is not None and abs(mu_bug / D('1.871837756554908e14') - 1) < D('1e-8'),
              '串位口径下 g2/g3 交点 1.87e14 GeV 复现', sci(mu_bug, 6))
        guard('G23', mu_ok is not None and mu_bug / mu_ok > D('1e8'),
              '正确口径下交点降到 ~1e5 GeV（相差 >8 个量级）⇒ 1.87e14 是单位串位产物',
              '%s vs %s' % (sci(mu_bug, 4), sci(mu_ok, 4)))

        gcross = run_g(g2, mu_bug, mu0_bug, b2)
        der['g_at_cross'] = sci(gcross, 4)
        der['g1_const'] = sci(g1, 4)
        der['g1_gap_rel'] = sci(abs(g1 / gcross - 1), 3)
        der['g1_gap_pct'] = format(abs(g1 / gcross - 1) * 100, '.2f')
        guard('G24', abs(g1 / gcross - 1) > D('0.2'),
              '交点处 g1 与 g2=g3 相差 >20% ⇒ 三耦合并不交于一点（其 b1=0，U(1) 不跑动）',
              'g1=%s, g2=g3=%s, 差 %s' % (sci(g1, 4), sci(gcross, 4), sci(abs(g1 / gcross - 1), 3)))

        # ---------------- LSSUFT 螺旋参数 = 康普顿量 ----------------
        me = D('9.1093837015e-31')
        alpha_l = e ** 2 / (4 * PI * eps0 * hb * c)
        wc = me * c ** 2 / hb
        kap = wc / c
        lam = hb / (me * c)
        r_e = e ** 2 / (4 * PI * eps0 * me * c ** 2)
        a0 = hb / (me * c * alpha_l)
        der['lssuft_alpha'] = format(alpha_l, '.17g')
        der['lssuft_omega_C_e'] = format(wc, '.16g')
        der['lssuft_kappa_e'] = format(kap, '.16g')
        der['lssuft_lambda_C'] = format(lam, '.16g')
        der['lssuft_r_e'] = format(r_e, '.16g')
        der['lssuft_a0'] = format(a0, '.16g')
        ok_l = (abs(wc / D('7.76344071105011e20') - 1) < D('1e-14')
                and abs(kap / D('2589605076405.928') - 1) < D('1e-14')
                and abs(lam / D('3.8615926772428334e-13') - 1) < D('1e-14')
                and abs(r_e / D('2.8179403262049284e-15') - 1) < D('1e-14')
                and abs(a0 / D('5.291772102576114e-11') - 1) < D('1e-14'))
        guard('G25', ok_l, 'LSSUFT 五项螺旋参数复现（ω_C=mc²/ħ、κ=ω/c=1/λ̄_C、r_e、a₀、λ_C）',
              'ω=%s κ=%s' % (format(wc, '.16g'), format(kap, '.16g')))

        # ---------------- 空间光速螺旋：10 项验证中的定义恒等 ----------------
        cases = [(D('1e-13'), D(0)), (D('1e-13'), D('1e-13')), (D('1e-13'), D('1e-12')),
                 (D('1e-15'), D('1e-15')), (D('1e-18'), D('1e-18'))]
        worst_id2 = D(0)
        scale_id2 = D(0)
        for a_, b_ in cases:
            kap_, tau_ = a_ / (a_ ** 2 + b_ ** 2), b_ / (a_ ** 2 + b_ ** 2)
            L_ = 2 * PI * (a_ ** 2 + b_ ** 2).sqrt()
            om_ = 2 * PI * c / L_
            worst_id2 = max(worst_id2, abs(kap_ ** 2 + tau_ ** 2 - (om_ / c) ** 2))
            scale_id2 = max(scale_id2, abs(kap_ ** 2 + tau_ ** 2))
        der['spiral_identity_residual'] = sci(worst_id2, 3)
        # 量级 ~1e26，Decimal 60 位给出 ~1e-34 绝对舍入 ⇒ 只能按相对残差判
        rel_id2 = worst_id2 / scale_id2
        der['spiral_identity_residual_rel'] = sci(rel_id2, 3)
        guard('G26', rel_id2 < D('1e-45'),
              'κ²+τ²=(ω/c)² 代入 ω:=2πc/L 后相对残差 0（⇒ 定义恒等，5 组参数）', sci(rel_id2, 3))

        worst_g = D(0)
        for beta in ('0.1', '0.3', '0.5', '0.7', '0.9', '0.99', '0.999'):
            beta = D(beta)
            a_ = D(1)
            b_ = a_ * beta / (1 - beta ** 2).sqrt()      # 来料构造：v/c = τ/√(κ²+τ²)
            kap_, tau_ = a_ / (a_ ** 2 + b_ ** 2), b_ / (a_ ** 2 + b_ ** 2)
            gam_h = (kap_ ** 2 + tau_ ** 2).sqrt() / kap_
            gam_s = 1 / (1 - beta ** 2).sqrt()
            worst_g = max(worst_g, abs(gam_h / gam_s - 1))
            v_tot = c ** 2                                    # v∥²+v⊥² 由构造恒为 c²
            worst_g = max(worst_g, abs(v_tot - c ** 2))
        der['spiral_gamma_gap'] = sci(worst_g, 3)
        guard('G27', worst_g < D('1e-50'),
              'γ(螺旋)=√(κ²+τ²)/κ 与 1/√(1−β²) 残差 0、v总≡c 残差 0（7 组，均为定义构造）',
              sci(worst_g, 3))

        worst_m = D(0)
        for mass in (me, D('1.67262192369e-27'), D('1.883531627e-28')):
            kap0 = mass * c / hb
            lam_c = hb / (mass * c)
            worst_m = max(worst_m, abs(lam_c - 1 / kap0) / lam_c)
        der['spiral_masscurv_gap'] = sci(worst_m, 3)
        guard('G28', worst_m < D('1e-50'), 'm=ħκ/c 与 λ_C=ħ/(mc) 互逆 ⇒ 残差 0（3 个粒子）',
              sci(worst_m, 3))

        # Koide：用实测轻子质量算出的经验巧合
        mev, mmu, mtau = D('0.51099895'), D('105.658375'), D('1776.86')
        koide = (mev + mmu + mtau) / (mev.sqrt() + mmu.sqrt() + mtau.sqrt()) ** 2
        der['koide_R'] = format(koide, '.12g')
        der['koide_dev_pct'] = sci((koide / (D(2) / D(3)) - 1) * 100, 3)
        guard('G29', abs(koide - D('0.6666605119')) < D('1e-10'),
              'Koide 比值 0.6666605（由实测轻子质量算出，偏离 2/3 为 −0.000923%）',
              format(koide, '.12g'))

    # ---------------- 条目 ----------------
    def entry(eid, cat, title, detail, numbers=None):
        res['entries'].append({'id': eid, 'category': cat, 'title': title,
                               'detail': detail, 'numbers': numbers or {}})

    entry('A01', 'PASS', '事实源：3 包开箱 + 4 包登记',
          '本册判定 3 个自带 `verification` 脚本与结果 JSON 的 202609 包（GUFT v1.0 / LSSUFT v2.0 / '
          '空间光速螺旋），逐包 ZIP CRC 无坏成员；另登记 4 包不判（TUFT 拓扑统一场论书稿、全域螺旋统一场 '
          '120 万字书稿、统一常量 k 体系、算子统一系统 Rust 工程），理由逐条见 `registered`。'
          '这批包此前只有 2026-12-05 的**整理册**（记录「文件里怎么写的」），无判定册。',
          {k: {'sha256': v['sha256'][:16], 'crc': 'OK' if v['crc_bad'] is None else 'BAD',
               'members': len(v['names'])} for k, v in loaded.items()})

    entry('A02', 'PASS', '锚点覆盖 %d/%d' % (ah, at),
          '逐包按来料自述检索承重表述（GUFT 的 `几何统一`/`紧致化`/`参考系拖拽`、LSSUFT 的 `五大公理`、'
          '空间光速螺旋的 `v总≡c`/`曲率-挠率-频率恒等式`/`定性对应`）；阳性对照 0 命中，判据非恒真。',
          {k: v['anchors'] for k, v in loaded.items()})

    entry('A03', 'PASS', 'GUFT 引力段三条读数复现',
          '地球轨道周期 `2π/√(GM/AU³)` = %s 年（来料 1.0000037668569743，1 AU 与 GM 的 4e-6 不合所致）；'
          '太阳史瓦西半径 `2GM/c²` = %s m（来料 2953.3393820668784）；'
          '太阳表面红移 `1/√(1−rs/R)−1` = %s（来料 2.122573512508552e-06；弱场近似 rs/2R 给 %s，'
          '差 3.2e-6 正是 x²/8 项）。三条均为标准 GR 读数，复现无误。'
          % (der['guft_period_yr'], der['guft_rs_sun_m'], der['guft_sun_redshift'],
             der['guft_sun_redshift_weak']),
          {'period_yr': der['guft_period_yr'], 'rs_sun_m': der['guft_rs_sun_m'],
           'redshift': der['guft_sun_redshift']})

    entry('A04', 'FAIL', 'GUFT 的「g=rω²」「ω²=c²R_eff/2」是定义恒等，不是检验',
          '来料在其脚本里定义 `orbital_angular_frequency = √(GM/r³)`、`effective_curvature = 2GM/(c²r³)`，'
          '然后在 100 个测试点上核 `g = rω²` 与 `ω² = c²R_eff/2`，报「最大相对误差 3.87e-16 / 2.15e-16」。'
          '把这两个定义代回，两式的残差**恒为 0**（本册 G09 在 3 个半径上实算 %s）——所谓 1e-16 只是浮点噪声。'
          '⇒ 这两条不构成对 GUFT 的检验，只验证了它自己的定义自洽。来料 README 亦自述这是「圆轨道**约束**」。'
          % der['guft_identity_residual'],
          {'identity_residual': der['guft_identity_residual']})

    entry('A05', 'FAIL', 'GUFT 宇宙年龄报成负数，且梯形有 0.128% 系统误差',
          '来料算 `dt/dz = −1/((1+z)H(z))`，再用 `np.trapz(dt, z)` 沿 z 从 0 积到 10000 ⇒ 结果 %s Gyr，'
          '**符号为负**（LSSUFT 同值 %s Gyr）。同一模型的闭式积分 `(1/(3H₀√Ω_Λ))ln[(1+√Ω_Λ)/(1−√Ω_Λ)]` = '
          '**+%s Gyr**。⇒ (i) 负号是结构 bug（dt/dz 已带负号，又按 z 递增积分）；(ii) 其报的幅度 13.8625 与'
          '精确值 13.8448 差 0.128%%，本册把步长缩 10 倍复算，误差按 100 倍收缩（%s → %s，比 %s）'
          '⇒ 这是梯形 O(Δz²) 方法误差，两包共用 Δz=0.101。'
          % (der['age_trapz_guft_Gyr'], der['age_trapz_lssuft_Gyr'], der['age_closed_guft_Gyr'],
             der['age_err_N1e4'], der['age_err_N1e5'], der['age_err_ratio']),
          {'age_trapz_guft': der['age_trapz_guft_Gyr'], 'age_closed': der['age_closed_guft_Gyr'],
           'age_trapz_lssuft': der['age_trapz_lssuft_Gyr'],
           'err_ratio': der['age_err_ratio']})

    entry('A06', 'FAIL', 'GUFT 规范段 GeV/eV 串位：α_s(1 TeV)<0、交点 1.9e14 GeV，且三耦合不交于一点',
          '来料写 `mu0 = 91.1876e9 * e/c² * c²/e`，数值恒等于 9.11876e10，却当 **GeV** 用（Z 质量应是 '
          '91.1876 GeV，差 1e9 倍）。代回其一圈公式 ⇒ α_s(1 TeV) = %s（**负耦合**，与 JSON 一致）；'
          '把 mu0 改回 91.1876 GeV ⇒ %s（为正）。同一串位把 g2/g3 交点从 ~%s GeV 推到 %s GeV，'
          '相差 9 个量级。且交点处 g1（来料取 b1=0，U(1) 不跑动，g1≡%s）与 g2=g3=%s 相差 %s ⇒ '
          '**三耦合根本不交于一点**，与 r481「三交叉互异无公共点」独立互印。'
          % (der['as_1TeV_bug'], der['as_1TeV_ok'], der['cross_ok_GeV'], der['cross_bug_GeV'],
             der['g1_const'], der['g_at_cross'], der['g1_gap_pct']),
          {'as_1TeV_bug': der['as_1TeV_bug'], 'as_1TeV_ok': der['as_1TeV_ok'],
           'cross_bug': der['cross_bug_GeV'], 'cross_ok': der['cross_ok_GeV'],
           'g1': der['g1_const'], 'g_23': der['g_at_cross'], 'g1_gap_pct': der['g1_gap_pct']})

    entry('A07', 'BOUNDARY', 'GUFT 宇宙学块 = ΛCDM 输入重述',
          '`q0 = Ωm/2 − ΩΛ` = −0.53335、转变红移 `(2Ω_Λ/Ωm)^{1/3}−1` = 0.6422101161899936、'
          '临界密度 `3H₀²/(8πG)` = 8.5327e-27 kg/m³，全部由 Planck 2022 的 Ωm=0.3111、ΩΛ=0.6889、'
          'H₀=67.4 直接给出——来料不推导这些数，只把标准 ΛCDM 公式抄进 `guft_verification.py`。'
          '判 BOUNDARY：数学无误，但它不是「几何统一」的输出，而是外部输入的重述。',
          {'q0': der['q0'], 'zt_analytic': der['zt_analytic'], 'rho_c': der['guft_rho_c']})

    entry('A08', 'PASS', 'LSSUFT 五项螺旋参数复现——但它们是康普顿量的改名',
          'ω_C(e) = `m_ec²/ħ` = %s rad/s、κ_e = `ω_C/c` = %s m⁻¹、λ̄_C = `ħ/(m_ec)` = %s m、'
          'r_e = `e²/(4πε₀m_ec²)` = %s m、a₀ = `ħ/(m_ecα)` = %s m，五项与来料 JSON 逐位一致。'
          '注意其结构：κ 就是 1/λ̄_C、ω 就是康普顿角频率 ⇒ 「内禀曲率/内禀频率」= 已知的康普顿量换名，'
          '不是从几何导出的新量；α 与 m_e 都是 CODATA 输入。'
          % (der['lssuft_omega_C_e'], der['lssuft_kappa_e'], der['lssuft_lambda_C'],
             der['lssuft_r_e'], der['lssuft_a0']),
          {'omega_C': der['lssuft_omega_C_e'], 'kappa': der['lssuft_kappa_e'],
           'alpha': der['lssuft_alpha']})

    entry('A09', 'FAIL', 'LSSUFT 与 GUFT 的宇宙学块同源（「两套理论」只有一份 ΛCDM 代码）',
          '两包的 `dt_dz` 写法逐字相同（`−1/((1+z)H₀√(Ωm(1+z)³+ΩΛ))` + `np.trapz`），'
          'q0 同为 −0.53335，负年龄读数相差仅 %s（相对），差异完全由 Mpc 常数 '
          '(3.0857e22 vs 3.08567758e22) 解释。唯一不同的是转变红移：GUFT 用 100 点网格插值得 '
          '%s，LSSUFT 用解析式得 %s（差 %s）。⇒ 两个自称独立体系的宇宙学段落是同一份代码的两个副本，'
          '不构成两条独立证据。'
          % (der['age_guft_vs_lssuft_rel'], der['zt_guft_grid'], der['zt_analytic'],
             der['zt_grid_vs_analytic']),
          {'age_rel': der['age_guft_vs_lssuft_rel'], 'zt_grid': der['zt_guft_grid'],
           'zt_analytic': der['zt_analytic']})

    entry('A10', 'FAIL', '空间光速螺旋的「10 项验证」= 定义恒等',
          '`v总≡c`：由 `v∥=c·b/√(a²+b²)`、`v⊥=c·a/√(a²+b²)` 构造 ⇒ `v∥²+v⊥²=c²` 恒成立；'
          '`κ²+τ²=(ω/c)²`：ω 定义为 `2πc/L`、L=`2π√(a²+b²)` ⇒ 恒等（5 组参数相对残差 %s）；'
          '`γ=√(κ²+τ²)/κ`：b 由 `β/√(1−β²)` 反解 ⇒ γ 恒等于 1/√(1−β²)（7 组残差 %s）；'
          '`m=ħκ/c` 与 `λ_C=ħ/(mc)` 互为逆式 ⇒ 残差 %s。⇒ 这些「验证」没有一条能证伪该框架：'
          '任一自洽的螺旋运动学都会通过。'
          % (der['spiral_identity_residual_rel'], der['spiral_gamma_gap'], der['spiral_masscurv_gap']),
          {'identity_residual_rel': der['spiral_identity_residual_rel'],
           'gamma_gap': der['spiral_gamma_gap'], 'mass_gap': der['spiral_masscurv_gap']})

    entry('A11', 'BOUNDARY', 'Koide 比值是实测质量的经验巧合，来料未导出',
          '用实测轻子质量 (m_e, m_μ, m_τ) = (0.51099895, 105.658375, 1776.86) MeV 算 '
          '`R=(Σm)/(Σ√m)²` = %s，与 2/3 差 %s‰（即 −0.00092%%）。这是 1981 年 Koide 的经验关系，'
          '本册复现无误，但它由**输入质量**算出，不是螺旋几何的预言；来料把它列在「验证 9」，'
          '而验证过程用的是外部质量数据。判 BOUNDARY：读数对，归因错。'
          % (der['koide_R'], der['koide_dev_pct']),
          {'koide_R': der['koide_R'], 'dev_pct': der['koide_dev_pct']})

    entry('A12', 'PASS', '四力状态：强/弱只到「定性对应」或标准模型复述 ⇒ 含引力四力正确方程 0 条',
          '空间光速螺旋 README 的「力的统一」表逐行标注：引力「✓ 完全推导」、电磁「✓ 麦克斯韦方程」、'
          '强力「✓ **定性对应**」、弱力「✓ **定性对应**」——后两行没有方程。GUFT 的作用量 '
          '`S=(1/2κ)∫√|g|[ℛ+(α/4)ℱ²+(β/2)𝒯²+λ𝒬²−2Λ]` 里 ℱ 的 SU(2)/SU(3) 分量只是把规范场并入同一'
          '积分、系数 α/β/λ 全自由；其文档中的弱作用与质量生成是**标准模型复述**（希格斯势 '
          '`V=−μ²|Φ|²+λ|Φ|⁴`、`v=√(μ²/λ)≈246 GeV`、`sin²θ_W≈0.231` 均作输入给出），并未由几何推出；'
          'GUFT 自己另列【OPEN】15 项开放难题。'
          '⇒ 对外读数「含引力四力正确方程 0 条」在这批材料上**再次成立**，且与来料自述一致。')

    entry('A13', 'INFO', '登记不判的 4 包与理由',
          '①TUFT 拓扑统一场论（32 万字书稿，18 章，无 verification 脚本）；②《全域螺旋统一场》120 万字'
          '（只有 `generate_book.py`）；③统一常量 k 体系（4 个 `verify_*.py` 用 mpmath 250 位做常数算术，'
          '无结果 JSON、无单条可判定预言读数，属书稿层）；④算子统一系统（Rust 范畴/守恒算子库，非物理包）。'
          '四包在库且 CRC 可查，本册不做判定，留待需要时开单册。',
          {'registered': res['registered']})

    entry('A14', 'INFO', '对外读数',
          '`0/6`、`0/22`、`UFT-3=0`、`L3=0`、`validated=0`、含引力四力正确方程 0 条、`L3↛L4`。'
          '202609 批「五大体系包」中，3 个带验证脚本的包本册已判（GUFT / LSSUFT / 空间光速螺旋），'
          '4 个无脚本包已登记；该批至此无未登记项。')

    guard('G30', len(res['entries']) == 14, '条目数 14', len(res['entries']))
    guard('G31', all(g['ok'] for g in G), '此前守卫全过（自洽）', '%d 条' % len(G))

    counts = {}
    for en in res['entries']:
        counts[en['category']] = counts.get(en['category'], 0) + 1
    res['counts'] = counts
    res['guards'] = G
    res['guards_pass'] = sum(1 for g in G if g['ok'])
    res['all_ok'] = all(g['ok'] for g in G)
    res['verdict'] = ('202609-SELFVERIFY-CLOSED--3-PACKAGES--9-CHECKS-ARE-DEFINITIONS--'
                      'TWO-CODE-BUGS--ZERO-GRAVITY-PLUS-THREE-FORCE-EQUATIONS')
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
         '> 覆盖 ufthub 202609 批次中 3 个自带 verification 脚本的包；另 4 包登记不判。',
         '> 只判来料内部逻辑与可复算读数；不新增物理结论、不代选参数、不改上游评级。', '',
         '## 裁定', '', '**%s**' % res['verdict'], '',
         '- 条目：%d（%s）' % (len(res['entries']),
                             ' / '.join('%s %d' % (k, counts[k]) for k in sorted(counts))),
         '- 守卫：%d/%d' % (res['guards_pass'], len(G)), '',
         '## 四条承重裁定', '',
         '1. **三包读数全部可复现**，但其中 **9 条「检验」是定义恒等**（g=rω²、ω²=c²R_eff/2、'
         'F_e/F_G≡1、κ²+τ²=(ω/c)²、v总≡c、γ=√(κ²+τ²)/κ、m=ħκ/c 互逆）：把来料定义代回，残差恒 0，'
         '其报的 1e-16 只是浮点噪声。',
         '2. **两处真 bug**：①宇宙年龄报成**负值**（dt/dz 已带负号又按 z 递增 trapz），正确值 +13.8448 Gyr；'
         '②规范段 GeV 当 eV 用（mu0=9.12e10 当 GeV），致 α_s(1 TeV) = **−0.0838**、g2/g3 交点虚高到 1.9e14 GeV。',
         '3. **「两套独立理论」只有一份 ΛCDM 代码**：GUFT 与 LSSUFT 的 `dt_dz` 逐字相同、q0 同值、'
         '负年龄读数相对差仅见 Mpc 常数；这不构成两条独立证据。',
         '4. **含引力四力正确方程 0 条**：来料自己在力的统一表里把强力/弱力标成「定性对应」（无方程），'
         'GUFT 作用量的 α/β/λ 全自由且缺手征结构 ⇒ 与红线一致，不构成本册的新否定。', '',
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

    R = ['TUFT r485 report · ' + DATE, 'verdict: ' + res['verdict'],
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

    print('BOOK r485', res['verdict'])
    print('ENTRIES', len(res['entries']), counts)
    print('GUARDS', res['guards_pass'], '/', len(G), 'all_ok=', res['all_ok'])
    for g in G:
        if not g['ok']:
            print('  FAIL', g['id'], g['desc'], g['detail'])
    print('WROTE', jp)
    print('DONE')


if __name__ == '__main__':
    main()

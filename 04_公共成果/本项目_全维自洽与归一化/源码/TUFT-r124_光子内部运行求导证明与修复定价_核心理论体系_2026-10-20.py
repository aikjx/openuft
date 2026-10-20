# -*- coding: utf-8 -*-
"""r124 · 2026-10-20
光子内部运行：四条承重定理的求导证明 + 修复路径穷举定价 + 精算复算 + 核心理论体系固化

定位（与同主题册的互补分工，不重复裁定）：
  r116 命题侧 36 格穷举 + 传统比价 + 立场矩阵   （结论层）
  r117 相位不变性与内时钟门（七门 + 180 枚举）
  r118 电子环形光子模型 + OAM 避难所（退守路径攻破）
  r121 语料层 H0-H8（《光子的几何本源》文本机审）
  r122/r123 并行会话在写（修复版 v2 反噬审计 / 大统一退守路径总攻破）
  ===> r124 求导证明层：把 r116 的「数值结论」升级为「导数定理」，
       并对「要让它成立需要付出什么」做修复路径穷举定价，最后固化为核心理论体系。

纯标准库：decimal 60 位 + fractions 四元组量纲 (M,L,T,Q) + 解析导数 vs 中心差分对拍。
抗恒等复读纪律：残差必须停在差分截断极限（h 减半残差降约 4 倍），不能恒为 0。
"""
from decimal import Decimal as Dc, getcontext
from fractions import Fraction as Fr
import io, json, os, sys

getcontext().prec = 60

ROUND = 'r124'
TAG = '光子内部运行求导证明与修复定价_核心理论体系'
STAMP = '2026-10-20'
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTD = os.path.join(BASE, '数据')
os.makedirs(OUTD, exist_ok=True)

# ============================================================
# 0. 四元组量纲工具 (M, L, T, Q)——乘法=指数相加，取逆=取负
# ============================================================
def dmul(a, b):
    return tuple(a[i] + b[i] for i in range(4))


def ddiv(a, b):
    return tuple(a[i] - b[i] for i in range(4))


def dpow(a, n):
    return tuple(a[i] * n for i in range(4))


def dstr(a):
    names = ['M', 'L', 'T', 'Q']
    out = []
    for i in range(4):
        if a[i] == 0:
            continue
        out.append(names[i] + ('^' + str(a[i]) if a[i] != 1 else ''))
    return ' '.join(out) if out else '1'


def deq(a, b):
    return tuple(a) == tuple(b)


def dnum(x):
    if isinstance(x, Dc):
        return x
    return Dc(str(x))


# 基元量纲登记（守卫先校验这些，再用于对外判定）
REG = {
    'c':    (0, 1, -1, 0),
    'hbar': (1, 2, -1, 0),
    'e':    (0, 0, 0, 1),
    'm_e':  (1, 0, 0, 0),
    'eps0': (-1, -3, 4, 2),
    'kappa': (0, -1, 0, 0),
    'tau':  (0, -1, 0, 0),
    'omega': (0, 0, -1, 0),
    'lambda': (0, 1, 0, 0),
    'energy': (1, 2, -2, 0),
    'momentum': (1, 1, -1, 0),
}
T_INV = (0, 0, -1, 0)     # 频率量纲
DIMLESS = (0, 0, 0, 0)

# ============================================================
# 1. 常数（全部现算，不抄录）
# ============================================================
C = Dc('299792458')
HBAR = Dc('1.0545718176461563912634281E-34')
M_E = Dc('9.1093837139280834837939664E-31')
ALPHA = Dc('7.2973525643000000000000000E-3')
LAM = Dc('500E-9')                       # 500 nm 可见光
OMEGA = 2 * Dc('3.14159265358979323846264338327950288419716939937510582097494') * C / LAM
H_HEL = LAM / (2 * Dc('3.14159265358979323846264338327950288419716939937510582097494'))
LAM_C = HBAR / (M_E * C)
E_PHOTON = HBAR * OMEGA
P_PHOTON = HBAR * (2 * Dc('3.14159265358979323846264338327950288419716939937510582097494')) / LAM
PI = Dc('3.14159265358979323846264338327950288419716939937510582097494')

# ============================================================
# 2. 条目与守卫系统
# ============================================================
ENTRIES = []
GUARDS = []
GOK = [0]


def add(code, verdict, title, detail):
    ENTRIES.append({'code': code, 'verdict': verdict, 'title': title, 'detail': detail})


def P_(c, t, d):
    add(c, 'PASS', t, d)


def F_(c, t, d):
    add(c, 'FAIL', t, d)


def B_(c, t, d):
    add(c, 'BOUNDARY', t, d)


def I_(c, t, d):
    add(c, 'INFO', t, d)


def C_(c, t, d):
    add(c, 'CORRECTED', t, d)


def guard(name, ok, note):
    GUARDS.append({'name': name, 'ok': bool(ok), 'note': note})
    if ok:
        GOK[0] += 1


def fv(x):
    try:
        return format(x, '.25E')
    except Exception:
        return str(x)


def rel(a, b):
    a = dnum(a)
    b = dnum(b)
    if b == 0:
        return abs(a)
    return abs((a - b) / b)


# ============================================================
# 3. G0 段：量纲与常数自检守卫（量纲工具必须先过守卫再对外判定）
# ============================================================
guard('G0-1 dim_c_hbar', deq(dmul(REG['c'], REG['hbar']), (1, 3, -2, 0)),
      '[c*hbar] = M L^3 T^-2')
guard('G0-2 eps0_from_coulomb', deq(dmul(REG['eps0'], dpow(REG['lambda'], 2)), (-1, -1, 4, 2)),
      'eps0*r^2 = Q^2 T^2 / (M L)')
guard('G0-3 hbar_over_mc_is_length', deq(ddiv(REG['hbar'], dmul(REG['m_e'], REG['c'])), (0, 1, 0, 0)),
      '[hbar/(m c)] = L')
guard('G0-4 energy_dim', deq(REG['energy'], (1, 2, -2, 0)), '[E] = M L^2 T^-2')
guard('G0-5 omega_dim', deq(REG['omega'], T_INV), '[omega] = T^-1')
guard('G0-6 E_over_hbar_is_freq', deq(ddiv(REG['energy'], REG['hbar']), T_INV),
      '[E/hbar] = T^-1（内禀频率候选的量纲必要条件）')
guard('G0-7 lam_c_value', rel(LAM_C, Dc('3.8615926743404704177429030E-13')) < Dc('1e-20'),
      'lambda_C(e) 复算 ' + fv(LAM_C))
guard('G0-8 helix_H_pos', rel(2 * PI * H_HEL, LAM) < Dc('1e-50'),
      '2*pi*H = lambda 残差机器零')
guard('G0-9 alpha_lt_1', ALPHA < 1, 'alpha = ' + fv(ALPHA))

# ============================================================
# 4. 求导工具：解析导数 vs 中心差分对拍
#   纪律：残差必须随 h 减半降约 4 倍（O(h^2) 截断），不能恒为 0
# ============================================================
def cdiff(f, x, h):
    return (f(x + h) - f(x - h)) / (2 * h)


def diff_pair(f, df, x, h0):
    """返回 (解析值, 差分值@h0, 差分值@h0/2, 残差@h0, 残差@h0/2, 收敛比)"""
    a = df(x)
    r1 = rel(cdiff(f, x, h0), a)
    r2 = rel(cdiff(f, x, h0 / 2), a)
    ratio = (r1 / r2) if r2 != 0 else Dc(0)
    return a, cdiff(f, x, h0), cdiff(f, x, h0 / 2), r1, r2, ratio


def conv_ok(ratio, lo=Dc('3.5'), hi=Dc('4.5')):
    """二阶中心差分的收敛比应落在 4 附近；恒 0 残差（假恒等）会被 ratio 判掉"""
    return lo < ratio < hi


# ============================================================
# 5. T1 光速预算定理的求导证明
#    沿圆柱螺旋（螺距 2πH、半径 R）以切向速率 c 前进 ⇒
#    v_z(rho) = c / sqrt(1+rho^2)，rho = R/H
#    解析导数  dv_z/drho = -c*rho/(1+rho^2)^(3/2)
#    ★一阶不可见：d(v_z/c)/drho |_{rho=0} = 0 ⇒ 必须到二阶才有信号
#      1 - v_z/c = rho^2/2 - 3rho^4/8 + O(rho^6)
# ============================================================
def vz(rho):
    return C / (1 + rho * rho).sqrt()


def dvz(rho):
    return -C * rho / ((1 + rho * rho).sqrt() * (1 + rho * rho))


RHO_T = Dc('1e-4')
_a1, _d1, _d1h, _r1, _r1h, _ratio1 = diff_pair(vz, dvz, RHO_T, Dc('1e-6'))
guard('G-D1 t1_derivative_conv', conv_ok(_ratio1),
      'T1 解析导数 vs 中心差分收敛比 ' + fv(_ratio1) + '（应≈4，非恒零 ⇒ 排除恒等复读）')

# 二阶展开核对：1 - v_z/c 与 rho^2/2 - 3rho^4/8
_rho2 = Dc('1e-3')
_lhs = 1 - vz(_rho2) / C
_rhs = _rho2 * _rho2 / 2 - 3 * (_rho2 ** 4) / 8
_res_t1 = rel(_lhs, _rhs)
guard('G-D2 t1_second_order', _res_t1 < Dc('1e-20'),
      'T1 二阶展开残差 ' + fv(_res_t1) + '（一阶项为 0 ⇒ 光速亏损必为二阶效应）')

# 一阶项确实为 0（阳性对照：若一阶非零则上面的二阶展开不成立）
_d0 = dvz(Dc('0'))
guard('G-D3 t1_first_order_zero', _d0 == 0,
      'T1 一阶导数在 rho=0 处恒为 0 ⇒ 低速一阶近似看不见螺旋')

# 反解：给定允许亏损 delta，rho_max = sqrt(1/(1-delta)^2 - 1)
def rho_max(delta):
    d = dnum(delta)
    return (1 / ((1 - d) ** 2) - 1).sqrt()


def drho_max(delta):
    d = dnum(delta)
    return 1 / (((1 - d) ** 3) * (1 / ((1 - d) ** 2) - 1).sqrt())


_dlt = Dc('1e-3')
_a2, _dd2, _dd2h, _r2, _r2h, _ratio2 = diff_pair(rho_max, drho_max, _dlt, Dc('1e-7'))
guard('G-D4 t1_inverse_derivative', conv_ok(_ratio2) and _a2 > 0,
      'T1 反解 rho_max(delta) 导数 > 0 且收敛比 ' + fv(_ratio2) + ' ⇒ 预算越严半径越小')

RM18 = rho_max(Dc('1e-18'))
CURV_R = H_HEL * ((1 + RM18 * RM18).sqrt()) / RM18 * (1 + RM18 * RM18) / (1 + RM18 * RM18)
# 曲率半径 1/kappa：圆柱螺旋 kappa = R/(R^2+H^2)
_kappa = (H_HEL * RM18) / (H_HEL ** 2 + (H_HEL * RM18) ** 2)
CURV_R = 1 / _kappa
guard('G-D5 t1_curvature_radius', rel(CURV_R, Dc('5.6269769759819129417537162E+1')) < Dc('1e-20'),
      'delta=1e-18 曲率半径 ' + fv(CURV_R) + ' m（与 r116 逐位一致）')

F_('T01', '★T1 光速预算定理·求导证明',
   'v_z(rho)=c/sqrt(1+rho^2)（rho=R/H）；解析导数 dv_z/drho = -c*rho/(1+rho^2)^(3/2)；'
   '中心差分对拍收敛比 ' + fv(_ratio1) + '（≈4，停在差分截断极限而非 0 ⇒ 非恒等复读）。'
   '★求导给出的新结论：**一阶导数在 rho=0 处恒为 0**，光速亏损 1-v_z/c = rho^2/2 - 3rho^4/8 + O(rho^6) '
   '（残差 ' + fv(_res_t1) + '）⇒ 螺旋对光速的影响是**二阶效应**，任何一阶（线性）近似都必然看不见它 —— '
   '这解释了为什么「低速近似」永远检验不到螺旋，也说明**要检验必须走二阶观测量**。'
   '反解 rho_max(delta)=sqrt(1/(1-delta)^2-1) 的导数恒正（收敛比 ' + fv(_ratio2) +
   '）⇒ 预算越严、允许半径越小，单调无反转。delta=1e-18 ⇒ R<=**' + fv(H_HEL * RM18) +
   ' m**、曲率半径 **' + fv(CURV_R) + ' m**。')

# ============================================================
# 6. T2 自转载荷定理的求导证明（★约束面导数 vs 固定变量偏导数）
#    S = I*omega = hbar,  I = a*m*R^2,  m_eff = hbar*omega/c^2
#    ⇒ R(omega,a) = c/(omega*sqrt(a))    ⇒ v_eq = omega*R = c/sqrt(a)
#    ★关键区分：
#      固定 R 的偏导   (partial v_eq / partial omega)_R = R            （非零！）
#      沿约束面的全导 (d v_eq / d omega)_约束面          = 0           （恒零）
#    二者必须同时存在，否则「独立性」判据无判别力。
# ============================================================
def v_eq_of_omega(omega, a):
    """沿约束面：R 由 S=hbar 与 m_eff=hbar*omega/c^2 解出后代入"""
    Rr = C / (omega * dnum(a).sqrt())
    return omega * Rr


def dv_eq_domega(omega, a):
    return Dc(0)          # 沿约束面恒零（解析）


def v_eq_of_a(a):
    return C / dnum(a).sqrt()


def dv_eq_da(a):
    return -C / (2 * dnum(a) ** Dc('1.5'))


AA = Dc('0.4')            # 实心球
OM0 = OMEGA
_h = Dc('1e-7') * OM0
_a3 = dv_eq_domega(OM0, AA)
_d3 = cdiff(lambda w: v_eq_of_omega(w, AA), OM0, _h)
guard('G-D6 t2_constraint_derivative_zero', rel(_d3, Dc(0)) < Dc('1e-40'),
      'T2 沿约束面 d v_eq/d omega = ' + fv(_d3) + '（机器零）')

# 阳性对照（判据必须有判别力）：固定 R 的偏导必须非零
_Rfix = C / (OM0 * AA.sqrt())
_d3b = cdiff(lambda w: w * _Rfix, OM0, _h)
guard('G-D7 t2_partial_derivative_nonzero', abs(_d3b - _Rfix) / abs(_Rfix) < Dc('1e-30') and abs(_Rfix) > 0,
      'T2 阳性对照：固定 R 的偏导 = R = ' + fv(_Rfix) + ' ≠ 0 ⇒ 「约束面导数 ≠ 固定偏导」，判据有判别力')

_a4, _d4, _d4h, _r4, _r4h, _ratio4 = diff_pair(v_eq_of_a, dv_eq_da, AA, Dc('1e-8'))
guard('G-D8 t2_dv_eq_da', conv_ok(_ratio4) and _a4 < 0,
      'T2 d v_eq/da = ' + fv(_a4) + ' < 0，收敛比 ' + fv(_ratio4))

V_SPHERE = v_eq_of_a(AA)
guard('G-D9 t2_superluminal', V_SPHERE / C > 1,
      'T2 实心球 v_eq/c = ' + fv(V_SPHERE / C) + ' > 1')

F_('T02', '★T2 自转载荷定理·求导证明（约束面导数）',
   'S=I*omega=hbar、I=a*m*R^2、取 m_eff=hbar*omega/c^2 ⇒ R=c/(omega*sqrt(a))、v_eq=c/sqrt(a)。'
   '★求导证明的核心不是数值，而是**两种导数必须分开**：'
   '(i) **沿约束面的全导数** d v_eq/d omega = ' + fv(_d3) + '（机器零）—— '
   '因为 R 被约束反向吸收了 omega 的变化；'
   '(ii) **固定 R 的偏导数** = R = ' + fv(_Rfix) + ' ≠ 0（阳性对照，证明判据不是恒零）。'
   '⇒ 「v_eq 与 omega、lambda 无关」这句话的严格含义是**沿约束曲面**成立；把 R 当自由变量时会得到相反结论 —— '
   '这是同族推导里最常见的口径漂移点，本册用双条件守卫锁死。'
   '另有 d v_eq/da = ' + fv(_a4) + ' < 0（收敛比 ' + fv(_ratio4) + '）⇒ a 越小越超光速；'
   'a∈(0,1] ⇒ v_eq >= c，实心球 a=0.4 ⇒ **' + fv(V_SPHERE / C) + ' c**。')

# __NEXT__

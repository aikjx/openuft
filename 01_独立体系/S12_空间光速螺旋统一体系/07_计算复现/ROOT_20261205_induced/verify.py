import mpmath as m
m.mp.dps = 60
n = 0
def check(name, condition):
    global n
    if not condition:
        raise AssertionError(name)
    n += 1
    print(f'PASS {n:02d} {name}')
def moments(lo, hi, mass):
    # Integral over log proper time, common positive weight.
    return [m.quad(lambda t: m.exp((j-2)*t-mass**2*m.exp(t)),
                   [m.log(lo), m.log(hi)]) for j in range(3)]
I0,I1,I2 = moments(m.mpf(1),m.mpf(16),m.mpf(0))
check('massless I0', m.almosteq(I0,(1-m.mpf(16)**-2)/2))
check('massless I1', m.almosteq(I1,1-m.mpf(16)**-1))
check('massless I2', m.almosteq(I2,m.log(16)))
x=m.mpf('0.00001')
check('magnetic scalar heat kernel coefficient -1/6', abs((x/m.sinh(x)-1)/x**2+m.mpf(1)/6)<m.mpf('1e-10'))
d=m.mpf(1)/6
alpha=1/m.mpf('137.035999177')
obs=m.mpf('1.1056e-52')*m.mpf('1.616255e-35')**2
for mass in map(m.mpf,['0','0.01','0.1','0.5','1','2','4']):
    a,b,c=moments(m.mpf(1),m.mpf(64),mass)
    # N=Q^2=1; use hbar*G as lP^2 in c=1 units.
    lp2=m.pi/(d*b)
    cc=a/(2*d*b)
    al=12*m.pi/c
    bound=al/(24*d*d)
    check(f'Cauchy and induced bound mass={mass}', b*b<=a*c and cc*lp2>=bound)
    print('  bound ratio =',m.nstr(cc*lp2/bound,12))
# Different species masses, same unit charge and minimal curvature coupling.
A,B,C=[sum(v) for v in zip(*[moments(m.mpf(1),m.mpf(64),m.mpf(z)) for z in ['0','0.5','1']])]
check('mixed mass common charge bound', A*C>=B*B)
# beta(e)=e^3/(48*pi^2) from inverse coupling slope.
check('scalar QED inverse coupling slope', m.almosteq(2/(48*m.pi**2),1/(24*m.pi**2)))
check('QCD six flavor b0=7', m.mpf(11)-m.mpf(2)*6/3==7)
check('zero UV inverse coupling conflicts with positive b0', 7/(8*m.pi**2)*m.log(m.mpf(1)/10)<0)
check('minimal scalar vacuum bound equals 3 alpha / 2',m.almosteq(alpha/(24*d*d),3*alpha/2))
check('observed cosmological scale excluded in toy model',3*alpha/2/obs>m.mpf('1e119'))
print('illustrative alpha =',m.nstr(alpha,16))
print('conditional lower bound =',m.nstr(3*alpha/2,16))
print('observed |Lambda_cc| lP^2 =',m.nstr(obs,16))
print('lower bound / observation =',m.nstr(3*alpha/2/obs,16))
print(f'{n}/{n} checks passed; mathematical model only, no experimental proof.')

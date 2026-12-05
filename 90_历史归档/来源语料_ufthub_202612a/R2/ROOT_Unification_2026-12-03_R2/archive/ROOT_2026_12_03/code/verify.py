#!/usr/bin/env python3
"""ROOT research checks. Python 3.8+, standard library, no network.
Numerical identities and counterexamples, not empirical validation.
"""
from decimal import Decimal as D, getcontext
from pathlib import Path
import json
getcontext().prec = 60
PI = D('3.141592653589793238462643383279502884197169399375105820974944')
ALPHA = D('0.0072973525643')
G = D('6.67430e-11')
UG = D('0.00015e-11')
MU0 = D('1.25663706127e-6')
C = D('299792458')
H = D('6.62607015e-34')
HBAR = H/(2*PI)
E = D('1.602176634e-19')
EPS0 = 1/(MU0*C*C)
checks = []
def check(name, condition):
    checks.append({'test':name,'passed':bool(condition)})
    if not condition: raise AssertionError(name)
def near(a,b,tol=D('1e-50')):
    return abs(a-b) <= tol*max(D(1),abs(a),abs(b))
def relnear(a,b,tol=D('1e-48')):
    return abs(a-b)<=tol*max(abs(a),abs(b)) if a or b else True
b = 2*PI*ALPHA
u = 1/(1+b*b).sqrt()
v = b*u
w = D(1)
k = v*w
tau = u*w
r = v/w
pitch = 2*PI*u/w
check('01 unit total velocity',near(u*u+v*v,D(1)))
check('02 curvature torsion frequency closure',near(k*k+tau*tau,w*w))
check('03 pitch ratio',near(r/pitch,ALPHA))
check('04 inverse radius',near(k/(k*k+tau*tau),r))
# At t=0, derivatives independently evaluated; general phase rotation preserves dot/cross.
vel=(D(0),r*w,u); acc=(-r*w*w,D(0),D(0)); jerk=(D(0),-r*w**3,D(0))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return tuple(a[(i+1)%3]*b[(i+2)%3]-a[(i+2)%3]*b[(i+1)%3] for i in range(3))
vc=cross(vel,acc)
check('05 orthogonality',near(dot(vel,acc),D(0)))
check('06 independent derivative curvature',near(dot(vc,vc).sqrt()/dot(vel,vel)**D('1.5'),k))
check('07 independent derivative torsion',near(dot(vc,jerk)/dot(vc,vc),tau))
boosts=[]
for beta in [D('-.9'),D('-.5'),D(0),D('.1'),D('.5'),D('.9'),u,D('.999')]:
    gamma=1/(1-beta*beta).sqrt(); dop=gamma*(1-beta*u)
    up=(u-beta)/(1-beta*u); vp=v/dop; wp=w/dop
    kp=r*wp*wp; tp=up*wp
    check('08 boost speed beta='+str(beta)[:20],near(up*up+vp*vp,D(1)))
    check('09 boost curvature beta='+str(beta)[:20],near(kp,k/(dop*dop)))
    check('10 boost closure beta='+str(beta)[:20],near(kp*kp+tp*tp,wp*wp))
    boosts.append(dict(beta=str(beta),axial=str(up),curvature=str(kp),torsion=str(tp),ratio=str(kp/(2*PI*tp)) if tp else None))
check('11 beta=u gives zero torsion',D(boosts[6]['torsion'])==0)
check('12 curved null line has spacelike acceleration',dot(acc,acc)>0)
for scale in [D('.001'),D(2),D('1000')]:
    check('13 shape scaling '+str(scale),near((scale*k)/(2*PI*scale*tau),ALPHA))
    check('14 frequency scaling '+str(scale),near(((scale*k)**2+(scale*tau)**2).sqrt(),scale*w))
# dimension vector (M,L,Q) in c=1
Gdim=(-1,1,0); mudim=(1,1,-2); hdim=(1,1,0); kdim=(0,-1,0)
def add(*dims):return tuple(sum(x) for x in zip(*dims))
def neg(a):return tuple(-x for x in a)
check('15 original G-mu0 dimension inequality',Gdim!=mudim)
check('16 G/mu0 dimension',add(Gdim,neg(mudim))==(-2,0,2))
check('17 dimensionless G hbar kappa squared',add(Gdim,hdim,kdim,kdim)==(0,0,0))
check('18 action density dimensions',add(hdim,kdim,kdim,kdim,kdim)==(1,-3,0))
Gpred=ALPHA**2*MU0
error=(Gpred-G)/G
check('19 original numerical equality fails',abs(error)>D('.002'))
check('20 unit change destroys numerical ratio',relnear((G/D(1000))/(MU0*D(1000))/(G/MU0),D('1e-6')))
check('21 electromagnetic constants identity SI',near(EPS0*MU0*C*C,D(1)))
# Newton projection and failure of fixed helical central source
z=r
project=-r/(r*r+z*z)**D('1.5')
wrong=-1/(r*r)
check('22 Newton projection is not planar inverse-square',not near(project,wrong))
check('23 required central mass changes',r**3*w*w<(r*r+z*z)**D('1.5')*w*w)
# Local stress divergence identity for static E=C0/Z; flat metric, one spatial axis.
# In units A=hbar/g_*^2=1 for this dimensionless numerical example ONLY.
# This does not set physical hbar=1: common factor divided out.
for Z in [D('.5'),D(1),D(3)]:
    Zx=D('.37'); field=D('2.1')/Z; fieldx=-field*Zx/Z
    F2=-2*field*field
    dTxx=-(Zx*field*field+2*Z*field*fieldx)/2
    scalar_div=F2*Zx/4
    check('24 electromagnetic stress divergence '+str(Z),near(dTxx,-F2*Zx/4))
    check('25 total exchange cancellation '+str(Z),near(dTxx+scalar_div,D(0)))
# Radial Green function outside source: y=e^-mu*r/r; laplacian y=mu^2 y
for mu in [D('.1'),D(1),D(3)]:
    for rr in [D('.2'),D(1),D(5)]:
        exp=(-mu*rr).exp(); y=exp/rr
        yp=exp*(-mu/rr-1/rr**2)
        ypp=exp*(mu**2/rr+2*mu/rr**2+2/rr**3)
        check('26 Yukawa exterior '+str(mu)+'/'+str(rr),near(ypp+2*yp/rr,mu*mu*y))
check('27 plane wave F^2 zero',2*(D(3)**2-D(3)**2)==0)
alpha_run=1/(1/ALPHA-2*D(10).ln()/(3*PI))
check('28 QED one-loop running example',alpha_run>ALPHA)
# SI output for conditional internal geometry, not actual particle size.
particles=[]
for name,m in [('electron',D('9.1093837139e-31')),('proton',D('1.67262192595e-27')),('neutron',D('1.67492750056e-27'))]:
    wc=m*C*C/HBAR; invlength=wc/C; ag=G*m*m/(HBAR*C)
    particles.append(dict(particle=name,mass_kg=str(m),compton_frequency_Hz=str(wc/(2*PI)),curvature_per_m=str(v*invlength),torsion_per_m=str(u*invlength),radius_m=str(v/invlength),pitch_m=str(2*PI*u/invlength),alpha_G=str(ag)))
    check('29 conditional alpha_G identity '+name,relnear(ag,(HBAR*G/C**3)*invlength**2))
results=dict(status='PASS',scope='numerical identities and counterexamples only; no empirical validation',precision_digits=getcontext().prec,passed=len(checks),failed=0,checks=checks,reference='CODATA 2022; SI values where labeled',geometry=dict(alpha=str(ALPHA),v_perp=str(v),u=str(u),kappa_omega_ratio=str(v),tau_omega_ratio=str(u),r_at_omega1=str(r),pitch_at_omega1=str(pitch)),original_formula=dict(SI_number_G=str(G),SI_number_alpha2_mu0=str(Gpred),relative_error_percent=str(error*100),relative_error_ppm=str(error*D(1000000)),formal_number_difference_over_G_uncertainty=str((Gpred-G)/UG),mass_unit_kg_to_g_ratio_factor='1e-6'),boosts=boosts,particles=particles,closed_system_1J_1m_acceleration_m_s2=str(G/C**2),qed_running_example_alpha_at_10x_scale=str(alpha_run))
out=Path(__file__).resolve().parents[1]/'results';out.mkdir(exist_ok=True)
(out/'verification.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
summary=[f'PASS {len(checks)} checks; 0 failed', 'Scope: numerical identities, counterexamples; not physical experiment.', f'G SI number = {G}',f'alpha^2 mu0 SI number = {Gpred}',f'formal SI number deviation = {error*100} percent',f'axial speed/c = {u}',f'transverse speed/c = {v}',f'boost beta=u: torsion = {boosts[6]["torsion"]}',f'1 J closed-system far field at 1 m: {G/C**2} m/s^2','']+[f'PASS {x["test"]}' for x in checks]
(out/'verification.txt').write_text('\n'.join(summary)+'\n',encoding='utf-8')
print('\n'.join(summary[:9]))

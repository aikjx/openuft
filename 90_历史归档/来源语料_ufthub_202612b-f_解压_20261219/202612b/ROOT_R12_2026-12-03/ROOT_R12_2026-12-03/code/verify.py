from pathlib import Path
import csv,json,math,io,zipfile,hashlib
import mpmath as mp
import sympy as s
import numpy as np
mp.mp.dps=70
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
checks=[]; data={}
def check(name,ok):
    checks.append((name,bool(ok)))
    if not ok: raise AssertionError(name)
def near(a,b,tol=mp.mpf('1e-55')):return abs(a-b)<=tol*max(1,abs(a),abs(b))
def put(k,v):data[k]=mp.nstr(v,55) if isinstance(v,mp.mpf) else v
# A. Linearized projected connection: z=(1,epsilon*w)/norm, local expansion.
e,u,v,ux,uy,vx,vy=s.symbols('epsilon u v ux uy vx vy',real=True)
# a = eps^2*(u dv-v du)/(1+eps^2*(u^2+v^2)); curvature coefficient
f=2*e**2*(ux*vy-uy*vx)/(1+e**2*(u*u+v*v))**2
check('projected curvature zero at epsilon=0',f.subs(e,0)==0)
check('linear curvature zero',s.diff(f,e).subs(e,0)==0)
check('quadratic curvature nonzero generically',s.simplify(s.diff(f,e,2).subs(e,0)-4*(ux*vy-uy*vx))==0)
for k in range(4):check(f'curvature squared Taylor derivative {k} zero',s.diff(f*f,e,k).subs(e,0)==0)
# Any number of projective components: random tangent perturbations, exact order.
rng=np.random.default_rng(1203)
for n in (1,2,3,8):
    for trial in range(4):
        w=rng.normal(size=n)+1j*rng.normal(size=n); p=rng.normal(size=(4,n))+1j*rng.normal(size=(4,n))
        def cur(eps):
            z=np.r_[1+0j,eps*w]; Z=np.vdot(z,z).real
            dz=np.c_[np.zeros(4),eps*p]; q=(dz.conj()@dz.T)/Z-np.outer(dz.conj()@z,z.conj()@dz.T)/Z**2
            return 2*q.imag
        c1,c2=cur(1e-4),cur(2e-4)
        check(f'CP^{n} quadratic scaling {trial}',np.linalg.norm(c2-4*c1)<1e-5*max(np.linalg.norm(c2),1e-30))
# B. Scalar one-loop induced Maxwell coefficient and bound.
alpha=mp.mpf('0.0072973525643'); G=mp.mpf('6.67430e-11'); h=mp.mpf('6.62607015e-34'); hb=h/(2*mp.pi); c=mp.mpf('299792458'); me=mp.mpf('9.1093837139e-31')
mpmass=mp.sqrt(hb*c/G); ratio=mpmass/me; E1=mp.e1(ratio**-2); required=12*mp.pi/alpha; nmin=required/E1
for name,val in [('alpha_reference',alpha),('planck_to_electron_mass_ratio',ratio),('E1_max',E1),('sum_required',required),('N_eff_min_continuous',nmin)]:put(name,val)
put('N_unit_charge_min_integer',int(mp.ceil(nmin)))
check('50 unit scalar species insufficient',50*E1<required);check('51 species can meet reference bound',51*E1>=required)
for R in (2,10,100,mp.mpf('1e8')):
    x=mp.mpf(R)**-2; integ=mp.quad(lambda t:mp.exp(-t)/t,[x,1,mp.inf]);check(f'E1 quadrature {R}',near(integ,mp.e1(x)))
for n in (1,3,10,50,51,100):
    # monotonic solve in log radius; bracket and bisect at arbitrary precision
    goal=required/n; lo=mp.mpf('0'); hi=goal/2+2
    for _ in range(260):
        mid=(lo+hi)/2
        if mp.e1(mp.exp(-2*mid))<goal:lo=mid
        else:hi=mid
    L=(lo+hi)/2; check(f'cutoff inverse solve N={n}',near(mp.e1(mp.exp(-2*L)),goal));put(f'log10_cutoff_ratio_N{n}',L/mp.log(10))
# C. Homogeneous sphere exact scalar profile and closure relation.
# Use dimensionless radius and mu, and normalize to total scalar source charge.
def S(x):return 3*(x*mp.cosh(x)-mp.sinh(x))/x**3 if x else mp.mpf(1)
for x in map(mp.mpf,['0.0001','0.1','1','3','10']):
    check(f'sphere form factor integral x={x}',near(S(x),3*mp.quad(lambda t:t*t*mp.sinh(x*t)/(x*t) if t else 0,[0,1])))
    check(f'form factor positive x={x}',S(x)>=1)
r,mu,A,d,zeta=s.symbols('r mu A d zeta', positive=True)
chi=-A*s.exp(-mu*r)/r; X=-zeta*chi; ad=-d*s.diff(chi,r)
check('signed clock acceleration closure',s.simplify(zeta*ad-d*s.diff(X,r))==0)
check('radial log slope',s.simplify(-s.diff(s.log(r*X),r)-mu)==0)
# rank-one outer product, exact minors using rational source amplitudes
coef=s.Matrix([s.Rational(2,7),s.Rational(-5,11),s.Rational(1,3)]); grad=s.Matrix([[s.Rational(1,10),s.Rational(3,10),s.Rational(-1,2),s.Rational(4,7)]])
M=coef*grad
for i in range(3):
    for j in range(i+1,3):
        for k in range(4):
            for l in range(k+1,4):check(f'rank one minor {i}{j}{k}{l}',M.extract([i,j],[k,l]).det()==0)
M2=M+s.Matrix([1,0,1])*s.Matrix([[0,1,2,0]])
check('two independent fields counterexample rank 2',M2.rank()==2)
# finite sphere direct spherical integration (stable radial Green expression)
rows=[]; R=mp.mpf('1'); A0=mp.mpf('0.2'); ds=mp.mpf('0.03'); dt=mp.mpf('0.07'); zz=mp.mpf('0.11')
for m in map(mp.mpf,['0.01','0.1','1','3']):
    for rr in map(mp.mpf,['1.1','2','4']):
        # angular integral for external point: average Yukawa kernel
        direct=3*mp.quad(lambda t:t*t*(mp.exp(-m*(rr-t))-mp.exp(-m*(rr+t)))/(2*m*rr*t) if t else 0,[0,1]); expected=S(m)*mp.exp(-m*rr)/rr
        check(f'exterior sphere integral {m},{rr}',near(direct,expected))
        fchi=lambda r:-A0*ds*S(m)*mp.exp(-m*r)/r
        xx=-zz*fchi(rr); derivative=mp.diff(lambda r:-zz*fchi(r),rr); accel=-dt*mp.diff(fchi,rr)
        check(f'finite source clock closure {m},{rr}',near(zz*accel,dt*derivative))
        rows.append([str(m),str(rr),mp.nstr(S(m),20),mp.nstr(xx,20),mp.nstr(derivative,20),mp.nstr(accel,20)])
with (OUT/'finite_source.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['mu_R','r_R','form_factor','delta_ln_alpha','d_ln_alpha_dr_normalized','accel_difference_normalized']);w.writerows(rows)
# D. Selected historical numeric audit (not full reproduction).
for k,vv in [('helix_angle_deg',mp.atan(2*mp.pi*alpha)*180/mp.pi),('helix_vperp',mp.sin(mp.atan(2*mp.pi*alpha))),('helix_vaxis',mp.cos(mp.atan(2*mp.pi*alpha))),('finite_gravity_spectrum',mp.log(mp.mpf(27)/16)),('finite_vacuum_R4',(108*mp.log(3)-176*mp.log(2))/(64*mp.pi**2)),('alphaG_electron',G*me**2/(hb*c))]:put(k,vv)
check('helix normalization',near(mp.mpf(data['helix_vperp'])**2+mp.mpf(data['helix_vaxis'])**2,1,mp.mpf('1e-53')))
check('finite gravity integral',near(mp.quad(lambda x:mp.exp(-x)*(-mp.expm1(-x))**2/x**2 if x else 1,[0,1,mp.inf]),mp.log(mp.mpf(27)/16)))
# historical spectral lower bound and normalization independent shape
for n in range(1,8):
    p=[mp.mpf(i+1) for i in range(n)]; scales=[mp.mpf(i+2) for i in range(n)]; f0=sum(p); f2=sum(a*b for a,b in zip(p,scales)); f4=sum(a*b*b for a,b in zip(p,scales));check(f'positive Laplace moment bound {n}',f0*f4>=f2*f2)
# R8 Wilson potential values recompute from analytic expression (Boson convention)
for a in (mp.mpf(0),mp.mpf(1)/4,mp.mpf(1)/2):
    V=-3/(32*mp.pi**6)*mp.re(mp.polylog(5,mp.exp(2j*mp.pi*a)));put('R8_V_times1e4_a'+str(a),V*10000)
# R8 global minimum of the single periodic Dirac potential can be proved by integral: sum cos/n^5 increasing in cos theta.
for x in map(mp.mpf,['0.1','0.2','0.3','0.4']):check(f'Wilson potential interior derivative {x}',mp.im(mp.polylog(4,mp.exp(2j*mp.pi*x)))>0)
# Earlier V119 discrete-spectrum diagnostic, general two exponential formula.
a,b,p,q=s.symbols('a b p q'); D=lambda n:a*p**n+b*q**n
for n in range(5):
    H=s.expand(D(n)*D(n+2)-D(n+1)**2)
    check(f'Hankel two-mode identity n={n}',s.simplify(H-a*b*(p*q)**n*(p-q)**2)==0)
check('Hankel ratio is product, not individual decay',s.simplify((D(1)*D(3)-D(2)**2)-p*q*(D(0)*D(2)-D(1)**2))==0)
# recursive archived CRC and record paths
archive=ROOT/'archive'/'ROOT_R11_2026-12-03.zip'
def scan(blob,level=0):
    with zipfile.ZipFile(blob) as z:
        check(f'archive CRC depth={level}: {len(z.namelist())} entries',z.testzip() is None)
        for n in z.namelist():
            if n.endswith('.zip'):scan(io.BytesIO(z.read(n)),level+1)
if archive.exists():scan(archive)
else:print('Historical archive not available; skipped')
report={'checks':len(checks),'passed':sum(x[1] for x in checks),'failed':sum(not x[1] for x in checks),'mpmath_dps':mp.mp.dps,'values':data,'checks_detail':[{'name':n,'pass':ok} for n,ok in checks]}
(OUT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');(OUT/'verification.txt').write_text(f"R12 checks {report['passed']}/{report['checks']}; failed {report['failed']}\n70 digit working precision for mpmath; numpy uses double.\n"+'\n'.join(f'{n}: {"PASS" if ok else "FAIL"}' for n,ok in checks)+'\n\n'+ '\n'.join(f'{k}={v}' for k,v in data.items())+'\n',encoding='utf-8');print((OUT/'verification.txt').read_text())

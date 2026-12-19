from pathlib import Path
import json,csv,math
import numpy as np
import sympy as s
import mpmath as mp
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results'; R.mkdir(exist_ok=True)
checks=[]
def check(name, condition, detail=''):
    checks.append({'name':name,'pass':bool(condition),'detail':str(detail)})
    print(('PASS' if condition else 'FAIL'),name,detail)
def zero(M):return all(s.simplify(x)==0 for x in M)
I=s.eye(2); X=s.Matrix([[0,1],[1,0]]); Y=s.Matrix([[0,-s.I],[s.I,0]]); Z=s.diag(1,-1)
t,q=s.symbols('theta q',real=True)
U=(s.cos(t)*I-s.I*s.sin(t)*X)*(s.cos(q)*I-s.I*s.sin(q)*Z)
check('symbolic unitary',zero(U.H*U-I))
check('symbolic determinant',s.trigsimp(U.det())==1)
check('symbolic trace',s.simplify(s.trace(U)-2*s.cos(t)*s.cos(q))==0)
check('speed bound',s.trigsimp(1-s.cos(t)**2*s.cos(q)**2-s.cos(t)**2*s.sin(q)**2-s.sin(t)**2)==0)
a,b,e=s.symbols('a b e',real=True)
w2=(a*a+b*b)*e**2-a*a*b*b*e**4/3
check('fourth order dispersion',s.expand(s.series(1-w2/2+w2**2/24-s.cos(a*e)*s.cos(b*e),e,0,6).removeO())==0)
A=[s.kronecker_product(X,M) for M in (X,Y,Z)]; B=s.kronecker_product(Z,I); mats=A+[B]; I4=s.eye(4)
for i,M in enumerate(mats):
    check(f'Clifford Hermitian {i}',zero(M.H-M));check(f'Clifford square {i}',zero(M*M-I4))
    for j,N in enumerate(mats[:i]):check(f'Clifford anticommutator {j},{i}',zero(M*N+N*M))
p=s.symbols('px py pz',real=True); c,omega,hbar=s.symbols('c omega hbar',positive=True)
H=sum((c*pi*Ai for pi,Ai in zip(p,A)),s.zeros(4))+hbar*omega*B
check('3D energy square',zero(H*H-(c*c*sum(pi*pi for pi in p)+hbar*hbar*omega*omega)*I4))
x,L=s.symbols('x L',real=True,positive=True); chi=s.Matrix([1,-s.I]); f=s.cosh(x/L)**(-omega*L/c)
check('wall eigenspinor',zero(Y*chi+chi))
check('wall zero mode',zero(-s.I*hbar*c*Z*(f*chi).diff(x)+hbar*omega*s.tanh(x/L)*X*f*chi))
mp.mp.dps=65
for exponent in ['0.25','1','3.7']:
    z=mp.mpf(exponent); integ=2*mp.quad(lambda v:mp.cosh(v)**(-2*z),[0,1,mp.inf]); exact=mp.beta(z,mp.mpf('0.5'))
    check('wall normalization '+exponent,abs(integ/exact-1)<mp.mpf('1e-55'),mp.nstr(abs(integ/exact-1),5))
u,v=s.symbols('u v',real=True); P=s.cos(u/2)*I-s.I*s.sin(u/2)*X; Q=s.cos(v/2)*I-s.I*s.sin(v/2)*Y
check('holonomy trace',s.trigsimp(s.expand_trig(s.trace(P*Q*P.H*Q.H)/2-1+2*s.sin(u/2)**2*s.sin(v/2)**2))==0)
# Random walk conservation, exact support (no periodic wrap in simulation)
rng=np.random.default_rng(20261214); theta=.37; N=257; state=np.zeros((2,N),complex); state[:,N//2]=np.array([1,1j])/np.sqrt(2)
C=np.cos(theta)*np.eye(2)-1j*np.sin(theta)*np.array(X,dtype=complex)
maxerr=0.; maxoutside=0.
for n in range(1,101):
    state=C@np.stack([np.roll(state[0],1),np.roll(state[1],-1)])
    maxerr=max(maxerr,abs(np.sum(abs(state)**2)-1)); maxoutside=max(maxoutside,float(np.sum(abs(state[:,:N//2-n])**2)+np.sum(abs(state[:,N//2+n+1:])**2)))
check('100 step probability conservation',maxerr<1e-12,maxerr);check('100 step causal support',maxoutside==0,maxoutside)
theta=rng.uniform(.001,math.pi/2,10000); qv=rng.uniform(-math.pi,math.pi,10000)
vel=np.cos(theta)*np.sin(qv)/np.sqrt(1-(np.cos(theta)*np.cos(qv))**2)
check('10000 random group speed bound',np.max(abs(vel))<=1+1e-12,np.max(abs(vel)))
# High precision convergence of finite-step energy squared correction.
for d in ['0.01','0.001','0.0001']:
    d=mp.mpf(d); th=mp.mpf('1.3')*d; kv=mp.mpf('.7')*d
    exact=mp.acos(mp.cos(th)*mp.cos(kv))**2; approx=th**2+kv**2-th**2*kv**2/3
    check('dispersion remainder order '+str(d),abs(exact-approx)<d**6,mp.nstr(abs(exact-approx)/d**6,10))
# Gauge covariance with random complex unitary matrices
maxerr=0.; maxpure=0.
for _ in range(200):
    def unitary():return np.linalg.qr(rng.normal(size=(3,3))+1j*rng.normal(size=(3,3)))[0]
    links=[unitary() for i in range(4)]; gs=[unitary() for i in range(4)]
    W=links[0]@links[1]@links[2]@links[3]
    T=[gs[i]@links[i]@gs[(i+1)%4].conj().T for i in range(4)]
    maxerr=max(maxerr,float(np.linalg.norm(T[0]@T[1]@T[2]@T[3]-gs[0]@W@gs[0].conj().T)))
    J=[gs[i]@gs[(i+1)%4].conj().T for i in range(4)]
    maxpure=max(maxpure,float(np.linalg.norm(J[0]@J[1]@J[2]@J[3]-np.eye(3))))
check('200 gauge covariance samples',maxerr<1e-12,maxerr);check('200 pure gauge loops',maxpure<1e-12,maxpure)
# Weak static clock and ruler feedback.
phi,vel2,gamma,eps,m=s.symbols('Phi v2 gamma eps m',real=True)
lag=-m*c*c*s.sqrt(s.exp(2*eps*phi/c**2)-s.exp(-2*gamma*eps*phi/c**2)*eps*vel2/c**2)
check('Newtonian weak action',s.simplify(s.diff(lag,eps).subs(eps,0)-(-m*phi+m*vel2/2))==0)
check('coordinate index linear',s.simplify(s.diff(s.exp(-(1+gamma)*eps*phi/c**2),eps).subs(eps,0)+(1+gamma)*phi/c**2)==0)
check('conformal null cancellation',s.exp(-(1+gamma)*phi/c**2).subs(gamma,-1)==1)
impact,z=s.symbols('b z',positive=True)
check('bending integral',s.simplify(s.integrate(impact/(impact**2+z*z)**s.Rational(3,2),(z,0,s.oo))*2-2/impact)==0)
# dimensional algebra (M,L,T)
Cdim=s.Matrix([0,1,-1]); Hdim=s.Matrix([1,2,-1]); Gdim=s.Matrix([-1,3,-2]); Wdim=s.Matrix([0,0,-1]); Ldim=s.Matrix([0,1,0]); Mdim=s.Matrix([1,0,0]);
check('mass SI dimensions',Hdim+Wdim-2*Cdim==Mdim)
check('G SI restoration',2*Ldim+3*Cdim-Hdim==Gdim)
check('G impossible from c hbar only',s.linsolve((s.Matrix.hstack(Cdim,Hdim),Gdim))==s.EmptySet)
check('E squared correction dimensions',s.Matrix([0,0,2])+2*Mdim+6*Cdim+2*s.Matrix([1,1,-1])-2*Hdim==2*s.Matrix([1,2,-2]))
# Reference numerical values, SI.
c0=mp.mpf(299792458); h=mp.mpf('6.62607015e-34'); hb=h/(2*mp.pi); G=mp.mpf('6.67430e-11'); alpha=1/mp.mpf('137.035999177'); me=mp.mpf('9.1093837139e-31'); qe=mp.mpf('1.602176634e-19'); lp=mp.sqrt(hb*G/c0**3); tp=lp/c0; r0=2*lp/mp.sqrt(alpha); we=me*c0**2/hb; M_sun=mp.mpf('1.98847e30'); R_sun=mp.mpf('6.957e8'); delta=4*G*M_sun/(R_sun*c0**2); ag=G*me**2/(hb*c0)
check('KK G reconstruction (identity)',abs(alpha*r0*r0*c0**3/(4*hb)/G-1)<mp.mpf('1e-60'))
check('gravity frequency identity',abs((we*tp)**2/ag-1)<mp.mpf('1e-60'))
vals=[('c',c0,'m/s'),('hbar',hb,'J s'),('electron rest energy',me*c0**2,'J'),('electron angular frequency',we,'rad/s'),('electron ordinary frequency',we/(2*mp.pi),'Hz'),('electron reduced Compton length',c0/we,'m'),('Planck length',lp,'m'),('Planck time',tp,'s'),('KK radius (calibrated)',r0,'m'),('KK first excitation',hb*c0/r0/(qe*10**9),'GeV'),('electron gravitational coupling',ag,'1'),('solar limb bend gamma=1',delta*180/mp.pi*3600,'arcsec'),('solar limb bend gamma=0',delta*90/mp.pi*3600,'arcsec'),('solar limb bend gamma=-1',0,'arcsec')]
with (R/'precision.csv').open('w',newline='',encoding='utf-8') as f:
    wr=csv.writer(f);wr.writerow(['quantity','value','unit']);wr.writerows((n,mp.nstr(val,16),unit) for n,val,unit in vals)
summary={'checks_total':len(checks),'passed':sum(x['pass'] for x in checks),'checks':checks,'scope':'model identities and numerical tests only, not empirical confirmation'}
(R/'verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print('SUMMARY',summary['passed'],'/',summary['checks_total'])
if summary['passed']!=summary['checks_total']:raise SystemExit(1)

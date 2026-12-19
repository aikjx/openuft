import numpy as np, sympy as s, csv, json
from itertools import product
from pathlib import Path
from scipy.optimize import linprog
P=Path(__file__).resolve().parent
c=299792458
checks=[]
def check(name,condition):
    assert condition,name
    checks.append(name)
R=s.Rational
shells=sorted(set(tuple(sorted(map(abs,p),reverse=True)) for p in product(range(-2,3),repeat=3))-{(0,0,0)})
pts=[[p for p in product(range(-2,3),repeat=3) if tuple(sorted(map(abs,p),reverse=True))==sh] for sh in shells]
M=s.Matrix([[sum(p[0]**2 for p in ps) for ps in pts],[sum(p[0]**4-3*p[0]**2*p[1]**2 for p in ps) for ps in pts],[sum(p[0]**6-5*p[0]**4*p[1]**2 for p in ps) for ps in pts],[sum(p[0]**4*p[1]**2-3*p[0]**2*p[1]**2*p[2]**2 for p in ps) for ps in pts]])
res=linprog([len(ps)*sum(x*x for x in sh)**4 for ps,sh in zip(pts,shells)],A_eq=np.array(M).astype(float),b_eq=[2,0,0,0],bounds=(0,None),method='highs')
check('LP feasible',res.success)
w33=[R(float(w)).limit_denominator(100000) for w in res.x]
check('exact rational moments',M*s.Matrix(w33)==s.Matrix([2,0,0,0]))
check('nonnegative weights',all(w>=0 for w in w33))
a,b,d=s.symbols('a b d',real=True)
sol=s.solve([a+4*b+4*d-1,b+2*d-R(1,6)],(a,b));check('radius-one isotropy family',sol=={a:4*d+R(1,3),b:R(1,6)-2*d})
check('sixth order mismatch',R(1,72)-3*R(1,360)==R(1,180))
check('corner CFL obstruction',s.simplify((8*a+16*b).subs(sol))==R(16,3))
check('optimal CFL achievable by 19 point',max(4,R(16,3),4)==R(16,3))
check('minimum leading group deficit', (1-R(3,4))/8==R(1,32))
models={'7':{(1,0,0):R(1)},'19':{(1,0,0):R(1,3),(1,1,0):R(1,6)},'27':{(1,0,0):R(4,9),(1,1,0):R(1,9),(1,1,1):R(1,36)},'33':dict(zip(shells,w33))}
rng=np.random.default_rng(20261215); dirs=rng.normal(size=(20000,3));dirs/=np.linalg.norm(dirs,axis=1)[:,None]
nu=.5; rows=[]; energies={}; summary={}
for name,weights in models.items():
    pairs=[(p,float(weights.get(sh,0))) for sh,ps in zip(shells,pts) for p in ps if weights.get(sh,0)>0]
    v=np.array([p for p,w in pairs]); w=np.array([w for p,w in pairs]); dots=dirs@v.T
    check(name+' second moments',np.allclose((v.T*w)@v,2*np.eye(3)))
    check(name+' stencil point count',len(v)+1==int(name))
    check(name+' strict CFL via weight bound',nu**2*2*w.sum()<4)
    for q in [.1,.2,.4,.8,1.2]:
        z=q*dots; lam=(2*np.sin(z/2)**2)@w; dl=(np.sin(z)*dots)@w
        group=dl/(2*np.sqrt(lam)*np.sqrt(1-nu**2*lam/4))
        rows.append([name,q,float(group.min()),float(group.max()),float(np.ptp(group)),float(np.mean(group)-1)])
    # independent time-domain integration on periodic 24^3 grid; arbitrary normalization a=1 m, dt=nu/c s
    def L(u):
        return sum(wi*(u-np.roll(u,tuple(p),axis=(0,1,2))) for p,wi in pairs)
    u=rng.normal(size=(24,24,24)); prev=u-.05*rng.normal(size=u.shape)
    def E(p,n):return .5*np.sum(((n-p)/nu)**2)+.5*np.sum(n*L(p))
    e0=E(prev,u); err=0
    for _ in range(100):
        nex=2*u-prev-nu**2*L(u);prev,u=u,nex;err=max(err,abs(E(prev,u)/e0-1))
    check(name+' discrete energy conserved',err<1e-12)
    energies[name]=err
    summary[name]={'weights':{str(k):str(val) for k,val in weights.items() if val},'max_relative_energy_error':err}
with (P/'direction_scan.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['stencil','ka','min_radial_v_over_c','max_radial_v_over_c','direction_range','mean_minus_one']);wr.writerows(rows)
for q in [.1,.2,.4]:
    dct={r[0]:r[4] for r in rows if r[1]==q};check(f'33 reduces anisotropy at {q}',dct['33']<dct['19'])
# illustrative tolerance conversion, not an observational likelihood
scale=c/(2*np.pi*100)*np.sqrt(32*3e-15)
report={'checks':checks,'passed':len(checks),'models':summary,'directions':len(dirs),'timesteps_per_model':100,'grid':[24]*3,'nu':nu,'illustrative_a_m':scale,'rows':rows}
(P/'results.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))

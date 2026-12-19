from pathlib import Path
import numpy as np, sympy as sp, json, csv, platform, sys
from scipy.linalg import expm
from scipy.integrate import quad, solve_bvp
import scipy
root=Path(__file__).resolve().parents[1]; out=root/'results'; out.mkdir(exist_ok=True)
rng=np.random.default_rng(20261215); checks=[]; metrics={}
def check(name, condition, detail=None):
    checks.append(dict(name=name,passed=bool(condition),detail=detail))
    if not condition: print('FAIL',name,detail)
eta=np.diag([-1.]+[1.]*13); P=np.diag([0.]*4+[1.]*10); Q=np.eye(14)-P; e=np.eye(14)[:,:4]
def comm(a,b):return a@b-b@a
def alg():
    z=rng.normal(size=(14,14))*.12
    return z-eta@z.T@eta
def proj(A,P):return A+comm(P,comm(A,P))
def err(a,b):return float(np.max(np.abs(a-b)))
rot=[]; boosts=[]
for i in range(14):
 for j in range(i+1,14):
    a=np.zeros((14,14)); a[i,j]=1; a[j,i]=-eta[i,i]*eta[j,j]
    (boosts if i==0 else rot).append(-np.trace(a@a)/2)
check('full Lie algebra count',len(rot)+len(boosts)==91)
check('78 positive rotation signs',len(rot)==78 and min(rot)==1)
check('13 negative boost signs',len(boosts)==13 and max(boosts)==-1)
maxes={x:0. for x in ['metric','projector','orthogonal','compatibility','curvature','covariance','mixed_removed','pure_mixed_curvature_cancel']}; minpos=float('inf')
for _ in range(300):
    U=expm(alg()); Ui=eta@U.T@eta; E=U@e; g=E.T@eta@E; p=np.eye(14)-E@np.linalg.inv(g)@E.T@eta; q=np.eye(14)-p
    a,b=alg(),alg(); F=comm(a,b); da,db=comm(a,p),comm(b,p); ah,bh=proj(a,p),proj(b,p)
    fhat=comm(ah,bh); fp=p@(F+comm(da,db))@p; fq=q@(F+comm(da,db))@q
    ua,ub=U@a@Ui,U@b@Ui
    vals={'metric':err(U.T@eta@U,eta),'projector':err(p@p,p),'orthogonal':err(p@E,np.zeros((14,4))),'compatibility':err(comm(ah,p),np.zeros((14,14))),'curvature':err(fhat,fp+fq),'covariance':err(proj(ua,U@P@Ui),U@proj(a,P)@Ui),'mixed_removed':err(p@ah@q,np.zeros((14,14)))}
    ma=p@a@q+q@a@p; mb=p@b@q+q@b@p
    vals['pure_mixed_curvature_cancel']=err(p@(comm(ma,mb)+comm(comm(ma,p),comm(mb,p)))@p,np.zeros((14,14)))
    for k,v in vals.items():maxes[k]=max(maxes[k],v)
    k=p@a@p; minpos=min(minpos,float(-np.trace(k@k)/2))
for k,v in maxes.items():check(k,v<1e-10,v)
check('compact trace energy positive in samples',minpos>0,minpos); metrics['projection_max_residuals']=maxes; metrics['projection_samples']=300; metrics['compact_norm_min']=minpos
# Infinitesimal varying projector: pure gauge transformed connection with local generator C.
maxvary=0.
for _ in range(100):
    a,C=alg(),alg(); U=expm(alg()); Ui=eta@U.T@eta; p=U@P@Ui; dp=comm(C,p); ap=U@a@Ui-C
    dpa=dp+comm(ap,p); ah=ap+comm(p,dpa)
    maxvary=max(maxvary,err(ah,U@proj(a,P)@Ui-C),err(dp+comm(ah,p),np.zeros((14,14))))
check('local gauge connection transformation',maxvary<1e-10,maxvary)
# BPS monopole: scalar in inverse metres, dimensionless gauge g, x=g v r.
x=sp.symbols('x',positive=True); h=sp.coth(x)-1/x; w=x/sp.sinh(x)
check('BPS h equation',sp.simplify(sp.diff(h,x)-(1-w*w)/x**2)==0)
check('BPS w equation',sp.simplify(sp.diff(w,x)+w*h)==0)
check('origin h slope',sp.series(h,x,0,4).removeO().coeff(x,1)==sp.Rational(1,3))
check('origin w curvature',sp.limit((w-1)/x**2,x,0)==-sp.Rational(1,6))
def profile(r):
    if r<1e-3:
        h=r/3-r**3/45+2*r**5/945; w=1-r*r/6+7*r**4/360
    elif r>350:h=1-1/r;w=0.
    else:h=1/np.tanh(r)-1/r;w=r/np.sinh(r)
    return h,w
def integrand(r):
    h,w=profile(r);return (1-w*w)**2/r**2+2*w*w*h*h
rows=[]
for R in [2,5,10,20,50,100,200]:
    energy,qe=quad(integrand,0,R,epsabs=1e-11,epsrel=1e-11);h,w=profile(R); exact=h*(1-w*w)
    rows.append([R,energy,exact,energy+1/R]); check(f'BPS surface identity R={R}',abs(energy-exact)<1e-10,abs(energy-exact))
with (out/'bps_energy.csv').open('w') as f:
    wr=csv.writer(f);wr.writerow(['radius_gvr','energy_over_bound','surface_value','tail_corrected_energy']);wr.writerows(rows)
energy,qe=quad(integrand,0,np.inf,epsabs=1e-10);check('BPS total energy',abs(energy-1)<1e-9,energy);metrics['bps_energy_normalized']=energy
# Independent non-BPS radial BVP, potential lambda/(4g²)*(h²-1)^2.
# h''+2h'/r=2w²h/r²+beta*h*(h²-1), w''=w*(w²-1)/r²+w*h²
bvp=[]; r=np.geomspace(1e-3,30,750); H=np.array([profile(t)[0] for t in r]); W=np.array([profile(t)[1] for t in r]); y=np.vstack([H,(1-W*W)/r**2,W,-W*H])
for beta in [0.,.05,.25,1.]:
    def fun(r,y):
        h,hp,w,wp=y;return np.vstack([hp,2*w*w*h/r**2+beta*h*(h*h-1)-2*hp/r,wp,w*(w*w-1)/r**2+w*h*h])
    def bc(a,b):
        # regular-origin expansions; at R use BPS scalar Robin (beta=0) or massive tail Robin
        return np.array([a[1]-a[0]/r[0],a[3]-2*(a[2]-1)/r[0],b[1]+(np.sqrt(2*beta)+1/r[-1])*(b[0]-1),b[2]])
    sol=solve_bvp(fun,bc,r,y,tol=2e-7,max_nodes=30000)
    check(f'nonlinear radial BVP beta={beta}',sol.success,str(sol.message)); y=sol.sol(r)
    def dens(t):
        h,hp,w,wp=sol.sol(t);return .5*t*t*hp*hp+w*w*h*h+wp*wp+(w*w-1)**2/(2*t*t)+beta*t*t*(h*h-1)**2/4
    en=quad(dens,r[0],r[-1],epsabs=1e-8,limit=300)[0]+1/(2*r[-1]);
    if beta==0:en+=.5*r[-1]*(1-sol.y[0,-1])**2
    bvp.append([beta,sol.success,sol.x.size,en,float(np.max(sol.rms_residuals)),float(sol.sol(1)[0])]); check(f'BVP energy bound beta={beta}',en>=1-1e-5,en)
    if beta==0:check('BVP analytic profile',np.max(np.abs(y[0]-H))<1e-5,float(np.max(np.abs(y[0]-H))))
with (out/'radial_bvp.csv').open('w') as f:
    wr=csv.writer(f);wr.writerow(['lambda_over_g_squared','success','nodes','energy_over_BPS_approx','max_rms_residual','h_at_1']);wr.writerows(bvp)
metrics['bvp']=bvp
# Gauge running illustrative inputs at MZ (SU5 normalization)
MZ=91.1876; a0=1/np.array([.01695,.0338,.1179]); b=np.array([4.1,-19/6,-7.]); slope=-b/(2*np.pi)
pairs=[]
for i,j in [(0,1),(0,2),(1,2)]:
    t=(a0[j]-a0[i])/(slope[i]-slope[j]); vals=a0+slope*t
    pairs.append(dict(pair=f'{i+1}-{j+1}',energy_GeV=float(MZ*np.exp(t)),inverse_couplings=vals.tolist(),spread=float(np.ptp(vals))))
check('one-loop pair crossings distinct',min(p['spread'] for p in pairs)>1);metrics['RG_crossings']=pairs
with (out/'running.csv').open('w') as f:
    wr=csv.writer(f);wr.writerow(['energy_GeV','alpha1_inv','alpha2_inv','alpha3_inv']);
    for mu in np.geomspace(MZ,1e19,200):wr.writerow([mu,*(a0+slope*np.log(mu/MZ))])
# SI energy conversion, dimensional audit
c=299792458; hb=6.62607015e-34/(2*np.pi); G=6.67430e-11; Lp=np.sqrt(hb*G/c**3); g=.7; v=1e15*1.602176634e-10/(hb*c) # 10^15 GeV in inverse m
m=4*np.pi*hb*v/(g*c); R=1/(g*v); compact=2*G*m/(R*c*c)
check('monopole SI dimensionless compactness identity',np.isclose(compact,8*np.pi*(Lp*v)**2,rtol=1e-14,atol=0));metrics['SI_example']={'c_m_s':c,'hbar_J_s':hb,'v_inverse_m':v,'g':g,'mass_kg':m,'core_scale_m':R,'compactness':compact,'mass_GeV_over_c2':m*c*c/1.602176634e-10}
# Mass dimension in SI (M,L,T): c^a hbar^b cannot give G
A=sp.Matrix([[0,1],[1,2],[-1,-1]]); target=sp.Matrix([-1,3,-2]);check('c,hbar alone cannot construct G',A.rank()!=A.row_join(target).rank())
metrics['versions']={'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__,'sympy':sp.__version__}
report={'passed':sum(c['passed'] for c in checks),'total':len(checks),'checks':checks,'metrics':metrics}
(out/'report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));print(json.dumps({'passed':report['passed'],'total':report['total'],'metrics':metrics},indent=2));sys.exit(0 if report['passed']==report['total'] else 1)

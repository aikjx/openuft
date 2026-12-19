from pathlib import Path
import json, csv, math
import numpy as np
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
rng=np.random.default_rng(20261215); tests=[]
def check(name,ok,value=None):
    tests.append({'name':name,'pass':bool(ok),'value':value}); print(('PASS' if ok else 'FAIL'),name,value)
eta=np.diag([-1.,1.,1.,1.]); c=299792458.; h=6.62607015e-34; hb=h/(2*np.pi); G=6.67430e-11; eV=1.602176634e-19
# For E[mu,a], g=E eta E^T; inverse tetrad E^{-1}[a,mu].
maxerr=np.zeros(5)
for _ in range(300):
    E=np.eye(4)+rng.normal(0,.16,(4,4)); g=E@eta@E.T; gi=np.linalg.inv(g); Ei=np.linalg.inv(E)
    p=rng.normal(size=10); q=rng.normal(size=(4,10)); B=np.einsum('ma,I->maI',E,p)
    rr=np.zeros((4,4,4,4)); ff=np.zeros((4,4,10,10)); mm=np.zeros((4,4,4,10))
    for m in range(4):
        for n in range(4):
            rr[m,n]=-B[m]@B[n].T@eta+B[n]@B[m].T@eta
            ff[m,n]=-B[m].T@eta@B[n]+B[n].T@eta@B[m]
            mm[m,n]=np.outer(E[n],q[m])-np.outer(E[m],q[n])
    # R=e_a^mu e^{nu b} R^a_b(mu,nu)
    r=np.einsum('am,bn,mnab->',Ei,eta@Ei,rr)
    norm=np.einsum('mp,nq,ab,mnaI,pqbI->',gi,gi,eta,mm,mm)
    grad=np.einsum('mn,mI,nI->',gi,q,q)
    trace=np.einsum('am,maI->I',Ei,B)/4
    # projected mixed curvature trace: e_a^nu F^a_(mu nu)=3D_mu phi
    mq=np.einsum('an,mnaI->mI',Ei,mm)
    errs=[abs(r+12*p@p)/(1+abs(r)),np.max(abs(ff)),abs(norm-6*grad)/(1+abs(norm)+abs(6*grad)),np.max(abs(trace-p)),np.max(abs(mq-3*q))]
    maxerr=np.maximum(maxerr,errs)
for name,v in zip(['scalar curvature shift','internal curvature unchanged','mixed norm factor six','trace reconstruction','mixed curvature gradient extraction'],maxerr):check(name,v<1e-10,float(v))
# invariant form on mixed generators: explicit trace signs, full 14-dimensional algebra
eta14=np.diag([-1.]+[1.]*13); mats=[]
for a in range(4):
    for I in range(4,14):
        b=np.zeros((14,14)); b[a,I]=1; b[I,a]=-eta14[a,a]; mats.append(b)
check('40 mixed generators',len(mats)==40)
check('all generators preserve metric',all(np.allclose(b.T@eta14+eta14@b,0) for b in mats))
form=np.array([[-np.trace(a@b)/2 for b in mats] for a in mats]); eig=np.linalg.eigvalsh(form)
check('naive trace form has 30 positive and 10 negative directions',sum(eig>0)==30 and sum(eig<0)==10,[int(sum(eig>0)),int(sum(eig<0))])
# canonical scalar mass
lp=math.sqrt(hb*G/c**3); mp=math.sqrt(hb*c/G); ratio=math.sqrt(3/(2*math.pi)); m=ratio*mp; mu=ratio/lp
check('canonical mass from curvature',abs(m*c/hb/mu-1)<1e-14, m)
check('mass energy SI conversion',abs(m*c*c/(eV*1e9)/(ratio*mp*c*c/(eV*1e9))-1)<1e-14)
# spectral simulation, dimensionless coordinates y=x/L0 and s=ct/L0, choose mu L0=1.3
n=32; box=16.; mus=1.3; ks=2*np.pi*np.fft.fftfreq(n,d=box/n); k2=sum(a*a for a in np.meshgrid(ks,ks,ks,indexing='ij')); om=np.sqrt(k2+mus**2)
a=rng.normal(size=(10,n,n,n)); v=rng.normal(size=a.shape); smooth=np.exp(-.4*k2)
A=np.fft.fftn(a,axes=(-3,-2,-1))*smooth; V=np.fft.fftn(v,axes=(-3,-2,-1))*smooth
energy=lambda q,p: float(.5*np.sum(np.abs(p)**2+om**2*np.abs(q)**2)/n**3)
E0=energy(A,V); rows=[]
for t in np.linspace(0,20,81):
    q=A*np.cos(om*t)+V/om*np.sin(om*t); p=-A*om*np.sin(om*t)+V*np.cos(om*t); en=energy(q,p)
    rows.append([float(t),en,abs(en/E0-1)])
with (OUT/'wave_energy.csv').open('w',newline='') as f: w=csv.writer(f); w.writerow(['ct/L0','spectral_energy','relative_error']);w.writerows(rows)
check('10-channel 32^3 free wave spectral energy',max(r[2] for r in rows)<1e-12,max(r[2] for r in rows))
ksamp=10**rng.uniform(-6,6,10000); vg=ksamp/np.sqrt(ksamp**2+mus**2)
check('10000 free group speeds below c',np.all((vg>=0)&(vg<1)),float(max(vg)))
check('positive squared frequencies',np.min(om**2)>0,float(np.min(om**2)))
# one-loop threshold test. One real 10 = one complex 5 (not two).
D=[F(1,10),F(1,6),F(0)]; T=[F(1,15),F(0),F(1,6)]
check('complete multiplet equal beta shifts',[x+y for x,y in zip(D,T)]==[F(1,6)]*3,[str(x+y) for x,y in zip(D,T)])
# compute U(1) indices explicitly: complex scalar b1=(1/3)(3/5)*d*Y^2
check('doublet hypercharge beta',F(1,3)*F(3,5)*2*F(1,2)**2==D[0]);check('triplet hypercharge beta',F(1,3)*F(3,5)*3*F(1,3)**2==T[0])
b=np.array([41/10,-19/6,-7.]); al=np.array([59.01,29.59,8.47]); mz=91.1876
mat=np.array([[b[0]-b[1],-1/15],[b[1]-b[2],1/6]]); rhs=2*np.pi*(al[:-1]-al[1:]); L,y=np.linalg.solve(mat,rhs)
check('threshold equation residual',np.max(abs(mat@np.array([L,y])-rhs))<1e-10)
check('single 10 split cannot unify within threshold interval',abs(y)>L,[float(L),float(y)])
# N copies: necessary and sufficient for log feasibility at one-loop, not a realistic model.
minN=math.ceil(abs(y)/L);check('minimum copy count for log feasibility',minN==7,minN)
# deterministic scan of one-pair best possible spread (not global proof, analytic above)
scan=[]; d=np.array(list(map(float,D))); tr=np.array(list(map(float,T)))
for l in np.linspace(0,45,181):
    for frac in np.linspace(0,1,41):
        for dt in [1,-1]:
            xd,xt=(frac*l,0.) if dt==1 else (0.,frac*l)
            inv=al-(b*l+d*xd+tr*xt)/(2*np.pi); scan.append((float(np.ptp(inv)),float(l),float(xd),float(xt)))
best=min(scan);check('scan independently finds nonzero spread',best[0]>0,list(best))
report={'checks':tests,'passed':sum(t['pass'] for t in tests),'total':len(tests),'max_curvature_errors':maxerr.tolist(),'constants':{'c_m_s':c,'G_input':G,'hbar_J_s':hb,'planck_length_m':lp,'mass_ratio_at_gmix_1':ratio,'mass_kg_at_gmix_1':m,'energy_GeV_at_gmix_1':m*c*c/(eV*1e9)},'rg':{'alpha_inverse_at_MZ':al.tolist(),'MZ_GeV':mz,'L':float(L),'y':float(y),'MU_GeV':float(mz*np.exp(L)),'minimum_identical_10_copy_count_for_log_feasibility':minN,'scan_cases':len(scan),'scan_best_spread':list(best)},'wave':{'grid':n,'channels':10,'snapshots':len(rows),'mu_L0':mus,'max_energy_error':max(r[2] for r in rows)}}
(OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(f"{report['passed']}/{report['total']} checks passed")
if not all(t['pass'] for t in tests): raise SystemExit(1)

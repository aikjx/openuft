from pathlib import Path
import numpy as np, sympy as sp, mpmath as mp, json,csv
from scipy.integrate import solve_ivp
P=Path(__file__).resolve().parent
checks={}
def check(k,v):
    checks[k]=bool(v)
    if not v: raise AssertionError(k)
# Exact rank/sign of static force for particle/antiparticle
A,B=sp.symbols('A B',positive=True)
C=sp.Matrix([[A-B,-A-B],[-A-B,A-B]])
check('determinant',sp.factor(C.det())==-4*A*B)
check('charge_even_eigenmode',C*sp.Matrix([1,1])==-2*B*sp.Matrix([1,1]))
check('charge_odd_eigenmode',C*sp.Matrix([1,-1])==2*A*sp.Matrix([1,-1]))
check('both_channels_required',C.rank()==2)
# SI, rounded CODATA 2022 inputs
mp.mp.dps=90
c=mp.mpf(299792458); h=mp.mpf('6.62607015e-34'); hb=h/(2*mp.pi)
G=mp.mpf('6.67430e-11'); me=mp.mpf('9.1093837139e-31'); alpha=mp.mpf('7.2973525643e-3')
a=alpha*hb*c; b=G*me**2
mat=mp.matrix([[a-b,-a-b],[-a-b,a-b]])
check('90digit_det',abs(mp.det(mat)/(-4*a*b)-1)<mp.mpf('1e-44'))
check('scale_separation',a/b>mp.mpf('1e42'))
# Rank and inertia bound for random signed Gram matrices, numerical illustration only
rng=np.random.default_rng(20261215)
max_rec=0.; total=0
for _ in range(1000):
    n=int(rng.integers(2,9)); p=int(rng.integers(0,5)); m=int(rng.integers(0,5))
    V=rng.normal(size=(n,p)); S=rng.normal(size=(n,m)); K=V@V.T-S@S.T
    vals,U=np.linalg.eigh(K); tol=1e-10*max(1,np.max(abs(vals)))
    ip=vals>tol; im=vals<-tol
    assert np.sum(ip)<=p and np.sum(im)<=m
    R=U[:,ip]@np.diag(vals[ip])@U[:,ip].T+U[:,im]@np.diag(vals[im])@U[:,im].T
    max_rec=max(max_rec,float(np.max(abs(K-R)))); total+=1
check('1000_signed_gram_inertia',total==1000)
check('spectral_reconstruction',max_rec<1e-10)
# Pointwise energy flux bound for scalar/gauge fields in orthonormal frame (dimensionless derivatives)
max_flux=0.
for _ in range(10000):
    t=rng.normal(size=3); d=rng.normal(size=(3,3)); E=rng.normal(size=3); Bv=rng.normal(size=3); f=np.exp(rng.uniform(-6,6)); pot=rng.uniform(0,1)
    eps=.5*(t@t+np.sum(d*d)+f*(E@E+Bv@Bv))+pot
    flux=-(t@d)+f*np.cross(E,Bv)
    max_flux=max(max_flux,float(np.linalg.norm(flux)/eps))
check('10000_energy_flux_samples',max_flux<=1+1e-12)
# Nonlinear 1D Hamiltonian dynamics of scalar plus transverse gauge polarization, periodic box.
# Length unit L, time unit L/c; fields rescaled by L. f(s)=exp(2 beta s).
rows=[]; runs=[]
for N in (128,256):
    L=2*np.pi; dx=L/N; x=np.arange(N)*dx; beta=.3; m0=.7; lam=.25
    def parts(y): return np.split(y,4)
    def grad(q): return (np.roll(q,-1)-q)/dx
    def div(q): return (q-np.roll(q,1))/dx
    def rhs(t,y):
        s,A,ps,pA=parts(y); f=np.exp(2*beta*s); fl=np.exp(beta*(s+np.roll(s,-1))); ga=grad(A); z=fl*ga**2
        return np.concatenate([ps,pA/f,div(grad(s))-m0*m0*s-lam*s**3+beta*pA*pA/f-.5*beta*(z+np.roll(z,1)),div(fl*ga)])
    def energy(y):
        s,A,ps,pA=parts(y); f=np.exp(2*beta*s); fl=np.exp(beta*(s+np.roll(s,-1)))
        Es=dx*np.sum(.5*ps**2+.5*grad(s)**2+.5*m0*m0*s*s+lam*s**4/4)
        Ea=dx*np.sum(.5*pA*pA/f+.5*fl*grad(A)**2)
        return Es,Ea
    y0=np.concatenate([np.zeros(N),.8*np.cos(2*x),np.zeros(N),np.zeros(N)])
    sol=solve_ivp(rhs,(0,10),y0,t_eval=np.linspace(0,10,201),method='DOP853',rtol=2e-10,atol=2e-12)
    check(f'solve_{N}',sol.success)
    ens=np.array([energy(y) for y in sol.y.T]); tot=ens.sum(axis=1); drift=np.max(abs(tot/tot[0]-1)); transfer=np.max(ens[:,0]/tot[0]);
    check(f'energy_{N}',drift<1e-7); check(f'interaction_{N}',transfer>.01)
    for t,(es,ea) in zip(sol.t,ens): rows.append([N,t,es,ea,es+ea])
    runs.append({'nodes':N,'energy_initial':float(tot[0]),'max_relative_energy_drift':float(drift),'peak_scalar_energy_fraction':float(transfer),'final_scalar_energy_fraction':float(ens[-1,0]/tot[0]),'nfev':sol.nfev})
check('mesh_transfer_agreement',abs(runs[0]['peak_scalar_energy_fraction']-runs[1]['peak_scalar_energy_fraction'])<.005)
with (P/'energy_exchange.csv').open('w',newline='') as f:
    w=csv.writer(f); w.writerow(['nodes','ct_over_L0','scalar_energy','gauge_energy','total_energy']); w.writerows(rows)
# MICROSCOPE published summary only; conservative illustrative 2sigma absolute envelope, independence assumption
eta=1.5+2*np.hypot(2.3,1.5)
report={'checks':checks,'passed':sum(checks.values()),'total':len(checks),'signed_gram_trials':total,'max_reconstruction_residual':max_rec,'energy_flux_trials':10000,'max_sampled_flux_ratio':max_flux,'SI':{'c_m_s':str(c),'alpha':str(alpha),'G':str(G),'electron_mass_kg':str(me),'A_J_m':mp.nstr(a,18),'B_J_m':mp.nstr(b,18),'A_over_B':mp.nstr(a/b,18),'eigen_even_J_m':mp.nstr(-2*b,18),'eigen_odd_J_m':mp.nstr(2*a,18),'relative_rank1_spectral_error':mp.nstr(b/a,18)},'simulation':runs,'microscope_summary_illustrative_abs_2sigma_envelope':float(eta*1e-15)}
(P/'results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))

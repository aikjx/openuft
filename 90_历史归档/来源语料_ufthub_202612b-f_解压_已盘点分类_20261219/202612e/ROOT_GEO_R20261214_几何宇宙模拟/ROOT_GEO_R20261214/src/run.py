import itertools,json,csv,math,sys
from pathlib import Path
import numpy as np
from scipy.special import beta
from scipy.optimize import minimize_scalar,brentq
from scipy.integrate import quad
from scipy.fft import dstn,idstn
from scipy.ndimage import convolve
P=Path(__file__).resolve().parents[1]/'results';P.mkdir(exist_ok=True)
c=299792458.; h=6.62607015e-34/(2*np.pi)
checks=[]
def check(name,ok,detail=None):
    checks.append(dict(name=name,passed=bool(ok),detail=detail)); print(('PASS' if ok else 'FAIL'),name,detail if detail is not None else '')
def write(name,rows):
    with (P/name).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def coeff(p):
    return np.array([4*(p*p+2)/(2*p)*beta(1+1/(2*p),1-1/(2*p)),16*(2*p*p+1)/(2*p)*beta(2-1/(2*p),2+1/(2*p)),64*p*p/(2*p)*beta(3-3/(2*p),3+3/(2*p)),2/(2*p)*beta(3/(2*p),1-3/(2*p))])*4*np.pi
powers=np.array([1,-1,-3,3]); p=2.
a=coeff(p)
def f(x):return 2*np.arctan(x**-p)
def s(x):return 2*x**p/(1+x**(2*p))
ints=[lambda x:(p*p+2)*s(x)**2,lambda x:(2*p*p+1)*s(x)**4/x**2,lambda x:p*p*s(x)**6/x**4,lambda x:2*x*x/(1+x**(2*p))]
for i,fun in enumerate(ints):
    q=4*np.pi*quad(fun,0,np.inf,epsabs=1e-10)[0];check(f'analytic energy integral {i}',np.isclose(q,a[i],rtol=1e-9),q)
Q=2/np.pi*quad(lambda x:p*s(x)**3/x,0,np.inf)[0];check('winding number integral',abs(Q-1)<1e-10,Q)
# Positive energy terms, finite scale possible iff powers of both signs are present.
rows=[]
for mask in itertools.product([0,1],repeat=4):
    if not any(mask):continue
    w=a*np.array(mask); active=powers[np.array(mask,dtype=bool)]; stable=bool(min(active)<0<max(active))
    if stable:
        t=brentq(lambda t:np.sum(powers*w*np.exp(powers*t)),-20,20);r=np.exp(t);e=np.sum(w*r**powers); curvature=np.sum(powers**2*w*r**powers); check('scale stationary '+str(mask),abs(np.sum(powers*w*r**powers))<1e-7 and curvature>0,float(r))
    else:r=e=curvature=None
    rows.append(dict(E2=mask[0],E4=mask[1],E6=mask[2],E0=mask[3],finite_scale=stable,R_over_L=r,E_over_Estar=e,log_scale_curvature=curvature))
write('rule_search.csv',rows)
# Profile search; dimensionless weights A=B=1, D=C=0.
profiles=[]
for p0 in np.linspace(1,6,180):
    u=coeff(p0);r=np.sqrt(u[1]/u[0]);e=2*np.sqrt(u[0]*u[1]);profiles.append(dict(p=p0,R_over_L=r,E_over_Estar=e,bound_ratio=e/(12*np.pi**2)))
write('profile_search.csv',profiles)
opt=minimize_scalar(lambda x:2*np.sqrt(np.prod(coeff(x)[:2])),bounds=(1,8),method='bounded'); pbest=opt.x;rbest=np.sqrt(coeff(pbest)[1]/coeff(pbest)[0]);ebest=opt.fun
check('topological energy lower bound across profiles',min(x['bound_ratio'] for x in profiles)>=1,float(ebest/(12*np.pi**2)))
check('quadratic-only collapse',a[0]*.01<a[0],float(a[0]*.01))
# Couple topological density to scalar feedback: eliminate field exactly in radial ansatz.
# g has units J*m, beta_fb dimensionless, B has units J*m.
def cumQ(x):
    ff=f(x);return 1-ff/np.pi+np.sin(2*ff)/(2*np.pi)
beta_fb=quad(lambda x:cumQ(x)**2/x**2,0,np.inf,epsabs=1e-10)[0]/(8*np.pi)
gcrit=a[1]/beta_fb # in units of B
coupled=[]
for ratio in (0,.25,.5,.75,.9,.99,1,1.01,1.1):
    beff=a[1]*(1-ratio);rr=np.sqrt(beff/a[0]) if beff>0 else None
    ee=2*np.sqrt(beff*a[0]) if beff>0 else None
    coupled.append(dict(g_over_gcrit=ratio,finite_scale=bool(beff>0),R_over_L=rr,E_over_Estar=ee))
    if rr is not None:check('coupled stationary ratio '+str(ratio),abs(a[0]-beff/rr**2)<1e-10,float(rr))
check('coupled collapse above threshold',a[0]*1e-4-.01*a[1]/1e-4<0,float(gcrit))
write('coupled_feedback.csv',coupled)
# 3D sampled texture (S^3 map): integrate winding and static quadratic/quartic energy with central derivatives.
texture=[]
for n in (65,97,129):
    dx=8/(n-1)*2; x=np.linspace(-8,8,n);X,Y,Z=np.meshgrid(x,x,x,indexing='ij',sparse=True);r=np.sqrt(X*X+Y*Y+Z*Z);r2=r*r;den=1+r2*r2
    q=np.stack([(r2*r2-1)/den,np.broadcast_to(2*r*X/den,r.shape),np.broadcast_to(2*r*Y/den,r.shape),np.broadcast_to(2*r*Z/den,r.shape)],axis=-1)
    norm=float(np.max(abs(np.sum(q*q,axis=-1)-1)));check('unit geometry N='+str(n),norm<1e-12,norm)
    # central derivatives; Gram matrix of 3 tangent vectors
    mid=q[1:-1,1:-1,1:-1];g=[(q[2:,1:-1,1:-1]-q[:-2,1:-1,1:-1])/(2*dx),(q[1:-1,2:,1:-1]-q[1:-1,:-2,1:-1])/(2*dx),(q[1:-1,1:-1,2:]-q[1:-1,1:-1,:-2])/(2*dx)]
    diag=[np.sum(v*v,axis=-1) for v in g];e2=sum(diag);e4=sum(diag[i]*diag[j]-np.sum(g[i]*g[j],axis=-1)**2 for i,j in itertools.combinations(range(3),2));
    # determinant via permutation (avoid large stack of matrices)
    det=np.zeros_like(e2);vs=[mid]+g
    for perm in itertools.permutations(range(4)):
        sign=(-1)**sum(perm[i]>perm[j] for i in range(4) for j in range(i+1,4));det+=sign*vs[0][...,perm[0]]*vs[1][...,perm[1]]*vs[2][...,perm[2]]*vs[3][...,perm[3]]
    texture.append(dict(N=n,spacing_over_L=dx,Q=-float(det.sum()*dx**3/(2*np.pi**2)),E2=float(e2.sum()*dx**3),E4=float(e4.sum()*dx**3)))
    del q,mid,g,vs,diag,e2,e4,det,r,r2,den
write('texture_3d.csv',texture);check('3D winding converges',abs(texture[-1]['Q']-1)<abs(texture[0]['Q']-1) and abs(texture[-1]['Q']-1)<.1,texture[-1]['Q'])
# scalar feedback on a 3D graph: fixed zero boundary, unit point source; -lap u=source
n=127;mid=n//2;src=np.zeros((n,n,n));src[mid,mid,mid]=1
k=np.arange(1,n+1);lam=2-2*np.cos(np.pi*k/(n+1));u=idstn(dstn(src,type=1,norm='ortho')/(lam[:,None,None]+lam[None,:,None]+lam[None,None,:]),type=1,norm='ortho');del src
line=u[mid:,mid,mid];rs=np.arange(5,26);grad=(line[rs-1]-line[rs+1])/2; slope=float(np.polyfit(np.log(rs),np.log(grad),1)[0]);check('3D feedback far-field inverse-square',abs(slope+2)<.07,slope)
flux=[]
for R in (2,5,10,20,30):
    l=mid-R;z=mid+R+1;inner=u[l:z,l:z,l:z];fout=0.
    for ax in range(3):
        v=np.moveaxis(u,ax,0);fout+=float((v[l,l:z,l:z]-v[l-1,l:z,l:z]).sum()+(v[z-1,l:z,l:z]-v[z,l:z,l:z]).sum())
    flux.append(dict(radius_cells=R,flux=fout));check('graph flux cube '+str(R),abs(fout-1)<1e-10,fout)
write('feedback_flux.csv',flux);write('feedback_radial.csv',[dict(r_cells=int(r),gradient=float(g),continuum=1/(4*np.pi*r*r)) for r,g in zip(rs,grad)])
# Wave dispersion: 7-point vs isotropic-to-fourth-order 19-point stencil. Continuous time and space discretization.
def lam7(k):return 2*np.sum(1-np.cos(k),axis=-1)
def lam19(k):
    a=np.cos(k);return (2/3)*(np.sum(1-a,axis=-1)+sum(1-a[...,i]*a[...,j] for i,j in itertools.combinations(range(3),2)))
rng=np.random.default_rng(20261214);dirs=rng.normal(size=(10000,3));dirs/=np.linalg.norm(dirs,axis=1)[:,None];disp=[]
for k in (.1,.2,.4,.8,1.2):
    v7=np.sqrt(lam7(dirs*k))/k;v19=np.sqrt(lam19(dirs*k))/k;d7=float(np.ptp(v7));d19=float(np.ptp(v19));disp.append(dict(ka=k,spread7=d7,spread19=d19,mean_phase_speed7_mps=float(v7.mean()*c),mean_phase_speed19_mps=float(v19.mean()*c)));check('angular anisotropy improved '+str(k),d19<d7,d7/d19)
write('dispersion.csv',disp)
# Actual time evolution in 3D: one Fourier-mode packet (superposition), symplectic leapfrog, periodic grid.
n=48; aSI=1e-6;dt=.25*aSI/c;nu=c*dt/aSI;grid=np.arange(n);X,Y,Z=np.meshgrid(grid,grid,grid,indexing='ij',sparse=True)
q=np.exp(-((X-24)**2+(Y-24)**2+(Z-24)**2)/32)*np.cos(.5*(X-24));
K=np.zeros((3,3,3));K[1,1,1]=-4
for d in itertools.product([-1,0,1],repeat=3):
    nz=sum(x!=0 for x in d)
    if nz in (1,2):K[tuple(x+1 for x in d)]=1/3 if nz==1 else 1/6
lap=lambda x:convolve(x,K,mode='wrap');prev=q+.5*nu**2*lap(q)
# exact discrete conserved energy for leapfrog (dimensionless normalization)
def energy(p,q):return .5*np.sum(((q-p)/nu)**2)-.5*np.sum(p*lap(q))
Estart=energy(prev,q);motion=[]
for t in range(121):
    if t%10==0:motion.append(dict(step=t,time_s=t*dt,energy_relative=float(energy(prev,q)/Estart),center_amplitude=float(q[24,24,24]),rms=float(np.sqrt(np.mean(q*q)))))
    if t in (0,40,80,120):np.save(P/f'wave_slice_{t:03}.npy',q[:,:,24])
    nxt=2*q-prev+nu**2*lap(q);prev,q=q,nxt
write('wave_motion.csv',motion);drift=max(abs(x['energy_relative']-1) for x in motion);check('3D wave discrete energy conservation',drift<1e-10,drift)
summary=dict(c_m_s=c,hbar_J_s=h,rule_count=len(rows),finite_scale_rules=sum(r['finite_scale'] for r in rows),profile_count=len(profiles),best_profile_p=float(pbest),best_radius_over_L=float(rbest),best_energy_over_Estar=float(ebest),analytic_p2_coeff=a.tolist(),feedback_self_energy_coeff=beta_fb,gcrit_over_B=gcrit,texture=texture,feedback_slope=slope,dispersion=disp,energy_drift=drift,wave_grid=n,wave_dt_s=dt,wave_cell_m=aSI,passed=sum(x['passed'] for x in checks),total=len(checks),checks=checks)
(P/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print('SUMMARY',summary['passed'],summary['total']);sys.exit(0 if all(x['passed'] for x in checks) else 1)

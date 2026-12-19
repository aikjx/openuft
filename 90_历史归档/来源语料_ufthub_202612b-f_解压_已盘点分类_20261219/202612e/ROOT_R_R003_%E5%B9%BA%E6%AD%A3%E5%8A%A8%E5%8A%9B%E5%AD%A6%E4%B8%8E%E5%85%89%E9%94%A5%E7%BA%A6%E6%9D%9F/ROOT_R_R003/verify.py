import numpy as np
from scipy.spatial import ConvexHull
from itertools import product
import json,csv,math
from pathlib import Path
P=Path(__file__).resolve().parent
c=299792458; hbar=6.62607015e-34/(2*np.pi)
rng=np.random.default_rng(20261215)
I=np.eye(2,dtype=complex); s=[np.array([[0,1],[1,0]],complex),np.array([[0,-1j],[1j,0]]),np.diag([1,-1]).astype(complex)]
A=np.array([np.kron(s[0],x) for x in s]+[np.kron(s[2],I)])
Id=np.eye(4,dtype=complex)
checks={}
def check(name,cond):
    checks[name]=bool(cond)
    if not cond: raise AssertionError(name)
def expj(t,M): return np.cos(t)*Id-1j*np.sin(t)*M
def coeff(q,mu):
    x,y,z=q; C=np.cos(mu)
    return C*np.cos(x)*np.cos(y)*np.cos(z),np.array([C*np.cos(y)*np.cos(z)*np.sin(x),C*np.cos(z)*np.sin(y),C*np.sin(z),np.sin(mu)])
def walk(q,mu):
    a,b=coeff(q,mu); return a*Id-1j*np.einsum('i,ijk->jk',b,A)
def product_walk(q,mu):
    X,Y,Z=[expj(t/2,M) for t,M in zip(q,A[:3])]; return X@Y@Z@expj(mu,A[3])@Z@Y@X
def velocity(q,mu):
    s0=np.sin(q); c0=np.cos(q); u=np.cos(mu)*np.prod(c0); den=np.sqrt(max(0,1-u*u))
    return np.cos(mu)*s0*np.array([c0[1]*c0[2],c0[0]*c0[2],c0[0]*c0[1]])/den
check('Clifford relations',max(np.linalg.norm(A[i]@A[j]+A[j]@A[i]-2*(i==j)*Id) for i,j in product(range(4),repeat=2))<1e-14)
errs=[]; vmax=0.; opmax=0.; slopeerr=0.
for q,mu in zip(rng.uniform(-np.pi,np.pi,(3000,3)),rng.uniform(0,.8,3000)):
    U=walk(q,mu); a,b=coeff(q,mu); target=np.array([a-1j*np.linalg.norm(b)]*2+[a+1j*np.linalg.norm(b)]*2)
    ev=np.linalg.eigvals(U)
    errs.append([np.linalg.norm(U-product_walk(q,mu)),np.linalg.norm(U.conj().T@U-Id),max(min(abs(e-target)) for e in ev)])
    vg=velocity(q,mu); vmax=max(vmax,np.linalg.norm(vg))
    n=rng.normal(size=3); n/=np.linalg.norm(n); eps=1e-5
    der=(walk(q+eps*n,mu)-walk(q-eps*n,mu))/(2*eps)
    W=1j*U.conj().T@der; opmax=max(opmax,np.max(np.abs(np.linalg.eigvalsh((W+W.conj().T)/2)))/np.sum(abs(n)))
    th=lambda x:np.arccos(np.clip(coeff(x,mu)[0],-1,1))
    slopeerr=max(slopeerr,abs((th(q+eps*n)-th(q-eps*n))/(2*eps)-vg@n))
mx=np.max(errs,axis=0); check('sandwich closed form',mx[0]<1e-12);check('unitarity',mx[1]<1e-12);check('double eigenphases',mx[2]<1e-12);check('group velocity bound',vmax<=1+1e-12);check('operator velocity support bound',opmax<=1+1e-8);check('phase derivative',slopeerr<1e-7)
# Exact finite stencil recovered with discrete Fourier transform. Convention U(q)=sum A_r exp(-iq.r).
N=8; mu=.31
Ugrid=np.array([walk(np.array(q)*2*np.pi/N,mu) for q in product(range(N),repeat=3)]).reshape(N,N,N,4,4)
weights=np.fft.ifftn(Ugrid,axes=(0,1,2)); support=[]; outside=0.
for ix in product(range(N),repeat=3):
    r=tuple(x if x<N//2 else x-N for x in ix); norm=np.linalg.norm(weights[ix]);
    if norm>1e-12:support.append(r)
    if max(abs(x) for x in r)>1:outside=max(outside,norm)
check('finite integer support',outside<1e-12);check('all eight corner coefficients nonzero',all(p in support for p in product([-1,1],repeat=3)))
# Real lattice evolution from delta initial state (periodic box, no wrap on support through step 6).
N=17; state=np.zeros((N,N,N,4),complex); state[N//2,N//2,N//2,0]=1
# use convolution weights at mu=.31 above
terms=[(r,weights[tuple(x%8 for x in r)]) for r in support]; normerr=0.; leaked=0.
for step in range(1,7):
    state=sum(np.einsum('ij,...j->...i',W,np.roll(state,r,axis=(0,1,2))) for r,W in terms)
    normerr=max(normerr,abs(np.vdot(state,state).real-1))
    mask=np.max(np.abs(np.indices((N,N,N))-N//2),axis=0)>step
    leaked=max(leaked,np.linalg.norm(state[mask]))
check('lattice norm conservation',normerr<1e-12);check('exact support after six steps',leaked<1e-12)
# Eight exact degeneracies, four at zero and four at pi quasienergy.
zeros=[]
for q in product([0,np.pi],repeat=3):
    a,b=coeff(q,0); zeros.append((q,'0' if a>0 else 'pi'))
    check('gap closing '+str(tuple(int(x/np.pi) for x in q)),np.linalg.norm(b)<1e-14 and abs(abs(a)-1)<1e-14)
check('four zero and four pi nodes',sum(v=='0' for _,v in zeros)==4)
# Low-q convergence: leading isotropic speed and mass gap. Scale q and mu together.
for scale in [1e-2,1e-3,1e-4]:
    q=scale*np.array([.3,.4,.5]); m=.7*scale
    th=np.arctan2(np.linalg.norm(coeff(q,m)[1]),coeff(q,m)[0]); expected=np.sqrt(q@q+m*m)
    check('continuum limit '+str(scale),abs(th/expected-1)<scale**2)
# Convex hull inradius relative to longest hop: geometric upper bound, not existence of saturating walk.
rows=[]
for R in [1,np.sqrt(2),np.sqrt(3),2,3,4,6,8,12]:
    M=math.ceil(R); pts=np.array([p for p in product(range(-M,M+1),repeat=3) if sum(x*x for x in p)<=R*R+1e-10]); hull=ConvexHull(pts); rmin=float(np.min(-hull.equations[:,-1]/np.linalg.norm(hull.equations[:,:3],axis=1)));rmax=float(np.max(np.linalg.norm(pts,axis=1))); rows.append(dict(radius=R,points=len(pts),inradius=rmin,max_hop=rmax,ratio=rmin/rmax,minimum_hop_speed_for_c_over_c=rmax/rmin))
check('strict finite convex hull gap',all(0<r['ratio']<1 for r in rows)); check('axial nearest inradius',abs(rows[0]['ratio']-1/np.sqrt(3))<1e-12);check('cube inradius',abs(rows[2]['ratio']-1/np.sqrt(3))<1e-12)
with (P/'geometry.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
# Explicit positive branch projector at fixed massive 1D slice: nonlocal coefficients.
q=np.arange(4096)*2*np.pi/4096
# P+=(I+(cos(mu)sin(q) alpha_x+sin(mu) beta)/sqrt(...))/2
m=.31; component=np.sin(m)/np.sqrt((np.cos(m)*np.sin(q))**2+np.sin(m)**2)
fc=np.fft.ifft(component)
check('positive branch projection nonlocal example',abs(fc[20])>1e-7)
report=dict(checks=checks,total=len(checks),samples=3000,maximum_errors=dict(sandwich=float(mx[0]),unitarity=float(mx[1]),spectrum=float(mx[2]),phase_derivative=slopeerr,real_space_norm=normerr,leakage=leaked,outside_stencil=outside),max_sampled_group_speed_over_a_dt=vmax,max_sampled_directional_operator_over_support=opmax,nonzero_hops=len(support),max_hop_over_a=max(np.linalg.norm(r) for r in support),strict_hop_calibrated_speed=c/np.sqrt(3),positive_projector_fourier_coefficient_20=float(abs(fc[20])),geometry=rows,degeneracies=[dict(q=list(q),phase=v) for q,v in zeros],c=c,hbar=hbar)
(P/'results.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(report,indent=2,ensure_ascii=False))

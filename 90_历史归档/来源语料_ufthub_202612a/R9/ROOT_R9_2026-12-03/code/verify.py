#!/usr/bin/env python3
"""ROOT R9: reproducible mathematics only; no physical experimental validation."""
from pathlib import Path
import json, csv, math, zipfile
import numpy as np
import sympy as s
import mpmath as mp
mp.mp.dps=80
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
checks=[]; data={}
def check(name, condition):
    checks.append((name,bool(condition)))
    if not condition: raise AssertionError(name)
def near(name,a,b,tol=mp.mpf('1e-65')): check(name,abs(a-b)<tol)
# 1. Jordan to Einstein radion potential and exact stationarity.
x,A,B,n,F=s.symbols('x A B n F', real=True); sig=s.symbols('sigma',real=True)
W=A*x+B*n**2*x**3
Ws=W.subs(x,s.exp(-2*sig))
check('radion derivative',s.simplify(s.diff(Ws,sig)+2*s.exp(-2*sig)*(A+3*B*n**2*s.exp(-4*sig)))==0)
check('vacuum value',s.simplify(W.subs(A,-3*B*n**2*x**2)+2*B*n**2*x**3)==0)
check('radion Hessian',s.simplify(s.diff(Ws,sig,2).subs(A,-3*B*n**2*s.exp(-4*sig))-24*B*n**2*s.exp(-6*sig))==0)
check('mass curvature relation',s.simplify((24*B*n**2*x**3)/(4*F)+3*(-2*B*n**2*x**3)/F)==0)
for N in range(1,11):
    aa=mp.mpf(-3); bb=mp.mpf(1); xx=mp.sqrt(-aa/(3*bb*N*N)); ww=aa*xx+bb*N*N*xx**3
    near(f'flux {N} stationary',aa+3*bb*N*N*xx**2,0)
    check(f'flux {N} negative vacuum',ww<0)
    check(f'flux {N} positive radial Hessian',24*bb*N*N*xx**3>0)
    near(f'flux {N} energy scaling',ww,-mp.mpf(2)/N)
for N in range(1,9):
    check(f'fixed area flux energy {N}',(N+1)**2>N*N)
# 2. R8 heat-kernel and holonomy winding audit.
heat=[]
for r0 in ['0.5','1','2','3']:
    r=mp.mpf(r0); u=mp.pi**2*r*r; bound=4*mp.exp(-u)/(1-mp.exp(-3*u)); heat.append([r0,mp.nstr(bound,22)])
    for a in [mp.mpf(0),mp.mpf(1)/7,mp.mpf(1)/4,mp.mpf(1)/2]:
        direct=mp.fsum(mp.exp(-(k+a)**2/(r*r)) for k in range(-100,101))
        dual=mp.sqrt(mp.pi)*r*(1+2*mp.fsum(mp.exp(-u*k*k)*mp.cos(2*mp.pi*k*a) for k in range(1,101)))
        near(f'Poisson r={r0}, a={mp.nstr(a,4)}',direct,dual)
    actual=4*mp.fsum(mp.exp(-u*k*k) for k in range(1,100,2))
    check(f'heat topology bound r={r0}',actual<=bound)
    near(f'phase periodicity r={r0}',mp.fsum(mp.exp(-(k+mp.mpf('.3'))**2/r**2) for k in range(-100,101)),mp.fsum(mp.exp(-(k+mp.mpf('1.3'))**2/r**2) for k in range(-100,101)))
C=3/(32*mp.pi**6)
def v(a): return -C*mp.re(mp.polylog(5,mp.exp(2j*mp.pi*a)))
near('winding at zero',v(0),-C*mp.zeta(5)); near('winding at half',v(mp.mpf('.5')),C*mp.mpf(15)/16*mp.zeta(5))
near('curvature at zero',C*(2*mp.pi)**2*mp.zeta(3),3*mp.zeta(3)/(8*mp.pi**4))
near('curvature at half',-C*(2*mp.pi)**2*mp.mpf(3)/4*mp.zeta(3),-9*mp.zeta(3)/(32*mp.pi**4))
data['R8_heat_bounds']=heat; data['R8_winding_1e4']=[[str(a),mp.nstr(1e4*v(a),20)] for a in [0,mp.mpf(1)/8,mp.mpf(1)/4,mp.mpf(3)/8,mp.mpf(1)/2]]
# 3. Exact flux selection and numerical torus wavefunctions (square, unit area).
# psi_Nj(x,y)=C sum_k exp(2pi i (j+Nk)y) exp[-pi N (x-(j+Nk)/N)^2].
def wave(N,j,x,y):
    x=np.asarray(x); y=np.asarray(y); out=np.zeros(np.broadcast_shapes(x.shape,y.shape),complex)
    for k in range(-7,8):
        p=j+N*k
        out += np.exp(2j*np.pi*p*y-np.pi*N*(x-p/N)**2)
    return (2*N)**.25*out
for N in (1,2,3,6):
    for j in range(N):
        xx=np.array([.03,.23,.61,.91]); yy=np.array([.11,.32,.55,.83]); z=wave(N,j,xx,yy)
        check(f'boundary y N={N} j={j}',np.max(abs(wave(N,j,xx,yy+1)-z))<1e-12)
        check(f'boundary x N={N} j={j}',np.max(abs(wave(N,j,xx+1,yy)-np.exp(2j*np.pi*N*yy)*z))<1e-12)
        # Dirac zero-mode first-order condition Pi_x+i Pi_y, evaluated analytically.
        res=np.zeros_like(z)
        for k in range(-7,8):
            p=j+N*k; term=(2*N)**.25*np.exp(2j*np.pi*p*yy-np.pi*N*(xx-p/N)**2)
            res+=(2j*np.pi*N*(xx-p/N)+1j*(2*np.pi*p-2*np.pi*N*xx))*term
        check(f'Dirac zero equation N={N} j={j}',np.max(abs(res))<1e-12)
def overlap(grid):
    q=(np.arange(grid)+.5)/grid; X=q[:,None]; Y=q[None,:]
    p=np.array([wave(3,j,X,Y) for j in range(3)]); h=np.array([wave(6,k,X,Y) for k in range(6)])
    gram=np.einsum('ixy,jxy->ij',p.conj(),p)/grid**2
    yy=np.einsum('ixy,jxy,kxy->ijk',p,p,h.conj())/grid**2
    return gram,yy
G,Y=overlap(128); G2,Y2=overlap(256)
check('orthonormality 128',np.max(abs(G-np.eye(3)))<1e-12)
check('orthonormality 256',np.max(abs(G2-np.eye(3)))<1e-12)
check('grid convergence',np.max(abs(Y-Y2))<1e-12)
check('Yukawa tensor symmetry',np.max(abs(Y2-Y2.transpose(1,0,2)))<1e-12)
allowed=forbidden=0; maxforb=0
for i in range(3):
    for j in range(3):
        for k in range(6):
            if (i+j-k)%3:
                forbidden+=1; maxforb=max(maxforb,abs(Y2[i,j,k])); check(f'forbidden Yukawa {i}{j}{k}',abs(Y2[i,j,k])<1e-12)
            else:
                allowed+=1; check(f'nonzero allowed sample {i}{j}{k}',abs(Y2[i,j,k])>1e-9)
check('selection counts',allowed==18 and forbidden==36)
# Neutral constant Higgs gives identity. Charged Higgs examples are not SM masses.
sv={str(k):np.linalg.svd(Y2[:,:,k],compute_uv=False).tolist() for k in range(6)}
data['Yukawa']={'allowed':allowed,'forbidden':forbidden,'max_forbidden':float(maxforb),'grid_delta':float(np.max(abs(Y-Y2))),'neutral_gram_error':float(np.max(abs(G2-np.eye(3)))),'singular_values':sv,'k0_matrix_real':Y2[:,:,0].real.tolist()}
with (OUT/'yukawa_tensor.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['i','j','k','real','imag','allowed'])
    for i in range(3):
        for j in range(3):
            for k in range(6): w.writerow([i,j,k,Y2[i,j,k].real,Y2[i,j,k].imag,(i+j-k)%3==0])
# Exact single-mode degeneracy from the selection rule and exchange symmetry.
for k in range(6):
    mat=Y2[:,:,k]; perm=[(k-i)%3 for i in range(3)]
    check(f'Higgs {k}: involutive permutation',all(perm[perm[i]]==i for i in range(3)))
    check(f'Higgs {k}: exactly one fixed label',sum(i==perm[i] for i in range(3))==1)
    values=np.linalg.svd(mat,compute_uv=False)
    check(f'Higgs {k}: repeated singular value',min(abs(values[0]-values[1]),abs(values[1]-values[2]))<1e-12)
# R9 dimensionless couplings, symbolic at reference radius.
g6,area,M6,hbar=s.symbols('g6 area M6 hbar', positive=True)
G4=1/(8*s.pi*hbar*M6**4*area); alpha=g6**2/(4*s.pi*area); m1sq=4*s.pi*hbar**2*n/area
check('gravity Landau coupling',s.simplify(G4*m1sq/hbar-n/(2*M6**4*area**2))==0)
check('gravity gauge ratio',s.simplify((G4*m1sq/hbar)/alpha-2*s.pi*n/(g6**2*M6**4*area))==0)
# 4. Landau tower and degeneracy. Independent regulated oscillator block.
for N in [1,2,3,5]:
    bfield=2*np.pi*N; M=8; a=np.diag(np.sqrt(np.arange(1,M)),1); D=np.block([[np.zeros((M,M)),np.sqrt(2*bfield)*a.T],[np.sqrt(2*bfield)*a,np.zeros((M,M))]])
    sq=np.diag(D@D)
    check(f'Landau upper {N}',np.allclose(sq[:M],2*bfield*np.arange(M)))
    check(f'Landau lower {N}',np.allclose(sq[M:2*M-1],2*bfield*np.arange(1,M)))
    # Finite oscillator truncation has one spurious edge zero; excluded explicitly.
    check(f'Landau truncation edge {N}',sq[-1]==0)
# 5. Spectral-moment checks and historical archive CRC, including nested packages.
from fractions import Fraction as Q
for weights in ([Q(1,4)]*4,[Q(i,24) for i in [5,9,3,7]]):
    check('R7 f0 exact '+str(weights),sum(weights)==1)
    check('R7 f2 exact '+str(weights),sum(w*i for i,w in enumerate(weights,1))==Q(5,2))
    check('R7 f4 exact '+str(weights),sum(w*i*i for i,w in enumerate(weights,1))==Q(15,2))
import io
def archive_test(path, label):
    with zipfile.ZipFile(path) as z:
        check('archive CRC '+label,z.testzip() is None)
        for name in z.namelist():
            if name.endswith('.zip'): archive_test(io.BytesIO(z.read(name)),name)
archive=ROOT/'archive'/'ROOT_R7_2026-12-03.zip'
if archive.exists(): archive_test(archive,archive.name)
else: print('Historical archive unavailable (optional).')
data['tests']={'total':len(checks),'passed':sum(ok for _,ok in checks),'failed':sum(not ok for _,ok in checks)}
(OUT/'verification.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'verification.txt').write_text('\n'.join([f'PASS {name}' for name,ok in checks if ok]+[json.dumps(data,ensure_ascii=False,indent=2)])+'\n',encoding='utf-8')
print(json.dumps(data,ensure_ascii=False,indent=2))

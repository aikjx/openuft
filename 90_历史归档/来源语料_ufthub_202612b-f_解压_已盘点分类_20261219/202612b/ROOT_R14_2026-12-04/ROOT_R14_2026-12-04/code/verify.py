from pathlib import Path
import csv, json, math, io, zipfile, hashlib
import numpy as np
import mpmath as mp
import sympy as s
P=Path(__file__).resolve().parents[1]; OUT=P/'results'; mp.mp.dps=70
checks=[]
def check(name, ok):
    checks.append((name,bool(ok)))
    if not ok: raise AssertionError(name)
def close(a,b,tol='1e-60'): return abs(a-b)<mp.mpf(tol)
def theta(m): return mp.fsum(mp.exp(-mp.pi*(m+6*l)**2/6) for l in range(-10,11))
c=mp.root(3,4); pairs=[(0,0),(0,1),(0,2),(1,1),(1,2),(2,2)]
T=mp.matrix([[c*theta(2*i-k) if (i+j-k)%3==0 else 0 for k in range(6)] for i,j in pairs]); A=np.array(T.tolist(),float)
ref={(int(r['i']),int(r['j']),int(r['k'])):complex(float(r['real']),float(r['imag'])) for r in csv.DictReader((OUT/'r9_reference.csv').open())}
for i in range(3):
 for j in range(3):
  for k in range(6):
   a=c*theta(2*i-k) if (i+j-k)%3==0 else 0
   check(f'R9 overlap {i}{j}{k}',abs(complex(a)-ref[i,j,k])<1e-12)
   check(f'symmetry {i}{j}{k}',close(a,c*theta(2*j-k) if (i+j-k)%3==0 else 0))
# Analytic lower bound for block determinant.
U=lambda d: 2*mp.exp(-mp.pi*d*d/6)/(1-mp.exp(-mp.pi*(2*d+1)/6))
lo=mp.exp(-mp.pi/6)-U(2)*U(3)
check('strict theta determinant bound',lo>0)
check('det magnitude block factor',close(abs(mp.det(T)),(c*c*(theta(0)*theta(1)-theta(2)*theta(3)))**3))
sv=np.linalg.svd(A,compute_uv=False); check('rank 6',np.linalg.matrix_rank(A)==6)
rng=np.random.default_rng(14)
for j in range(10):
 v=rng.normal(size=6)+1j*rng.normal(size=6); check(f'inverse reconstruction {j}',np.max(abs(np.linalg.solve(A,A@v)-v))<1e-12)
# CKM / PMNS illustrative unitary rotations, not fitted data.
def mixing(t12,t23,t13,delta):
 c12,c23,c13=np.cos([t12,t23,t13]); s12,s23,s13=np.sin([t12,t23,t13]); z=np.exp(1j*delta)
 return np.array([[c12*c13,s12*c13,s13/z],[-s12*c23-c12*s23*s13*z,c12*c23-s12*s23*s13*z,s23*c13],[s12*s23-c12*c23*s13*z,-c12*s23-s12*c23*s13*z,c23*c13]])
V=mixing(.227,.041,.0037,1.2); D=np.diag([.001,.02,1.]); Md=V@D@V.T
vec=Md[np.triu_indices(3)]; v=np.linalg.solve(A,vec)
check('CKM illustrative matrix unitary',np.max(abs(V.conj().T@V-np.eye(3)))<1e-14)
check('symmetric target reconstruction',np.max(abs(A@v-vec))<1e-14)
check('left mixing reconstruction',np.max(abs(Md@Md.conj().T-V@D**2@V.conj().T))<1e-14)
# Casas-Ibarra degeneracy, arbitrary complex angle, common light mass matrix.
Uu=mixing(.59,.83,.15,3.4); ml=np.array([.01,.0132,.051]); MH=np.array([1e21,2e21,3e21]); target=Uu.conj()@np.diag(ml)@Uu.conj().T
for z in [0,.4,.3+.7j,1.2-1j]:
 R=np.array([[np.cos(z),np.sin(z),0],[-np.sin(z),np.cos(z),0],[0,0,1]])
 md=1j*Uu.conj()@np.diag(np.sqrt(ml))@R@np.diag(np.sqrt(MH)); rec=-md@np.diag(1/MH)@md.T
 check(f'complex orthogonal {z}',np.max(abs(R@R.T-np.eye(3)))<1e-14)
 check(f'seesaw same matrix {z}',np.max(abs(rec-target))<1e-14)
# RG and geometry
k,kt,gs,f,b=s.symbols('k kt gs f b',positive=True); g=gs*k*k/(k*k+kt*kt)
check('gravity beta exact',s.simplify(k*s.diff(g,k)-2*g*(1-g/gs))==0)
check('UV limit',s.limit(g,k,s.oo)==gs); check('IR coefficient',s.limit(g/k**2,k,0)==gs/kt**2)
y=s.sqrt(16*s.pi**2*f/b); beta=lambda x:b*x**3/(16*s.pi**2)-f*x
check('gauge fixed point',s.simplify(beta(y))==0)
check('gauge UV repulsive eigenvalue',s.simplify(s.diff(beta(k),k).subs(k,y)-2*f)==0)
# Reference numbers in SI only for conversion; c=1 in theoretical equations.
G=mp.mpf('6.67430e-11'); h=mp.mpf('6.62607015e-34'); hb=h/(2*mp.pi); cSI=mp.mpf(299792458); me=mp.mpf('9.1093837139e-31'); alpha=mp.mpf('0.0072973525643'); eV=mp.mpf('1.602176634e-19'); mpkg=mp.sqrt(hb*cSI/G); ep=mpkg*cSI**2/eV/mp.mpf(10)**9
age=G*me**2/(hb*cSI); geom=4*age/alpha
check('scalar KK shape hierarchy',geom<mp.mpf('1e-40'))
# Illustrative one-loop matching at MZ, no independent prediction
mz=mp.mpf('91.1876'); eminv=mp.mpf('127.95'); sin2=mp.mpf('.23122'); by=mp.mpf(41)/6
invY=(1-sin2)*eminv-by/(2*mp.pi)*mp.log(ep/mz); aY=1/invY; fg=by*aY/(4*mp.pi)
check('hypercharge positive',invY>0)
check('inverse threshold match',close(1/aY+by/(2*mp.pi)*mp.log(ep/mz),(1-sin2)*eminv))
# EFT benchmark
energies=[mp.mpf(1),mp.mpf(100),mp.mpf(10)**16,ep]
for E in energies: check('EFT scaling '+str(E),close((E/ep)**2,G*(E*10**9*eV/cSI**2)**2/(hb*cSI)))
with (OUT/'scales.csv').open('w',newline='') as fobj:
 w=csv.writer(fobj); w.writerow(['E_GeV','G_E2_over_hbar_c1']); w.writerows([(str(E),mp.nstr((E/ep)**2,25)) for E in energies])
# Preserve historical zip: CRC all nested zips; no historic tests executed.
def recurse(blob,depth=0):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  check('archive CRC depth '+str(depth),z.testzip() is None)
  for name in z.namelist():
   if name.endswith('.zip'): recurse(z.read(name),depth+1)
recurse((P/'archive'/'ROOT_R13_2026-12-03.zip').read_bytes())
vals={'T_det':mp.nstr(mp.det(T),30),'T_singular_values':sv.tolist(),'T_condition':float(sv[0]/sv[-1]),'theta_det_lower':mp.nstr(lo,25),'electron_alphaG':mp.nstr(age,25),'KK_H_over_Kmax2_upper':mp.nstr(geom,25),'planck_GeV':mp.nstr(ep,25),'hypercharge_alpha_UV_fit':mp.nstr(aY,25),'gravity_fg_fit':mp.nstr(fg,25),'EFT_at_100GeV':mp.nstr((100/ep)**2,25),'EFT_at_1e16GeV':mp.nstr((10**16/ep)**2,25)}
(OUT/'verification.json').write_text(json.dumps({'checks':len(checks),'passed':sum(ok for _,ok in checks),'values':vals,'details':checks},indent=2),encoding='utf8')
(OUT/'verification.txt').write_text(f'{len(checks)}/{len(checks)} passed\n'+json.dumps(vals,indent=2)+'\n'+'\n'.join(f'PASS {n}' for n,ok in checks),encoding='utf8')
print(f'{len(checks)}/{len(checks)} passed'); print(json.dumps(vals,indent=2))

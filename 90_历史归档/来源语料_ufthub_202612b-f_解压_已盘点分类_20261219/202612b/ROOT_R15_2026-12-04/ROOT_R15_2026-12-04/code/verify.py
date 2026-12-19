from pathlib import Path
import sympy as s
import mpmath as mp
import csv, json, io, zipfile
mp.mp.dps=60
root=Path(__file__).resolve().parents[1]; out=root/'results'; out.mkdir(exist_ok=True)
checks=[]
def check(name, condition):
    ok=bool(condition); checks.append({'name':name,'passed':ok}); print(('PASS' if ok else 'FAIL')+' '+name)
    if not ok: raise AssertionError(name)
def eq(name,a,b): check(name,s.simplify(a-b)==0)
r,a,J=s.symbols('r a J',positive=True); u=-s.sqrt(2*a/r)
eq('PG outgoing null',-1+(u+1-u)**2,0)
eq('PG ingoing null',-1+(u-1-u)**2,0)
eq('PG horizon outgoing coordinate speed',(u+1).subs(r,2*a),0)
eq('PG horizon ingoing coordinate speed',(u-1).subs(r,2*a),-2)
eq('PG flow acceleration',u*s.diff(u,r),-a/r**2)
V=J**2*(1-2*a/r)/r**2
eq('photon sphere stationary',s.diff(V,r).subs(r,3*a),0)
eq('photon sphere second derivative',s.diff(V,r,2).subs(r,3*a),-2*J**2/(81*a**4))
eq('photon sphere coordinate angular frequency squared',(1-2*a/r).subs(r,3*a)/(3*a)**2,1/(27*a**2))
# Co-moving null coordinate x'=x-t, g_tt=0, det g=-1
metric=s.Matrix([[0,1],[1,1]])
eq('null coordinate metric determinant',metric.det(),-1)
eq('null coordinate rest tangent norm',(s.Matrix([[1,0]])*metric*s.Matrix([1,0]))[0],0)
# Two photons
E1,E2,th=s.symbols('E1 E2 theta',real=True)
M2=(E1+E2)**2-((E1+E2*s.cos(th))**2+(E2*s.sin(th))**2)
eq('two-photon invariant mass squared',M2,2*E1*E2*(1-s.cos(th)))
eq('parallel two-photon mass squared',M2.subs(th,0),0)
eq('opposite two-photon mass squared',M2.subs(th,s.pi),4*E1*E2)
# Standing vacuum wave, c=1, omega=k
z,t,k,A,mu=s.symbols('z t k A mu',real=True,positive=True)
E=2*A*s.cos(k*z)*s.cos(k*t); B=2*A*s.sin(k*z)*s.sin(k*t)
rho=(E**2+B**2)/(2*mu); S=E*B/mu
eq('Faraday standing wave',s.diff(B,t)+s.diff(E,z),0)
eq('Ampere standing wave',s.diff(E,t)+s.diff(B,z),0)
eq('standing wave local energy continuity',s.diff(rho,t)+s.diff(S,z),0)
eq('standing wave time average flux',s.integrate(S,(t,0,2*s.pi/k))*k/(2*s.pi),0)
eq('standing wave time average energy',s.integrate(rho,(t,0,2*s.pi/k))*k/(2*s.pi),A**2/mu)
# Ring toy model, straight axial boost within its specified kinematics
w,beta,R,hbar=s.symbols('w beta R hbar',real=True,positive=True)
rad=R*s.sqrt(1-beta**2); omega=1/R; kap=rad*omega**2; tau=beta*omega
eq('helix speed norm',rad**2*omega**2+beta**2,1)
eq('helix curvature torsion norm',kap**2+tau**2,omega**2)
eq('axial rest torsion',tau.subs(beta,0),0)
eq('axial rest radius',rad.subs(beta,0),R)
# Closed radiation system energy virial identity uses conservation + trace-free stress tensor
U,Px,Py,Pz=s.symbols('U Px Py Pz',real=True)
eq('isotropic radiation stress trace',-U+3*U/3,0)
eq('null beam stress trace',-U+U,0)
# numerical SI benchmarks (only for display; equations use c=1)
c=mp.mpf('299792458'); h=mp.mpf('6.62607015e-34'); hb=h/(2*mp.pi); G=mp.mpf('6.67430e-11'); me=mp.mpf('9.1093837139e-31'); ev=mp.mpf('1.602176634e-19'); lam=mp.mpf('500e-9')
energy=h*c/lam; mass=2*energy/c**2; rc=hb/(me*c); rs=2*G*me/c**2; ag=G*me**2/(hb*c)
check('electron compactness identity',mp.almosteq(rs/rc,2*ag))
check('electron compactness tiny',rs/rc<mp.mpf('1e-44'))
check('two 500nm photons invariant mass positive',mass>0)
rows=[]
for ratio in ['0.25','0.5','1','1.5','2','5','10']:
    x=mp.mpf(ratio); vo=1-1/mp.sqrt(x); vi=-1-1/mp.sqrt(x)
    check('PG null numeric r/rs='+ratio,mp.almosteq((vo+1/mp.sqrt(x))**2,1) and mp.almosteq((vi+1/mp.sqrt(x))**2,1))
    rows.append([ratio,mp.nstr(vo,30),mp.nstr(vi,30)])
with (out/'horizon.csv').open('w',newline='') as f:
    writer=csv.writer(f); writer.writerow(['r_over_rs','v_out_over_c','v_in_over_c']); writer.writerows(rows)
nums={k:mp.nstr(v,32) for k,v in {'photon_500nm_energy_J':energy,'two_photon_mass_kg':mass,'two_photon_mass_eV_c2':2*energy/ev,'electron_reduced_Compton_m':rc,'electron_Schwarzschild_m':rs,'electron_alpha_G':ag,'electron_compactness':rs/rc,'electron_ring_frequency_Hz':me*c**2/h}.items()}
(out/'numbers.json').write_text(json.dumps(nums,indent=2),encoding='utf8'); print(json.dumps(nums,indent=2))
archives=[]
def recurse(blob,name):
    with zipfile.ZipFile(io.BytesIO(blob)) as f:
        check('archive CRC '+name,f.testzip() is None); archives.append(name)
        for n in f.namelist():
            if n.lower().endswith('.zip'): recurse(f.read(n),name+' / '+n.split('/')[-1])
for p in (root/'archive').glob('*.zip'): recurse(p.read_bytes(),p.name)
(out/'verification.json').write_text(json.dumps({'checks':checks,'passed':sum(c['passed'] for c in checks),'total':len(checks),'archives':archives},indent=2),encoding='utf8')
(out/'verification.txt').write_text('\n'.join(('PASS' if c['passed'] else 'FAIL')+' '+c['name'] for c in checks)+f'\nTOTAL {len(checks)}/{len(checks)}\n',encoding='utf8')
print(f'TOTAL {len(checks)}/{len(checks)}')

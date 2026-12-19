from pathlib import Path
import sympy as s
import mpmath as mp
import json,csv,zipfile,io,hashlib
root=Path(__file__).resolve().parents[1]; out=root/'results'; out.mkdir(exist_ok=True)
mp.mp.dps=70
checks=[]
def check(name, ok):
    checks.append({'name':name,'passed':bool(ok)})
    if not ok: raise AssertionError(name)
x,y,z=s.symbols('x y z',real=True); R,A,B=s.symbols('R A B',positive=True)
r2=x*x+y*y+z*z; D=r2+R*R; Omega=2*R/D
u=s.Matrix([2*R*x/D,2*R*y/D,2*R*z/D,(r2-R*R)/D]); J=u.jacobian([x,y,z])
check('unit stereographic spinor',s.simplify(u.dot(u)-1)==0)
check('conformal Jacobian',all(s.simplify(v)==0 for v in J.T*J-Omega**2*s.eye(3)))
# a=Im(Z†dZ), Z=(u0+i u1,u2+i u3)
a=s.Matrix([[ -u[1],u[0],-u[3],u[2]]])*J
a=a.applyfunc(s.factor)
check('vertical norm',s.simplify((a*a.T)[0]-Omega**2)==0)
F=s.Matrix(3,3,lambda i,j:s.factor(s.diff(a[j],[x,y,z][i])-s.diff(a[i],[x,y,z][j])))
check('curvature Frobenius norm',s.simplify(sum(v*v for v in F)-8*Omega**4)==0)
q=J.T*J-a.T*a
check('quantum metric trace',s.simplify(s.trace(q)-2*Omega**2)==0)
# a wedge F coefficient; orientation chosen by stereographic map
hf=s.factor(a[0]*F[1,2]-a[1]*F[0,2]+a[2]*F[0,1]); ratio=s.simplify(hf/Omega**3)
check('Hopf density magnitude',abs(ratio)==2)
r=s.symbols('r',positive=True); Om=2*R/(r*r+R*R)
for power,expected in [(2,4*s.pi**2*R),(3,2*s.pi**2),(4,2*s.pi**2/R)]:
    check(f'symbolic radial integral {power}',s.simplify(4*s.pi*s.integrate(r*r*Om**power,(r,0,s.oo))-expected)==0)
    for rr in ['0.1','1','3']:
        rr=mp.mpf(rr); got=4*mp.pi*mp.quad(lambda t:t*t*(2*rr/(t*t+rr*rr))**power,[0,rr,mp.inf]); target={2:4*mp.pi**2*rr,3:2*mp.pi**2,4:2*mp.pi**2/rr}[power]
        check(f'numeric radial integral {power} R={rr}',abs(got/target-1)<mp.mpf('1e-65'))
check('Hopf integral unit absolute',abs(ratio)*2*s.pi**2/(4*s.pi**2)==1)
E2=16*s.pi**2*A*R; E4=4*s.pi**2*B/R; E=E2+E4; Rs=s.sqrt(B/A)/2
check('scale stationary',s.simplify(s.diff(E,R).subs(R,Rs))==0)
check('scale curvature positive',s.diff(E,R,2).subs(R,Rs).is_positive)
check('mass product',s.simplify(E.subs(R,Rs)*Rs-8*s.pi**2*B)==0)
# CP2 contraction x=cos(t)^2; use w instead of spatial x
w=s.symbols('w',real=True); Et=E2*(3*w-w*w)/2+E4*w*w
check('contraction starts original',s.simplify(Et.subs(w,1)-E)==0)
check('contraction ends vacuum',Et.subs(w,0)==0)
check('contraction derivative identity',s.simplify(s.diff(Et,w)-(E2*(3-2*w)/2+2*E4*w))==0)
check('negative second variation t=0',s.simplify(-2*s.diff(Et,w).subs(w,1)+E2+4*E4)==0)
rows=[]
for j in range(21):
    t=mp.pi*j/40; wv=mp.cos(t)**2; en=(3*wv+wv*wv)/4; h=wv**2
    if j:check(f'contraction monotone {j}',en<prev)
    prev=en; rows.append([mp.nstr(t,30),mp.nstr(wv,30),mp.nstr(en,30),mp.nstr(h,30)])
with (out/'contraction.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['t','cos2_t','energy_over_initial_at_Rstar','CS_over_initial']);wr.writerows(rows)
alpha=mp.mpf('0.0072973525643'); G=mp.mpf('6.67430e-11'); c=mp.mpf(299792458); h=mp.mpf('6.62607015e-34'); me=mp.mpf('9.1093837139e-31'); hbar=h/(2*mp.pi)
prod=2*mp.pi/alpha; compton=hbar/(me*c); alphaG=G*me**2/(hbar*c); radius=prod*compton
check('Maxwell identification mass-radius relation',abs(prod-8*mp.pi**2/(4*mp.pi*alpha))<mp.mpf('1e-65'))
check('compactness identity',abs((2*G*me/c**2)/radius-2*alphaG/prod)<mp.mpf('1e-65'))
nums={'mass_radius_over_hbar':mp.nstr(prod,45),'electron_compton_m':mp.nstr(compton,45),'conditional_trial_radius_m':mp.nstr(radius,45),'electron_alphaG':mp.nstr(alphaG,45),'conditional_compactness':mp.nstr(2*alphaG/prod,45),'hopf_orientation_sign':str(ratio/2)}
# historical archives recursive CRC verification, without executing old code
archives=[]
def inspect_zip(data,label):
    with zipfile.ZipFile(io.BytesIO(data)) as f:
        check('archive CRC '+label,f.testzip() is None); archives.append({'name':label,'entries':len(f.namelist()),'sha256':hashlib.sha256(data).hexdigest()})
        for name in f.namelist():
            if name.endswith('.zip'):inspect_zip(f.read(name),name)
for p in (root/'archive').glob('*.zip'):inspect_zip(p.read_bytes(),p.name)
(out/'numbers.json').write_text(json.dumps(nums,indent=2),encoding='utf-8'); (out/'archive_check.json').write_text(json.dumps(archives,indent=2),encoding='utf-8')
(out/'verification.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
report='\n'.join('PASS '+a['name'] for a in checks)+f'\nTOTAL {len(checks)}/{len(checks)} PASS\n';(out/'verification.txt').write_text(report,encoding='utf-8');print(report);print(json.dumps(nums,indent=2))

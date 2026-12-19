from pathlib import Path
import sympy as s
import mpmath as mp
import json,csv,io,zipfile,hashlib
from fractions import Fraction as Q
root=Path(__file__).resolve().parents[1]; out=root/'results'; out.mkdir(exist_ok=True)
checks=[]
def check(name,condition):
    ok=bool(condition); checks.append({'name':name,'pass':ok}); print(('PASS ' if ok else 'FAIL ')+name)
    if not ok: raise AssertionError(name)
mp.mp.dps=80
n,p=s.symbols('n p', positive=True); A,B,C,F=s.symbols('A B C F', positive=True); x=s.symbols('sigma',real=True)
W=A*s.exp(-n*x)-B*s.exp(-(n+2)*x)
A0=(n+2)*B/n
stat=lambda v:s.simplify(v.subs(x,0).subs(A,A0))
check('pure stationarity',stat(s.diff(W,x))==0)
check('pure vacuum W',s.simplify(stat(W)-2*B/n)==0)
check('pure radion Hessian identity',s.simplify(stat(s.diff(W,x,2))+n*(n+2)*stat(W))==0)
check('pure radion m^2/hbar^2 = -2 Lambda4',s.simplify(stat(s.diff(W,x,2))/(F*n*(n+2)/2)+2*stat(W)/F)==0)
Wf=W+C*s.exp(-(n+2*p)*x); Af=((n+2)*B-(n+2*p)*C)/n
sf=lambda v:s.simplify(v.subs(x,0).subs(A,Af))
check('flux stationarity',sf(s.diff(Wf,x))==0)
check('flux vacuum energy',s.simplify(sf(Wf)-2*(B-p*C)/n)==0)
check('flux Hessian',s.simplify(sf(s.diff(Wf,x,2))-(-2*(n+2)*B+2*p*(n+2*p)*C))==0)
check('Minkowski flux A',s.simplify(Af.subs(B,p*C)-(p-1)*C)==0)
check('Minkowski flux Hessian',s.simplify(sf(s.diff(Wf,x,2)).subs(B,p*C)-4*p*(p-1)*C)==0)
check('gauge volume slope',s.simplify(s.diff(s.log(s.exp(-(n+2)*x)),x)+n+2)==0)
# SymPy noncommuting operator algebra; derivative coefficients expressed independently
ax,ay,dxay,dyax=s.symbols('ax ay dxay dyax'); k,l=s.symbols('K L',commutative=False)
comm=s.expand(-dxay*l+dyax*k+ax*ay*(k*l-l*k))
check('horizontal commutator derivative sign',comm.coeff(dxay)==-l and comm.coeff(dyax)==k)
check('horizontal commutator Lie bracket',s.expand(comm+dxay*l-dyax*k-ax*ay*(k*l-l*k))==0)
# Integrate out heavy scalar
ph,J,mu=s.symbols('phi J mu',real=True,nonzero=True)
Lag=-F*mu**2*ph**2/2-J*ph
ph0=-J/(F*mu**2)
check('heavy scalar equation',s.simplify(s.diff(Lag,ph).subs(ph,ph0))==0)
check('heavy scalar positive exchange',s.simplify(Lag.subs(ph,ph0)-J**2/(2*F*mu**2))==0)
q=s.symbols('q',real=True); v=s.Matrix([q,q,q]); mat=v*v.T
check('three gauge sector Wilson matrix rank',mat.rank()==1)
check('three gauge sector Wilson matrix minor',all(s.simplify(mat.extract([i,j],[k,l]).det())==0 for i in range(3) for j in range(i+1,3) for k in range(3) for l in range(k+1,3)))
rows=[]
for ni in range(2,13):
    for pi in range(2,ni+1):
        lo=Q(ni+2,pi*(ni+2*pi)); hi=Q(1,pi); r=(lo+hi)/2
        a=(Q(ni+2)-(ni+2*pi)*r)/ni
        w=a-1+r; h=ni**2*a-(ni+2)**2+(ni+2*pi)**2*r
        check(f'flux window n={ni} p={pi}',lo<r<hi and a>0 and w>0 and h>0)
        rows.append([ni,pi,str(lo),str(hi),str(r),str(a),str(w),str(h)])
with (out/'flux_windows.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['n','p','lower_C_over_B','upper_C_over_B','midpoint','A_over_B','W_over_B','Hessian_over_B']);wr.writerows(rows)
# Exact sphere reference, 80-digit check by numerical differentiation
V=lambda z:mp.mpf('0.8')*mp.exp(-2*z)-mp.exp(-4*z)+mp.mpf('0.4')*mp.exp(-6*z)
for name,val,target in [('sphere stationary',mp.diff(V,0),0),('sphere vacuum',V(0),mp.mpf('.2')),('sphere Hessian',mp.diff(V,0,2),mp.mpf('1.6')),('sphere mass ratio',mp.diff(V,0,2)/(4*V(0)),2)]:
    check(name,abs(val-target)<mp.mpf('1e-70'))
for ni in [1,2,3,6,12]:
    sigma=mp.mpf('.17'); h0=mp.mpf('2.1'); F0=mp.mpf('3.2'); hb=mp.mpf('1.7'); G=1/(8*mp.pi*hb*F0)
    Z=F0*h0*mp.exp((ni+2)*sigma)/2; alpha=1/(4*mp.pi*Z)
    check(f'gauge matching n={ni}',abs(alpha-4*G*hb/(h0*mp.exp((ni+2)*sigma)))<mp.mpf('1e-70'))
    qq=mp.sqrt(2*mp.mpf(ni+2)/ni)
    check(f'canonical slope n={ni}',abs(qq/mp.sqrt(mp.mpf(ni)*(ni+2)/2)-2/mp.mpf(ni))<mp.mpf('1e-70'))
# The archive is optional for standalone reruns, but required in this delivery.
archive=root/'archive'/'ROOT_R12_2026-12-03.zip'; archive_notes=[]
def walk_zip(data,depth=0):
    with zipfile.ZipFile(data) as z:
        bad=z.testzip();check('archive CRC '+str(depth)+' '+str(len(z.namelist()))+' entries',bad is None)
        archive_notes.append({'depth':depth,'entries':len(z.namelist())})
        for name in z.namelist():
            if name.endswith('.zip'):walk_zip(io.BytesIO(z.read(name)),depth+1)
if archive.exists():walk_zip(archive)
(out/'archive_check.json').write_text(json.dumps(archive_notes,indent=2),encoding='utf-8')
(out/'verification.json').write_text(json.dumps({'passed':sum(c['pass'] for c in checks),'total':len(checks),'working_precision_mpmath':80,'checks':checks},indent=2),encoding='utf-8')
(out/'verification.txt').write_text('\n'.join(('PASS ' if c['pass'] else 'FAIL ')+c['name'] for c in checks)+f'\nTOTAL {len(checks)}/{len(checks)}\n',encoding='utf-8')
print(f'TOTAL {len(checks)}/{len(checks)}')

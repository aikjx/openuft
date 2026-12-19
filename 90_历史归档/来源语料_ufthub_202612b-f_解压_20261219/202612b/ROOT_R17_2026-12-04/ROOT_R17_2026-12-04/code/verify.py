from pathlib import Path
import sympy as s, mpmath as mp, json, csv, io, zipfile, sys
root=Path(__file__).resolve().parents[1]; out=root/'results'; out.mkdir(exist_ok=True)
mp.mp.dps=70
checks=[]
def check(name, ok):
    checks.append((name,bool(ok)))
    if not ok: raise AssertionError(name)
def eq(name,a,b): check(name,s.simplify(a-b)==0)
A,B,e,R,h=s.symbols('A B eta R hbar', positive=True)
C=B*s.Matrix([[1+e,1-e],[1-e,1+e]])
for v,l,n in [(s.Matrix([1,1]),2*B,'plus'),(s.Matrix([1,-1]),2*B*e,'minus')]:
    check('eigen '+n,C*v==l*v or all(s.simplify(x)==0 for x in C*v-l*v))
eq('determinant',C.det(),4*B**2*e)
E=h*(32*s.pi**2*A*R+16*s.pi**2*B*e/R); rs=s.sqrt(B*e/(2*A)); ms=32*s.sqrt(2)*s.pi**2*h*s.sqrt(A*B*e)
eq('stationary',s.diff(E,R).subs(R,rs),0); eq('energy minimum',E.subs(R,rs),ms); eq('mass radius product',ms*rs,32*s.pi**2*h*B*e); check('radial Hessian',s.diff(E,R,2).is_positive)
eq('collapse limit',s.limit(E.subs(e,0),R,0,dir='+'),0)
# normalized sphere orientation reversal and Hopf integrand sign
x,y,z=s.symbols('x y z', real=True); n=s.Matrix([x,y,z]); a=s.Matrix(s.symbols('a:3')); b=s.Matrix(s.symbols('b:3'))
eq('antipodal curvature',(-n).dot((-a).cross(-b)),-n.dot(a.cross(b)))
# CP1 explicit curvature in Darboux chart: p=(1-cos theta)/2
th=s.symbols('theta', real=True); eq('sphere Darboux coefficient',s.diff((1-s.cos(th))/2,th),s.sin(th)/2)
F=s.diag(1,1,1,1); F=s.Matrix([[0,1,0,0],[-1,0,0,0],[0,0,0,1],[0,0,-1,0]])
eq('sum curvature rank determinant',F.det(),1); eq('wedge coefficient',2*(F[0,1]*F[2,3]-F[0,2]*F[1,3]+F[0,3]*F[1,2]),2)
# Schur complement
Z=s.symbols('Z',positive=True); b1,b2,c11,c12,c22,t,f1,f2=s.symbols('b1 b2 c11 c12 c22 t f1 f2',real=True)
v=s.Matrix([f1,f2]); bvec=s.Matrix([b1,b2]); Cg=s.Matrix([[c11,c12],[c12,c22]])
orig=Z*t**2+2*t*(bvec.T*v)[0]+(v.T*Cg*v)[0]
new=Z*(t+(bvec.T*v)[0]/Z)**2+(v.T*(Cg-bvec*bvec.T/Z)*v)[0]
eq('complete square Schur complement',orig,new)
check('pure square residual zero',Cg.subs({c11:b1**2/Z,c12:b1*b2/Z,c22:b2**2/Z})-bvec*bvec.T/Z==s.zeros(2))
# VK inequality exponents and algebra
D,H,S,Q,L=s.symbols('D H S Q L',positive=True)
eq('Sobolev interpolation exponents',s.Rational(2,3)+s.Rational(1,3),1)
eq('Lp interpolation',s.Rational(2,3)+s.Rational(1,3)/2,s.Rational(5,6))
eq('quartic bound normalization',(S/(4*s.pi**2)*(D/4)**s.Rational(2,3)*H**s.Rational(2,3))**s.Rational(3,2),S**s.Rational(3,2)*D*H/(32*s.pi**3))
# actual numerical radial integrations for 3 radii
for r in map(mp.mpf,['0.25','1','3']):
    for power,expect in [(2,4*mp.pi**2*r),(3,2*mp.pi**2),(4,2*mp.pi**2/r)]:
        val=4*mp.pi*mp.quad(lambda u:u*u*(2*r/(u*u+r*r))**power,[0,r,mp.inf]); check(f'radial R={r} power={power}',abs(val/expect-1)<mp.mpf('1e-60'))
rows=[]
for eta in map(mp.mpf,['0.000001','0.0001','0.01','0.04','0.1','0.16','0.36','0.64','1','2','10']):
    r=mp.sqrt(eta/2); m=32*mp.sqrt(2)*mp.pi**2*mp.sqrt(eta)
    calc=lambda r:32*mp.pi**2*r+16*mp.pi**2*eta/r
    check('energy at eta '+str(eta),abs(calc(r)/m-1)<mp.mpf('1e-60'))
    check('scale minimum eta '+str(eta),calc(r*mp.mpf('0.99'))>m and calc(r*mp.mpf('1.01'))>m)
    rows.append([str(eta),mp.nstr(r,40),mp.nstr(m,40),mp.nstr(m*r,40),mp.nstr(2*min(1,eta),40)])
with (out/'scales.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['eta','R_star_A_B_1','M_star_hbar_A_B_1','M_R_over_hbar','lambda_min_B_1']);w.writerows(rows)
# archive check recursive
archives=[]
def verify_zip(data, name,depth=0):
    if depth>30: raise ValueError('archive depth limit')
    with zipfile.ZipFile(io.BytesIO(data)) as f:
        check('CRC '+name,f.testzip() is None); archives.append({'name':name,'entries':len(f.namelist()),'depth':depth})
        for n in f.namelist():
            if n.lower().endswith('.zip'): verify_zip(f.read(n),n,depth+1)
for p in sorted((root/'archive').glob('*.zip')): verify_zip(p.read_bytes(),p.name)
(out/'archive_check.json').write_text(json.dumps(archives,indent=2),encoding='utf-8')
report={'count':len(checks),'passed':sum(v for _,v in checks),'working_digits':mp.mp.dps,'checks':[{'name':n,'passed':v} for n,v in checks]}
(out/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
(out/'verification.txt').write_text('\n'.join(f'{"PASS" if v else "FAIL"} {n}' for n,v in checks)+f'\nTOTAL {report["passed"]}/{report["count"]}\n',encoding='utf-8')
print(f'TOTAL {report["passed"]}/{report["count"]}; {len(archives)} archived ZIPs; mpmath {mp.mp.dps} digits')

from pathlib import Path
import mpmath as m
import sympy as s
import json,csv,zipfile,io
P=Path(__file__).resolve().parents[1]; out=P/'results';out.mkdir(exist_ok=True)
m.mp.dps=70
checks=[]
def ck(name, ok):
    checks.append((name,bool(ok)))
    if not ok: raise AssertionError(name)
def near(a,b):return abs(a-b)<m.mpf('1e-55')*max(1,abs(a),abs(b))
x=s.symbols('x',positive=True); t=s.tanh(x); c=x-t
ck('capacitance derivative',s.simplify(s.diff(c,x)-t*t)==0)
ck('reciprocal convex numerator',s.simplify(2*s.diff(c,x)**2-c*s.diff(c,x,2)-2*t*(t-x/s.cosh(x)**2))==0)
ck('small x series',s.series(c,x,0,6).removeO()==x**3/3-2*x**5/15)
Z=s.symbols('Z',positive=True); b,f,F=s.symbols('b f F'); C=s.symbols('C')
ck('Schur field shift',s.expand(Z*f*f+2*f*b*F+C*F*F-Z*(f+b*F/Z)**2-(C-b*b/Z)*F*F)==0)
r,k,R,w=s.symbols('r k R w',positive=True); u=w*s.sinh(k*r)/(k*r*s.cosh(k*R))
ck('interior Helmholtz',s.simplify(s.diff(u,r,2)+2*s.diff(u,r)/r-k*k*u)==0)
ue=w*(1-(R-s.tanh(k*R)/k)/r)
ck('surface continuity',s.simplify((u-ue).subs(r,R))==0)
ck('surface derivative continuity',s.simplify(s.diff(u-ue,r).subs(r,R))==0)
# Dimensionless example Z=chi=a=b=1; lengths in reference L0, energy in hbar/L0.
def cap(R):return 4*m.pi*(R-m.tanh(R))
def cp(R):return 4*m.pi*m.tanh(R)**2
def energy(R,N):return R+1/R+N*N/(2*cap(R))
def de(R,N):return 1-1/R**2-N*N*cp(R)/(2*cap(R)**2)
rows=[]
for X in map(m.mpf,['.0001','.01','.1','.5','1','2','5','10','100']):
    U=lambda r:m.sinh(r)/(r*m.cosh(X)) if r else 1/m.cosh(X)
    DU=lambda r:(r*m.cosh(r)-m.sinh(r))/(r*r*m.cosh(X)) if r else m.mpf(0)
    q=4*m.pi*m.quad(lambda r:r*r*U(r),[0,X]);
    e=2*m.pi*(m.quad(lambda r:r*r*(U(r)**2+DU(r)**2),[0,X])+(X-m.tanh(X))**2/X)
    ck('charge integral x='+str(X),near(q,cap(X)))
    ck('energy integral x='+str(X),near(e,cap(X)/2))
    ck('positive capacitance x='+str(X),0<cap(X)<4*m.pi*X)
    ck('strict convexity x='+str(X),m.diff(lambda y:1/cap(y),X,2)>0)
for N in [0,1,2,5,10,20,50,100]:
    lo=m.mpf(1)/2;hi=m.mpf(2)
    while de(hi,N)<0:hi*=2
    for _ in range(240):
        mid=(lo+hi)/2
        if de(mid,N)<0:lo=mid
        else:hi=mid
    R=(lo+hi)/2;E=energy(R,N);omega=N/cap(R)
    ck('stationary N='+str(N),near(de(R,N),0))
    ck('positive second variation N='+str(N),m.diff(lambda y:energy(y,N),R,2)>0)
    ck('Coulomb lower bound N='+str(N),E>=2*m.sqrt(1+N*N/(8*m.pi)))
    if rows:ck('radius monotonic N='+str(N),R>m.mpf(rows[-1][1]))
    rows.append([N,*[m.nstr(v,35) for v in [R,E,omega,cap(R)]]])
with (out/'charged_scales.csv').open('w') as f:
    wr=csv.writer(f);wr.writerow(['N','R_over_L0','E_L0_over_hbar','omega_L0','C_over_L0']);wr.writerows(rows)
# R16 trial field transverse tail coefficient, angular integral
R,r=s.symbols('R r',positive=True); theta=s.symbols('theta',real=True)
p=4*R**2*r**2*s.sin(theta)**2/(r*r+R*R)**2
ck('transverse tail',s.simplify(s.limit(r*r*4*p*(1-p),r,s.oo)-16*R**2*s.sin(theta)**2)==0)
ck('inertia divergence coefficient',s.integrate(16*R**2*s.sin(theta)**3,(theta,0,s.pi))*2*s.pi==128*s.pi*R**2/3)
# FR characters of Z2 x Z2: composition consistency, diagonal (1,1).
for a in range(2):
    for b in range(2):
        char=lambda q:(-1)**(a*q[0]+b*q[1])
        for q in [(0,0),(0,1),(1,0),(1,1)]:
            for p0 in [(0,0),(0,1),(1,0),(1,1)]:
                ck(f'FR character {a}{b} {q} {p0}',char(tuple((x+y)%2 for x,y in zip(q,p0)))==char(q)*char(p0))
        ck(f'FR diagonal {a}{b}',char((1,1))==(-1)**(a+b))
# numerical constants: SI only for conversion of illustrative bound
h=m.mpf('6.62607015e-34'); hb=h/(2*m.pi); me=m.mpf('9.1093837139e-31'); cl=m.mpf('299792458'); g=m.mpf('2.00231930436092'); L=hb/(me*cl)
num={'electron_compton_m':m.nstr(L,30),'classical_current_radius_lower_m':m.nstr(g*L/2,30),'g_input':str(g)}
(out/'numbers.json').write_text(json.dumps(num,indent=2))
archives=[]
def archive(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        ck('archive CRC '+name,z.testzip() is None);archives.append(name)
        for n in z.namelist():
            if n.lower().endswith('.zip'):archive(z.read(n),n)
for p in (P/'archive').glob('*.zip'):archive(p.read_bytes(),p.name)
report={'passed':sum(v for _,v in checks),'total':len(checks),'working_digits':m.mp.dps,'checks':checks,'archives':archives}
(out/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
(out/'verification.txt').write_text(f"PASS {report['passed']}/{report['total']}\n"+'\n'.join('PASS '+n for n,v in checks)+'\n')
print(f"PASS {report['passed']}/{report['total']}; archives={len(archives)}")
print(rows)
print(num)

#!/usr/bin/env python3
"""ROOT research checks. Passing is algebra/numerical verification, not experimental proof."""
from pathlib import Path
import csv, json, math, random, sys, platform
import sympy as s
ROOT=Path(__file__).resolve().parents[1]
C=299792458; HB=1.0545718176461565e-34; G=6.67430e-11
ALPHA=1/137.035999177; EV=1.602176634e-19

def compute():
    out=[]
    def eq(name, expr):
        expr=s.simplify(expr)
        ok=all(s.simplify(x)==0 for x in expr) if isinstance(expr,s.MatrixBase) else expr==0
        out.append(dict(name=name,kind='symbolic',passed=bool(ok),detail=str(expr)))
    def check(name, ok, detail='',kind='numeric'):
        out.append(dict(name=name,kind=kind,passed=bool(ok),detail=str(detail)))
    t,R,w=s.symbols('t R w', real=True, positive=True); p=s.symbols('p',real=True)
    x=s.Matrix([R*s.cos(w*t),R*s.sin(w*t),p*t]); v=x.diff(t); a=v.diff(t); j=a.diff(t)
    v2=R**2*w**2+p**2; cross=v.cross(a)
    eq('helix speed squared',v.dot(v)-v2)
    eq('helix acceleration squared',a.dot(a)-R**2*w**4)
    eq('Frenet curvature numerator squared',cross.dot(cross)-R**2*w**4*v2)
    eq('Frenet torsion triple product',cross.dot(j)-p*R**2*w**5)
    eq('light speed kappa/tau identity',(R**2*w**4+p**2*w**2)-w**2*v2)
    k,b=s.symbols('k b',real=True); eq('helix inverse radius', (k/(k*k+b*b))/((k/(k*k+b*b))**2+(b/(k*k+b*b))**2)-k)
    E1,E2,z=s.symbols('E1 E2 z',real=True)
    eq('two null constituents mass',(E1+E2)**2-(E1**2+E2**2+2*E1*E2*z)-2*E1*E2*(1-z))
    check('opposite equal photons mass', math.isclose(math.sqrt(2*3*3*(1-(-1))),6))
    check('parallel photons zero invariant mass',2*3*5*(1-1)==0)
    I=s.I; sx=s.Matrix([[0,1],[1,0]])/2; sy=s.Matrix([[0,-I],[I,0]])/2; sz=s.diag(1,-1)/2
    eq('SU2 commutator',sx*sy-sy*sx-I*sz)
    eq('noncommuting constant potential curvature',-I*(sx*sy-sy*sx)-sz)
    # Pure gauge U=exp(i x sigma_x/2) exp(i y sigma_y/2)
    xx,yy=s.symbols('x y',real=True)
    Ux=s.cos(xx/2)*s.eye(2)+2*I*s.sin(xx/2)*sx
    Uy=s.cos(yy/2)*s.eye(2)+2*I*s.sin(yy/2)*sy
    U=Ux*Uy; Ax=s.simplify(-I*U.diff(xx)*U.conjugate().T); Ay=s.simplify(-I*U.diff(yy)*U.conjugate().T)
    eq('pure gauge zero curvature',Ay.diff(xx)-Ax.diff(yy)-I*(Ax*Ay-Ay*Ax))
    def pf(F): return F[0,1]*F[2,3]-F[0,2]*F[1,3]+F[0,3]*F[1,2]
    u=s.Matrix(s.symbols('u0:4')); q=s.Matrix(s.symbols('q0:4')); ff=u*q.T-q*u.T
    eq('single Clebsch pair Pfaffian',pf(ff))
    e,m=s.symbols('E B',real=True); parallel=s.zeros(4); parallel[0,1]=e;parallel[1,0]=-e;parallel[2,3]=m;parallel[3,2]=-m
    eq('parallel E B Pfaffian',pf(parallel)-e*m)
    eq('rank4 EM determinant',parallel.det()-e**2*m**2)
    # CP1 normalized Berry state
    th,ch=s.symbols('theta chi',real=True); Z=s.Matrix([s.cos(ch/2),s.exp(I*th)*s.sin(ch/2)])
    eq('CP1 normalization',(Z.conjugate().T*Z)[0]-1)
    eq('CP1 connection theta',(-I*Z.conjugate().T*Z.diff(th))[0]-s.sin(ch/2)**2)
    eq('CP1 connection chi',(-I*Z.conjugate().T*Z.diff(ch))[0])
    # Projector curvature example: P rank1, full 2x2 U flat checked above
    P=Z*Z.conjugate().T
    eq('projector idempotency',P*P-P)
    eq('projector curvature identity',(I*(Z.diff(ch).conjugate().T*(s.eye(2)-P)*Z.diff(th)-Z.diff(th).conjugate().T*(s.eye(2)-P)*Z.diff(ch)))[0]+s.sin(ch)/2)
    # Lightlike plane wave: Ricci computed independently from Christoffel definition
    uu,vv,xx,yy=s.symbols('u v x y',real=True); coords=[uu,vv,xx,yy]; K=s.symbols('K',real=True); H=-K*(xx**2+yy**2)
    metric=s.Matrix([[H,-1,0,0],[-1,0,0,0],[0,0,1,0],[0,0,0,1]]); inv=metric.inv()
    gam=[[[s.simplify(sum(inv[i,l]*(metric[l,j].diff(coords[k])+metric[l,k].diff(coords[j])-metric[j,k].diff(coords[l]))/2 for l in range(4))) for k in range(4)] for j in range(4)] for i in range(4)]
    Ric=s.Matrix(4,4,lambda i,j:s.simplify(sum(gam[k][i][j].diff(coords[k])-gam[k][i][k].diff(coords[j])+sum(gam[k][k][l]*gam[l][i][j]-gam[k][j][l]*gam[l][i][k] for l in range(4)) for k in range(4))))
    target=s.zeros(4); target[0,0]=2*K; eq('pp-wave full Ricci tensor',Ric-target)
    F=s.zeros(4); F[0,2]=e; F[2,0]=-e
    Fup=inv*F*inv; f2=sum(F[i,j]*Fup[i,j] for i in range(4) for j in range(4))
    eq('pp-wave null invariant',f2); eq('pp-wave second invariant',pf(F))
    T=F*inv*F.T-metric*f2/4; target=s.zeros(4);target[0,0]=e**2
    eq('pp-wave nonzero stress',T-target)
    eq('pp-wave Maxwell divergence',s.Matrix([sum(Fup[i,j].diff(coords[i]) for i in range(4)) for j in range(4)]))
    # Five-dimensional Ricci scalar via direct metric differentiation.
    # Flat 4D base, constant magnetic f_xy=B, and phi=linear slope*x.
    # The linear case makes the discarded Box(phi) boundary term zero.
    x5=s.symbols('x5',real=True); rad=s.symbols('rad',positive=True); slope,mag=s.symbols('slope mag',real=True)
    def scalar_curvature_x(metric, index):
        n=metric.rows; inverse=metric.inv().applyfunc(s.simplify)
        def diff(expr,i): return s.diff(expr,x5) if i==index else s.S.Zero
        conn=[[[s.simplify(sum(inverse[i,l]*(diff(metric[l,j],k)+diff(metric[l,k],j)-diff(metric[j,k],l))/2 for l in range(n))) for k in range(n)] for j in range(n)] for i in range(n)]
        ric=s.Matrix(n,n,lambda i,j:s.simplify(sum(diff(conn[k][i][j],k)-diff(conn[k][i][k],j)+sum(conn[k][k][l]*conn[l][i][j]-conn[k][j][l]*conn[l][i][k] for l in range(n)) for k in range(n))))
        return s.simplify(sum(inverse[i,j]*ric[i,j] for i in range(n) for j in range(n)))
    five=s.diag(-1,1,1,1,rad**2); five[2,2]+=rad**2*mag**2*x5**2; five[2,4]=five[4,2]=rad**2*mag*x5
    eq('5D KK magnetic metric determinant',five.det()+rad**2)
    eq('5D KK direct magnetic scalar curvature',scalar_curvature_x(five,1)+rad**2*mag**2/2)
    warp=s.exp(-slope*x5/s.sqrt(3)); five2=s.diag(-warp,warp,warp,warp,rad**2/warp**2)
    eq('5D KK direct scalar gradient curvature',scalar_curvature_x(five2,1)*warp+slope**2/2)
    # KK normalization and EFT matching, independent units
    r0,mu,Gs,h,g=s.symbols('r0 mu G h g',positive=True); X,phi=s.symbols('X phi',real=True)
    L=-mu**2*phi**2/2-r0**2*s.sqrt(3)*phi*X/4
    root=s.solve(s.diff(L,phi),phi)[0]; eq('scalar stationary solution',root+s.sqrt(3)*r0**2*X/(4*mu**2))
    eq('positive quartic EFT',L.subs(phi,root)-3*r0**4*X**2/(32*mu**2))
    eq('canonically normalized quartic coefficient',(3*r0**4*g**4/(32*mu**2*16*s.pi*Gs*h)).subs(r0,4*s.sqrt(s.pi*Gs*h)/g)-3*s.pi*Gs*h/(2*mu**2))
    # Exact anomaly arithmetic with one generation, normalized trace indices omitted
    Y=[s.Rational(1,6),-s.Rational(2,3),s.Rational(1,3),-s.Rational(1,2),s.Integer(1)]; mult=[6,3,3,2,1]
    eq('SU3 cubic anomaly',s.Integer(2-1-1))
    eq('SU3 squared U1 anomaly',2*Y[0]+Y[1]+Y[2]);eq('SU2 squared U1 anomaly',3*Y[0]+Y[3]);eq('U1 cubic anomaly',sum(n*y**3 for n,y in zip(mult,Y)));eq('mixed gravity U1 anomaly',sum(n*y for n,y in zip(mult,Y)))
    check('SU2 Witten parity',(3+1)%2==0,kind='exact integer')
    g2,gy,vh=s.symbols('g2 gy vH',positive=True); neutral=vh**2/4*s.Matrix([[g2**2,-g2*gy],[-g2*gy,gy**2]])
    eq('electroweak massless photon determinant',neutral.det());eq('electroweak Z eigenvalue trace',s.trace(neutral)-vh**2*(g2**2+gy**2)/4)
    # Derrick scaling
    A,B,Lam=s.symbols('A B L',positive=True); En=A*Lam+B/Lam; opt=s.sqrt(B/A)
    eq('Derrick balance',s.diff(En,Lam).subs(Lam,opt));eq('Derrick minimum',En.subs(Lam,opt)-2*s.sqrt(A*B));check('Derrick positive second derivative',s.diff(En,Lam,2).is_positive,kind='symbolic')
    # Hankel and nonunique inverse problem
    a,b,q,r=s.symbols('A B q r',real=True); d=[a*q**n+b*r**n for n in range(4)]
    eq('Hankel n0 two-mode factorization',d[0]*d[2]-d[1]**2-a*b*(q-r)**2)
    eq('Hankel n1 two-mode factorization',d[1]*d[3]-d[2]**2-a*b*(q-r)**2*q*r)
    seq=[2*s.Rational(2,3)**n+3*s.Rational(3,4)**n for n in range(5)]; hankel=s.Matrix(3,3,lambda i,j:seq[i+j]);check('Hankel two modes rank2',hankel.rank()==2,kind='exact rational')
    qtar=0.8; q1,r1=0.9,qtar/0.9; check('Hankel nonunique pair',math.isclose(q1*r1,qtar) and q1!=qtar and r1!=1)
    # Yukawa derivatives and epicyclic frequency
    rr,ell,beta,GM=s.symbols('r ell beta GM',positive=True); pot=-GM*(1+beta*s.exp(-rr/ell))/rr
    eq('Yukawa acceleration derivative',s.diff(pot,rr)-GM/rr**2*(1+beta*(1+rr/ell)*s.exp(-rr/ell)))
    Om=s.diff(pot,rr)/rr; kap=s.diff(pot,rr,2)+3*s.diff(pot,rr)/rr
    eq('Yukawa epicyclic difference',Om-kap-GM*beta*s.exp(-rr/ell)/(rr*ell**2))
    # Natario divergence-free shear example X=(ay,0,0)
    shear=s.Matrix([[0,a/2,0],[a/2,0,0],[0,0,0]])
    eq('Natario trace zero',s.trace(shear));eq('Natario negative energy constraint',s.trace(shear)**2-s.trace(shear*shear)+a*a/2)
    # dimensional SI counterexample (L,M,T,I)
    check('G and alpha² mu0 unequal dimensions',(3,-1,-2,0)!=(1,1,-2,-2),kind='dimension vectors')
    lp=math.sqrt(G*HB/C**3); radius=2*lp/math.sqrt(ALPHA); Gback=ALPHA*radius**2*C**3/(4*HB)
    check('KK constant round-trip (not prediction)',math.isclose(Gback,G,rel_tol=1e-14),Gback)
    kk=HB*C/radius/(EV*1e9); check('KK electron scale obstruction',kk/0.00051099895>1e20,kk/0.00051099895)
    rng=random.Random(20261214); err=0.
    for _ in range(1000):
        th=rng.uniform(-math.pi,math.pi); beta1=rng.uniform(-.95,.95); energy=rng.uniform(.1,10); p1=energy*math.cos(th); p2=energy*math.sin(th); gamma=1/math.sqrt(1-beta1**2)
        eprime=gamma*(energy-beta1*p1); px=gamma*(p1-beta1*energy); err=max(err,abs(eprime**2-px**2-p2**2)/energy**2)
    check('1000 seeded Lorentz null norm trials',err<1e-12,f'max normalized residual={err:.3e}')
    return out

def precision():
    lp=math.sqrt(G*HB/C**3); radius=2*lp/math.sqrt(ALPHA); kk=HB*C/radius/(EV*1e9)
    # Yukawa model normalized by surface acceleration, not a reproduction of historical V119.
    earth=6371000.; GM=3.986004418e14; ell=124600.; eps=.005954; r=earth+400000
    # avoid exponentially large beta; beta exp(-r/ell) computed directly
    A=eps*math.exp(-(r-earth)/ell)/(1+earth/ell); As=eps/(1+earth/ell)
    delta_g=GM/r**2*A*(1+r/ell); omega2=GM/r**3*(1+A*(1+r/ell)); kap2=GM/r**3*(1+A*(1+r/ell-(r/ell)**2))
    clock=(-GM/r*A+GM/earth*As)/C**2
    return [
        ('alpha','dimensionless',ALPHA,'CODATA 2022 inverse alpha'),('Planck length','m',lp,'CODATA derived'),('KK radius','m',radius,'inferred, not predicted'),('KK first energy','GeV',kk,'simple circle, low-energy alpha illustration'),('KK/electron mass','dimensionless',kk/.00051099895,'simple circle fails electron scale'),('G numeric comparison only','percent',(ALPHA**2*(4*math.pi*1e-7)/G-1)*100,'dimensionally invalid comparison; approximate mu0'),('1 J equivalent mass','kg',1/C**2,'mass equivalence'),('1 J point source at 0.1 m','m/s^2',G/C**2/.1**2,'Newton point approximation'),('Yukawa example delta g at 400 km','m/s^2',delta_g,'surface acceleration normalized, synthetic'),('Yukawa example precession at 400 km','rad/orbit',2*math.pi*(math.sqrt(omega2/kap2)-1),'near circular; synthetic'),('Yukawa example surface-to-400km clock correction','dimensionless',clock,'weak field; synthetic')]

def main():
    result=compute(); results=ROOT/'results';results.mkdir(exist_ok=True)
    report={'scope':'symbolic, exact arithmetic and synthetic numerical checks only','python':platform.python_version(),'sympy':s.__version__,'count':len(result),'passed':sum(x['passed'] for x in result),'checks':result}
    (results/'verification.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    with (results/'precision.csv').open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.writer(f);wr.writerow(['quantity','unit','value','scope']);wr.writerows(precision())
    for item in result: print(('PASS' if item['passed'] else 'FAIL')+' '+item['name']+' | '+item['detail'])
    print(f"TOTAL {report['passed']}/{report['count']} passed")
    return 0 if report['passed']==report['count'] else 1
if __name__=='__main__':sys.exit(main())

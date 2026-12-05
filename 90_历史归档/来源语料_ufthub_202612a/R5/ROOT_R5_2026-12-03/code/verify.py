#!/usr/bin/env python3
"""ROOT R5: conditional mathematical checks; no experimental observations."""
from pathlib import Path
import json, csv
import mpmath as m
import sympy as s
m.mp.dps=70
D=m.mpf
out=Path(__file__).resolve().parents[1]/'results'; out.mkdir(exist_ok=True)
checks=[]
def check(name,ok):
    checks.append(dict(name=name,passed=bool(ok)))
def close(a,b): return abs(a-b)<D('1e-58')*max(1,abs(a),abs(b))
def fmt(x): return m.nstr(x,45)
# One-/two-loop Veneziano gauge-Yukawa system (Litim-Sannino).
def beta(z,eps):
    g,y,h,v=z
    B=4*eps/3; C=25+26*eps/3; T=2*(D('5.5')+eps)**2; E=13+2*eps
    return m.matrix([g*g*(B+C*g-T*y),y*(E*y-6*g),-(11+2*eps)*y*y+4*h*(y+2*h),12*h*h+4*v*(v+4*h+y)])
rows=[]
for eps in map(D,['.001','.005','.01','.02','.05','.1']):
    B=4*eps/3; C=25+26*eps/3; T=2*(D('5.5')+eps)**2; E=13+2*eps
    g=B*E/(6*T-C*E); y=6*g/E
    h=y*(m.sqrt(23+4*eps)-1)/4
    v=(-(4*h+y)+m.sqrt((4*h+y)**2-12*h*h))/2
    z=m.matrix([g,y,h,v]); J=m.matrix([[C*g*g,-T*g*g],[-6*y,E*y]])
    eig=sorted(m.eig(J)[0])+[4*y+16*h,4*(2*v+4*h+y)]
    check('positive denominator '+str(eps),6*T-C*E>0)
    check('four beta residuals '+str(eps),max(abs(i) for i in beta(z,eps))<D('1e-65'))
    check('quartic bounded branch '+str(eps),h>0 and h+v>0)
    check('one UV-attractive direction '+str(eps),sum(i<0 for i in eig)==1 and sum(i>0 for i in eig)==3)
    Jnum=m.matrix(4)
    for i in range(4):
        for j in range(4):
            def f(x):
                zz=m.matrix(z); zz[j]=x; return beta(zz,eps)[i]
            Jnum[i,j]=m.diff(f,z[j])
    en=sorted([m.re(i) for i in m.eig(Jnum)[0]])
    check('independent Jacobian eigenvalues '+str(eps),all(close(i,j) for i,j in zip(en,sorted(eig))))
    rows.append(dict(epsilon=fmt(eps),ag=fmt(g),ay=fmt(y),ah=fmt(h),av=fmt(v),ah_plus_av=fmt(h+v),**{f'eig{i+1}':fmt(x) for i,x in enumerate(sorted(eig))}))
# Symbolic identities for the covariant two-scalar Einstein-frame potential.
K,C,U=s.symbols('K C U', positive=True); t,x=s.symbols('t x', real=True)
F=K**2*C/(8*s.pi); W=K**4*U
check('fixed point radial flatness',s.simplify(s.diff(W/F**2,K))==0)
check('fixed point radial zero Hessian',s.simplify(s.diff(W/F**2,K,2))==0)
D0,E0,L0,b,d,A=s.symbols('D0 E0 L0 b d A',real=True)
P=A+b*t+d*x+D0*t*t+2*L0*t*x+E0*x*x
H=s.hessian(P,(t,x)); sol=s.Matrix([[D0,L0],[L0,E0]]).inv()*s.Matrix([-b/2,-d/2]);
check('joint stationary solution',all(s.simplify(i)==0 for i in s.Matrix([s.diff(P,t),s.diff(P,x)]).subs({t:sol[0],x:sol[1]})))
check('Hessian determinant',s.expand(H.det()-4*(D0*E0-L0**2))==0)
# Arbitrary uncalibrated example; t and x are dimensionless.
subs={A:s.Rational(1,50),b:-s.Rational(1,50),d:s.Rational(1,100),D0:s.Rational(1,200),E0:s.Rational(1,50),L0:s.Rational(1,500)}
sv=sol.subs(subs); hv=H.subs(subs); pv=s.simplify(P.subs(subs).subs({t:sv[0],x:sv[1]}))
check('example local minimum',hv[0,0]>0 and hv.det()>0)
# Einstein frame matter mass cancels radial dependence if all Jordan masses ∝ K.
y=s.Function('y')(x); cr=s.Function('cr')(x); k0,c0,hb=s.symbols('k0 c0 hb',positive=True)
mE=hb*K*y*s.sqrt(k0**2*c0/(K*K*cr))
check('universal radial cancellation',s.simplify(s.diff(mE,K))==0)
check('shape scalar charge',s.simplify(s.diff(mE,x)/mE-s.diff(y,x)/y+s.diff(cr,x)/(2*cr))==0)
# Rank test: geometry cannot determine independent finite local coefficients.
R0,F0,A0,B0=s.symbols('R0 F0 A0 B0',positive=True)
obs=s.Matrix([1/(16*s.pi*(R0+A0)),hb/(16*s.pi*(F0+B0))]); det=s.factor(obs.jacobian((A0,B0)).det())
check('independent local counterterms rank 2',det.equals(hb/(256*s.pi**2*(A0+R0)**2*(B0+F0)**2)))
# Audit R3/R4 and previous constants; SI only for dimensional reference.
cs=m.log(D(27)/16); q=[1,2,3,4]; w=[4,-12,12,-4]
for k in range(3): check(f'R4 vacuum moment {k}',sum(wi*qi**k for wi,qi in zip(w,q))==0)
uf=sum(wi*qi**2*m.log(qi) for wi,qi in zip(w,q))/(64*m.pi**2)
check('R4 finite vacuum sign',uf<0)
check('R4 finite vacuum algebra',close(uf,(108*m.log(3)-176*m.log(2))/(64*m.pi**2)))
alpha=D('0.0072973525643'); G=D('6.67430e-11'); c=D(299792458); hsi=D('6.62607015e-34'); hbar=hsi/(2*m.pi); lp=m.sqrt(G*hbar/c**3)
ls=lp*m.sqrt(cs/(12*m.pi)); Ri=2*lp/m.sqrt(alpha); eta=Ri/ls
check('R2 KK and induced scale match',close(48*m.pi/(cs*eta**2),alpha))
check('R3 curvature weights', [6-24*s.Rational(5,24),6-24*s.Rational(1,3),6-24*s.Rational(5,24)]==[1,-2,1])
check('R3 gauge beta coefficient',3*(s.Rational(4,3)+2*s.Rational(1,3))==6)
check('R3 Weyl coefficient',s.Rational(12,120)+s.Rational(3,20)==s.Rational(1,4))
# Recompute threshold matching using explicitly stated input, not a new prediction.
MZ=D('91.1876'); MU=D('1e16'); av=[D('59.02'),D('29.585'),D('8.4746')]; b=[D('4.1'),-D(19)/6,-D(7)]
A=[a-bi*m.log(MU/MZ)/(2*m.pi) for a,bi in zip(av,b)]
MT=MU*m.exp(-3*m.pi/4*(A[1]-A[0])); MO=MU*m.exp(-m.pi/2*(A[2]-A[0]))
check('R3 threshold weak matching',close(A[1]-D(8)/3*m.log(MU/MT)/(2*m.pi),A[0]))
check('R3 threshold strong matching',close(A[2]-4*m.log(MU/MO)/(2*m.pi),A[0]))
check('R3 threshold range',MZ<MT<MU and MZ<MO<MU)
# RG invariant transmutation scale: beta=-b g², arbitrary integration constant.
g,bb,mu=s.symbols('g bb mu', positive=True); logL=s.log(mu)-1/(bb*g)
check('RG invariant scale',s.simplify(mu*s.diff(logL,mu)-bb*g*g*s.diff(logL,g))==0)
summary={'working_digits':70,'passed':sum(c['passed'] for c in checks),'total':len(checks),'checks':checks,'fixed_points':rows,'example':{'t0':str(sv[0]),'x0':str(sv[1]),'Hessian':str(hv),'Umin':str(pv),'K_over_mu':fmt(m.exp(D(str(sv[0].evalf(65)))/2))},'audit':{'finite_spectrum':fmt(cs),'U_finite':fmt(uf),'U_target_reference':fmt(D('2.846e-122')*(cs/(12*m.pi))**2/(8*m.pi)),'eta':fmt(eta),'ls_m':fmt(ls),'Ri_m':fmt(Ri),'R3_MT_GeV':fmt(MT),'R3_MO_GeV':fmt(MO),'R3_alpha_U_inv':fmt(A[0])}}
(out/'verification.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
with (out/'fixed_points.csv').open('w',newline='',encoding='utf-8') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys()); writer.writeheader(); writer.writerows(rows)
text='ROOT R5 mathematical verification\n'+ '\n'.join(('PASS ' if c['passed'] else 'FAIL ')+c['name'] for c in checks)+'\n'+json.dumps({k:v for k,v in summary.items() if k!='checks'},indent=2,ensure_ascii=False)
(out/'verification.txt').write_text(text+'\n',encoding='utf-8'); print(f"{summary['passed']}/{summary['total']} passed")
if summary['passed']!=summary['total']: raise SystemExit(1)

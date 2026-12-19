"""ROOT audit: checks of identities and counterexamples; not physics certification."""
import sympy as s
import math
from fractions import Fraction as F
n=0
def check(name, cond):
    global n
    if not bool(cond): raise AssertionError(name)
    n+=1; print(f'PASS {n:02d} {name}')
t,R,w,h=s.symbols('t R w h', real=True); r=s.Matrix([R*s.cos(w*t),R*s.sin(w*t),h*t]); v=r.diff(t); a=v.diff(t)
check('helix speed squared',s.simplify(v.dot(v))==R**2*w**2+h**2)
check('helix orthogonality',s.simplify(v.dot(a))==0)
check('helix acceleration squared',s.simplify(a.dot(a))==R**2*w**4)
check('nonzero axial speed contradicts R*omega=1 and total speed=1',s.simplify(v.dot(v).subs({R:1,w:1})-1)==h*h)
# Fixed-axis helix curvatures in unit speed; formula for w>0,R>0.
k=R*w*w/(R*R*w*w+h*h); tau=h*w/(R*R*w*w+h*h)
check('helix curvature torsion frequency identity',s.simplify(k*k+tau*tau-w*w/(R*R*w*w+h*h))==0)
# SI dimensions (M,L,T,I).
def add(*ds): return tuple(sum(x) for x in zip(*ds))
def scale(d,k): return tuple(k*x for x in d)
G=(-1,3,-2,0); c=(0,1,-1,0); eps=(-1,-3,4,2); mu=(1,1,-2,-2); m=(1,0,0,0); acc=(0,1,-2,0); B=(1,0,-2,-1); E=(1,1,-3,-1); q=(0,0,1,1); omega=(0,0,0,0); dt=(0,0,-1,0)
check('G vs alpha^2 mu0 dimensional contradiction',G!=mu)
f_req=add(E,scale(add(acc,dt),-1)); f_expr=add(c,scale(add(eps,G),F(1,2)))
check('required f dimensions kg/A',f_req==(1,0,0,-1))
check('original f incompatible',f_expr==(-1,1,0,1) and f_expr!=f_req)
check('nuclear D dimensions jerk not acceleration',add(G,m,c,(0,-3,0,0))==(0,1,-3,0))
check('magnetic formula missing velocity dimensions',add(mu,q,(0,-2,0,0))!=B and add(mu,q,(0,-2,0,0),c)==B)
check('Z prime dimensions',add(c,scale(eps,-1))==(1,4,-5,-2))
check('k prime dimensions from q formula',add(q,scale(m,-1),scale(dt,-1))==(-1,0,2,1))
# Motion momentum: p=m(C-v) produces reversed acceleration.
M,C,A,V=s.symbols('M C A V',real=True)
check('rest momentum nonzero for M,C nonzero',(M*(C-V)).subs(V,0)==M*C)
check('fixed mass force sign',s.diff(M*(C-(V+A*t)),t)==-M*A)
# Electric charge is derivative of bounded observable, and E is sign reversed.
K,Q,O=s.symbols('K Q O', nonzero=True, real=True)
invOmega=1/O-Q*t/K
check('constant charge implies affine inverse solid angle',-K*s.diff(invOmega,t)==Q)
check('periodic inverse angle net charge zero',s.integrate(-K*s.diff(2+s.sin(t),t),(t,0,2*s.pi))==0)
eps0_sym, r0=s.symbols('epsilon0 r0', positive=True)
E_source=-Q/(4*s.pi*eps0_sym*r0**2); E_coulomb=Q/(4*s.pi*eps0_sym*r0**2)
check('electric sign conflict',s.simplify(E_source/E_coulomb)==-1)
# Uniform static charge B candidate nonzero: take dimensionless units at x=1.
vel,gamma,mu0_sym=s.symbols('vel gamma mu0', real=True)
B_source=mu0_sym*gamma*Q*(r0-vel*t)/(4*s.pi*(gamma**2*(r0-vel*t)**2)**s.Rational(3,2))
B_static=s.simplify(B_source.subs({vel:0,gamma:1}))
check('static charge candidate B nonzero vs Maxwell zero',B_static==mu0_sym*Q/(4*s.pi*r0**2))
# Derivative of Newton acceleration for constant source mass.
x,y,z,vx,vy,vz=s.symbols('x y z vx vy vz', real=True); X=s.Matrix([x,y,z]); U=s.Matrix([vx,vy,vz]); rr=s.sqrt(X.dot(X)); g=-M*X/rr**3
jerk=g.jacobian(X)*U
check('nuclear formula equals Newton jerk when C=dR/dt',s.simplify(jerk+M*(U-3*X*X.dot(U)/rr**2)/rr**3)==s.zeros(3,1))
check('vacuum tidal trace zero',s.simplify(s.trace(g.jacobian(X)))==0)
check('tidal eigenvalues radial axis',s.simplify(g.jacobian(X).subs({y:0,z:0,x:1}))==s.diag(2*M,-M,-M))
# General radial wave repair, c=1.
rho=s.symbols('r',positive=True); f=s.Function('f'); j=s.Function('j'); L=f(t-rho)+j(t+rho)
wave=lambda u:s.diff(u,rho,2)+2/rho*s.diff(u,rho)-s.diff(u,t,2)
check('unscaled radial wave generic nonzero residual',s.simplify(wave(L)-2/rho*(s.diff(L,rho)))==0 and wave(L)!=0)
check('scaled radial wave solves equation r>0',s.simplify(wave(L/rho))==0)
# Paired heat kernel coefficients; independent algebra based on standard a4.
xi,riem,ric,sc=s.symbols('xi Riem2 Ric2 R2',real=True)
scalar=(riem-ric)/180+s.Rational(1,2)*(xi-s.Rational(1,6))**2*sc
dirac=(5*sc-8*ric-7*riem)/360
paired=s.expand(2*scalar-dirac/2)
weyl=riem-2*ric+sc/3; euler=riem-4*ric+sc
check('paired a4 curvature squared decomposition',s.simplify(paired-(weyl/24-euler/48+(xi-s.Rational(1,6))**2*sc))==0)
check('nonvanishing Weyl coefficient independent of xi',s.diff(paired,riem)==s.Rational(1,48) and s.diff(paired,ric)==0)
check('flat vacuum cancels but curved Ricci-flat a4 survives',paired.subs({sc:0,ric:0})==riem/48)
p,A0,B0=s.symbols('p A0 B0',nonzero=True)
check('fourth-order propagator opposite residues',s.cancel(1/(p*(A0+B0*p))-(1/p-1/(p+A0/B0))/A0)==0)
# Numerical illustration: values are CODATA 2022, not an equality test of mismatched units.
c0=299792458.; G0=6.67430e-11; al=7.2973525643e-3; mu0=1.25663706127e-6; eps0=1/(mu0*c0*c0); hb=6.62607015e-34/(2*math.pi); e=1.602176634e-19; me=9.1093837139e-31; mp=1.67262192595e-27
print('SI numeric only alpha^2 mu0 = %.12g, G = %.12g, numerical relative gap = %.8g'%(al**2*mu0,G0,al**2*mu0/G0-1))
print('Z=Gc/2 %.12g; Zprime=c/(8*pi*eps0) %.12g'%(G0*c0/2,c0/(8*math.pi*eps0)))
print('electron-proton electric/gravity ratio %.10g'%(e*e/(4*math.pi*eps0*G0*me*mp)))
check('electric/gravity magnitude ratio > 1e39',e*e/(4*math.pi*eps0*G0*me*mp)>1e39)
check('SI numeric coincidence differs > 0.1 percent',abs(al**2*mu0/G0-1)>0.001)
# Scaled e.g. alpha fixed, freely chosen length -> different G; dimensional input not predicted.
print('Weyl coefficient ratio scale L^2/lP^2 for q=1 = %.10g'%(1/(12*al)))
print(f'{n}/{n} audit assertions passed (including successful detection of contradictions).')

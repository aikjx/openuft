"""ROOT mass-gap and Gauss-law audit; algebra and radial electrostatic slice only."""
import math
import sympy as s
import mpmath as mp
from scipy.integrate import solve_ivp, quad
mp.mp.dps=60
n=0
def check(name,ok):
    global n
    if not bool(ok): raise AssertionError(name)
    n+=1; print(f'PASS {n:02d} {name}')
a,b,m,w,k,t,R,A,B,P,N,C,D=s.symbols('a b mu omega k t R A B P N C D',positive=True)
u=s.symbols('u',real=True)
check('potential identity supporting gap bound',s.factor(a*m*m*(1-u)-a*m*m*(1-u*u)/2)==a*m*m*(u-1)**2/2)
check('massive dispersion still has unit front speed',s.limit(s.sqrt(k*k+m*m)/k,k,s.oo)==1)
check('group speed below 1',s.simplify(1-(k/s.sqrt(k*k+m*m))**2)==m*m/(k*k+m*m))
check('fixed charge energy square completion',s.simplify(N*N/(2*C)+C*w*w/2-w*N-(N-C*w)**2/(2*C))==0)
I=C*R**3+D*R
E=A*R+B/R+P*R**3+N*N/(2*I)
check('strict convexity of inverse inertia',s.expand(2*s.diff(I,R)**2-I*s.diff(I,R,2))==12*C*C*R**4+6*C*D*R**2+2*D*D)
check('potential term increases curvature',s.diff(P*R**3,R,2)==6*P*R)
check('Derrick virial identity',s.simplify(R*s.diff(E,R)-(A*R-B/R+3*P*R**3-N*N*R*s.diff(I,R)/(2*I**2)))==0)
z=s.symbols('z',positive=True)
ratio=3*(z-s.tanh(z))/z**3
check('weak coupling inertia expansion',s.series(ratio,z,0,6).removeO()==1-s.Rational(2,5)*z*z+s.Rational(17,105)*z**4)
check('strong coupling ratio tends zero',s.limit(ratio,z,s.oo)==0)
check('strong coupling capacity factor tends one',s.limit(1-s.tanh(z)/z,z,s.oo)==1)
r=s.symbols('r',positive=True); L=s.symbols('L',positive=True)
f=s.sinh(k*r)/(k*r*s.cosh(k*L))
check('constant sphere interior Gauss differential equation',s.simplify(s.diff(f,r,2)+2*s.diff(f,r)/r-k*k*f)==0)
check('boundary matching to Coulomb solution',s.simplify((f+r*s.diff(f,r)).subs(r,L))==1)
check('central regularity',s.limit(s.diff(f,r),r,0)==0)
for zv in ('0.01','0.1','1','3','10'):
    zz=mp.mpf(zv); rat=3*(zz-mp.tanh(zz))/zz**3
    check(f'positive screened inertia smaller than ungauged z={zv}',0<rat<1)
    print(f'  I_g/I_0 = {mp.nstr(rat,16)}; capacity fraction = {mp.nstr(1-mp.tanh(zz)/zz,16)}')
# Radial independent numerical ODE: y=r*(1-A0/omega), y''=e² w(r)y, y(0)=0, y'(R)=1.
# R=1, omega=1. w>=0 compact support. For smooth profile w=(1-r²)^2.
for label,e2,profile in [('ball',0.01,lambda r:1.),('ball',1.,lambda r:1.),('ball',9.,lambda r:1.),('smooth',.1,lambda r:(1-r*r)**2),('smooth',1.,lambda r:(1-r*r)**2),('smooth',10.,lambda r:(1-r*r)**2)]:
    sol=solve_ivp(lambda r,Y:(Y[1],e2*profile(r)*Y[0]),(0.,1.),(0.,1.),rtol=2e-12,atol=2e-13,dense_output=True)
    assert sol.success
    norm=sol.y[1,-1]; cap=1-sol.y[0,-1]/norm
    def yy(r):return sol.sol(r)/norm
    def ff(r):return yy(r)[0]/r if r else 1/norm
    def fp(r):
        if not r: return 0.
        y,yp=yy(r);return (yp-y/r)/r
    I0=4*math.pi*quad(lambda r:r*r*profile(r),0,1,epsabs=1e-11)[0]
    Ig=4*math.pi*quad(lambda r:r*r*profile(r)*ff(r),0,1,epsabs=1e-11)[0]
    Ig_flux=4*math.pi*cap/e2
    kinetic=2*math.pi*quad(lambda r:r*r*profile(r)*ff(r)**2,0,1,epsabs=1e-11)[0]
    electric=2*math.pi/e2*(quad(lambda r:r*r*fp(r)**2,0,1,epsabs=1e-11)[0]+cap**2)
    check(f'{label} e2={e2}: flux matches matter charge',abs(Ig-Ig_flux)<2e-9)
    check(f'{label} e2={e2}: energy=omega N/2',abs(kinetic+electric-Ig/2)<2e-9)
    check(f'{label} e2={e2}: screened inertia and capacitance bounds',0<Ig<min(I0,4*math.pi/e2))
    if label=='ball':
        z=math.sqrt(e2); exact=4*math.pi/e2*(1-math.tanh(z)/z)
        check(f'ball e2={e2}: independent ODE vs analytic',abs(Ig-exact)<2e-9)
    print(f'  I_g={Ig:.12g}; I_g/I0={Ig/I0:.12g}; capacity_fraction={cap:.12g}; flux_residual={abs(Ig-Ig_flux):.3g}; energy_residual={abs(kinetic+electric-Ig/2):.3g}')
# Numerical fixed-shape energy: A=B=C=D=P=1, N varying. No PDE existence claim.
from scipy.optimize import brentq
for q in (0,1,4,10):
    der=lambda R:1-1/R**2+3*R**2-q*q*(3*R**2+1)/(2*(R**3+R)**2)
    rstar=brentq(der,.01,20,xtol=1e-13)
    check(f'fixed shape virial residual N={q}',abs(der(rstar))<1e-10)
    print(f'  radius={rstar:.12g}; omega={q/(rstar**3+rstar):.12g}')
print(f'{n}/{n} checks passed; identities and restricted radial Gauss ODE, not a full soliton or experiment.')

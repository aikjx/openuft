"""Conditional mathematical tests, not particle-physics certification."""
import math
import sympy as s
from scipy.integrate import quad
n=0
def check(name, cond):
    global n
    assert bool(cond), name
    n+=1
    print(f'PASS {n:02d} {name}')
r,R,c,d=s.symbols('r R c d',positive=True)
f=c*r**3+d*r
check('rotor inverse inertia strictly convex',s.expand(2*s.diff(f,r)**2-f*s.diff(f,r,2))==12*c*c*r**4+6*c*d*r*r+2*d*d)
# angular integrals for explicit Hopf map, n_perp^2=4u(1-u)
x=s.symbols('x',real=True)
check('angular sin squared',s.integrate(2*s.pi*(1-x*x),(x,-1,1))==8*s.pi/3)
check('angular sin fourth',s.integrate(2*s.pi*(1-x*x)**2,(x,-1,1))==32*s.pi/15)
D=128*s.pi*R**2*r**4/(3*(r*r+R*R)**2)-2048*s.pi*R**4*r**6/(15*(r*r+R*R)**4)
check('Hopf inertia asymptotic shell density',s.limit(D,r,s.oo)==128*s.pi*R**2/3)
check('shell density at origin',s.limit(D,r,0)==0)
# R=1 and a=1. Radial deformation rho=r sqrt(1+r^2), degree 1.
def density(r, improved=False):
    rho=r*math.sqrt(1+r*r) if improved else r
    u=4*rho*rho/(1+rho*rho)**2
    return r*r*(32*math.pi*u/3-128*math.pi*u*u/15)
for L in (10,100,1000):
    val=quad(density,0,L,epsabs=1e-8)[0]
    print(f'original inertia L={L}: {val:.9g}; I/L={val/L:.9g}')
check('original inertia diverges linearly',abs(quad(density,0,1000)[0]/1000/(128*math.pi/3)-1)<.01)
new=quad(lambda r:density(r,True),0,math.inf)[0]
print(f'localized trial inertia a=R=1: {new:.12g}')
check('deformed tail finite and positive',new>0 and math.isfinite(new))
# Exact initial data for a= b=1, charge N=1, radial smooth polynomial bump.
# H_ij=0; I=4pi integral r^2 sin(f)^2 (a+b f_r^2) dr.
prev=None
for L in [2,4,8,16,32,64,128]:
    def theta(y):return (1-y*y)**3/L
    def derivative(y):return -6*y*(1-y*y)**2/L**2
    inertia=4*math.pi*L**3*quad(lambda y:y*y*math.sin(theta(y))**2*(1+derivative(y)**2),0,1)[0]
    omega=1/inertia
    Egrad=2*math.pi*L**3*quad(lambda y:y*y*derivative(y)**2,0,1)[0]
    E=Egrad+1/(2*inertia)
    check(f'charge held fixed L={L}',abs(inertia*omega-1)<1e-14)
    if prev is not None: check(f'charge packet energy decreases L={L}',E<prev)
    prev=E
    print(f'packet L={L}, I={inertia:.10g}, E/hbar={E:.10g}, L*E/hbar={L*E:.10g}')
# Exterior Maxwell energy flux Cauchy bound. Coulomb saturates.
alpha,N,rad,hbar=s.symbols('alpha N rad hbar',positive=True)
e2=4*s.pi*alpha
check('Coulomb exterior energy integral',s.simplify(hbar/(2*e2)*s.integrate(4*s.pi*r*r*(e2*N/(4*s.pi*r*r))**2,(r,rad,s.oo)))==hbar*alpha*N*N/(2*rad))
# CODATA approximate input, not predictions. SI restored.
hb=6.62607015e-34/(2*math.pi); speed=299792458.; me=9.1093837139e-31; al=7.2973525643e-3
Rmin=al*hb/(2*me*speed)
print(f'conditional classical electron R_min={Rmin:.12g} m; E_ext/E_rest at 1e-19 m={Rmin/1e-19:.12g}')
check('classical Coulomb bound micromodel conflict for R=1e-19 m',Rmin/1e-19>1e4)
print(f'{n}/{n} checks passed; no claim of actual particle identification.')

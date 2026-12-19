import sympy as s
import math
n=0
def check(name,condition):
 global n
 assert bool(condition),name
 n+=1; print(f'PASS {n:02d} {name}')
r,R,w=s.symbols('r R w',positive=True)
u=s.symbols('u',real=True)
n3=-1+8*R**2*r**2*(1-u*u)/(r*r+R*R)**2
flux=s.simplify(2*s.pi*r*r*w/2*s.integrate(s.diff(n3,r),(u,-1,1)))
check('rotating Hopf composite F0i flux',s.simplify(flux-64*s.pi*w*R**2*r**3*(R**2-r**2)/(3*(r*r+R*R)**3))==0)
check('composite net electric flux zero',s.limit(flux,r,s.oo)==0)
check('flux regular at origin',s.limit(flux,r,0)==0)
check('flux at r=R zero',flux.subs(r,R)==0)
# positive spectral measure model in physical scalarized channel, no contact terms
x,Z,W,m2=s.symbols('x Z W m2',positive=True)
D=Z/x+W/(x+m2)
check('massless positive spectral lower bound',s.simplify(x*D-Z)==W*x/(x+m2))
check('spectral xD monotonic',s.simplify(s.diff(x*D,x)-W*m2/(x+m2)**2)==0)
check('inverse derivative expansion',s.simplify(s.limit((1/D-x/Z)/x**2,x,0)+W/(Z**2*m2))==0)
check('UV nonzero residue',s.limit(x*D,x,s.oo)==Z+W)
A,B=s.symbols('A B',positive=True)
check('fourth order truncation negative massive residue',s.cancel(1/(x*(A+B*x))-(1/x-1/(x+A/B))/A)==0)
check('fourth order UV incompatible with positive massless pole',s.limit(x/(x*(A+B*x)),x,s.oo)==0)
for k in (0.01,1,100):
 healthy=1/k+1/(k+1); trunc=1/(k*(1+k))
 print(f'x={k:g} xD_positive={k*healthy:.10g} xD_fourth={k*trunc:.10g}')
print(f'{n}/{n} checks passed; restricted spectral-channel algebra, not quantum gravity proof.')

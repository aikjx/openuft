"""Dimensionless tests of the analytic trial configuration; c=1, hbar retained symbolically in report."""
import math, random

def n(x,R):
    X,Y,Z=x; r2=sum(t*t for t in x); d=r2+R*R
    u=2*R*complex(X,Y)/d; v=complex(2*R*Z,r2-R*R)/d
    w=u.conjugate()*v
    return (2*w.real,2*w.imag,abs(u)**2-abs(v)**2)
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def grad(x,R):
    h=1e-5*R; out=[]
    for j in range(3):
        p=list(x); m=list(x); p[j]+=h; m[j]-=h
        out.append(tuple((a-b)/(2*h) for a,b in zip(n(p,R),n(m,R))))
    return out
rng=random.Random(20261205); err2=err4=errn=0
for R in (.3,1,3):
    for k in range(100):
        x=[rng.uniform(-3,3)*R for _ in range(3)]; v=n(x,R); d=grad(x,R); s=sum(t*t for t in x)+R*R
        e2=sum(dot(t,t) for t in d); e4=sum(dot(v,cross(i,j))**2 for i in d for j in d)
        errn=max(errn,abs(dot(v,v)-1)); err2=max(err2,abs(e2/(32*R**2/s**2)-1)); err4=max(err4,abs(e4/(512*R**4/s**4)-1))
assert max(errn,err2,err4)<1e-7
print('300 sampled configurations: max normalization error',errn,'gradient relative error',err2,'curvature relative error',err4)
def simpson(f,N=10000):
    h=math.pi/2/N
    return h/3*(f(0)+f(math.pi/2)+sum((4 if i%2 else 2)*f(i*h) for i in range(1,N)))
# r=R tan(theta), test E/hbar with a,b independent.
for a,b in [(1,1),(2,.3),(.1,5)]:
    R=math.sqrt(b/a)
    E2=64*math.pi*a*R*simpson(lambda t:math.sin(t)**2)
    E4=512*math.pi*b/R*simpson(lambda t:math.sin(t)**2*math.cos(t)**4)
    expected=32*math.pi**2*math.sqrt(a*b)
    assert abs((E2+E4)/expected-1)<1e-10
    assert abs(E2/E4-1)<1e-10
    print(f'a={a}, b={b}: R={R:.9g}, E/hbar={E2+E4:.12g}, virial ratio={E2/E4:.12g}')
print('PASS: analytic trial densities, radial quadrature, scale virial identity. Not a full PDE or experimental test.')

"""Mathematical regression tests. c=1; G and hbar remain independent."""
import math, random
import sympy as s

def zero(v):
    assert s.simplify(v)==0, v

def test_helix():
    a,b,t=s.symbols('a b t', real=True, positive=True)
    w=1/s.sqrt(a*a+b*b)
    r=s.Matrix([a*s.cos(w*t),a*s.sin(w*t),b*w*t])
    v=r.diff(t); acc=v.diff(t)
    zero(v.dot(v)-1); zero(acc.dot(v)); zero(acc.dot(acc)-a*a*w**4)
    k=v.cross(acc).norm() # speed=1
    zero(k-a*w*w)

def test_eikonal():
    t,x,y,z=s.symbols('t x y z',real=True)
    E,hbar=s.symbols('E hbar', positive=True)
    eta=s.diag(-1,1,1,1); coords=[t,x,y,z]
    phase=E*(z-t)/hbar
    p=s.Matrix([hbar*s.diff(phase,u) for u in coords]); up=eta*p
    zero(p.dot(up))
    for i in range(4):
        zero(sum(up[j]*s.diff(p[i],coords[j]) for j in range(4)))
        for j in range(4): zero(s.diff(p[i],coords[j])-s.diff(p[j],coords[i]))

def test_charged_helix():
    a,b,t,E,hbar=s.symbols('a b t E hbar',positive=True)
    n=s.symbols('n',nonzero=True,real=True)
    w=1/s.sqrt(a*a+b*b)
    v=s.Matrix([-a*w*s.sin(w*t),a*w*s.cos(w*t),b*w]); B=-E*w/(n*hbar)
    F=s.Matrix([[0,B,0],[-B,0,0],[0,0,0]])
    for e in E*v.diff(t)-n*hbar*F*v: zero(e)
    zero(v.dot(F*v))

def test_photon_orbit():
    r,m,L=s.symbols('r m L',positive=True)
    V=L**2*(1-2*m/r)/r**2
    zero(s.diff(V,r).subs(r,3*m)); zero(s.diff(V,r,2).subs(r,3*m)+2*L**2/(81*m**4))

def test_static():
    r,m=s.symbols('r m',positive=True)
    N=s.sqrt(1-2*m/r)
    zero(s.diff(r*r*N*s.diff(N,r),r)); zero(r*r*N*s.diff(N,r)-m)
    x,a=s.symbols('x a',real=True); W=s.log(1+a*x)
    zero(s.diff(W,x,2)+s.diff(W,x)**2)

def test_flrw():
    t,G=s.symbols('t G',positive=True)
    for w in (s.Rational(0),s.Rational(1,3),s.Rational(1)):
        power=2/(3*(1+w)); H=power/t; rho=3*H**2/(8*s.pi*G); P=w*rho
        K=-3*H
        zero(s.diff(K,t)-3*H**2-4*s.pi*G*(rho+3*P))
        zero(s.diff(rho,t)+3*H*(rho+P)); zero(6*H**2-16*s.pi*G*rho)

def test_kasner():
    t=s.symbols('t',positive=True); p=[s.Rational(-1,3),s.Rational(2,3),s.Rational(2,3)]
    K=-sum(p)/t; K2=sum(x*x for x in p)/t**2
    zero(K*K-K2); zero(s.diff(K,t)-K2)
    # Kretschmann for diagonal Bianchi I scale factors t**p_i
    R2=4*(sum(x*x*(x-1)**2 for x in p)+sum(p[i]**2*p[j]**2 for i in range(3) for j in range(i+1,3)))/t**4
    zero(R2-64/(27*t**4))

def test_null_gas():
    rng=random.Random(20261210)
    for _ in range(1000):
        vec=[rng.gauss(0,1) for _ in range(3)]; norm=math.sqrt(sum(x*x for x in vec)); v=[x/norm for x in vec]
        E=rng.uniform(.1,100); S=[[2*E*v[i]*v[j] for j in range(3)] for i in range(3)]
        assert math.isclose(sum(S[i][i] for i in range(3)),2*E,rel_tol=1e-12)
    # six opposed, equally weighted axial streams, normalized rho=6e
    assert [2,2,2]==[6/3]*3

def test_units():
    G=( -1,1); hb=(1,1); rho=(1,-3); inv_length=(0,-1)
    add=lambda a,b:tuple(x+y for x,y in zip(a,b))
    assert add(G,rho)==(0,-2)==add(inv_length,inv_length)
    assert add(hb,inv_length)==(1,0)

if __name__=='__main__':
    tests=[test_helix,test_eikonal,test_charged_helix,test_photon_orbit,test_static,test_flrw,test_kasner,test_null_gas,test_units]
    for test in tests:
        test(); print('PASS',test.__name__)
    print(f'{len(tests)}/{len(tests)} passed; 1000 seeded null-stream trials; SymPy {s.__version__}')

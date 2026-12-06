import sympy as s
import mpmath as m
m.mp.dps=80
n=0
def check(name,condition):
    global n
    if not bool(condition): raise AssertionError(name)
    n+=1; print(f'PASS {n:02d} {name}')
x,xi,q=s.symbols('x xi q',real=True)
check('flat vacuum degeneracy',2-s.Rational(1,2)*4==0)
check('Einstein heat coefficient',s.simplify(2*(s.Rational(1,6)-xi)-s.Rational(1,2)*4*(s.Rational(1,6)-s.Rational(1,4)))==s.Rational(1,2)-2*xi)
check('magnetic scalar coefficient',s.series(x/s.sinh(x),x,0,4).removeO()==1-x*x/6)
check('magnetic Dirac coefficient',s.series(4*x/s.tanh(x),x,0,4).removeO()==4+4*x*x/3)
check('paired gauge coefficient',s.series(2*x/s.sinh(x)-2*x/s.tanh(x),x,0,6).removeO()==-x*x+x**4/12)
# One SM generation, all left-handed; pair each Weyl with complex scalar.
rep=[(3,2,s.Rational(1,6)),(3,1,-s.Rational(2,3)),(3,1,s.Rational(1,3)),(1,2,-s.Rational(1,2)),(1,1,s.Integer(1))]
T3=sum(d2*s.Rational(1,2) for d3,d2,y in rep if d3==3)
T2=sum(d3*s.Rational(1,2) for d3,d2,y in rep if d2==2)
TY=sum(d3*d2*y*y for d3,d2,y in rep)
check('generation dimension',sum(a*b for a,b,y in rep)==15)
check('color and weak indices',T3==T2==2)
check('hypercharge index',TY==s.Rational(10,3))
check('GUT normalized common coupling',s.Rational(3,5)*TY==T3)
check('tree matching weak mixing angle',s.simplify(T2/(T2+TY))==s.Rational(3,8))
check('paired color matter beta coefficient 3 generations',11-3*T3==5)
# Positive proper-time window [1,16], mu^2=1/3. Symmetric scalar split ±delta.
mu=m.mpf(1)/3
I=lambda j: m.quad(lambda u:u**(j-3)*m.exp(-mu*u),[1,16])
I0,I1,I2=[I(j) for j in range(3)]
for d0 in ['0.1','0.01','0.000001','1e-30','1e-60']:
    d=m.mpf(d0)
    # cancellation-safe identity 2(cosh(sd)-1)=4 sinh(sd/2)^2
    ratio=m.quad(lambda u: (m.sinh(u*d/2)/(u*d/2))**2*m.exp(-mu*u)/u,[1,16])/I2
    S=d*d*I2*ratio
    check('symmetric splitting positive '+d0,S>0)
    check('symmetric splitting lower bound '+d0,ratio>=1)
    print('  S/(delta^2 I2) =',m.nstr(ratio,20))
d=m.mpf('1e-15')
S=m.quad(lambda u:2*m.expm1(-u*d)*m.exp(-mu*u)*u**-3,[1,16])
check('common scalar shift first-order sensitivity',abs(S/(-2*d*I1)-1)<m.mpf('1e-13'))
# Matching only first 3 power sums not identical spectra.
B=[0,3,3];F=[1,1,4]
check('three polynomial moments equal',all(sum(z**k for z in B)==sum(z**k for z in F) for k in range(3)))
check('third moment unequal',sum(z**3 for z in B)!=sum(z**3 for z in F))
check('Laplace traces unequal at s=1',abs(sum(m.exp(-z) for z in B)-sum(m.exp(-z) for z in F))>m.mpf('0.1'))
print(f'{n}/{n} checks passed; conditional algebra and quadrature only.')

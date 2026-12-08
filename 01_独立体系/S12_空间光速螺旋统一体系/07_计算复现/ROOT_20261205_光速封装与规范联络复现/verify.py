import sympy as s
n=0
def check(name, cond):
    global n
    assert bool(cond), name
    n+=1
    print(f'PASS {n:02d} {name}')
I=s.I
sig=[s.Matrix([[0,1],[1,0]]),s.Matrix([[0,-I],[I,0]]),s.diag(1,-1)]
p=s.symbols('px py pz', real=True); M=s.symbols('M', real=True)
S=sum((x*y for x,y in zip(p,sig)),s.zeros(2))
H=(-S).row_join(M*s.eye(2)).col_join((M*s.eye(2)).row_join(S))
check('Weyl-Dirac dispersion',s.simplify(H*H-(sum(x*x for x in p)+M*M)*s.eye(4))==s.zeros(4))
for j,a in enumerate(sig):
    v=s.diag(-a,a)
    check(f'directional velocity operator square {j}',v*v==s.eye(4))
K,F,J=s.symbols('K F J',real=True)
L=K*K/4-K*F/2
check('auxiliary variation',s.diff(L,K).subs(K,F)==0)
check('Maxwell reduction',s.expand(L.subs(K,F)+F*F/4)==0)
v,e,A=s.symbols('v e A',real=True)
check('fundamental vacuum locking mass',s.diff(v*v*e*e*A*A,A,2)==2*v*v*e*e)
P=s.diag(1,1,1,0,0)
gens=[]
for j in range(5):
    for k in range(j+1,5):
        x=s.zeros(5);x[j,k]=x[k,j]=1;gens.append(x)
        x=s.zeros(5);x[j,k]=-I;x[k,j]=I;gens.append(x)
for j in range(4):
    gens.append(s.diag(*([1]*(j+1)+[-(j+1)]+[0]*(3-j))))
C=[-I*(g*P-P*g) for g in gens]
Gram=s.Matrix(24,24,lambda j,k:s.trace(C[j]*C[k]))
check('SU5 projector mass matrix rank 12',Gram.rank()==12)
check('12 unbroken directions',len(Gram.nullspace())==12)
check('mass matrix positive semidefinite',all(x>=0 for x in Gram.eigenvals()))
Y=s.diag(-s.Rational(1,3),-s.Rational(1,3),-s.Rational(1,3),s.Rational(1,2),s.Rational(1,2))
check('hypercharge unbroken',Y*P==P*Y and s.trace(Y)==0)
check('hypercharge normalization',s.trace(Y*Y)==s.Rational(5,6))
rep=[(3,2,s.Rational(1,6),1),(3,1,-s.Rational(2,3),-1),(3,1,s.Rational(1,3),-1),(1,2,-s.Rational(1,2),0),(1,1,s.Integer(1),0)]
check('mixed gravitational-U1 anomaly',sum(d3*d2*y for d3,d2,y,_ in rep)==0)
check('U1 cubed anomaly',sum(d3*d2*y**3 for d3,d2,y,_ in rep)==0)
check('SU3 cubed anomaly',sum(d2*sgn for d3,d2,y,sgn in rep)==0)
check('SU3 squared U1 anomaly',sum(d2*y/2 for d3,d2,y,_ in rep if d3==3)==0)
check('SU2 squared U1 anomaly',sum(d3*y/2 for d3,d2,y,_ in rep if d2==2)==0)
check('SU2 Witten even doublets',sum(d3 for d3,d2,y,_ in rep if d2==2)%2==0)
w=s.symbols('w',real=True)
check('Weyl characteristic light cone',s.expand((w*s.eye(2)-S).det()-(w*w-sum(x*x for x in p)))==0)
print(f'{n}/{n} checks passed; algebra only, no experimental claim.')

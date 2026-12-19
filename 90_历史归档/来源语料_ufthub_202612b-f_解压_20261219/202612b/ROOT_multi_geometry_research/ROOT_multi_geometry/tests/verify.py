#!/usr/bin/env python3
import sympy as s
import numpy as np
import zipfile, pathlib

def check(label, condition):
    assert condition, label
    print('PASS', label)

t,x,y,z=s.symbols('t x y z', real=True)
coords=(t,x,y,z); eta=s.diag(-1,1,1,1)
def wedge(p,q):
    u=s.Matrix([s.diff(p,c) for c in coords]); v=s.Matrix([s.diff(q,c) for c in coords]); return u*v.T-v*u.T

def pf(F): return s.simplify(F[0,1]*F[2,3]-F[0,2]*F[1,3]+F[0,3]*F[1,2])
def divergence(F):
    U=eta*F*eta
    return s.Matrix([s.simplify(sum(s.diff(U[i,j],coords[i]) for i in range(4))) for j in range(4)])
def closed(F):
    return all(s.simplify(s.diff(F[j,k],coords[i])+s.diff(F[k,i],coords[j])+s.diff(F[i,j],coords[k]))==0 for i in range(4) for j in range(i+1,4) for k in range(j+1,4))
F1=wedge(t,x); F2=wedge(y,z); F=F1+F2
check('single decomposable field Pfaffian zero',pf(F1)==0 and pf(F2)==0)
check('double field rank four, nonzero Pfaffian',F.rank()==4 and pf(F)==1)
check('Bianchi identity',closed(F))
check('constant field vacuum Maxwell',divergence(F)==s.zeros(4,1))
# A rank-two field satisfying composite equations but not source-free Maxwell.
p=z; q=x*s.cos(z)-y*s.sin(z); C=wedge(p,q).applyfunc(s.simplify); J=divergence(C)
check('rank-two counterexample closed',closed(C) and pf(C)==0)
check('rank-two counterexample nonzero Maxwell residual',s.simplify(J.dot(J))==1)
check('rank-two counterexample projected EOM',all(s.simplify(sum(J[i]*s.diff(v,coords[i]) for i in range(4)))==0 for v in (p,q)))
# Nonlinear composite connection near homogeneous vacuum: F order epsilon^2.
e=s.symbols('epsilon',real=True); Fsmall=wedge(e*t,e*x)+wedge(e*y,e*z)
check('no first-order composite photon about constant vacuum',Fsmall.diff(e).subs(e,0)==s.zeros(4))
check('curvature leading order quadratic',Fsmall==e**2*F)
# Explicit S^2 chart with n_z=1-2p, phase q: H/2=dp wedge dq.
u,v=s.symbols('p q',real=True); n=s.Matrix([2*s.sqrt(u*(1-u))*s.cos(v),2*s.sqrt(u*(1-u))*s.sin(v),1-2*u]);
check('sphere chart normalization',s.simplify(n.dot(n))==1)
check('sphere chart Berry curvature normalization',s.simplify(n.dot(n.diff(u).cross(n.diff(v)))/2)==1)
# Grassmannian frame curvature identity numerically at a point, exact tangent vectors.
rng=np.random.default_rng(20261205); err=0.; cov=0.; max_comm=0.
for k in (1,2,3,5):
    N=2*k+3
    for _ in range(50):
        Z=np.linalg.qr(rng.normal(size=(N,k))+1j*rng.normal(size=(N,k)))[0]; P=Z@Z.conj().T
        D=[]
        for i in range(2):
            H=rng.normal(size=(k,k))+1j*rng.normal(size=(k,k)); A=H-H.conj().T
            D.append(Z@A+(np.eye(N)-P)@(rng.normal(size=(N,k))+1j*rng.normal(size=(N,k))))
        X,Y=D; Ax=Z.conj().T@X; Ay=Z.conj().T@Y
        direct=X.conj().T@Y-Y.conj().T@X+Ax@Ay-Ay@Ax
        projected=X.conj().T@(np.eye(N)-P)@Y-Y.conj().T@(np.eye(N)-P)@X
        err=max(err,np.max(np.abs(direct-projected)))
        U=np.linalg.qr(rng.normal(size=(k,k))+1j*rng.normal(size=(k,k)))[0]
        X1=X@U; Y1=Y@U
        transformed=X1.conj().T@(np.eye(N)-P)@Y1-Y1.conj().T@(np.eye(N)-P)@X1
        cov=max(cov,np.max(np.abs(transformed-U.conj().T@projected@U)))
check('200 Grassmannian curvature identity samples',err<1e-10)
check('200 Grassmannian gauge covariance samples',cov<1e-10)
print(f'max curvature error={err:.3e}; max covariance error={cov:.3e}')
# Static scale balance and gravity dimensionless compactness.
a,b,R,h,G=s.symbols('a b R h G',positive=True); M=16*s.pi**2*h*(a*R+b/R); R0=s.sqrt(b/a)
check('Hopf trial energy scale stationary',s.simplify(s.diff(M,R).subs(R,R0))==0)
check('Hopf trial energy mass-radius relation',s.simplify(M.subs(R,R0)*R0-32*s.pi**2*h*b)==0)
check('Hopf compactness formula',s.simplify(2*G*M.subs(R,R0)/R0-64*s.pi**2*G*h*a)==0)
# SU(5) block hypercharge embedding and normalization.
Y=s.diag(-s.Rational(1,3),-s.Rational(1,3),-s.Rational(1,3),s.Rational(1,2),s.Rational(1,2));
check('SU(5) hypercharge trace zero',s.trace(Y)==0)
check('SU(5) normalized generator trace 1/2',s.trace((s.sqrt(s.Rational(3,5))*Y)**2)==s.Rational(1,2))
# Historical package integrity (not rerunning old numerical tests).
p=pathlib.Path(__file__).resolve().parents[1]/'history'/'ROOT_Hopf_research.zip'
with zipfile.ZipFile(p) as f: check('historical ZIP CRC',f.testzip() is None)
print('All checks passed. These are mathematical identities/counterexamples, not experiments or a proof of unification.')

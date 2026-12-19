"""Conditional toy-model checks, not experimental validation. c=1 only."""
import math
import unittest
import sympy as s
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

BETA1=4.1/(2*math.pi)
MZ=91.1876 # GeV
MP=1.22089e19 # GeV; observed G used as input
TARGET=59.0192406 # prior-round approximate GUT-normalized inverse hypercharge at MZ
ET=math.sqrt(2)*MP # B=1 illustrative benchmark
Z=(MZ/ET)**2

def inverse_critical(z,p):
    # x= (a/2)(1+z)^p integral_{ln z}^inf exp[-p log(1+exp(q))] dq
    assert z>0 and p>0
    return BETA1/2*math.exp(p*math.log1p(z))*quad(lambda q:math.exp(-p*float(np.logaddexp(0,q))),math.log(z),np.inf,epsabs=1e-10)[0]

class TestAudit(unittest.TestCase):
    def test_fixed_point_jacobian(self):
        u,a,b,c,B,C=s.symbols('u a b c B C', positive=True)
        coeff=[s.Rational(41,10),-s.Rational(19,6),-s.Integer(7)]
        f=s.Matrix([2*u-B*u*u]+[k*x*x/(2*s.pi)-C*u*x for k,x in zip(coeff,[a,b,c])]); star={u:2/B,a:4*s.pi*C/(B*coeff[0]),b:0,c:0}
        self.assertEqual(s.simplify(f.subs(star)),s.zeros(4,1))
        J=s.simplify(f.jacobian([u,a,b,c]).subs(star)); self.assertEqual(J.eigenvals(),{-2:1,2*C/B:1,-2*C/B:2})
    def test_critical_closed_form(self):
        for z in (1e-12,.01,1,10,100):
            self.assertAlmostEqual(inverse_critical(z,1),BETA1/2*(1+z)*math.log1p(1/z),places=11)
    def test_critical_ode(self):
        p=.7
        for t in (-6,-2,0,2):
            x=lambda t:inverse_critical(math.exp(2*t),p)
            h=1e-4
            numeric=(x(t+h)-x(t-h))/(2*h)
            exact=2*p/(1+math.exp(-2*t))*x(t)-BETA1
            self.assertLess(abs(numeric-exact),1e-7)
    def test_critical_forward_integration(self):
        p=.7; t0=-5; t1=2
        x0=inverse_critical(math.exp(2*t0),p)
        sol=solve_ivp(lambda t,x:2*p/(1+math.exp(-2*t))*x-BETA1,(t0,t1),[x0],rtol=1e-11,atol=1e-12)
        self.assertTrue(sol.success)
        self.assertLess(abs(sol.y[0,-1]-inverse_critical(math.exp(2*t1),p)),1e-8)
    def test_fit_not_prediction(self):
        p=brentq(lambda p:inverse_critical(Z,p)-TARGET,.001,1)
        self.assertAlmostEqual(inverse_critical(Z,p),TARGET,places=8)
        self.assertGreater(abs(inverse_critical(Z,1)-TARGET),30)
    def test_critical_uv_limit(self):
        p=.7
        self.assertAlmostEqual(inverse_critical(1e7,p),BETA1/(2*p),places=6)
    def test_einstein_frame(self):
        x,x0,xi,lam,q=s.symbols('x x0 xi lam q',positive=True)
        Omega=x/x0
        K=s.simplify(1/Omega**2+6*xi*x0**2*(s.diff(s.log(Omega),x))**2)
        self.assertEqual(s.simplify(K-(1+6*xi)*x0**2/x**2),0)
        V=s.simplify(lam*x**4/(4*Omega**4)); self.assertEqual(s.diff(V,x),0)
        mass=x**q/Omega
        self.assertEqual(s.simplify(x*s.diff(mass,x)/mass),q-1)
    def test_ppn(self):
        for xi in (.001,1,1000):
            d=6.7e-5 # conservative absolute 2sigma benchmark, not combined constraints
            beta=math.sqrt(d/(4-2*d))
            q=1+beta*math.sqrt(6+1/xi)
            beta2=(q-1)**2/(6+1/xi)
            self.assertAlmostEqual(4*beta2/(1+2*beta2),d,places=13)
        self.assertEqual((1-2*0)/(1+2*0),1)
    def test_dimensions(self):
        # (mass,length), c=1; no hbar or G set to unity
        M=(1,0); L=(0,1); h=(1,1); G=(-1,1); chi=(0,-1)
        add=lambda *a:tuple(map(sum,zip(*a)))
        self.assertEqual(add(G,M,M,(-h[0],-h[1])),(0,0))
        self.assertEqual(add(G,h,chi,chi),(0,0))

if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(TestAudit)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful(): raise SystemExit(1)
    p=brentq(lambda p:inverse_critical(Z,p)-TARGET,.001,1)
    print(f'ET_GeV={ET:.12e}; z={Z:.12e}')
    print(f'benchmark p=1: inverse_alpha1={inverse_critical(Z,1):.12f}')
    print(f'fit p={p:.12f}; inverse_alpha1={inverse_critical(Z,p):.12f}')
    print(f'PPN conservative |beta| <= {math.sqrt(6.7e-5/(4-2*6.7e-5)):.12f}')
    print('All checks are mathematical/numerical; no physical experiment performed.')

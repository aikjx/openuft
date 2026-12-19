"""Independent symbolic and quadrature checks; c=1 except SI reporting."""
import json, math, pathlib, unittest
import numpy as np
import sympy as s
ROOT=pathlib.Path(__file__).resolve().parents[1]
C=299792458; G=6.67430e-11

def coefficient(R,D):
    return 95*D/924+10*R/21+5*R**2/(6*D)+5*R**3/(7*D**2)+5*R**4/(14*D**3)

def shear_quadrature(R,D,beta):
    # Direct Cartesian symmetric gradient, integrated over r and cos(theta).
    nodes,weights=np.polynomial.legendre.leggauss(32)
    E=0.; max_div=0.; V=np.array([0.,0.,beta]); eye=np.eye(3)
    for z,w in zip(nodes,weights):
        u=(z+1)/2; r=R+D*u
        fp=(-30*u*u+60*u**3-30*u**4)/D
        fpp=(-60*u+180*u*u-120*u**3)/D**2
        ap=1.5*fp+r*fpp/2; bp=-(fp+r*fpp)/2; b=-r*fp/2
        for mu,wm in zip(nodes,weights):
            n=np.array([math.sqrt(1-mu*mu),0.,mu]); q=V@n
            J=ap*np.outer(V,n)+bp*q*np.outer(n,n)+b/r*(np.outer(n,V-q*n)+q*(eye-np.outer(n,n)))
            K=(J+J.T)/2
            max_div=max(max_div,abs(np.trace(J)))
            E+=w*wm*(D/2)*r*r*np.sum(K*K)/8
    return E,max_div

class Checks(unittest.TestCase):
    def test_exact_integral(self):
        u=s.symbols('u'); R,D=s.symbols('R D', positive=True)
        f=1-10*u**3+15*u**4-6*u**5; r=R+D*u
        I=s.integrate(s.expand(r**2*(2*s.diff(f,u)/D+r*s.diff(f,u,2)/(2*D**2))**2*D),(u,0,1))/12
        self.assertEqual(s.simplify(I-coefficient(R,D)),0)
    def test_quadrature(self):
        for R,D,b in [(10,10,.1),(10,1,.1),(10,10,.2),(3,7,0),(100,10,1.1)]:
            value,div=shear_quadrature(R,D,b)
            self.assertTrue(math.isclose(value,b*b*coefficient(R,D),rel_tol=1e-12,abs_tol=1e-12))
            self.assertLess(div,1e-12)
    def test_mass(self):
        for deg in [0,10,60,90,180]:
            a=math.radians(deg); P=np.array([1+math.cos(a), math.sin(a)])
            self.assertAlmostEqual(4-P@P,4*math.sin(a/2)**2,places=12)
    def test_scaling(self):
        self.assertAlmostEqual(coefficient(20,20)/coefficient(10,10),2)
        self.assertTrue(coefficient(10,.01)>coefficient(10,.02))

if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Checks)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    rows=[]
    for R,D,b in [(10,10,.1),(10,1,.1),(10,10,.2),(10,10,1),(10,10,0.000001)]:
        q,div=shear_quadrature(R,D,b); value=b*b*coefficient(R,D)*C**4/G
        rows.append(dict(R_m=R,wall_m=D,beta=b,negative_energy_magnitude_J=value,mass_equivalent_kg=value/C**2,quadrature_geometry_m=q,max_divergence_per_m=div))
    (ROOT/'results'/'verification.json').write_text(json.dumps(dict(tests_run=result.testsRun,passed=result.wasSuccessful(),cases=rows),indent=2),encoding='utf-8')
    raise SystemExit(not result.wasSuccessful())

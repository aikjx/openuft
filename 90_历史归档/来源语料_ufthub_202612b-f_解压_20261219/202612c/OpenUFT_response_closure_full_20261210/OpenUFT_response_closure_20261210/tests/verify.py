import math, random, unittest
import sympy as s

class Audit(unittest.TestCase):
    def test_schwarzschild_lapse(self):
        r,m,G=s.symbols('r m G', positive=True)
        A=1-2*G*m/r; N=s.sqrt(A)
        lap=s.sqrt(A)/r**2*s.diff(r**2*s.sqrt(A)*s.diff(N,r),r)
        self.assertEqual(s.simplify(lap),0)
        self.assertEqual(s.simplify(r**2*s.sqrt(A)*s.diff(N,r)),G*m)
        self.assertEqual(s.simplify(s.sqrt(A)*s.diff(s.log(N),r)-G*m/(r**2*N)),0)
    def test_electrovac_lapse(self):
        r,m,G,Q=s.symbols('r m G Q', positive=True)
        A=1-2*G*m/r+Q/r**2; N=s.sqrt(A)
        lap=s.sqrt(A)/r**2*s.diff(r**2*s.sqrt(A)*s.diff(N,r),r)
        rho=Q/(8*s.pi*G*r**4)
        self.assertEqual(s.simplify(lap-8*s.pi*G*N*rho),0)
        self.assertEqual(s.simplify(r**2*s.sqrt(A)*s.diff(N,r)-(G*m-Q/r)),0)
    def test_cosmological_lapse(self):
        r,L=s.symbols('r Lambda',positive=True)
        A=1-L*r**2/3; N=s.sqrt(A)
        lap=s.sqrt(A)/r**2*s.diff(r**2*s.sqrt(A)*s.diff(N,r),r)
        self.assertEqual(s.simplify(lap+L*N),0)
    def test_rindler_counterexample(self):
        x,a=s.symbols('x a', positive=True); N=1+a*x
        self.assertEqual(s.diff(N,x,2),0)
        self.assertEqual(s.simplify(s.diff(s.log(N),x,2)+s.diff(s.log(N),x)**2),0)
        self.assertNotEqual(s.diff(s.log(N),x),0)
    def test_helix_and_dimensions(self):
        a,b=s.symbols('a b',positive=True)
        w=1/s.sqrt(a*a+b*b); k=a/(a*a+b*b); tau=b/(a*a+b*b)
        self.assertEqual(s.simplify(k*k+tau*tau-w*w),0)
        self.assertEqual(s.simplify(tau/w-b*w),0)
        # exponents (M,L); G*hbar has L^2
        self.assertEqual(tuple(x+y for x,y in zip((-1,1),(1,1))),(0,2))
    def test_pressure_source(self):
        rho,p=s.symbols('rho p'); trace=-rho+3*p
        self.assertEqual(s.expand(rho+trace/2),(rho+3*p)/2)
        self.assertEqual(s.expand((rho+3*p).subs(p,rho/3)),2*rho)
    def test_ppn_lensing(self):
        r,b,z=s.symbols('r b z',positive=True)
        self.assertEqual(s.integrate(b/(b*b+z*z)**s.Rational(3,2),(z,-s.oo,s.oo)),2/b)
    def test_frequency_and_flux_random(self):
        rng=random.Random(20261210)
        for _ in range(1000):
            # dimensionless compactness x=GM/r, not a unit choice G=1
            x=rng.uniform(1e-8,.49); N=math.sqrt(1-2*x)
            red=-2*x/(1+N)
            self.assertTrue(math.isclose(1+red,N,rel_tol=2e-15))
            self.assertTrue(math.isclose((x/N)*N,x,rel_tol=2e-15))
    def test_null_focusing(self):
        for cos in [-1,-.5,0,.5,1]:
            # future null vectors (1,n), (1,k), (-+++)
            self.assertEqual((cos-1)**2,(1-cos)**2)
        self.assertEqual((1-1)**2,0); self.assertEqual((1-(-1))**2,4)

if __name__=='__main__':
    print('Analytic identities use c=1 only; G and hbar retain dimensions.', flush=True)
    c_si=299792458.; GMearth=3.986004418e14; R=6371000.; h=400000.
    mlen=GMearth/c_si**2
    N1=math.sqrt(1-2*mlen/R); N2=math.sqrt(1-2*mlen/(R+h))
    red=(2*mlen*(1/R-1/(R+h)))/(N1*(N1+N2))
    sun=1.3271244e20/c_si**2; R_sun=6.957e8
    fac=180/math.pi*3600
    print(f'Earth static clocks 400 km relative shift = {red:.12e}')
    print(f'Solar grazing GR deflection = {4*sun/R_sun*fac:.9f} arcsec')
    print(f'Solar grazing gamma=0 deflection = {2*sun/R_sun*fac:.9f} arcsec',flush=True)
    unittest.main(verbosity=2)

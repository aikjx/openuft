"""Reproducible analytic-model checks. No external dependencies. c=1; hbar and G are explicit in equations."""
import math, unittest
from fractions import Fraction
X=(59.0192406,29.584599,8.474576271)
B=(4.1,-19/6,-7.)
MZ=91.1876

def cross(i,j): return 2*math.pi*(X[i]-X[j])/(B[i]-B[j])
def J(t,f): return t if f==0 else -math.expm1(-2*f*t)/(2*f)
def inv(t,f,i): return math.exp(2*f*t)*(X[i]-B[i]*J(t,f)/(2*math.pi))
def crossing_t(j,f):
    if f==0: return j
    if 2*f*j>=1: return math.inf
    return -math.log1p(-2*f*j)/(2*f)
def u(E,Et,u_star): return u_star/(1+(Et/E)**2)
def beta_u(u,coef): return 2*u-coef*u*u
def beta_a(a,b,c,u): return b*a*a/(2*math.pi)-c*u*a

class Audit(unittest.TestCase):
    def test_distinct_crossings(self):
        js=[cross(i,j) for i,j in ((0,1),(0,2),(1,2))]
        self.assertTrue(js[0]<js[1]<js[2])
        self.assertAlmostEqual(js[0],25.450913893103266)
    def test_universal_flow(self):
        for f in (0,.005,.01,.014,.02):
            for i,j in ((0,1),(0,2),(1,2)):
                s=cross(i,j);t=crossing_t(s,f)
                if math.isfinite(t):
                    self.assertAlmostEqual(J(t,f),s,places=10)
                    self.assertTrue(math.isclose(inv(t,f,i),inv(t,f,j),rel_tol=1e-12))
                else: self.assertGreaterEqual(s,1/(2*f))
    def test_differential_equation(self):
        for f in (0,.01,.02):
            for i in range(3):
                t=12;h=1e-4
                d=(inv(t+h,f,i)-inv(t-h,f,i))/(2*h)
                self.assertAlmostEqual(d,2*f*inv(t,f,i)-B[i]/(2*math.pi),places=8)
    def test_fixedpoint(self):
        coef=3.;c=.2;us=2/coef
        self.assertAlmostEqual(beta_u(us,coef),0)
        for b in B:
            a=2*math.pi*c*us/b
            self.assertAlmostEqual(beta_a(a,b,c,us),0)
            self.assertEqual(a>0,b>0)
    def test_crossover(self):
        for Et in (1.,10.,100.):
            us=.5;E=Et*1e-5
            self.assertTrue(math.isclose(u(E,Et,us)/E**2,us/Et**2,rel_tol=2e-10))
            self.assertAlmostEqual(u(Et,Et,us),us/2)
            h=1e-5; d=(u(Et*math.exp(h),Et,us)-u(Et*math.exp(-h),Et,us))/(2*h)
            self.assertAlmostEqual(d,beta_u(us/2,2/us),places=9)
    def test_dimensionless_scalars(self):
        # mass dimensions (M,L), c=1
        G=( -1,1);hb=(1,1);chi=(0,-1);m=(1,0)
        self.assertEqual(tuple(G[i]+2*m[i]-hb[i] for i in range(2)),(0,0))
        self.assertEqual(tuple(G[i]+hb[i]+2*chi[i] for i in range(2)),(0,0))

if __name__=='__main__':
    for i,j in ((0,1),(0,2),(1,2)):
        s=cross(i,j)
        print(f'pair {i+1},{j+1}: J={s:.12f}, E_SM={MZ*math.exp(s):.8e} GeV')
        for f in (.01,.02):
            t=crossing_t(s,f)
            print(f'  f={f}: t={t:.9g}, E={MZ*math.exp(t):.6e} GeV' if math.isfinite(t) else f'  f={f}: no finite crossing')
    ae=1/137.035999177; mp=1.22089e19; me=.00051099895
    ag=(me/mp)**2
    print(f'alphaG_e={ag:.10e}, alpha/alphaG={ae/ag:.10e}')
    print(f'illustrative xi for chi0=246.22 GeV/hbar: {(mp/246.22)**2/(8*math.pi):.10e}')
    unittest.main(verbosity=2)

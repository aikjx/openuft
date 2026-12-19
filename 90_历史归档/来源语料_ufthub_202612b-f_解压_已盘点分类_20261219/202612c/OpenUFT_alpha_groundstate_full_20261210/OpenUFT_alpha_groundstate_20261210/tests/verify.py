import math, random, unittest
ALPHA=0.0072973525643
Q0=ALPHA/math.sqrt(1-ALPHA**2)
def energy(R,s,T,A,B,C=0,N=1):
    return 2*math.pi*N*(T*R+(A+(B-A)*s+C*s*s)/(2*R))
def opt(s,T,A,B,C=0,N=1):
    D=A+(B-A)*s+C*s*s
    return math.sqrt(D/(2*T)),2*math.pi*N*math.sqrt(2*T*D)
def K(q): return math.hypot(1,q)/(4*math.pi*q)
def Qem(Z,A): return .00077*Z*(Z-1)/A**(4/3)
def metrics():
    eta=1.5e-15+1.96*math.hypot(2.3e-15,1.5e-15)
    d=abs(Qem(78,195)-Qem(22,48)); e=Qem(26,56)
    g=math.sqrt(eta/(2*d*e))
    return eta,d,e,g,1/(g*Q0*(1+Q0*Q0))
class Verify(unittest.TestCase):
    def test_geometry(self):
        self.assertAlmostEqual(Q0/math.hypot(1,Q0),ALPHA,places=16)
    def test_radial_minimum(self):
        rng=random.Random(20261210)
        for _ in range(1000):
            T,A,B=(10**rng.uniform(-2,2) for i in range(3));s=rng.random()
            R,E=opt(s,T,A,B)
            self.assertTrue(math.isclose(energy(R,s,T,A,B),E,rel_tol=1e-13))
            for factor in (.5,.9,1.1,2): self.assertGreater(energy(R*factor,s,T,A,B),E)
    def test_monotonic(self):
        for A,B in [(1,2),(2,1),(1,1)]:
            e=[opt(i/100,1,A,B)[1] for i in range(100)]
            for a,b in zip(e,e[1:]):
                if B>A:self.assertGreater(b,a)
                elif B<A:self.assertLess(b,a)
                else:self.assertEqual(a,b)
    def test_quartic(self):
        # large s* example, independently chosen parameters
        A,B,C=2.,1.,2.;s=(A-B)/(2*C)
        for d in [-.1,-.01,.01,.1]:self.assertGreater(opt(s+d,1,A,B,C)[1],opt(s,1,A,B,C)[1])
        self.assertAlmostEqual((2*ALPHA**2),.00010650270889539157,places=18)
    def test_canonical_coupling(self):
        h=Q0*1e-5
        numeric=(math.log(K(Q0+h))-math.log(K(Q0-h)))/(2*h)
        analytic=-1/(Q0*(1+Q0**2))
        self.assertTrue(math.isclose(numeric,analytic,rel_tol=1e-8))
    def test_integrating_out(self):
        f,mu,I=2.,3.,.001
        g=1/(f*Q0*(1+Q0**2)); phi=g*I/(4*mu**2)
        direct=-mu**2*phi**2/2+g*phi*I/4
        self.assertTrue(math.isclose(direct,g*g*I*I/(32*mu**2),rel_tol=1e-14))
    def test_eh_ratio(self):
        me=1.7; f=3.1; mu=4.2
        g=1/(f*Q0*(1+Q0**2))
        r=(g*g/(32*mu*mu))/(ALPHA**2/(90*me**4))
        c=math.sqrt(90/32)/(ALPHA*Q0*(1+Q0**2))
        self.assertTrue(math.isclose(r,(c*me*me/(f*mu))**2,rel_tol=1e-14))
    def test_ep(self):
        eta,d,e,g,f=metrics()
        self.assertTrue(math.isclose(2*g*g*d*e,eta,rel_tol=1e-14))
        self.assertTrue(math.isclose(1/(f*Q0*(1+Q0**2)),g,rel_tol=1e-14))
if __name__=='__main__':
    print('CODATA alpha input:',ALPHA,flush=True)
    print('q0:',Q0,' 2 alpha^2:',2*ALPHA**2,flush=True)
    print('EP illustrative eta, delta Q, source Q, Mbar*g_gamma, f/Mbar:',metrics(),flush=True)
    print('EH coefficient equality f*mu/(m_e/hbar)^2:',math.sqrt(90/32)/(ALPHA*Q0*(1+Q0**2)),flush=True)
    unittest.main(verbosity=2)

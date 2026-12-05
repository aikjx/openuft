import unittest
from verify import sieve, trial, omega, convolution, obstruction
from audit_preprint import patterns

class TestGoldbach(unittest.TestCase):
    def test_sieve(self):
        self.assertEqual(list(sieve(1000)),[int(trial(i)) for i in range(1001)])
    def test_convolution(self):
        c=convolution(200)
        for n in range(4,201,2):
            self.assertEqual(c[n],sum(trial(p) and trial(n-p) for p in range(2,n-1)))
    def test_omega(self):
        self.assertEqual([omega(i) for i in [2,4,8,9,15,49,101]],[1,2,3,2,2,2,1])
    def test_crt(self):
        a=obstruction(19,8); n=int(a['n']); N=int(a['N'])
        self.assertEqual(N,2*n)
        for p,q in a['edge_factors']: self.assertTrue(trial(q) and (N-p)%q==0 and N-p>q)
        for d,q in a['center_factors']: self.assertTrue(trial(q) and (n-d)%q==0 and n-d>q)
    def test_preprint(self):
        self.assertEqual(patterns(60000,sieve(60000)),[195,2972,190,2992])
    def test_known_small(self):
        c=convolution(20)
        self.assertEqual([c[i] for i in [4,6,8,10,12,20]],[1,1,2,3,2,4])

if __name__=='__main__': unittest.main(verbosity=2)

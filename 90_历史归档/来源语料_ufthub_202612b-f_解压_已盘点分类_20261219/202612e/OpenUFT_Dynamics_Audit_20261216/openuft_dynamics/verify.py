import unittest, csv, math
import numpy as np
from pathlib import Path
P=Path(__file__).parent
rows=list(csv.DictReader((P/'radial_results.csv').open()))
class Audit(unittest.TestCase):
 def test_registry(self):
  with (P/'prior_formula_registry.tsv').open() as f: self.assertEqual(len(list(csv.DictReader(f,delimiter='\t'))),46)
 def test_geometry(self):
  c=299792458.; h=6.62607015e-34/(2*math.pi); G=6.67430e-11; a=.0072973525643
  for m in [9.1093837139e-31,1.67262192595e-27,math.sqrt(h*c/G)]:
   l=h/(m*c); r=G*m/c**2; re=a*l; lp2=G*h/c**3
   self.assertAlmostEqual(r*l/lp2,1.); self.assertAlmostEqual(re/l,a);self.assertAlmostEqual(r/l/(G*m*m/(h*c)),1.)
 def test_helix(self):
  a=.0072973525643; R=a; b=1.; k=R/(R*R+b*b); t=b/(R*R+b*b)
  self.assertAlmostEqual(k/t,a); self.assertAlmostEqual(k/math.hypot(k,t),a/math.sqrt(1+a*a)); self.assertTrue(abs(k/math.hypot(k,t)/a-1)>1e-5)
 def test_gaussian_bound(self):
  for Q,A,R in [(1000,.8,5.),(10000,.8,11.)]:
   I=math.pi**1.5*A*A*R**3; E=Q*Q/(4*I)+1.5*I/R**2+I-I*A*A/2**1.5+I*A**4/3**1.5
   self.assertTrue(math.sqrt(.75)<E/Q<1.)
 def test_profiles(self):
  for Q in [1000,10000]:
   r,f=np.loadtxt(P/f'profile_Q{Q}.csv',delimiter=',',skiprows=1).T; h=r[1]-r[0]; edges=np.arange(len(r)+1)*h; w=4*np.pi/3*np.diff(edges**3)
   I=np.sum(w*f*f); K=np.sum(4*np.pi*edges[1:-1]**2/h*np.diff(f)**2)+4*np.pi*edges[-1]**2/(h/2)*f[-1]**2
   U=np.sum(w*(f*f-f**4+f**6)); T=Q*Q/(4*I); E=K+U+T
   row=next(x for x in rows if int(x['Q'])==Q and float(x['Rmax'])==60.)
   self.assertAlmostEqual(E/Q,float(row['E_per_Q']),places=10); self.assertTrue(abs((K+3*U-3*T)/E)<1e-5); self.assertTrue(math.sqrt(.75)<E/Q<1)
 def test_refinement(self):
  for Q in [1000,10000]:
   a,b,c,d=[float(x['E_per_Q']) for x in rows if int(x['Q'])==Q]; self.assertTrue(abs(c-b)<abs(b-a)/3.9);self.assertTrue(abs(d-c)<1e-9)
 def test_potential(self):
  x=np.linspace(0,10,1001);self.assertTrue(np.all(x*x-x**4+x**6>=.75*x*x-1e-12))
if __name__=='__main__':unittest.main(verbosity=2)

import math,csv,json,pathlib,unittest
P=pathlib.Path(__file__).resolve().parent/'results'
class Audit(unittest.TestCase):
 def test_counts(self):
  s=json.loads((P/'summary.json').read_text());self.assertEqual(s['kernel_nonzero'],10450);self.assertEqual(s['total_numeric_evaluations'],8583197);self.assertEqual(s['brute_force_B1'],50);self.assertEqual(s['models'][-1]['local_null_hits'],387)
 def test_all_kernel(self):
  dims=[(0,1,-1,0,0),(1,2,-1,0,0),(-1,3,-2,0,0),(0,0,0,1,0),(-1,-3,2,2,0),(1,1,0,-2,0),(1,0,0,0,0),(1,0,0,0,0),(0,0,0,0,0),(0,0,0,0,-1),(1,2,-1,0,0)]
  with (P/'kernel.csv').open() as f:
   r=csv.reader(f);next(r);rows={tuple(map(int,x)) for x in r}
  self.assertEqual(len(rows),10450)
  for x in rows:self.assertEqual(tuple(sum(a*b for a,b in zip(x,d)) for d in zip(*dims)),(0,)*5);self.assertEqual(x[9],0)
 def test_geometry(self):
  g=6.67430e-11;hb=6.62607015e-34/(2*math.pi);c=299792458.;a=.0072973525643
  for m in [9.1093837139e-31,1.67262192595e-27,1.,1e30]:
   l=hb/(m*c);rg=g*m/c**2;re=a*l;lp2=g*hb/c**3;ag=g*m*m/(hb*c)
   for x,y in [(rg*l,lp2),(re*rg,a*lp2),(rg/l,ag),(re/l,a)]:self.assertTrue(math.isclose(x,y,rel_tol=1e-14))
 def test_units(self):
  # mass unit kg -> gram, charge unit C unchanged. G numerical exponent -1, mu exponent +1
  g=6.67430e-11;mu=1.25663706127e-6;h=6.62607015e-34;m=9.1093837139e-31;c=299792458.
  self.assertTrue(math.isclose((g/1000)/(mu*1000)/(g/mu),1e-6))
  self.assertTrue(math.isclose((g/1000)*(m*1000)**2/(h*1000*c),g*m*m/(h*c)))
 def test_G_candidate(self):
  pred=4*math.pi**5*math.exp(3)*.0072973525643**23*(6.62607015e-34/(2*math.pi))*299792458/9.1093837139e-31**2
  self.assertTrue(math.isclose(pred,6.674430960721215e-11,rel_tol=1e-14));self.assertLess(abs(pred-6.67430e-11),1.5e-15)
 def test_scale(self):
  for a,b in [(1,1),(2,5),(1e-5,1e5)]:
   l=math.sqrt(b/a);e=a*l+b/l;self.assertTrue(math.isclose(e,2*math.sqrt(a*b)));self.assertGreater(a*l*1.1+b/(l*1.1),e)
 def test_ratio_rejected(self):self.assertGreater(abs(6*math.pi**5-1836.152673426)/3.2e-8,1e6)
if __name__=='__main__':unittest.main(verbosity=2)

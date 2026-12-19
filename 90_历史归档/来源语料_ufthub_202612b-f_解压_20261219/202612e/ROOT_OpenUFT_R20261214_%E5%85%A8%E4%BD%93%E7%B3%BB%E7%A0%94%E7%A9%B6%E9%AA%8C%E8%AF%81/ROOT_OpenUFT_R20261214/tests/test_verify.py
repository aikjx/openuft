import sys,unittest,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import verify
class TestROOT(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.checks=verify.compute()
    def test_all_algebra(self):
        for row in self.checks:
            with self.subTest(check=row['name']): self.assertTrue(row['passed'],row['detail'])
    def test_unique_names(self):self.assertEqual(len(self.checks),len({x['name'] for x in self.checks}))
    def test_precision_finite(self):
        for name,unit,value,scope in verify.precision():
            with self.subTest(quantity=name):self.assertTrue(math.isfinite(value))
    def test_scope(self):self.assertGreater(len(self.checks),35)
if __name__=='__main__':unittest.main()

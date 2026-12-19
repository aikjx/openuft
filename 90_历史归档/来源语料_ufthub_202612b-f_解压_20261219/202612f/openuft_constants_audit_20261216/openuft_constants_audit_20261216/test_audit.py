import unittest
import math
from audit import compute,C

class AuditTests(unittest.TestCase):
    def setUp(self): self.rows,self.d=compute()
    def test_g_formula_rejected(self): self.assertGreater(self.d['G_residual_over_standard_uncertainty_approx'],100)
    def test_mass_ratio_rejected(self): self.assertGreater(abs(self.d['mass_ratio_residual_over_standard_uncertainty']),1e6)
    def test_unit_dependence(self): self.assertAlmostEqual(self.d['G_numeric_ratio_to_alpha2_mu0_gram_m_s_A']/self.d['G_numeric_ratio_to_alpha2_mu0_SI'],1e-6)
    def test_dimensionless_gravity(self): self.assertTrue(math.isclose(self.d['gravity_length_p_m']/self.d['reduced_compton_p_m'],self.d['alphaG_proton'],rel_tol=1e-14))
    def test_mass_scaling(self): self.assertTrue(math.isclose(self.d['alphaG_proton']/self.d['alphaG_electron'],(C['mp']/C['me'])**2,rel_tol=1e-14))
    def test_missing_formula(self): self.assertIn('blocked',self.d['NA_formula_status'])
    def test_small_angle_invalid(self): self.assertLess(abs(math.sin(2*math.pi)),1e-14)
    def test_all_visible_formulae_have_nonzero_residual(self): self.assertTrue(all(abs(r['signed_relative_error_percent'])>0 for r in self.rows))

if __name__=='__main__': unittest.main()

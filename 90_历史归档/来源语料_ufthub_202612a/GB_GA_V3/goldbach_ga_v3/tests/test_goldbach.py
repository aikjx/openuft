"""Standard-library-only reproducibility/regression tests."""
import random
import unittest
from math import isqrt

from goldbach_lab.primes import (
    incremental_primes, primes_upto, segmented_primes, sieve_flags,
    is_prime64, is_prime_trial, next_prime,
)
from goldbach_lab.goldbach import (
    goldbach_pairs, centered_candidates, centered_survivors, centered_exact_pairs,
    centered_local_data, crt_exact_survivor_count, verify_even_range, goldbach_witness,
)


class PrimeTests(unittest.TestCase):
    def test_incremental_first(self):
        self.assertEqual(list(incremental_primes(10)), [2, 3, 5, 7, 11, 13, 17, 19, 23, 29])
        self.assertEqual(list(incremental_primes(0)), [])

    def test_segmented_vs_full_across_sizes(self):
        for limit in (0, 1, 2, 3, 4, 7, 10, 97, 100, 1000, 10000, 100001):
            reference = primes_upto(limit)
            for segment in (1, 2, 3, 9, 256, 32768):
                self.assertEqual(list(segmented_primes(limit, segment)), reference)

    def test_64bit_primality_boundaries_and_pseudoprimes(self):
        known_composites = [0, 1, 4, 9, 25, 49, 561, 1105, 1729, 2465, 2821,
                            6601, 3215031751, 341550071728321, (1 << 64) - 1]
        for n in known_composites:
            self.assertFalse(is_prime64(n), n)
        known_primes = [2, 3, 5, 11, 97, 65537, 2147483647, 18446744073709551557]
        for n in known_primes:
            self.assertTrue(is_prime64(n), n)
        with self.assertRaises(ValueError):
            is_prime64(1 << 64)
        with self.assertRaises(ValueError):
            is_prime64(-1)

    def test_random_32bit_mr_vs_trial(self):
        rng = random.Random(20261123)
        for _ in range(100):
            n = rng.randint(2, 10**7)
            self.assertEqual(is_prime64(n), is_prime_trial(n), n)

    def test_next_prime(self):
        for n, expected in [(0, 2), (1, 2), (2, 3), (3, 5), (14, 17), (100, 101)]:
            self.assertEqual(next_prime(n, "trial"), expected)
            self.assertEqual(next_prime(n, "mr64"), expected)
        self.assertEqual(next_prime(18446744073709551556, "mr64"), 18446744073709551557)
        with self.assertRaises(OverflowError):
            next_prime((1 << 64) - 1, "mr64")


class GoldbachTests(unittest.TestCase):
    def test_boundary_and_diagonal(self):
        self.assertEqual(goldbach_pairs(4), [(2, 2)])
        self.assertEqual(goldbach_pairs(6), [(3, 3)])
        self.assertEqual(goldbach_pairs(8), [(3, 5)])
        self.assertEqual(goldbach_pairs(10), [(3, 7), (5, 5)])
        self.assertEqual(centered_candidates(10), [0, 2])
        self.assertEqual(centered_candidates(12), [1, 3])
        self.assertEqual(centered_exact_pairs(4), [(2, 2)])
        # Pure roughness at z=3 rejects a genuine prime 3; boundary compensation restores it.
        self.assertEqual(centered_exact_pairs(14), [(3, 11), (7, 7)])
        self.assertNotIn(4, centered_survivors(14, 3))

    def test_centered_exact_equals_full_sieve(self):
        for n in range(4, 1002, 2):
            self.assertEqual(centered_exact_pairs(n), goldbach_pairs(n), n)

    def test_small_cutoff_not_primality(self):
        # d=27 survives z=5, but both numbers are composite.
        self.assertIn(27, centered_survivors(1000, 5))
        self.assertEqual((500 - 27, 500 + 27), (473, 527))
        self.assertFalse(is_prime64(473))
        self.assertFalse(is_prime64(527))
        self.assertNotIn(27, centered_survivors(1000, isqrt(997)))

    def test_crt_exact_and_error_bound(self):
        for n in (6, 8, 10, 12, 30, 100, 256, 1000):
            for z in (2, 3, 5, 7, 11, 13):
                info = crt_exact_survivor_count(n, z)
                self.assertEqual(info["exact_crt_count"], info["direct_count"])
                self.assertLessEqual(info["absolute_error"], info["error_bound"])
                local = centered_local_data(n, z)
                A = 1
                Q = 2
                for factor in local["local_factors"]:
                    ell = factor["prime"]
                    self.assertEqual(factor["roots"], 1 if (n // 2) % ell == 0 else 2)
                    A *= factor["allowed"]
                    Q *= ell
                self.assertEqual((A, Q), (info["allowed_classes_A"], info["modulus_Q"]))

    def test_witness_vs_sieve_for_many_cases(self):
        for n in range(4, 2002, 2):
            w = goldbach_witness(n)
            self.assertIn(w, goldbach_pairs(n))
        self.assertEqual(goldbach_witness(1000, "trial"), goldbach_witness(1000, "mr64"))

    def test_finite_range(self):
        r = verify_even_range(5000)
        self.assertEqual(r["counterexamples_in_range"], [])
        self.assertEqual(r["even_integers_checked"], 2499)

    def test_invalid_inputs(self):
        for n in (0, 1, 2, 3, 5, 7):
            with self.assertRaises(ValueError):
                goldbach_pairs(n)
        with self.assertRaises(ValueError):
            centered_survivors(10, 0)
        with self.assertRaises(ValueError):
            crt_exact_survivor_count(10, 19, max_modulus=1000)


if __name__ == "__main__":
    unittest.main(verbosity=2)

"""Exact finite Goldbach counts and centered square-difference sieve.

The operations here are *finite certification algorithms*, not proofs of
Goldbach's conjecture for all even integers.
"""
from __future__ import annotations

from math import isqrt
from typing import Dict, List, Optional, Tuple

from .primes import is_prime64, is_prime_trial, primes_upto, sieve_flags


def _validate_even(n: int) -> None:
    if n < 4 or n % 2:
        raise ValueError("expected an even integer >= 4")


def goldbach_pairs(n: int) -> List[Tuple[int, int]]:
    """All unordered (p,q), p<=q, p+q=n, as exact integer pairs."""
    _validate_even(n)
    flags = sieve_flags(n)
    return [(p, n - p) for p in range(2, n // 2 + 1) if flags[p] and flags[n - p]]


def goldbach_witness(n: int, method: str = "mr64") -> Optional[Tuple[int, int]]:
    """Find one pair without allocating a whole sieve up to n.

    mr64 applies only when n < 2**64. trial applies to all Python ints,
    potentially very slowly for large values.
    """
    _validate_even(n)
    if method not in ("mr64", "trial"):
        raise ValueError("method must be mr64 or trial")
    if method == "mr64" and n >= (1 << 64):
        raise ValueError("n must be < 2**64 for mr64")
    prime = is_prime64 if method == "mr64" else is_prime_trial
    if n == 4:
        return (2, 2)
    # All other even n have only odd-prime summands.
    p = 3
    while p <= n // 2:
        if prime(p) and prime(n - p):
            return p, n - p
        p += 2
    return None


def centered_candidates(n: int) -> List[int]:
    """All d>=0 giving odd factors m-d,m+d >=3 (N>=6)."""
    _validate_even(n)
    if n == 4:
        return []
    m = n // 2
    return [d for d in range(m - 2) if (m - d) % 2 == 1]


def centered_survivors(n: int, z: int) -> List[int]:
    """Candidate d surviving removal of odd prime factors <= z."""
    _validate_even(n)
    if z < 1:
        raise ValueError("z >= 1 required")
    if n == 4:
        return []
    m = n // 2
    odd_base_primes = [p for p in primes_upto(z) if p > 2]
    return [
        d for d in centered_candidates(n)
        if all((m * m - d * d) % p != 0 for p in odd_base_primes)
    ]


def centered_exact_pairs(n: int) -> List[Tuple[int, int]]:
    """Exact pairs from the centered rough sieve PLUS small-prime exceptions.

    IMPORTANT: a roughness sieve rejects a legitimate prime factor ell
    when the factor equals ell. Thus z=floor(sqrt(n-3)) alone is NOT
    exact without restoring the boundary pairs with m-d <= z.
    """
    _validate_even(n)
    if n == 4:
        return [(2, 2)]
    m = n // 2
    z = isqrt(n - 3)
    core = [(m - d, m + d) for d in centered_survivors(n, max(1, z))]
    boundary = []
    for d in centered_candidates(n):
        p, q = m - d, m + d
        if p <= z and is_prime_trial(p) and is_prime_trial(q):
            boundary.append((p, q))
    # Core pairs have both factors > z, so the union is disjoint.
    return sorted(core + boundary)


def centered_local_data(n: int, z: int) -> Dict[str, object]:
    """CRT modulus Q, allowed residue classes A, density A/Q for d integers.

    The residue test includes parity automatically. Practical CRT
    enumeration is intentionally separate to guard against huge Q.
    """
    _validate_even(n)
    if n == 4:
        raise ValueError("the odd-pair local model starts from n=6")
    if z < 2:
        raise ValueError("z must be >= 2")
    m = n // 2
    Q = 2
    A = 1
    local = []
    for ell in primes_upto(z):
        if ell == 2:
            continue
        omega = 1 if m % ell == 0 else 2
        Q *= ell
        A *= ell - omega
        local.append({"prime": ell, "roots": omega, "allowed": ell - omega})
    return {"n": n, "m": m, "z": z, "modulus_Q": Q,
            "allowed_classes_A": A, "density": A / Q,
            "local_factors": local}


def crt_exact_survivor_count(n: int, z: int, max_modulus: int = 2_000_000) -> Dict[str, object]:
    """Independently count centered survivor d via allowed residues modulo Q.

    Exact when the calculated CRT modulus fits within max_modulus.
    """
    data = centered_local_data(n, z)
    Q = int(data["modulus_Q"])
    if Q > max_modulus:
        raise ValueError(f"CRT modulus {Q} exceeds max_modulus {max_modulus}")
    m = n // 2
    L = m - 3
    allowed = []
    for r in range(Q):
        if (m-r) % 2 != 1:
            continue
        if all((m * m - r * r) % x["prime"] != 0 for x in data["local_factors"]):
            allowed.append(r)
    A = int(data["allowed_classes_A"])
    if len(allowed) != A:
        raise AssertionError("CRT product and direct residues disagree")
    exact = sum(((L - r) // Q + 1) if r <= L else 0 for r in allowed)
    expected = (L + 1) * A / Q
    brute = len(centered_survivors(n, z))
    if exact != brute:
        raise AssertionError("exact CRT residue count and direct sieve disagree")
    return {**data, "d_interval": [0, L], "expected_density_count": expected,
            "exact_crt_count": exact, "direct_count": brute,
            "absolute_error": abs(exact - expected), "error_bound": A}


def verify_even_range(max_even: int, sample_values=(4, 6, 10, 30, 100, 1000, 10000, 100000)) -> Dict[str, object]:
    """Every even N from 4 through max_even, using sieve with witness tests.

    Checks membership of each reported p and q in a common full sieve;
    absence of counterexamples in the range is a finite computational fact.
    """
    _validate_even(max_even)
    flags = sieve_flags(max_even)
    odd_primes = [p for p in range(3, max_even + 1, 2) if flags[p]]
    failures: List[int] = []
    first_witness: Dict[int, List[int]] = {}
    sample_set = {x for x in sample_values if x <= max_even}
    for n in range(4, max_even + 1, 2):
        found = (2, 2) if n == 4 else None
        if n != 4:
            for p in odd_primes:
                if p > n // 2:
                    break
                if flags[n - p]:
                    found = (p, n - p)
                    break
        if found is None:
            failures.append(n)
        else:
            p, q = found
            if not (flags[p] and flags[q] and p + q == n):
                raise AssertionError("invalid Goldbach witness")
            if n in sample_set:
                first_witness[n] = [p, q]
    return {"max_even": max_even, "even_integers_checked": (max_even - 4) // 2 + 1,
            "counterexamples_in_range": failures, "sample_first_witness": first_witness,
            "method": "Eratosthenes sieve + first-pair exact witness", "scope": "finite only"}

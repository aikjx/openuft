"""Certified-for-domain elementary prime generators and primality tests.

The uint64 Miller-Rabin witness set is valid for integers n < 2**64.
For arbitrary precision integers, use is_prime_trial, or an independently
verified unbounded prime-certification implementation (not supplied here).
"""
from __future__ import annotations

from math import isqrt
from typing import Iterator, List

UINT64_LIMIT = 1 << 64
MR64_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def is_prime_trial(n: int) -> bool:
    """Deterministic for *all* non-negative Python integers; O(sqrt(n))."""
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    d = 5
    while d <= n // d:
        if n % d == 0 or n % (d + 2) == 0:
            return False
        d += 6
    return True


def is_prime64(n: int) -> bool:
    """Deterministic Miller-Rabin for 0 <= n < 2**64, no probabilistic claim.

    For n outside that range, ValueError is deliberate: the seven-base
    guarantee must not be silently extended beyond its proved range.
    """
    if not 0 <= n < UINT64_LIMIT:
        raise ValueError("is_prime64 requires 0 <= n < 2**64")
    if n < 2:
        return False
    for p in SMALL_PRIMES:
        if n == p:
            return True
        if n % p == 0:
            return False
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in MR64_BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def incremental_primes(count: int) -> Iterator[int]:
    """Generate exactly the first count primes, using earlier primes only.

    The first accepted candidate after a known prime must be prime: if it
    were composite, its smallest prime divisor would already be in the
    generated list (as it is smaller than the candidate).
    """
    if count < 0:
        raise ValueError("count must be nonnegative")
    known: List[int] = []
    n = 2
    while len(known) < count:
        bound = isqrt(n)
        if all(n % p for p in known if p <= bound):
            known.append(n)
            yield n
        n = 3 if n == 2 else n + 2


def sieve_flags(limit: int) -> bytearray:
    """For 0 <= i <= limit, flags[i] = 1 iff i is prime."""
    if limit < 0:
        raise ValueError("limit must be nonnegative")
    flags = bytearray(b"\x01") * (limit + 1)
    flags[0] = 0
    if limit >= 1:
        flags[1] = 0
    for p in range(2, isqrt(limit) + 1):
        if flags[p]:
            start = p * p
            flags[start : limit + 1 : p] = b"\x00" * ((limit - start) // p + 1)
    return flags


def primes_upto(limit: int) -> List[int]:
    """Return every prime <= limit via an ordinary Eratosthenes sieve."""
    return [i for i, valid in enumerate(sieve_flags(limit)) if valid]


def segmented_primes(limit: int, segment_size: int = 32768) -> Iterator[int]:
    """Stream all primes <= limit, using O(segment_size + sqrt(limit)) RAM.

    The use of base primes up to floor(sqrt(limit)) guarantees every
    composite in [2, limit] has a crossed-out multiple in its segment.
    """
    if limit < 0:
        raise ValueError("limit must be nonnegative")
    if segment_size < 1:
        raise ValueError("segment_size must be >= 1")
    if limit < 2:
        return
    base = primes_upto(isqrt(limit))
    low = 2
    while low <= limit:
        high = min(limit, low + segment_size - 1)
        flags = bytearray(b"\x01") * (high - low + 1)
        for p in base:
            if p * p > high:
                break
            start = max(p * p, ((low + p - 1) // p) * p)
            for mult in range(start, high + 1, p):
                flags[mult - low] = 0
        for i, valid in enumerate(flags):
            if valid:
                yield low + i
        low = high + 1


def next_prime(n: int, method: str = "trial") -> int:
    """Return the smallest prime strictly larger than n.

    method='trial' works for any n >= 0. method='mr64' is restricted to
    prime candidates < 2**64, and raises when it cannot certify.
    """
    if n < 0:
        raise ValueError("n must be nonnegative")
    if method not in ("trial", "mr64"):
        raise ValueError("method must be trial or mr64")
    candidate = 2 if n < 2 else n + 1
    if candidate > 2 and candidate % 2 == 0:
        candidate += 1
    while True:
        if method == "mr64" and candidate >= UINT64_LIMIT:
            raise OverflowError("no eligible certified uint64 candidate")
        prime = is_prime_trial(candidate) if method == "trial" else is_prime64(candidate)
        if prime:
            return candidate
        candidate += 1 if candidate == 2 else 2

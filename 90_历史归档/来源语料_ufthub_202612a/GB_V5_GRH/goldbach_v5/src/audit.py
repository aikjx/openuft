import csv, json, math, random, sys
from fractions import Fraction as F
from pathlib import Path
from functools import lru_cache
@lru_cache(maxsize=None)
def prime(n):
    if n < 2: return False
    if n % 2 == 0: return n == 2
    return all(n % k for k in range(3, math.isqrt(n)+1, 2))
@lru_cache(maxsize=None)
def prime_power(n):
    if n < 2: return False
    for d in range(2, math.isqrt(n)+1):
        if n % d == 0:
            while n % d == 0: n //= d
            return n == 1 # first divisor necessarily prime
    return True

def main():
    path=Path(sys.argv[1] if len(sys.argv)>1 else 'results')
    rng=random.Random(20261202)
    with (path/'counts.csv').open() as f:
        rows=list(csv.DictReader(f))
    L=int(rows[-1]['N']); assert len(rows)==L//2-1
    samples=set(range(4,min(L,2000)+1,2)); samples.update(2*rng.randint(2,L//2) for _ in range(10)); samples.add(L)
    # Independent trial division for every emitted witness; caching avoids repeated tests.
    central_missing=[]; direct=0
    for i,row in enumerate(rows):
        n,c,d,a,b=map(int,row.values()); assert n==4+2*i
        assert c>0 and d>=c and a<=n//2 and prime(a) and prime(n-a)
        if b: assert 3*b>=n and b<=n//2 and prime(b) and prime(n-b)
        else:
            central_missing.append(n)
            assert not any(prime(k) and prime(n-k) for k in range((n+2)//3,n//2+1))
        if n in samples:
            assert c==sum(prime(k) and prime(n-k) for k in range(2,n-1))
            assert d==sum(prime_power(k) and prime_power(n-k) for k in range(2,n-1))
            direct+=1
    # Rational spectral projection tests (diagonal models, not Li-Liu operator).
    trials=10000; strict=0
    for _ in range(trials):
        eig=[F(rng.randint(-100,100),rng.randint(1,20)) for i in range(8)]
        v=[F(rng.randint(-10,10),rng.randint(1,20)) for i in eig]
        a=F(rng.randint(0,100),10); Q=sum(x*x for x in v)
        r=sum(t*x*x for t,x in zip(eig,v)); B=a*Q+sum(max(t-a,0)*x*x for t,x in zip(eig,v))
        assert r<=B
        # sign-discarded bound can be smaller than norm bound when a=0
        pos=sum(max(t,0)*x*x for t,x in zip(eig,v)); assert r<=pos<=max(abs(t) for t in eig)*Q
        strict+=pos<max(abs(t) for t in eig)*Q
    # Explicit arithmetic bound for N>=10^12, using log N<28 at endpoint, log_2 N<42.
    B0=F(2*28**2*(10**6+42*10**4),10**12); assert B0<F(1,12)
    result={'witnesses_independently_trial_division_checked':len(rows),'independent_direct_convolution_samples':direct,'central_missing':central_missing,'rational_spectral_model_tests':trials,'strict_positive_part_improvements':strict,'prime_power_upper_at_1e12_rational':str(B0),'status':'PASS','scope':'finite arithmetic and abstract diagonal models only; no actual Hardy operator norm computed'}
    (path/'audit.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
if __name__=='__main__':main()

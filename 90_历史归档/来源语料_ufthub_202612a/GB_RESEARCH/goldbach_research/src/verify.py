#!/usr/bin/env python3
"""Reproducible exact integer Goldbach experiments; standard library only."""
import argparse, csv, hashlib, json, math, platform, time
from itertools import takewhile
from pathlib import Path


def require(ok, msg):
    if not ok: raise RuntimeError(msg)


def sieve(n):
    a=bytearray(b'\x01')*(n+1); a[:2]=b'\x00\x00'
    for p in range(2,math.isqrt(n)+1):
        if a[p]: a[p*p::p]=b'\x00'*((n-p*p)//p+1)
    return a


def trial(n):
    if n<2:return False
    if n%2==0:return n==2
    return all(n%d for d in range(3,math.isqrt(n)+1,2))


def omega(n):
    k=0; d=2
    while d*d<=n:
        while n%d==0: n//=d; k+=1
        d+=1
    return k+(n>1)


def crt(res):
    m=math.prod(q for a,q in res)
    return sum(a*(m//q)*pow(m//q,-1,q) for a,q in res)%m,m


def obstruction(B,W):
    edge=[p for p in range(3,B+1,2) if trial(p)]
    qs=[]; q=max(B,W,3)+1
    while len(qs)<len(edge)+W+1:
        if trial(q):qs.append(q)
        q+=1
    res=[(p*pow(2,-1,q)%q,q) for p,q in zip(edge,qs)]
    res += [(d,q) for d,q in zip(range(W+1),qs[len(edge):])]
    n,M=crt(res)
    while n<=max(qs)+B+W: n+=M
    require(all((2*n-p)%q==0 and 2*n-p>q for p,q in zip(edge,qs)), 'edge')
    require(all((n-d)%q==0 and n-d>q for d,q in zip(range(W+1),qs[len(edge):])), 'center')
    return {'B':B,'W':W,'n':str(n),'N':str(2*n),'period':str(M),'edge_factors':[[p,q] for p,q in zip(edge,qs)],'center_factors':[[d,q] for d,q in zip(range(W+1),qs[len(edge):])]}


def convolution(n):
    # Independent primality via trial division; integer digit packing, no floating point.
    w=((n+1).bit_length()+7)//8
    require(256**w>n+1,'base too small')
    a=bytearray(w*(n+1))
    for i in range(2,n+1):
        if trial(i): a[w*i]=1
    b=int.from_bytes(a,'little'); c=(b*b).to_bytes(w*(2*n+1),'little')
    return [int.from_bytes(c[w*i:w*(i+1)],'little') for i in range(n+1)]


def run(limit,conv,out):
    require(limit>=4 and limit%2==0 and 4<=conv<=limit and conv%2==0,'limits must be even, 4 <= conv <= limit')
    out.mkdir(parents=True,exist_ok=True); t=time.perf_counter()
    a=sieve(limit); ps=[i for i in range(2,limit+1) if a[i]]
    digest=hashlib.sha256(); records=[]; peak=0; fails=[]; small=ps[1:300]
    for N in range(4,limit+1,2):
        p=next((p for p in ps if p<=N//2 and a[N-p]),None) if N==4 else next((p for p in small if p<=N//2 and a[N-p]),None)
        if p is None:
            p=next((p for p in ps if p<=N//2 and a[N-p]),None)
        if p is None: fails.append(N); continue
        digest.update(f'{N},{p},{N-p}\n'.encode())
        if p>peak: peak=p; records.append((N,p,N-p))
    require(not fails,f'counterexamples: {fails[:20]}')
    with (out/'minimal_prime_records.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['N','p','q']);w.writerows(records)
    t1=time.perf_counter()
    counts=convolution(conv); require(all(counts[N]>0 for N in range(4,conv+1,2)),'convolution zero')
    # Direct count using the main sieve on every even N <= 6000.
    direct_limit=min(conv,6000)
    for N in range(4,direct_limit+1,2):
        c=sum(a[N-p] for p in takewhile(lambda p:p<N,ps))
        require(c==counts[N],f'count mismatch {N}')
    with (out/'exact_counts.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['N','ordered','unordered'])
        for N in range(4,conv+1,2):w.writerow([N,counts[N],(counts[N]+int(trial(N//2)))//2])
    # Liouville correction on full unordered odd candidate set, including small primes via separate edge count.
    tested=0; parity_examples=[]
    for N in range(6,min(limit,2000)+1,2):
        z=1
        while (z+1)**3<=N: z+=1
        edge=sum(a[p] and a[N-p] for p in range(3,min(z,N//2)+1,2))
        S=L1=L2=L12=0
        for p in range(max(3,z+1),N//2+1):
            q=N-p
            if any(p%d==0 or q%d==0 for d in takewhile(lambda d:d<=z,ps)):continue
            l1=(-1)**omega(p); l2=(-1)**omega(q)
            S+=1; L1+=l1; L2+=l2; L12+=l1*l2
        require((S-L1-L2+L12)%4==0,'integrality')
        r=edge+(S-L1-L2+L12)//4
        require(r==sum(a[p] and a[N-p] for p in range(3,N//2+1,2)),f'parity identity {N}')
        tested+=1
        if S and (S-L1-L2+L12)==0 and len(parity_examples)<10: parity_examples.append(N)
    ob=obstruction(19,8)
    (out/'crt_obstruction.json').write_text(json.dumps(ob,indent=2)+'\n')
    result={'limit':limit,'evens_verified':limit//2-1,'counterexamples':fails,'max_minimal_prime':peak,'first_N_at_max':records[-1][0],'witness_stream_sha256':digest.hexdigest(),'independent_convolution_limit':conv,'independent_evens_verified':conv//2-1,'direct_count_crosscheck_limit':direct_limit,'direct_count_cases':direct_limit//2-1,'parity_identity_cases':tested,'nonempty_sieve_but_no_interior_prime_pair_examples':parity_examples,'crt_obstruction':ob,'sieve_seconds':round(t1-t,3),'total_seconds':round(time.perf_counter()-t,3),'python':platform.python_version(),'platform':platform.platform()}
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--limit',type=int,default=10000000);p.add_argument('--conv',type=int,default=200000);p.add_argument('--out',type=Path,default=Path(__file__).resolve().parents[1]/'results');args=p.parse_args();run(args.limit,args.conv,args.out)

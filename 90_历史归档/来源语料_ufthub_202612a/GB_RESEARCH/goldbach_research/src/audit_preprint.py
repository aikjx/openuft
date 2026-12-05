"""Exact audit of the four pattern counts in arXiv:2611.09007, section 2."""
import csv
from pathlib import Path
from verify import sieve, require, trial

def patterns(N,a):
    # adjacent pairs (x,y), (x+2,y-2) on I_N, all entries >= 3
    r=[0,0,0,0]
    for x in range(3,N-4,2):
        y=N-x
        A,B,C,D=(a[x],a[y],a[x+2],a[y-2])
        r[0]+=(A,B,C,D)==(1,0,1,1)
        r[1]+=(A,B,C,D)==(0,0,1,0)
        r[2]+=(A,B,C,D)==(1,1,1,0)
        r[3]+=(A,B,C,D)==(1,0,0,0)
    return r

if __name__=='__main__':
    Ns=[20,30,100,1000,10000,60000,100000,1000000]
    a=sieve(max(Ns)); rows=[(N,*patterns(N,a)) for N in Ns]
    require(any(r1!=r2 or r3!=r4 for _,r1,r2,r3,r4 in rows),'no counterexample')
    b=bytearray(trial(i) for i in range(60001))
    require(patterns(60000,b)==patterns(60000,a),'independent trial mismatch')
    path=Path(__file__).resolve().parents[1]/'results'/'preprint_pattern_audit.csv'
    with path.open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['N','R1','R2','R3','R4']);w.writerows(rows)
    for row in rows:print(*row,sep=',')

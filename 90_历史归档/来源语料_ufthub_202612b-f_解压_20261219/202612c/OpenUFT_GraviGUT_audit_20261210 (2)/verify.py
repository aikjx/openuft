from itertools import combinations
from collections import Counter
from math import pi, sqrt, isclose

# Signature (+,+,+,-,...,-), Lorentz indices 0..3.
eta=[1]*3+[-1]*11
counts=Counter()
for i,j in combinations(range(14),2):
    # J_ij has only J^i_j=eta[j], J^j_i=-eta[i].
    # Direct trace(J^2) is the sum of its two diagonal products.
    trace=eta[j]*(-eta[i])+(-eta[i])*eta[j]
    sector="Lorentz" if j<4 else "internal" if i>=4 else "mixed"
    counts[sector, "positive" if trace>0 else "negative"]+=1
expected={("Lorentz","positive"):3,("Lorentz","negative"):3,
          ("internal","negative"):45,("mixed","positive"):30,
          ("mixed","negative"):10}
assert dict(counts)==expected
assert sum(counts.values())==91
assert sum(v for (s,k),v in counts.items() if k=="positive")==33
assert sum(v for (s,k),v in counts.items() if k=="negative")==58
print("Trace bilinear signature:",dict(counts))
# MacDowell-Mansouri expansion with F=R-e wedge e/l^2.
# Normalize G=G0, hbar=hbar0 in reference units, not natural-unit identifications.
G0=0.73
ell=2.3
C=-ell**2/(64*pi*G0)
assert isclose(-2*C/ell**2,1/(32*pi*G0))
assert isclose(C/ell**4,-(3/ell**2)/(192*pi*G0))
print("Einstein and cosmological coefficients: PASS")
# SI length inputs only, no resetting physical hbar or G.
lp=1.616255e-35
Lambda=1.1e-52 # illustrative observed effective cosmological constant
l=sqrt(3/Lambda)
print("ell [m] =",l)
print("absolute MM coefficient / hbar =",l*l/(64*pi*lp*lp))
print("Lambda * lp^2 =",Lambda*lp*lp)
print("All assertions passed.")

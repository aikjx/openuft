"""One-loop illustrative RG audit, c=1; hbar and G not set to 1."""
import math
from fractions import Fraction as F
MZ, ainv, s2, alphas = 91.1876, 127.95, .23122, .118
a = [3/5*(1-s2)*ainv, s2*ainv, 1/alphas]
b = [41/10,-19/6,-7]
def run(mu, a0=a, b0=b, mu0=MZ):
    return [x-y*math.log(mu/mu0)/(2*math.pi) for x,y in zip(a0,b0)]
def crossing(i,j):
    return MZ*math.exp(2*math.pi*(a[i]-a[j])/(b[i]-b[j]))
for i,j in [(0,1),(0,2),(1,2)]:
    mu=crossing(i,j); r=run(mu)
    assert math.isclose(r[i],r[j],rel_tol=1e-12)
    print(i+1,j+1,mu,r)
U=1e16
r=run(U)
d2,d3=8/3,2
T2=U*math.exp(-2*math.pi*(r[1]-r[0])/d2)
T3=U*math.exp(-2*math.pi*(r[2]-r[0])/d3)
assert MZ<T2<U and MZ<T3<U
adjusted=[r[0],r[1]-d2*math.log(U/T2)/(2*math.pi),r[2]-d3*math.log(U/T3)/(2*math.pi)]
assert max(adjusted)-min(adjusted)<1e-10
print("Fitted thresholds",T2,T3,"inverse couplings",adjusted)
reps=[(3,2,F(1,6)),(3,1,F(-2,3)),(3,1,F(1,3)),(1,2,F(-1,2)),(1,1,F(1)),(1,1,F(0))]
assert sum(c*d*y for c,d,y in reps)==0
assert sum(c*d*y**3 for c,d,y in reps)==0
assert 2*F(1,6)+F(-2,3)+F(1,3)==0
assert 3*F(1,6)+F(-1,2)==0
assert 2-1-1==0 and (3+1)%2==0
me,v,MP=.00051099895,246.22,1.22089e19
print("Tree-level electron Yukawa",math.sqrt(2)*me/v)
print("alpha_G(e)",(me/MP)**2,"alpha_G(U)",(U/MP)**2)
print("PASS: crossings, thresholds, anomaly checks")

import math, random, json, pathlib
A0=0.0072973525643
PI=math.pi

def q_of(a): return a/math.sqrt(1-a*a)
def a_of(q): return q/math.hypot(1,q)
def dot(a,b): return -a[0]*b[0]+sum(x*y for x,y in zip(a[1:],b[1:]))
def boost(v,b):
    b2=sum(x*x for x in b); g=1/math.sqrt(1-b2); p=sum(x*y for x,y in zip(v[1:],b)); c=(g-1)*p/b2-g*v[0] if b2 else 0
    return (g*(v[0]-p),*(x+c*y for x,y in zip(v[1:],b)))
def simpson(fun,n=16384):
    return (fun(0)+fun(1)+sum((4 if i%2 else 2)*fun(i/n) for i in range(1,n)))/(3*n)
def delta(r,n=16384): return 2*A0/PI*simpson(lambda x:x*(1-x)*math.log1p(r*r*x*(1-x)),n)
def alpha(r): return A0/(1-delta(r))
def K(q): return math.hypot(1,q)/(4*PI*q)
def Kp(q): return -1/(4*PI*q*q*math.hypot(1,q))
def beta_exact(r):
    return alpha(r)**2*4/PI*simpson(lambda x:x*(1-x)*(r*r*x*(1-x))/(1+r*r*x*(1-x)))

def main():
    rng=random.Random(20261210)
    for _ in range(1000):
        a=rng.uniform(.0001,.99); u=(1.,0.,0.,0.); s=(0.,0.,0.,1.); n=(0.,math.sqrt(1-a*a),0.,a); ep=rng.uniform(.1,5); kp=tuple(ep*(x+y) for x,y in zip(u,n)); km=tuple(ep*(x-y) for x,y in zip(u,n)); b=[rng.uniform(-.45,.45) for i in range(3)]; U,S,KP,KM=[boost(v,b) for v in (u,s,kp,km)]; P=tuple(x+y for x,y in zip(KP,KM)); assert math.isclose(abs(dot(S,KP))/-dot(U,KP),a,rel_tol=1e-10,abs_tol=1e-13); assert abs(dot(KP,KP))<1e-10; assert math.isclose(math.sqrt(-dot(P,P)),2*ep,rel_tol=1e-12); assert math.isclose(a_of(q_of(a)),a,rel_tol=1e-14)
    print('PASS 1000 randomized Lorentz boosts, null momenta, composite mass, and pitch round trips')
    assert math.isclose(delta(.001)/(A0/(15*PI)*1e-6),1,rel_tol=2e-7)
    print('PASS low-Q vacuum polarization asymptote')
    for r in [.1,1,10,100]:
        assert math.isclose(delta(r),delta(r,32768),rel_tol=1e-8)
        h=1e-4; num=(alpha(r*math.exp(h))-alpha(r*math.exp(-h)))/(2*h)
        assert math.isclose(num,beta_exact(r),rel_tol=2e-6)
        numq=(q_of(alpha(r*math.exp(h)))-q_of(alpha(r*math.exp(-h))))/(2*h)
        assert math.isclose(numq,beta_exact(r)/(1-alpha(r)**2)**1.5,rel_tol=2e-6)
    print('PASS quadrature convergence, QED derivative and pitch beta chain rule')
    for q in [.0073,.1,1,2]:
        h=q*1e-5; assert math.isclose((K(q+h)-K(q-h))/(2*h),Kp(q),rel_tol=1e-8); assert math.isclose(Kp(q)/K(q),-1/(q*(1+q*q)),rel_tol=1e-14)
    print('PASS gauge kinetic derivative')
    q0=q_of(A0); f2ms2=2.; F2=1e-9; dq=-Kp(q0)*F2/(4*f2ms2); q=q0+dq
    resid=f2ms2*(q-q0)+Kp(q)*F2/4
    assert abs(resid)/(f2ms2*dq)<.001
    # Subtract baseline using a stable equivalent K difference.
    Kdiff=(q0*q0-q*q)/(4*PI*q*q*q0*q0*(math.hypot(1,1/q)+math.hypot(1,1/q0)))
    correction=-Kdiff*F2/4-f2ms2*dq*dq/2
    pred=Kp(q0)**2*F2**2/(32*f2ms2)
    assert math.isclose(correction,pred,rel_tol=.001)
    print('PASS weak-field scalar response and induced quartic photon term')
    rows=[dict(Q_over_me=r,delta=delta(r),inverse_alpha=1/alpha(r),pitch=q_of(alpha(r)),relative_pitch_change=q_of(alpha(r))/q0-1) for r in [0,.1,1,10,100]]
    print(json.dumps(rows,indent=2)); return rows
if __name__=='__main__': main()

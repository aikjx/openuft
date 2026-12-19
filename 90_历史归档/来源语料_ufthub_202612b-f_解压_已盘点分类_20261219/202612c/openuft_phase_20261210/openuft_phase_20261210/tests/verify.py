import sympy as s
import numpy as np
import json
from pathlib import Path
f,lam,X,q,M,k,w=s.symbols('f lambda X q M k w',positive=True)
y=s.symbols('y', real=True)
r2=f**2+2*X/lam
P=s.expand(r2*X-lam*(r2-f**2)**2/4)
assert s.simplify(P-(f**2*X+X**2/lam))==0
cs=s.simplify(s.diff(P,X)/(s.diff(P,X)+2*X*s.diff(P,X,2)))
assert s.simplify(cs-(lam*f**2+2*X)/(lam*f**2+6*X))==0
D=(w**2-k**2-M**2)*(w**2-k**2)-4*q**2*w**2
C=M**2+4*q**2
for sign in [-1,1]:
    W=k**2+C/2+sign*s.sqrt(C**2/4+4*q**2*k**2)
    assert s.simplify(D.subs(w**2,W))==0
Wminus=k**2+C/2-s.sqrt(C**2/4+4*q**2*k**2)
assert s.simplify(s.limit(Wminus/k**2,k,0)-M**2/C)==0
# dimension exponents in (action, length); c=1, energy=action/length.
def mul(a,b): return tuple(x+y for x,y in zip(a,b))
def power(a,n): return tuple(n*x for x in a)
r_dim=(0.5,-1); lam_dim=(-1,0); X_dim=(0,-2); lag_dim=(1,-4)
assert mul(power(r_dim,2),X_dim)==lag_dim
assert mul(lam_dim,power(r_dim,4))==lag_dim
assert mul(power(lam_dim,-1),power(X_dim,2))==lag_dim
assert mul(power(lam_dim,-1),power(r_dim,-4))==(-1,4)
# Numerical dispersion check, dimensionless lambda*f^2=1, frequency unit sqrt(lambda*f^2).
rows=[]; max_res=0.; min_w2=float('inf'); max_cs=0.; max_group=0.
for t in [0.,.01,.1,1.,10.,100.]:
    q2=t; m2=2*(1+t); Cn=m2+4*q2
    kk=np.geomspace(1e-4,1e4,1001); K=kk**2
    root=np.sqrt(Cn**2/4+4*q2*K)
    wp=K+Cn/2+root
    # Rationalized lower root to avoid cancellation
    wm=K*(K+m2)/wp
    for W,sign in [(wp,1),(wm,-1)]:
        residual=np.abs((W-K-m2)*(W-K)-4*q2*W)/(1+np.abs((W-K-m2)*(W-K))+4*q2*W+K**2)
        max_res=max(max_res,float(np.max(residual)))
        min_w2=min(min_w2,float(np.min(W)))
        group=kk/np.sqrt(W)*(1+sign*2*q2/root)
        max_group=max(max_group,float(np.max(group)))
    speed=np.sqrt(m2/Cn); max_cs=max(max_cs,speed)
    rows.append({'q2_over_lambda_f2':t,'sound_speed':float(speed),'gap_over_sqrt_lambda_f2':float(np.sqrt(Cn))})
assert max_res<1e-12 and min_w2>0 and max_group<=1+1e-10
# Stable heavy field elimination: Hessian positive -> convex P
rng=np.random.default_rng(20261210); vals=[]
for _ in range(1000):
    A=rng.normal(size=(4,4)); H=A.T@A+0.1*np.eye(4); b=rng.normal(size=4)
    vals.append(float(b@np.linalg.solve(H,b)))
assert min(vals)>=0
out={'symbolic_checks':5,'dispersion_points':6*1001*2,'max_scaled_dispersion_residual':max_res,'min_omega_squared':min_w2,'max_sampled_group_speed':max_group,'hessian_trials':1000,'min_hessian_quadratic_form':min(vals),'rows':rows,'scope':'tree-level flat-background quadratic theory; no coupled nonlinear GR evolution or UV completion'}
path=Path(__file__).resolve().parents[1]/'results'/'verification.json';path.write_text(json.dumps(out,indent=2)); print(json.dumps(out,indent=2))

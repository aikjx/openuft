import numpy as np
from scipy.integrate import solve_bvp,simpson
import json,csv,pathlib
from scipy.optimize import brentq
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
A=B=1.; C=.2; c=299792458.

def solve(k,R=20,eps=1e-4,tol=2e-7,prev=None,gamma=-1.):
    a,b,d=1-gamma,1+gamma,1-3*gamma
    r=np.geomspace(eps,R,400)
    def fun(r,y):
        f,p,u,v=y; s=np.sin(f); co=np.cos(f); e=np.exp(np.clip(a*u,-100,100)); eb=np.exp(np.clip(b*u,-100,100)); e4=np.exp(np.clip(d*u,-100,100))
        K=A*e*r*r+2*B*eb*s*s
        Kf=4*B*eb*s*co; Kr=2*A*e*r; Ku=a*A*e*r*r+2*b*B*eb*s*s
        Vf=4*A*e*s*co+4*B*eb*s**3*co/r**2+C*e4*r*r*s
        return np.array([p,(Vf-Kf*p*p-2*(Kr+Ku*v)*p)/(2*K),v,k*(a*A*e*(p*p+2*s*s/r**2)+b*B*eb*(2*s*s*p*p/r**2+s**4/r**4)+d*C*e4*(1-co))-2*v/r])
    def bc(a,b): return np.array([a[0]-eps*a[1]-np.pi,b[0],a[3],b[3]+b[2]/R])
    if prev is None: y=np.array([np.pi*np.exp(-r),-np.pi*np.exp(-r),np.zeros_like(r),np.zeros_like(r)])
    else: y=prev.sol(np.minimum(r,prev.x[-1]));
    sol=solve_bvp(fun,bc,r,y,tol=tol,max_nodes=30000)
    if not sol.success: raise RuntimeError((k,R,sol.message))
    r=np.geomspace(eps,R,16000); f,p,u,v=sol.sol(r); s=np.sin(f); co=np.cos(f)
    e1=4*np.pi*simpson(A*np.exp(a*u)*(r*r*p*p+2*s*s),x=r)
    e2=4*np.pi*simpson(B*np.exp(b*u)*(2*s*s*p*p+s**4/r**2),x=r)
    e0=4*np.pi*simpson(C*np.exp(d*u)*r*r*(1-co),x=r)
    eu=0 if k==0 else 4*np.pi/(2*k)*(simpson(r*r*v*v,x=r)+R*u[-1]**2)
    E=e1+e2+e0+eu; q=a*e1+b*e2+d*e0; qflux=q if k==0 else 4*np.pi*R*R*v[-1]/k
    N=-2/np.pi*simpson(s*s*p,x=r)
    vir=(e1-e2+3*e0+eu)/E
    rhalf=brentq(lambda x:sol.sol(x)[0]-np.pi/2,eps,R)
    # simultaneous radial scaling of both fields: E(l)=l(E1+Eu)+E2/l+l^3 E0
    stiffness=(2*e2+6*e0)/E
    row=dict(gamma=gamma,kappa=k,R=R,epsilon=eps,tol=tol,nodes=len(sol.x),E1=e1,E2=e2,E0=e0,Eu=eu,E=E,charge=q,charge_flux=qflux,charge_over_E=q/E,virial_relative=vir,flux_relative=(qflux-q)/q,identity_relative=(q-E-(gamma-1)*eu)/E,winding=N,r_half=rhalf,u_center=u[0],scale_stiffness_relative=stiffness,max_bvp_residual=float(max(sol.rms_residuals)))
    return sol,row

def main():
    rows=[]; prev=None
    for k in [0,.0005,.001,.002,.004,.008,.012,.02,.03,.05,.08,.12,.2,.3,.5,1.]:
        try: prev,row=solve(k,prev=prev); rows.append(row); print(k,row['E'],row['charge_over_E'],row['r_half'],row['virial_relative'],flush=True)
        except RuntimeError as e: print('FAIL',e,flush=True); break
    conv=[]
    for R,eps,tol in [(12,1e-3,1e-6),(20,1e-4,2e-7),(30,5e-5,3e-7)]:
        _,row=solve(.02,R,eps,tol,prev=None); conv.append(row)
    for name,data in [('scan',rows),('convergence',conv)]:
        with open(OUT/(name+'.csv'),'w',newline='') as f: w=csv.DictWriter(f,fieldnames=data[0].keys());w.writeheader();w.writerows(data)
    tests={}
    for i,row in enumerate(rows+conv):
        tests[f'winding_{i}']=abs(row['winding']-1)<1e-5
        tests[f'virial_{i}']=abs(row['virial_relative'])<3e-4
        tests[f'charge_identity_{i}']=abs(row['identity_relative'])<3e-4
        tests[f'flux_{i}']=abs(row['flux_relative'])<1e-5
        tests[f'positive_stiffness_{i}']=row['scale_stiffness_relative']>0
        tests[f'positive_charge_{i}']=0<row['charge_over_E']<=1.0003
    tests['convergence_energy']=abs(conv[-1]['E']/conv[-2]['E']-1)<1e-4
    tests['convergence_radius']=abs(conv[-1]['r_half']/conv[-2]['r_half']-1)<1e-4
    tests['feedback_suppresses_charge']=rows[-1]['charge_over_E']<rows[0]['charge_over_E']
    tests['feedback_negative']=all(r['u_center']<0 for r in rows[1:])
    # numerical solutions only: never interpret solver failure as physical collapse
    summary=dict(tests={k:bool(v) for k,v in tests.items()},passed=sum(bool(v) for v in tests.values()),total=len(tests),scan=rows,convergence=conv,physical_c=c)
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2))
    print('TESTS',summary['passed'],summary['total'],flush=True)
    assert all(tests.values())
def comparison():
    rows=[]; tests={}
    for gamma in [-1.,0.,1.]:
        prev=None
        for k in [0,.001,.004,.008,.012,.02,.03,.05,.08,.12,.2,.3,.5,1.]:
            try:
                prev,row=solve(k,prev=prev,gamma=gamma); rows.append(row)
                print('comparison',gamma,k,row['E'],row['charge_over_E'],row['r_half'],flush=True)
            except RuntimeError as e: print('FAIL',gamma,e,flush=True); break
    for i,row in enumerate(rows):
        tests[f'identity_{i}']=abs(row['identity_relative'])<3e-4
        tests[f'virial_{i}']=abs(row['virial_relative'])<3e-4
        tests[f'flux_{i}']=abs(row['flux_relative'])<1e-5
        tests[f'winding_{i}']=abs(row['winding']-1)<1e-5
        tests[f'charge_{i}']=row['charge']>0
        if row['gamma']==1: tests[f'universal_{i}']=abs(row['charge_over_E']-1)<3e-4
    with open(OUT/'comparison.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    summary=dict(tests={k:bool(v) for k,v in tests.items()},passed=sum(bool(v) for v in tests.values()),total=len(tests),rows=len(rows))
    (OUT/'comparison_tests.json').write_text(json.dumps(summary,indent=2))
    print('COMPARISON TESTS',summary['passed'],summary['total'],flush=True)
    assert all(tests.values())
if __name__=='__main__':
    main(); comparison()


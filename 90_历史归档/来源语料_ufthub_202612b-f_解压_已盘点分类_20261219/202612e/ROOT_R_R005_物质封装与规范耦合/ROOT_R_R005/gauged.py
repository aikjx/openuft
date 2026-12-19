"""Fixed-charge radial electrostatic minimization with Coulomb tail to infinity."""
import numpy as np
from scipy.linalg import solve_banded
from scipy.optimize import minimize
from run import grid,V,Vp,save,OUT
from math import pi
import csv,json

def solve(Q,g,h,initial,L=30.):
    r,w,d,o,K=grid(L,h); sw=np.sqrt(w); n=len(r); edge=4*pi*(np.arange(1,n)*h)**2/h
    # b=omega-g A0. At infinity b=omega. Outer resistor exactly integrates 1/r² from last center.
    bound=4*pi*r[-1]; diag=np.r_[edge,bound]+np.r_[0,edge]; rhs=np.zeros(n);rhs[-1]=bound
    ab=np.zeros((3,n));ab[0,1:]=-edge;ab[2,:-1]=-edge
    def details(x):
        s=(x/sw)**2;ab[1]=diag+2*g*g*w*s
        u=solve_banded((1,1),ab,rhs); I=np.dot(x*x,u); om=Q/(2*I); b=om*u
        T=x@K(x); P=w@V(s); charge=Q*Q/(4*I)
        kin=np.dot(x*x,b*b); electro=charge-kin
        grad=2*(K(x)+x*(Vp(s)-b*b))
        return T+P+charge,grad,om,u,kin,electro
    def fun(x):return details(x)[:2]
    x0=sw*np.interp(r,*initial,left=initial[1][0],right=0.)
    sol=minimize(fun,x0,jac=True,method='L-BFGS-B',options={'maxiter':5000,'ftol':2e-15,'gtol':1e-9,'maxcor':20})
    x=sol.x; E,grad,om,u,kin,electro=details(x); I=x@x
    # compare electrostatic energy from field differences including exact exterior tail
    b=om*u
    direct=(np.dot(edge,np.diff(b)**2)+bound*(om-b[-1])**2)/(2*g*g) if g else 0.
    # directional finite difference check of analytic gradient at a nonstationary field
    test=x*.93; rng=np.random.default_rng(19); direction=rng.normal(size=n);direction/=np.linalg.norm(direction)
    delta=1e-4; fd=(fun(test+delta*direction)[0]-fun(test-delta*direction)[0])/(2*delta);ad=fun(test)[1]@direction
    row=dict(Q=Q,g=g,h=h,L=L,E=E,E_per_Q=E/Q,omega=om,Rrms=np.sqrt((x*x)@(r*r)/I),electrostatic_E=electro,electrostatic_direct=direct,gauss_error=abs(direct-electro)/max(1,abs(electro)),residual=np.linalg.norm(grad)/np.linalg.norm(x),gradient_error=abs(fd-ad)/max(1,abs(ad)),success=bool(sol.success),iterations=sol.nit)
    return row,(r,x/sw)

def main():
    rows=list(csv.DictReader(open(OUT/'profiles.csv')));p=[(float(r['r']),float(r['f'])) for r in rows if float(r['Q'])==1000];p=np.array(p).T
    out=[]
    for h in (.2,.1):
        prof=p
        for g in (0.,.01,.025,.05,.075,.1):
            row,prof=solve(1000.,g,h,prof);out.append(row);print(row,flush=True)
    save('gauged_results.csv',out)
    # Independent weak-coupling check
    base=next(v for v in out if v['h']==.1 and v['g']==0.)
    weak=next(v for v in out if v['h']==.1 and v['g']==.01)
    slope=(weak['E']-base['E'])/.01**2
    prev=list(csv.DictReader(open(OUT/'radial_results.csv')));coef=float(next(v['coulomb_coefficient'] for v in prev if float(v['Q'])==1000 and float(v['h'])==.1))
    checks=dict(gauss=all(v['gauss_error']<1e-7 for v in out),gradient=all(v['gradient_error']<1e-6 for v in out),weak_coupling=abs(slope/coef-1)<.02,localized_bound=all(v['E_per_Q']<1 and v['omega']<1 for v in out),stationarity=all(v['residual']<1e-4 for v in out))
    summary=dict(weak_slope=float(slope),ungauged_coefficient=coef,checks={k:bool(v) for k,v in checks.items()},optimizer_success_count=sum(v['success'] for v in out),optimizer_cases=len(out))
    print(summary);(OUT/'gauged_summary.json').write_text(json.dumps(summary,indent=2));assert all(checks.values())
if __name__=='__main__':main()

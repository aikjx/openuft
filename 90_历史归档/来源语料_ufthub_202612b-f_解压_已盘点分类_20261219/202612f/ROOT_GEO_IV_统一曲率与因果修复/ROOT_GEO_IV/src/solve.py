"""Radial static boundary value problems. All variables dimensionless; c retained in SI conversion."""
from pathlib import Path
import json
import numpy as np
from scipy.integrate import solve_bvp, simpson
ROOT=Path(__file__).resolve().parents[1]

def solve(B0,D,mu,L,tol,K=100.,A=1.,B=1.,C=.1):
    eps=1e-3
    def fun(r,z):
        f,p,u,v=z
        eu=np.exp(np.clip(2*u,-100,100)); b=B0+B*eu; bu=2*B*eu
        s=np.sin(f); s2=s*s; sf=np.sin(2*f)
        M=A*r*r+2*b*s2
        Mf=2*b*sf; Mr=2*A*r; Mu=2*bu*s2
        Vf=2*A*sf+2*b*s2*sf/r**2+C/eu*r*r*s
        pp=(Vf-Mf*p*p-2*(Mr+Mu*v)*p)/(2*M)
        I2=2*p*p*s2/r**2+s2*s2/r**4
        source=bu*I2-2*C/eu*(1-np.cos(f))+2*K*mu**2*u
        vv=(source-6*D*eu*v**4-2/r*(2*K*v+4*D*eu*v**3))/(2*K+12*D*eu*v*v)
        return np.array([p,pp,v,vv])
    def bc(z0,z1):
        return [z0[0]-eps*z0[1]-np.pi,z0[3],z1[0],z1[3]+(mu+1/L)*z1[2]]
    r=np.geomspace(eps,L,600)
    f=2*np.arctan(1/r**2); p=-4*r/(1+r**4)
    z=np.array([f,p,-.12/np.sqrt(1+r*r),.12*r/(1+r*r)**1.5])
    sol=solve_bvp(fun,bc,r,z,tol=tol,max_nodes=5000)
    rr=np.geomspace(eps,L,18000)
    f,p,u,v=sol.sol(rr); eu=np.exp(2*u); s2=np.sin(f)**2
    I1=p*p+2*s2/rr**2; I2=2*p*p*s2/rr**2+s2**2/rr**4
    terms=[A*I1,B*eu*I2,B0*I2,C/eu*(1-np.cos(f)),K*v*v,D*eu*v**4,K*mu**2*u*u]
    ee=np.array([4*np.pi*simpson(rr**2*t,x=rr) for t in terms]); ue=u[-1]
    # Linear exterior approximation; for D>0 its neglected nonlinear tail is tiny, not exactly zero.
    tail=4*np.pi*K*L**2*(mu+1/L)*ue**2
    if mu==0: ee[4]+=tail
    else:
        rtail=np.linspace(L,L+max(40/mu,20*L),20000)
        ut=ue*L/rtail*np.exp(-mu*(rtail-L)); vt=-(mu+1/rtail)*ut
        ee[4]+=4*np.pi*K*simpson(rtail**2*vt**2,x=rtail)
        ee[6]+=4*np.pi*K*mu**2*simpson(rtail**2*ut**2,x=rtail)
    E=ee.sum(); vir=float(np.dot(ee,[1,-1,-1,3,1,-1,3]))
    q=4*np.pi*L**2*(2*K+4*D*eu[-1]*v[-1]**2)*v[-1]
    qpred=E-2*ee[2] if mu==0 else None
    rhalf=float(np.interp(np.pi/2,f[::-1],rr[::-1]))
    winding=float(-2/np.pi*simpson(s2*p,x=rr))
    record=dict(B0=B0,D=D,mu=mu,L=L,tol=tol,success=bool(sol.success),message=sol.message,nodes=int(sol.x.size),max_rms_residual=float(np.max(sol.rms_residuals)),energy=float(E),terms=ee.tolist(),virial_relative=float(vir/E),flux=float(q),predicted_flux=qpred,flux_relative_error=(float((q-qpred)/E) if qpred is not None else None),r_half=rhalf,min_u=float(u.min()),winding=winding,tail_energy=float(tail))
    return record,np.column_stack([rr,f,u,p,v])

def main():
    rows=[]
    cases=[('A',0.,1.,0.),('B_massless',.25,0.,0.),('B_massive',.25,0.,.5)]
    for name,B0,D,mu in cases:
        for L,tol in [(20,1e-5),(40,1e-5),(80,1e-5)]:
            result,profile=solve(B0,D,mu,L,tol)
            result['branch']=name; rows.append(result)
            print(name,L,result['success'],'E',result['energy'],'vir',result['virial_relative'],'q error',result['flux_relative_error'],'N',result['winding'],flush=True)
            if L==80: np.savetxt(ROOT/'results'/f'profile_{name}.csv',profile[::12],delimiter=',',header='r,f,u,f_prime,u_prime',comments='')
    (ROOT/'results'/'radial.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
    if not all(r['success'] for r in rows): raise SystemExit('A radial solve failed; see radial.json')
if __name__=='__main__': main()

import numpy as np, scipy
from scipy.optimize import minimize
from scipy.linalg import eigh_tridiagonal
from scipy.sparse.linalg import eigsh, LinearOperator
from pathlib import Path
import csv, json
from math import pi, sqrt
OUT=Path(__file__).resolve().parent
A=2.; B=1.25; w0=sqrt(1-A*A/(4*B))
def V(s):return s-A*s*s+B*s**3
def Vp(s):return 1-2*A*s+3*B*s*s
def Vpp(s):return -2*A+6*B*s

def grid(L,dr):
    n=round(L/dr); e=np.linspace(0,L,n+1); h=L/n;r=(e[:-1]+e[1:])/2; w=4*pi/3*np.diff(e**3)
    edge=4*pi*e[1:-1]**2/h; bound=8*pi*L**2/h
    diag=np.r_[edge, bound]+np.r_[0,edge]; off=-edge/np.sqrt(w[:-1]*w[1:]); diag=diag/w
    def K(x):
        y=diag*x; y[:-1]+=off*x[1:];y[1:]+=off*x[:-1];return y
    return r,w,diag,off,K

def fixed(Q,L,h,initial=None):
    r,w,d,o,K=grid(L,h); sw=np.sqrt(w)
    def fun(x):
        I=x@x; s=(x/sw)**2; t=K(x); om=Q/(2*I)
        return x@t+w@V(s)+Q*Q/(4*I), 2*(t+x*(Vp(s)-om*om))
    if initial is None:
        radius=(3*Q/(8*pi*w0*.8))**(1/3)
        f=np.sqrt(.8)*.5*(1-np.tanh((r-radius)/1.3));x=sw*f
    else:x=sw*np.interp(r,*initial,left=initial[1][0],right=0)
    sol=minimize(fun,x,jac=True,method='L-BFGS-B',options={'maxiter':10000,'gtol':1e-9,'ftol':2e-15,'maxcor':20})
    x=sol.x; f=x/sw; s=f*f; I=x@x; om=Q/(2*I); T=x@K(x); P=w@V(s); U=Q*Q/(4*I); E=T+P+U
    # fixed-charge Hessian in x coordinates, divided by 2
    hd=d+Vp(s)+2*s*Vpp(s)-om*om
    def H(z):
        y=hd*z;y[:-1]+=o*z[1:];y[1:]+=o*z[:-1];return y+4*om*om/I*x*(x@z)
    Hmat=LinearOperator((len(x),len(x)),matvec=H,dtype=float)
    lam=eigsh(Hmat,k=1,which='SA',tol=1e-8,return_eigenvectors=False)[0]
    r_rms=np.sqrt((w*s)@(r*r)/I);res=np.linalg.norm(fun(x)[1])/np.linalg.norm(x)
    # first derivative of E with respect to g^2 at zero coupling, using piecewise constant charge density
    enclosed=np.cumsum(2*om*w*s); charge_mid=enclosed-om*w*s
    coul=(np.sum(charge_mid**2/r**2)*(L/len(r))+Q**2/L)/(8*pi)
    return dict(Q=Q,L=L,h=h,E=E,E_per_Q=E/Q,omega=om,Rrms=r_rms,virial=(T+3*P-3*U)/E,residual=res,hessian_half_min=lam,coulomb_coefficient=coul,success=bool(sol.success),iterations=sol.nit), (r,f)

def dynamics(Q,profile,L=60.,h=.125,eps=0.05,steps=6400,dt=.01):
    r,w,d,o,K=grid(L,h); sw=np.sqrt(w); rr,ff=profile
    f=np.interp(r/(1+eps),rr,ff,left=ff[0],right=0)/(1+eps)**1.5
    x=(sw*f).astype(complex); om=Q/(2*np.vdot(x,x).real);p=-1j*om*x
    def acc(z):return -K(z)-Vp(abs(z/sw)**2)*z
    def metrics(t):
        norm=np.vdot(x,x).real;s=abs(x/sw)**2;E=np.vdot(p,p).real+np.vdot(x,K(x)).real+w@V(s);q=-2*np.vdot(x,p).imag
        return dict(t=t,E=E,Q=q,Rrms=np.sqrt((w*s)@(r*r)/norm),central_abs=float(abs(x[0]/sw[0])))
    rows=[metrics(0.)];a=acc(x)
    for j in range(steps):
        p+=dt/2*a;x+=dt*p;a=acc(x);p+=dt/2*a
        if (j+1)%40==0:rows.append(metrics((j+1)*dt))
    return rows

def save(name,rows):
    with open(OUT/name,'w',newline='',encoding='utf-8') as f:
        wr=csv.DictWriter(f,fieldnames=rows[0].keys());wr.writeheader();wr.writerows(rows)

def main():
    rows=[];profiles={}; checks={}
    for Q in (100,300,1000,3000):
        for h in (.2,.1):
            result,prof=fixed(Q,30,h,profiles.get(Q));rows.append(result);profiles[Q]=prof;print(result,flush=True)
    save('radial_results.csv',rows)
    save('profiles.csv',[dict(Q=Q,r=r,f=f) for Q,(rs,fs) in profiles.items() for r,f in zip(rs,fs)])
    Q=1000; dyn=[]; summaries=[]
    for h,dt in ((.2,.02),(.1,.01)):
        z=dynamics(Q,profiles[Q],h=h,dt=dt,steps=round(64/dt));dyn.extend([dict(h=h,dt=dt,**v) for v in z]);E0=z[0]['E'];Q0=z[0]['Q'];summaries.append(dict(h=h,dt=dt,max_energy_drift=max(abs(v['E']/E0-1) for v in z),max_charge_drift=max(abs(v['Q']/Q0-1) for v in z),min_R=min(v['Rrms'] for v in z),max_R=max(v['Rrms'] for v in z)))
    save('dynamics.csv',dyn);print(summaries)
    # rigorous trial upper bound using exact Gaussian integrals
    trialQ=1000.; amp=sqrt(.8);R=6.;I=amp**2*pi**1.5*R**3;Eg=3*I/(2*R**2)+I*(1-A*amp**2/2**1.5+B*amp**4/3**1.5)+trialQ**2/(4*I)
    print('Gaussian',Eg,Eg/trialQ)
    checks['potential_positive']=w0>0
    checks['gaussian_binding']=Eg<trialQ
    checks['lower_bound']=all(v['E']>=w0*v['Q'] for v in rows)
    checks['binding_high_Q']=all(v['E_per_Q']<1 for v in rows if v['Q']>=300)
    checks['stationary_high_Q']=all(v['residual']<1e-4 for v in rows if v['Q']>=300)
    checks['radial_hessian_high_Q']=all(v['hessian_half_min']>0 for v in rows if v['Q']>=300)
    checks['energy_drift']=all(v['max_energy_drift']<1e-3 for v in summaries)
    checks['charge_drift']=all(v['max_charge_drift']<1e-10 for v in summaries)
    checks['localized_radius']=all(v['max_R']<8 for v in summaries)
    print(checks)
    (OUT/'summary.json').write_text(json.dumps(dict(omega_min=w0,gaussian=dict(Q=trialQ,A=amp,R=R,E=Eg),dynamics=summaries,checks=checks,versions={'numpy':np.__version__,'scipy':scipy.__version__}),indent=2),encoding='utf-8')
    assert all(checks.values())
if __name__=='__main__': main()

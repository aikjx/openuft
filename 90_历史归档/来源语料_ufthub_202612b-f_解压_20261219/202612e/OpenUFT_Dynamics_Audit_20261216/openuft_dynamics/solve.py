import numpy as np
from scipy.optimize import minimize
import csv, json
from pathlib import Path
P=Path(__file__).parent

def solve(Q,h,Rmax):
 n=round(Rmax/h); h=Rmax/n
 faces=np.arange(n+1)*h; r=(faces[1:]+faces[:-1])/2
 W=4*np.pi/3*np.diff(faces**3); s=np.sqrt(W)
 C=4*np.pi*faces[1:-1]**2/h; Cb=4*np.pi*Rmax**2/(h/2)
 def parts(u):
  f=u/s; I=u@u; diff=np.diff(f); K=C@(diff**2)+Cb*f[-1]**2; U=W@(f**2-f**4+f**6); T=Q**2/(4*I)
  return f,I,K,U,T,diff
 def fun(u):
  f,I,K,U,T,d=parts(u)
  g=W*(2*f-4*f**3+6*f**5); g[:-1]-=2*C*d; g[1:]+=2*C*d; g[-1]+=2*Cb*f[-1]
  return K+U+T,g/s-2*T/I*u
 u0=s*.85*np.exp(-.5*(r/(Q/8)**(1/3))**2)
 opt=minimize(fun,u0,jac=True,method='L-BFGS-B',options={'maxiter':20000,'ftol':1e-14,'gtol':1e-8,'maxcor':30,'maxls':50})
 f,I,K,U,T,d=parts(opt.x); E=K+U+T; omega=Q/(2*I)
 return dict(Q=Q,h=h,Rmax=Rmax,N=n,E=E,E_per_Q=E/Q,omega=omega,virial_rel=(K+3*U-3*T)/E,gradient_inf=float(np.max(np.abs(fun(opt.x)[1]))),f0=f[0],r_rms=float(np.sqrt((W@(r*r*f*f))/I)),iterations=opt.nit,success=bool(opt.success)), r,f
if __name__=='__main__':
 rows=[]
 for Q in [1000,10000]:
  for h,Rmax in [(0.2,40),(0.1,40),(0.05,40),(0.05,60)]:
   row,r,f=solve(Q,h,Rmax); rows.append(row); print(row,flush=True)
   if h==.05 and Rmax==60: np.savetxt(P/f'profile_Q{Q}.csv',np.c_[r,f],delimiter=',',header='r_dimensionless,f',comments='')
 with open(P/'radial_results.csv','w') as out:
  w=csv.DictWriter(out,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)

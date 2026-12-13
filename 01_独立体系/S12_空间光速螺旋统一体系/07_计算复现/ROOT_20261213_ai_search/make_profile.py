"""Reconstruct the historical m=1 radial input; not needed when CSV exists."""
from pathlib import Path
import numpy as np
from scipy.integrate import solve_bvp
r=np.geomspace(.001,45.,500)
def fun(r,y):
    f,v=y;s=np.sin(f);c=np.cos(f)
    return np.vstack([v,((2+r*r)*s*c+4*s**3*c/r**2-2*r*v-4*s*c*v*v)/(r*r+4*s*s)])
def bc(a,b):return np.array([a[0]-np.pi-.001*a[1],b[1]+(1+1/45+1/(45*46))*b[0]])
sol=solve_bvp(fun,bc,r,np.vstack([2*np.arctan(1/r),-2/(1+r*r)]),tol=1e-7,max_nodes=40000)
assert sol.success,sol.message
r=np.geomspace(.001,45.,1000)
profile=np.column_stack([r,sol.sol(r).T])
p=Path(__file__).resolve().parent/'profile_mu_1.csv'
if p.exists():
    old=np.loadtxt(p,delimiter=',',skiprows=1)
    print('historical profile max absolute difference:',np.max(np.abs(profile-old)))
    assert np.max(np.abs(profile-old))<1e-10
else:
    np.savetxt(p,profile,delimiter=',',header='r_over_L0,f_rad,df_d_r_over_L0',comments='')
print('profile regenerated successfully')

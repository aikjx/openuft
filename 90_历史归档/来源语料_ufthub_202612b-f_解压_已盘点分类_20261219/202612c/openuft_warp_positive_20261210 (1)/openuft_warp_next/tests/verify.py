"""Dimensionless radial Einstein-constraint example, not a warp solution.
Lengths scaled by L; energy density by 1/(8*pi*G*L^2); G retained in conversion.
"""
import json
from pathlib import Path
import numpy as np
from scipy.integrate import cumulative_trapezoid, trapezoid

def solve(q, n, xmax=12.):
    x=np.linspace(0,xmax,n); dx=x[1]
    a=q*x*x*np.exp(-x*x)
    A2=2*a*a/3
    j=q*np.exp(-x*x)*(10*x-4*x**3)/3
    rho=q*np.exp(-x*x)*(10+4*x*x)*(1+x*x)/6
    assert np.all(rho>=abs(j)-1e-15)
    def source(p): return A2*p**-7/8+rho*p**-3/4
    def green(f):
        inner=cumulative_trapezoid(x*x*f,x,initial=0)
        outer=-cumulative_trapezoid((x*f)[::-1],x[::-1],initial=0)[::-1]
        return 1+np.divide(inner,x,out=np.zeros_like(x),where=x>0)+outer
    p=np.ones(n)
    for it in range(3000):
        new=green(source(p)); err=np.max(abs(new-p))
        if err<1e-13: break
        p=.5*(p+new)
    else: raise RuntimeError('not converged')
    f=source(p)
    mass_matter=.5*trapezoid(x*x*rho*p**-3,x)
    mass_shear=.25*trapezoid(x*x*A2*p**-7,x)
    mass=mass_matter+mass_shear # G M_ADM / L
    mass_tail=2*x[-1]*(p[-1]-1)
    # independent second-order finite-difference Hamiltonian residual, excluding center and far edge
    lap=(p[4:]-2*p[2:-2]+p[:-4])/(2*dx)**2+(p[4:]-p[:-4])/(2*dx*x[2:-2])
    residual=np.max(abs(lap[1:]+f[2:-2][1:]))
    # Independent derivative check for radial momentum divergence.
    j_fd=2/3*(a[2:]-a[:-2])/(2*dx)+2*a[1:-1]/x[1:-1]
    jerr=np.max(abs(j_fd-j[1:-1]))
    assert mass>0 and p.min()>1 and abs(mass-mass_tail)<1e-10
    return dict(q=q,n=n,iterations=it+1,psi_center=float(p[0]),GM_over_L=float(mass),matter=float(mass_matter),shear=float(mass_shear),tail_mass=float(mass_tail),hamiltonian_residual=float(residual),momentum_residual=float(jerr),max_j_over_rho=float(np.max(abs(j)/rho)),fixed_point_error=float(err))

if __name__=='__main__':
    rows=[solve(q,n) for q in (.1,1.,2.) for n in (1001,2001,4001)]
    for i in range(0,len(rows),3):
        group=rows[i:i+3]
        for key in ('hamiltonian_residual','momentum_residual'):
            assert group[-1][key]<group[0][key]/8, (key,group)
        assert abs(group[-1]['GM_over_L']-group[-2]['GM_over_L'])<1e-5
    out={'scope':'Radial maximal constraint data with phenomenological matter; not Einstein-Maxwell or stationary warp evolution','rows':rows,'checks':'DEC, fixed point, tail mass, positive mass, residual convergence all passed'}
    path=Path(__file__).resolve().parents[1]/'results'/'verification.json'; path.write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out,indent=2))

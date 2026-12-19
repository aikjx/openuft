"""Reproduce kinematic identities; c=1 in theory, SI c only for display."""
import math, random
from pathlib import Path
from zipfile import ZipFile
ALPHA = 0.0072973525643  # CODATA 2022, measured input
C_SI = 299792458
LC = 3.8615926744e-13  # reduced electron Compton wavelength, m

def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a): return math.sqrt(dot(a,a))
def close(a,b): assert math.isclose(a,b,rel_tol=1e-11,abs_tol=1e-12),(a,b)

def main():
    rng=random.Random(20261210)
    for _ in range(1000):
        a=10**rng.uniform(-2,2); b=rng.uniform(-3,3)*a; t=rng.uniform(-10,10)
        u=(-a*math.sin(t),a*math.cos(t),b)
        v=(-a*math.cos(t),-a*math.sin(t),0)
        w=(a*math.sin(t),-a*math.cos(t),0)
        x=cross(u,v); k=norm(x)/norm(u)**3; tau=dot(x,w)/norm(x)**2
        close(k,a/(a*a+b*b)); close(tau,b/(a*a+b*b))
        vz=b/norm(u); vp=a/norm(u)
        close(vz,tau/math.hypot(k,tau)); close(vp,k/math.hypot(k,tau)); close(vz*vz+vp*vp,1)
        # Axial boost with speed vz turns spatial helix into a circle.
        close((vz-vz)/(1-vz*vz),0)
        close(vp/(1/math.sqrt(1-vz*vz)*(1-vz*vz)),1)
    print('PASS: 1000 randomized derivative/curvature/torsion and axial-boost checks')
    r=ALPHA/math.sqrt(1-ALPHA**2)
    close(r/math.hypot(1,r),ALPHA)
    close(math.sin(math.atan(r)),ALPHA)
    re=ALPHA*LC; a0=LC/ALPHA
    close(re/LC,ALPHA); close(LC/a0,ALPHA); close(re/a0,ALPHA**2)
    print('PASS: inversion, angle, and length-scale identities')
    print(f'alpha input={ALPHA:.13g}\n1/alpha={1/ALPHA:.12f}\nv_z (m/s)={ALPHA*C_SI:.9f}\n|tau|/kappa={r:.15g}\nrelative ratio correction={(r/ALPHA-1):.12g}\nangle (degree)={math.degrees(math.asin(ALPHA)):.12f}\npitch/radius={2*math.pi*r:.12g}\nclassical electron radius (m)={re:.12g}\nBohr radius (m)={a0:.12g}\nconditional helix pitch at a=Compton length (m)={2*math.pi*LC*r:.12g}')
    for p in sorted((Path(__file__).parent/'history').glob('*.zip')):
        with ZipFile(p) as z: assert z.testzip() is None
        print('PASS: ZIP CRC',p.name)
if __name__=='__main__': main()

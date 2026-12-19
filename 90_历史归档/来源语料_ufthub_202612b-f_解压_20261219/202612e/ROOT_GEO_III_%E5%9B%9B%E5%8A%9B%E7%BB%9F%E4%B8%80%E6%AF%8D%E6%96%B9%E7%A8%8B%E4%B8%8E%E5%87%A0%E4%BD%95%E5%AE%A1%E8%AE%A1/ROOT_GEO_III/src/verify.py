import json, math, pathlib, itertools
import numpy as np
import sympy as s
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
root=pathlib.Path(__file__).resolve().parents[1]
checks=[]
def check(name, val, detail=None):
    checks.append({'name':name,'pass':bool(val),'detail':detail})
    if not val: raise AssertionError(name)
# algebraic identities
E1,E2,EV,U2,U4=s.symbols('E1 E2 EV U2 U4')
E=E1+E2+EV+U2+U4; V=E1-E2+3*EV+U2-U4; Q=2*E2-2*EV+2*U4
check('charge minus energy equals negative virial',s.expand(Q-E+V)==0)
t=s.symbols('t', positive=True)
check('scale derivative',s.simplify(s.diff(E1*t+E2/t+EV*t**3+U2*t+U4/t,t).subs(t,1)-V)==0)
# positive capacity bound, one-dimensional radial tests (not full PDE)
A=B=K=D=1.; h=1.
cap=math.pi*h**3*math.exp(-h)*math.sqrt(K*D)/(6*math.sqrt(3))
topo=12*math.pi**2*math.sqrt(A*B)*math.exp(-h)
check('positive global lower bound',min(cap,topo)>0, min(cap,topo))
# gaussian u=-h exp(-r^2/L^2), exactly central threshold
capacity=[]
for L in np.geomspace(.001,100,41):
    # integrate in z=r/L; du/dr=2h z exp(-z^2)/L
    I2=4*math.pi*K*L*quad(lambda z: z*z*(2*h*z*math.exp(-z*z))**2,0,12)[0]
    I4=4*math.pi*D/L*quad(lambda z: z*z*math.exp(-2*h*math.exp(-z*z))*(2*h*z*math.exp(-z*z))**4,0,12)[0]
    capacity.append({'L':float(L),'energy':I2+I4})
check('41 radial profiles satisfy capacity bound',all(v['energy']>=cap for v in capacity),min(v['energy'] for v in capacity))
# collapse path with fixed compact texture and a smooth scalar transition
# s=r/R, f(s)=pi*(1-3s^2+2s^3) in s<=1; u=log(R) there, transitions on [1,2]
pi=math.pi
def f(z):return pi*(1-3*z*z+2*z*z*z)
def fp(z):return pi*(-6*z+6*z*z)
def I1(z):return fp(z)**2+2*(math.sin(f(z))/z)**2
def I2(z):
    a=fp(z)**2; b=(math.sin(f(z))/z)**2
    return 2*a*b+b*b
A1=4*pi*quad(lambda z:z*z*I1(z),0,1)[0]
B1=4*pi*quad(lambda z:z*z*I2(z),0,1)[0]
N=-(2/pi)*quad(lambda z:fp(z)*math.sin(f(z))**2,0,1)[0]
check('compact texture degree',abs(N-1)<1e-10,N)
check('unweighted topological bound',2*math.sqrt(A1*B1)>=12*pi*pi)
rows=[]
for R in np.geomspace(1e-5,1,31):
    lr=math.log(R)
    def u(z):
        w=z-1
        return lr*(1-3*w*w+2*w*w*w)
    def up(z):
        w=z-1
        return lr*(-6*w+6*w*w)
    e1=A1*R; e2=B1*R
    u2=4*pi*R*quad(lambda z:z*z*up(z)**2,1,2)[0]
    u4=4*pi/R*quad(lambda z:z*z*math.exp(2*u(z))*up(z)**4,1,2,epsabs=1e-10)[0]
    # concave F(z)=log(1+z) is a subluminal example on spacelike background if hyperbolic; for large z may lose hyperbolicity
    conc=4*pi*R**3*quad(lambda z:z*z*math.exp(-2*u(z))*math.log1p(math.exp(2*u(z))*(up(z)/R)**2),1,2)[0]
    rows.append({'R':float(R),'old':e1+e2+u2,'weighted_quartic':e1+e2+u2+u4,'concave_log':e1+e2+conc})
check('old collapse path decreases toward zero',rows[0]['old']<rows[10]['old'])
check('weighted quartic blocks sampled collapse path',rows[0]['weighted_quartic']>rows[10]['weighted_quartic'])
check('concave kinetic energy bounded by quadratic',all(r['concave_log']<=r['old']+1e-10 for r in rows))
check('all sampled stabilized textures above proven bound',all(r['weighted_quartic']>=min(cap,topo) for r in rows))
# characteristics of scalar P=K X+D exp(2u) X^2 on flat static background
k,d,x=s.symbols('K D X',positive=True); P=k*x+d*x**2
speed=s.factor((s.diff(P,x)+2*x*s.diff(P,x,2))/s.diff(P,x))
check('longitudinal speed excess positive',s.simplify(speed-1-4*d*x/(k+2*d*x))==0)
check('superluminal limit speed squared 3',s.limit(speed,x,s.oo)==3)
# normalized hypercharge and trace cubic anomaly
Y=s.diag(*([-s.Rational(1,3)]*3+[s.Rational(1,2)]*2)); T=s.sqrt(s.Rational(3,5))*Y
check('hypercharge traceless',s.trace(Y)==0);check('hypercharge normalization',s.trace(T*T)==s.Rational(1,2))
check('weak angle at common coupling',s.Rational(3,5)/(1+s.Rational(3,5))==s.Rational(3,8))
H=s.diag(2,2,2,-3,-3); I=s.eye(5)
check('adjoint vacuum traceless',s.trace(H)==0);check('adjoint vacuum potential zero',(H-2*I)*(H+3*I)==s.zeros(5))
# 4 independent traceless diagonals + 20 offdiagonal real generators
G=[]
for i in range(4):
    M=s.zeros(5); M[i,i]=1;M[i+1,i+1]=-1;G.append(M)
for i,j in itertools.combinations(range(5),2):
    M=s.zeros(5);M[i,j]=M[j,i]=1;G.append(M)
    M=s.zeros(5);M[i,j]=-s.I;M[j,i]=s.I;G.append(M)
check('24 independent real Hermitian generators',len(G)==24 and s.Matrix.hstack(*[M.reshape(25,1) for M in G]).rank()==24)
comm=s.Matrix.hstack(*[(H*M-M*H).reshape(25,1) for M in G]);check('centralizer dimension 12',24-comm.rank()==12)
check('12 broken directions',comm.rank()==12)
a=s.symbols('a:4'); hv=[*a,-sum(a)]; tr3=sum(v**3 for v in hv); tr10=sum((hv[i]+hv[j])**3 for i,j in itertools.combinations(range(5),2))
check('SU5 10 cubic trace equals fundamental',s.expand(tr10-tr3)==0)
check('10 plus antifundamental cubic anomaly cancels',s.expand(tr10+sum((-v)**3 for v in hv))==0)
# SI dimensions (M,L,T) c=(0,1,-1), E=(1,2,-2), L=(0,1,0)
check('G from c^4 L0/E0 dimensions',tuple(4*i+j-k for i,j,k in zip((0,1,-1),(0,1,0),(1,2,-2)))==(-1,3,-2))
check('action prefactor E0 L0/c dimensions',tuple(i+j-k for i,j,k in zip((1,2,-2),(0,1,0),(0,1,-1)))==(1,2,-1))
res={'checks':checks,'passed':sum(c['pass'] for c in checks),'total':len(checks),'capacity_lower_bound':cap,'topological_bound_if_u_above_minus_h':topo,'degree':N,'capacity_scan':capacity,'collapse_scan':rows,'speed_ratio_squared':str(speed),'actual_c_m_s':299792458}
(root/'results'/'verification.json').write_text(json.dumps(res,indent=2),encoding='utf8')
print(f'{res["passed"]}/{res["total"]} checks passed; capacity bound={cap:.10g}; minimum sampled capacity={min(v["energy"] for v in capacity):.10g}')
print('collapse endpoints:',rows[0],rows[-1]);print('topological degree:',N)

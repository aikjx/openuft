from pathlib import Path
import sympy as s, numpy as np, itertools, csv, json, math, platform
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
checks={}
def test(name, condition):
    checks[name]=bool(condition)
    if not condition: raise AssertionError(name)
eta=s.diag(-1,1,1,1); p=s.Matrix(s.symbols('p0:4')); p_up=eta*p; p2=(p.T*p_up)[0]; m,b=s.symbols('m beta', nonzero=True, real=True)
inds=list(itertools.combinations_with_replacement(range(4),2)); ai=list(itertools.combinations(range(4),2))
h=s.zeros(4); z=s.symbols('h0:10'); t=s.symbols('b0:6'); B=s.zeros(4)
for (i,j),v in zip(inds,z): h[i,j]=h[j,i]=v
for (i,j),v in zip(ai,t): B[i,j]=v; B[j,i]=-v
tr=s.trace(eta*h); pp=(p_up.T*h*p_up)[0]; hp=h*p_up; bp=B*p_up
E=(p2+m*m)*h-p*hp.T-hp*p.T+p*p.T*tr+eta*(pp-(p2+b*m*m)*tr)
# divergence of massive 2-form, p^rho B_rho nu = - (B p_up)_nu
J=(p2+m*m)*B+p*bp.T-bp*p.T
zero=lambda A: all(s.expand(x)==0 for x in A)
test('FP divergence identity',zero(E*p_up-m*m*(hp-b*p*tr)))
test('FP trace identity',s.expand(s.trace(eta*E)-(2*pp+(-2*p2+(1-4*b)*m*m)*tr))==0)
test('2form divergence identity',zero(J*p_up-m*m*bp))
M=s.Matrix([E[i,j] for i,j in inds]).jacobian(z); N=s.Matrix([J[i,j] for i,j in ai]).jacobian(t)
sub={m:1,b:1,p[0]:-1,p[1]:0,p[2]:0,p[3]:0}
test('FP rest on-shell rank=5',M.subs(sub).rank()==5)
test('2form rest on-shell rank=3',N.subs(sub).rank()==3)
# Off-shell: no null modes for nonzero mass with FP tuning
for k in [0,2,3]:
    st=dict(sub); st[p[0]]=k
    test('FP off-shell rank '+str(k),M.subs(st).rank()==10)
    test('2form off-shell rank '+str(k),N.subs(st).rank()==6)
# Rest-frame determinant verifies unique additional scalar pole for detuned mass
q=s.symbols('q',real=True); rest={p[0]:q,p[1]:0,p[2]:0,p[3]:0}
det=s.factor(M.subs(rest).det()); det2=s.factor(N.subs(rest).det())
expected=m**8*(m*m-q*q)**5*((1-4*b)*m*m-2*(b-1)*q*q)
test('FP determinant factor',s.simplify(det/expected)==1 or s.simplify(det/expected)==-1)
test('2form determinant factor',s.simplify(det2/(m**6*(m*m-q*q)**3)) in [1,-1])
# Rational boosts: p0=-(1+v²)/(1-v²), p1=2v/(1-v²), m=1
for v in [s.Rational(1,7),s.Rational(1,3),s.Rational(2,3),s.Rational(9,10)]:
    st=dict(sub); st[p[0]]=-(1+v*v)/(1-v*v); st[p[1]]=2*v/(1-v*v)
    test('FP boosted rank '+str(v),M.subs(st).rank()==5)
    test('2form boosted rank '+str(v),N.subs(st).rank()==3)
# quadratic mass term has no h00^2 at FP point; trace detuning restores it
mass=s.trace(eta*h*eta*h)-b*tr**2
test('FP lapse multiplier',s.diff(mass,z[0],2).subs(b,1)==0)
test('detuned lapse quadratic',s.simplify(s.diff(mass,z[0],2)-(2-2*b))==0)
# Projector algebra: commutator tensor transforms covariantly, 40 mixed generators
rng=np.random.default_rng(20261215); maxres=0.
eta14=np.diag([-1]+[1]*13); P=np.diag([0]*4+[1]*10)
for i in range(250):
    X=rng.normal(size=(14,14)); A=X-eta14@X.T@eta14
    DP=A@P-P@A; C=P@DP-DP@P; Ah=A+C; off=A-Ah
    maxres=max(maxres,np.max(abs(Ah@P-P@Ah)),np.max(abs(P@off@P)),np.max(abs((np.eye(14)-P)@off@(np.eye(14)-P))))
test('250 projector split samples',maxres<1e-12)
# Standard model one-loop, rounded illustrative benchmark, not a fit
MZ=91.1876; aem=127.95; sw=.23122; alphas=.1180
A0=np.array([.6*(1-sw)*aem,sw*aem,1/alphas]); SM=np.array([41/10,-19/6,-7.])
# (label,dim3,dim2,Y,T3,T2,type), T fundamental=1/2, adjoint SU(N)=N
reps=[('S(1,2,1/2)',1,2,.5,0,.5,'complex'),('S(1,3,0)',1,3,0,0,2,'real'),('S(8,1,0)',8,1,0,3,0,'real'),('S(3,2,1/6)',3,2,1/6,.5,.5,'complex'),('S(3,1,-1/3)',3,1,-1/3,.5,0,'complex'),('S(3,1,2/3)',3,1,2/3,.5,0,'complex'),('S(6,1,-2/3)',6,1,-2/3,2.5,0,'complex'),('S(8,2,1/2)',8,2,.5,3,.5,'complex'),('F(1,2,1/2)',1,2,.5,0,.5,'Dirac'),('F(1,3,0)',1,3,0,0,2,'Dirac'),('F(8,1,0)',8,1,0,3,0,'Dirac'),('F(3,2,1/6)',3,2,1/6,.5,.5,'Dirac'),('F(3,1,-1/3)',3,1,-1/3,.5,0,'Dirac'),('F(3,1,2/3)',3,1,2/3,.5,0,'Dirac')]
def coeff(r):
    _,d3,d2,Y,T3,T2,kind=r; f={'complex':1/3,'real':1/6,'Dirac':4/3}[kind];return f*np.array([.6*Y*Y*d3*d2,T2*d3,T3*d2])
D=lambda a: np.array([a[0]-a[1],a[0]-a[2]])
bs=[coeff(r) for r in reps]
test('real triplet coefficient',np.allclose(bs[1],[0,1/3,0])); test('Dirac octet coefficient',np.allclose(bs[10],[0,0,4]))
# Complete SU(5) Dirac 5 = (3,1,-1/3)+(1,2,1/2): equal shifts.
test('degenerate full Dirac 5 equal shifts',np.allclose(bs[8]+bs[12],[2/3]*3))
# Dirac 10 = (3,2,1/6)+(bar3,1,-2/3)+(1,1,1).
last=coeff(('F(1,1,1)',1,1,1,0,0,'Dirac'))
test('degenerate full Dirac 10 equal shifts',np.allclose(bs[11]+bs[13]+last,[2]*3))
rows=[]; attempts=0; singular=0; accepted=0; solutions=[]
for logMU in np.linspace(15,18,121):
    MU=10**logMU; x=np.log(MU/MZ); rhs=2*np.pi*D(A0)-D(SM)*x
    for i,j in itertools.combinations(range(len(reps)),2):
        attempts+=1; mat=np.column_stack([D(bs[i]),D(bs[j])]);
        if abs(np.linalg.det(mat))<1e-12: singular+=1; continue
        yy=np.linalg.solve(mat,rhs); upper=np.log(MU/1e3)
        if np.any(yy<0) or np.any(yy>upper): continue
        masses=MU*np.exp(-yy); a=A0-(SM*x+bs[i]*yy[0]+bs[j]*yy[1])/(2*np.pi)
        if min(a)<1:continue
        accepted+=1; err=float(np.ptp(a)); rows.append([logMU,reps[i][0],reps[j][0],*masses,float(a.mean()),err]);solutions.append((logMU,i,j,*masses,float(a.mean()),err))
test('nonempty threshold solutions',len(rows)>0); test('threshold matching residual',max(r[-1] for r in rows)<1e-10)
with open(OUT/'threshold_scan.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['log10_MU_GeV','rep1','rep2','M1_GeV','M2_GeV','alphaU_inverse','residual']);w.writerows(rows)
with open(OUT/'representations.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['representation','delta_b1','delta_b2','delta_b3']);w.writerows([[r[0],*v] for r,v in zip(reps,bs)])
# Choose illustrative solution at MU closest to 1e16, maximize lower threshold (not best physics)
sel=min(solutions,key=lambda r:(abs(r[0]-16),-min(r[3],r[4]),r[1],r[2])); l,i,j,m1,m2,au,res=sel
cross={f'{i+1}-{j+1}':float(MZ*np.exp(2*np.pi*(A0[i]-A0[j])/(SM[i]-SM[j]))) for i,j in itertools.combinations(range(3),2)}
mu=np.geomspace(MZ,10**l,400); bare=A0[:,None]-SM[:,None]*np.log(mu/MZ)/(2*np.pi); matched=bare-bs[i][:,None]*np.maximum(0,np.log(mu/m1))/(2*np.pi)-bs[j][:,None]*np.maximum(0,np.log(mu/m2))/(2*np.pi)
fig,ax=plt.subplots(figsize=(7,3.9));
for k in range(3):
    line,=ax.plot(mu,matched[k],label=f'alpha {k+1} inverse');ax.plot(mu,bare[k],ls='--',color=line.get_color(),alpha=.55)
ax.set_xscale('log');ax.set_xlabel('Energy (GeV)');ax.set_ylabel('Inverse coupling');ax.set_title('One-loop threshold matching (illustrative, not a prediction)');ax.legend(frameon=False);ax.grid(alpha=.2);fig.tight_layout();fig.savefig(OUT/'running.png',dpi=180);plt.close(fig)
# Local sensitivity of log masses to benchmark input variation, fixed MU and representations.
mat=np.column_stack([D(bs[i]),D(bs[j])]); jac=-2*np.pi*np.linalg.inv(mat)@np.array([[1,-1,0],[1,0,-1]])
# vary benchmark alpha_s only by +/- 0.0009 (illustrative, not uncertainty propagation)
sensitivity=[]
for a_s in [.1171,.118,.1189]:
    a=A0.copy();a[2]=1/a_s
    yy=np.linalg.solve(mat,2*np.pi*D(a)-D(SM)*np.log(10**l/MZ)); sensitivity.append([a_s,*(10**l*np.exp(-yy))])
with open(OUT/'sensitivity.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['alpha_s_input','M1_GeV','M2_GeV']);w.writerows(sensitivity)
# SI constants; mass scale conversion explicit
c=299792458.; hbar=6.62607015e-34/(2*np.pi); G=6.67430e-11; gev=1.602176634e-10
planck=np.sqrt(hbar*c**5/G)/gev
# SI dispersion speed for example mixed mass = chosen 1 TeV; q is wave number
masskg=1000*gev/c**2; invlen=masskg*c/hbar; k=invlen*np.logspace(-6,6,1000); vel=c*k/np.sqrt(k*k+invlen**2)
test('SI massive group velocity bound',np.all((vel>=0)&(vel<c)))
# No dimensional G constructed from c,hbar alone
u,v=s.symbols('u v'); test('G dimensional obstruction',s.solve([v+1,u+2*v-3,-u-v+2],[u,v])==[])
report=dict(checks=checks,passed=sum(checks.values()),total=len(checks),projector_max_residual=float(maxres),fp_det=str(det),twoform_det=str(det2),scan=dict(attempts=attempts,singular=singular,accepted=accepted,unique_pairs=len(set((r[1],r[2]) for r in solutions)),max_residual=max(r[-1] for r in rows),selection=dict(logMU=l,rep1=reps[i][0],rep2=reps[j][0],M1=m1,M2=m2,alphaUinv=au,residual=res),baseline_crossings_GeV=cross,log_mass_jacobian=jac.tolist(),sensitivity=sensitivity),SI=dict(c=c,hbar=hbar,G=G,planck_energy_GeV=planck,alphaG_at_selected_MU=(10**l/planck)**2,example_1TeV_mass_kg=masskg,example_1TeV_inverse_length_m=invlen),versions=dict(python=platform.python_version(),numpy=np.__version__,sympy=s.__version__,matplotlib=matplotlib.__version__))
(OUT/'audit.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)); print(json.dumps(report,indent=2))

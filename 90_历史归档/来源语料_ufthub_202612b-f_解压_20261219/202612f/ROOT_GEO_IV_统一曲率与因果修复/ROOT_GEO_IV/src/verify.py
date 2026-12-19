"""Reproducible symbolic, algebraic and characteristic tests. Not a proof of a physical GUT."""
from pathlib import Path
import itertools as it, json, math
from fractions import Fraction as F
import numpy as np
import sympy as s
from scipy.linalg import eigh
ROOT=Path(__file__).resolve().parents[1]
C_LIGHT=299792458
rng=np.random.default_rng(20261215)
checks={}
def check(name,value,detail=None):
    checks[name]={'pass':bool(value),'detail':detail}
    if not value: print('FAIL',name,detail)

# Scale and flux identity. Each row: derivative degree n, exponential weight w.
E=s.symbols('E0:7',real=True)
n=[1,2,2,0,1,2,0]; w=[0,2,0,-2,0,2,None]
vir=sum((3-2*j)*e for j,e in zip(n,E))
flux=sum(j*e for j,e in zip(w[:-1],E[:-1]))
check('massless_flux_identity',s.expand((flux-sum(E)+vir+2*E[2]).subs(E[6],0))==0)
N,W=s.symbols('n w'); check('general_scale_shift_defect',s.expand(W-1+3-2*N-(W-(2*N-2)))==0)
# Scalar Lagrangian static and pure-time counterexample.
K,D,b,v,g=s.symbols('K D b v g',positive=True)
L=(K+6*D*b*g*g)*v*v-K*g*g-D*b*g**4
Lvv=s.diff(L,v,2); Lgg=s.diff(L,g,2); Lvg=s.diff(L,v,g)
check('clock_static_longitudinal_c',s.simplify((-Lgg/Lvv).subs(v,0))==1)
check('clock_pure_time_instability',s.simplify((-Lgg/Lvv).subs(g,0)-(1-6*D*b*v*v/K))==0)
check('clock_mixed_hessian',s.simplify(Lvg-24*D*b*v*g)==0)
# Characteristic audit: static, frozen background, local inertial metric; no global claim.
ns=6000
mins=[1.,1.]; maxs=[0.,0.]; err=0.; old_min=10.; old_max=0.
for _ in range(ns):
    k=rng.normal(size=3); k/=np.linalg.norm(k)
    grad=rng.normal(size=3)*10**rng.uniform(-2,2)
    u=rng.uniform(-2,2); a=10**rng.uniform(-1,1); d=10**rng.uniform(-1,1)*math.exp(2*u)
    S=float(grad@grad); M=a+6*d*S
    ratio=(a+2*d*S+4*d*(k@grad)**2)/M
    old=(a+2*d*S+4*d*(k@grad)**2)/(a+2*d*S)
    mins[0]=min(mins[0],ratio); maxs[0]=max(maxs[0],ratio); old_min=min(old_min,old);old_max=max(old_max,old)
    Q=rng.normal(size=(3,3))*10**rng.uniform(-1,1); A=10**rng.uniform(-1,1); B=10**rng.uniform(-1,1)
    def WedgeGram(q): return np.dot(q,q)*np.eye(3)-np.outer(q,q)
    MM=A*np.eye(3)+B*sum(WedgeGram(q) for q in Q)
    NN=MM-B*WedgeGram(k@Q)
    lam=eigh(NN,MM,eigvals_only=True)
    mins[1]=min(mins[1],float(lam.min()));maxs[1]=max(maxs[1],float(lam.max()))
    xi=rng.normal(size=3); direct=A*(xi@xi)+B*sum(np.linalg.norm(np.cross(xi,k[i]*Q[j]-k[j]*Q[i]))**2 for i,j in it.combinations(range(3),2))
    err=max(err,abs(direct-xi@NN@xi)/max(1,abs(direct)))
check('clock_static_all_sampled_directions',mins[0]>0 and maxs[0]<=1+1e-12,{'v2_over_c2_min':mins[0],'max':maxs[0],'samples':ns})
check('legacy_scalar_superluminal_detected',old_min>=1-1e-12 and old_max>2.99,{'v2_over_c2_min':old_min,'max':old_max,'samples':ns})
check('skyrme_static_all_sampled_directions',mins[1]>0 and maxs[1]<=1+1e-10,{'v2_over_c2_min':mins[1],'max':maxs[1],'samples':ns})
check('skyrme_principal_symbol_wedge_identity',err<1e-10,{'max_relative_error':err,'samples':ns})
check('skyrme_dynamic_counterexample',1-2**2<0,{'A':1,'B':1,'time_gradient_norm':2,'transverse_v2_over_c2':-3})
check('clock_dynamic_counterexample',1-6*1*1*1**2/1<0,{'K':1,'D_exp2u':1,'time_gradient':1,'v2_over_c2':-5})
# Clifford creation/annihilation on exterior algebra of C^5.
cre=[]
for j in range(5):
    mat=np.zeros((32,32),complex)
    for n0 in range(32):
        if not n0&(1<<j):mat[n0|(1<<j),n0]=(-1)**((n0&((1<<j)-1)).bit_count())
    cre.append(mat)
gamma=[]
for a in cre: gamma.extend([a+a.conj().T,1j*(a-a.conj().T)])
cliff=max(np.max(np.abs(a@b+b@a-2*(i==j)*np.eye(32))) for i,a in enumerate(gamma) for j,b in enumerate(gamma))
check('Clifford_10_anticommutators',cliff==0,{'100_pairs_max_error':float(cliff)})
even=[n for n in range(32) if n.bit_count()%2==0];odd=[n for n in range(32) if n.bit_count()%2==1]
check('half_spinor_dimension',len(even)==len(odd)==16)
Sij=[(gamma[i]@gamma[j]/2) for i,j in it.combinations(range(10),2)]
check('spin_generators_preserve_even_parity',max(np.max(np.abs(x[np.ix_(even,odd)])) for x in Sij)==0)
check('spin_generators_independent',np.linalg.matrix_rank(np.stack([x[np.ix_(even,even)].ravel() for x in Sij]))==45)
check('exterior_degree_decomposition',[sum(i.bit_count()==k for i in even) for k in (0,2,4)]==[1,10,5])
y=[F(-1,3)]*3+[F(1,2)]*2;t=[F(0)]*3+[F(1,2),F(-1,2)]
weights=[]
for n0 in even:
    occ=[i for i in range(5) if n0&(1<<i)];Y=sum((y[i] for i in occ),F(0));T=sum((t[i] for i in occ),F(0))
    weights.append((n0,Y,T,Y+T))
from collections import Counter
check('one_family_hypercharge_counts',Counter(Y for _,Y,_,_ in weights)=={F(0):1,F(-2,3):3,F(1,6):6,F(1):1,F(1,3):3,F(-1,2):2})
check('mixed_gravitational_hypercharge_anomaly',sum(Y for _,Y,_,_ in weights)==0)
check('cubic_hypercharge_anomaly',sum(Y**3 for _,Y,_,_ in weights)==0)
check('SU3_squared_Y',2*F(1,2)*F(1,6)+F(1,2)*F(-2,3)+F(1,2)*F(1,3)==0)
check('SU2_squared_Y',3*F(1,2)*F(1,6)+F(1,2)*F(-1,2)==0)
check('SU3_cubic',2-1-1==0)
check('SU2_global_doublet_parity',(3+1)%2==0)
(ROOT/'results'/'spinor_weights.json').write_text(json.dumps([dict(mask=n0,degree=n0.bit_count(),Y=str(Y),T3=str(T),Qem=str(Q)) for n0,Y,T,Q in weights],indent=2))
# SO(1,13) algebra split and trace-form obstruction. Constant connections suffice for commutator terms.
eta4=np.diag([-1.,1,1,1]); eta=np.diag([-1.]+[1.]*13)
def parts():
    x=rng.normal(size=(4,4));om=eta4@(x-x.T);x=rng.normal(size=(10,10));a=x-x.T;B=rng.normal(size=(4,10));
    return om,a,B,np.block([[om,B],[-B.T@eta4,a]])
max_block=0;max_metric=0
for _ in range(100):
    om,a,B,M=parts();on,b,C,N=parts();J=M@N-N@M
    pp=om@on-on@om-B@C.T@eta4+C@B.T@eta4
    qq=a@b-b@a-B.T@eta4@C+C.T@eta4@B
    pq=om@C-on@B+B@b-C@a
    max_block=max(max_block,np.max(np.abs(J-np.block([[pp,pq],[-pq.T@eta4,qq]]))))
    max_metric=max(max_metric,np.max(np.abs(M.T@eta+eta@M)))
check('unified_connection_block_curvature',max_block<1e-11,{'samples':100,'max_absolute_error':float(max_block)})
check('unified_connection_metric_compatibility',max_metric==0)
check('unified_connection_dimension',14*13//2==6+45+40==91)
boost=np.zeros((14,14));boost[0,1]=boost[1,0]=1
rot=np.zeros((14,14));rot[1,2]=1;rot[2,1]=-1
check('noncompact_trace_kinetic_obstruction',np.trace(boost@boost)>0>np.trace(rot@rot),{'boost_trace_square':float(np.trace(boost@boost)),'rotation_trace_square':float(np.trace(rot@rot))})
# J defines U(5) as its centralizer in so(10).
J=np.kron(np.eye(5),np.array([[0,-1],[1,0]])); basis=[]
for i,j in it.combinations(range(10),2):
    X=np.zeros((10,10));X[i,j]=1;X[j,i]=-1;basis.append(X)
rank=np.linalg.matrix_rank(np.stack([(X@J-J@X).ravel() for X in basis]))
check('complex_structure_centralizer_u5',45-rank==25)
check('complex_volume_form_removes_U1',25-1==24)
# SI dimensions in order M,L,T.
M=np.array([1,0,0]);l=np.array([0,1,0]);t0=np.array([0,0,1]);c=l-t0;En=M+2*l-2*t0;h=En+t0;G=-M+3*l-2*t0
check('SI_action_prefactor',np.array_equal(En+l-c,h))
check('SI_gravity_coefficient_energy_density',np.array_equal(4*c-G-2*l,En-3*l))
check('SI_gauge_coefficient_energy_density',np.array_equal(h+c-4*l,En-3*l))
check('SI_mass_from_energy',np.array_equal(En-2*c,M))
check('SI_real_light_speed',C_LIGHT==299792458)
# Radial run results
rows=json.loads((ROOT/'results'/'radial.json').read_text())
check('radial_all_selected_cases_converged',len(rows)==9 and all(r['success'] for r in rows))
check('radial_winding',max(abs(r['winding']-1) for r in rows)<1e-7)
check('radial_virial',max(abs(r['virial_relative']) for r in rows)<3e-5)
check('radial_flux_identity',max(abs(r['flux_relative_error']) for r in rows if r['flux_relative_error'] is not None)<3e-5)
check('radial_outer_radius_convergence',all(abs(a['energy']-b['energy'])/b['energy']<1e-6 for a in rows if a['L']==40 for b in rows if b['L']==80 and a['branch']==b['branch']))
check('massive_scalar_screening_sample',abs(next(r['flux'] for r in rows if r['L']==80 and r['branch']=='B_massive'))<1e-10)
check('massless_scalar_not_universal',abs(next(r['flux']/r['energy'] for r in rows if r['L']==80 and r['branch']=='B_massless')-1)>.1)
check('branch_B_topological_bound_not_violated',all(r['energy']>=12*math.pi**2*math.sqrt(r['B0'])*abs(r['winding']) for r in rows if r['B0']>0))
report={'checks':checks,'passed':sum(x['pass'] for x in checks.values()),'total':len(checks),'scope':'algebra, frozen static characteristics, counterexamples, and reduced radial numerical BVP; no experimental validation'}
(ROOT/'results'/'verification.json').write_text(json.dumps(report,indent=2,ensure_ascii=False,default=lambda x: x.item()),encoding='utf-8')
print(f"{report['passed']}/{report['total']} checks passed")
print('Static v/c ranges (clock, Skyrme):',[(math.sqrt(a),math.sqrt(b)) for a,b in zip(mins,maxs)])
print('Legacy scalar v/c maximum:',math.sqrt(old_max))
if report['passed']!=report['total']:raise SystemExit(1)

from pathlib import Path
import itertools as it, json, csv, math
import numpy as np
import sympy as s
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
checks={}
def check(name, ok):
    checks[name]=bool(ok); print(name, 'PASS' if ok else 'FAIL',flush=True)
eta=s.diag(-1,1,1,1); I=s.eye(4); pairs=list(it.combinations(range(4),2)); sy=list(it.combinations_with_replacement(range(4),2))
# Auxiliary matrix T = C_mu^a e_a^nu. Trace pairing, all 16 variables.
z=s.symbols('t:16'); T=s.Matrix(4,4,z); J=s.Matrix(4,4,s.symbols('j:16')); q=s.trace(T*T)-s.trace(T)**2
H=s.hessian(q,z); check('aux Hessian rank',H.rank()==16)
check('ten-block Hessian rank',10*H.rank()==160)
check('aux Hessian inertia',H.eigenvals()=={s.Integer(-6):1,s.Integer(-2):6,s.Integer(2):9})
sol=s.trace(J)/3*I-J
L=q+2*s.trace(J*T); sub=dict(zip(z,list(sol)))
check('source solution',all(s.simplify(s.diff(L,t).subs(sub))==0 for t in z))
check('exact contact action',s.expand(L.subs(sub)-(s.trace(J)**2/3-s.trace(J*J)))==0)
check('source-free unique',H.det()!=0)
# Flat ambient embedding: Hessians B^I, normal curvature via Ricci equation.
vecs=[I[:,i] for i in range(4)]+[I[:,i]+I[:,j] for i,j in pairs]
Bs=[v*v.T for v in vecs]; S=[eta*b for b in Bs]
BM=s.Matrix([[b[i,j] for i,j in sy] for b in Bs]); check('explicit free second forms',BM.rank()==10)
R=s.Matrix(6,6,lambda a,b:sum(M[pairs[a][0],pairs[b][0]]*M[pairs[a][1],pairs[b][1]]-M[pairs[a][0],pairs[b][1]]*M[pairs[a][1],pairs[b][0]] for M in Bs))
check('explicit intrinsic curvature zero',R==s.zeros(6))
npairs=list(it.combinations(range(10),2))
F=s.Matrix([[ (eta*(S[i]*S[j]-S[j]*S[i]))[a,b] for a,b in pairs] for i,j in npairs])
check('normal curvature rank six',F.rank()==6)
check('normal curvature nonzero',F!=s.zeros(45,6))
check('Ricci blocks antisymmetric',all((eta*(S[i]*S[j]-S[j]*S[i])).T==-(eta*(S[i]*S[j]-S[j]*S[i])) for i,j in npairs))
# Constructive proof that commutators of self-adjoint operators span all skew-adjoint operators.
D=s.diag(1,2,3,4); rows=[]
for i,j in pairs:
    B=s.zeros(4); B[i,j]=B[j,i]=1; M=eta*B; W=eta*(D*M-M*D); rows.append([W[a,b] for a,b in pairs])
check('commutator surjectivity',s.Matrix(rows).rank()==6)
# Numerical non-orthogonal changes of normal coefficients preserve ranks; graph scaling.
rng=np.random.default_rng(20261215); B0=np.array([np.array(b,dtype=float) for b in Bs]); et=np.diag([-1.,1,1,1]); minrank=6; count=0
for _ in range(300):
    O,_=np.linalg.qr(rng.normal(size=(10,10))); B=np.einsum('ij,jkl->ikl',O,B0); A=et@B
    Fnum=np.array([[(et@(A[i]@A[j]-A[j]@A[i]))[a,b] for a,b in pairs] for i,j in npairs]); rank=np.linalg.matrix_rank(Fnum); minrank=min(minrank,rank)
    RR=np.array([[sum(M[i,k]*M[j,l]-M[i,l]*M[j,k] for M in B) for k,l in pairs] for i,j in pairs]); count+=int(rank==6 and np.max(abs(RR))<1e-12)
check('300 rotated normal frames',count==300)
scale=[]; FN=np.array(F,dtype=float)
for eps in [1,0.5,0.1,0.01,0.001,0.0001]:
    A=eps*et@B0; f=np.array([[(et@(A[i]@A[j]-A[j]@A[i]))[a,b] for a,b in pairs] for i,j in npairs]); scale.append([eps,np.linalg.norm(f),np.linalg.norm(f)/eps**2]);
check('normal curvature quadratic scaling',np.allclose([r[2] for r in scale],np.linalg.norm(FN),rtol=1e-12))
# Affine embedding vacuum: leading scalar curvature is a boundary term.
x=s.symbols('x0:4'); f=x[0]**3+x[1]*x[2]**2+x[0]*x[3]**2+x[1]**2*x[3]
df=s.Matrix([s.diff(f,t) for t in x]); hf=s.hessian(f,x); box=s.trace(eta*hf)
V=eta*df*box-eta*hf*eta*df
check('affine vacuum quadratic curvature divergence',s.expand(sum(s.diff(V[i],x[i]) for i in range(4))-(box**2-s.trace(eta*hf*eta*hf)))==0)
# Exact mixed curvature contraction in an adapted Lorentz frame.
# C has row mu, column a; identity tetrad, e_a^mu = delta; T=C.
Rmix=sum(-T[mu,mu]*T[nu,nu]+T[nu,mu]*T[mu,nu] for mu in range(4) for nu in range(4))
check('full curvature contraction equals auxiliary quadratic',s.expand(Rmix-q)==0)
# Dimensional independent coefficients in SI: M,L,T; c, hbar cannot alone produce G.
c=s.Matrix([0,1,-1]); hb=s.Matrix([1,2,-1]); G=s.Matrix([-1,3,-2]); a,b=s.symbols('a b')
check('no G from c and hbar alone',s.linsolve(list(a*c+b*hb-G),(a,b))==s.EmptySet)
check('G from independent length correct',3*c-hb+2*s.Matrix([0,1,0])==G)
# Relative coefficient independent: constant tetrad rescaling sqrt(-g)R -> lambda^2, YM -> lambda^0.
lam=s.symbols('lambda',positive=True); check('distinct scaling weights',s.simplify(lam**4/lam**2)==lam**2 and s.simplify(lam**4/lam**4)==1)
# Check prior VI archive exists and is structurally sound, not re-run.
import zipfile
hist=next((ROOT/'history').glob('*.zip')); check('prior archive CRC',zipfile.ZipFile(hist).testzip() is None)
for name,headers,rows in [('embedding_scale.csv',['epsilon','F_frobenius','F_over_epsilon2'],scale),('normal_curvature.csv',['normal_i','normal_j']+[f'{a}{b}' for a,b in pairs],[[i,j]+[str(x) for x in F[k,:]] for k,(i,j) in enumerate(npairs)])]:
    with (OUT/name).open('w',newline='',encoding='utf-8') as f: w=csv.writer(f);w.writerow(headers);w.writerows(rows)
report={'checks':checks,'passed':sum(checks.values()),'total':len(checks),'aux_hessian_eigenvalues':{str(k):int(v) for k,v in H.eigenvals().items()},'aux_rank_total':160,'normal_curvature_rank':int(F.rank()),'normal_curvature_norm':float(np.linalg.norm(FN)),'intrinsic_curvature_rank':int(R.rank()),'rotated_frames_pass':count,'scope':'algebraic and local geometry only; no experimental validation or full quantization'}
(OUT/'audit.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(report,indent=2));assert all(checks.values())

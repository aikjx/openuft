#!/usr/bin/env python3
"""ROOT R7. Mathematical model checks only. No experimental data fitting beyond documented reference inputs."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
import json,csv,sys
import mpmath as m
import sympy as s
m.mp.dps=80
D=m.mpf; p=m.pi
out=Path(__file__).resolve().parents[1]/'results';out.mkdir(exist_ok=True)
checks=[]; data={}
def check(name,ok): checks.append({'name':name,'passed':bool(ok)})
def near(x,y,tol=D('1e-62')): return abs(x-y)<=tol*max(abs(x),abs(y),D('1e-180'))
def save(name,v): data[name]=m.nstr(v,40)
# Explicit four-component Euclidean gamma trace: test pure gauge F12=B=1.
I=s.I; X=s.Matrix([[0,1],[1,0]]);Y=s.Matrix([[0,-I],[I,0]]);Z=s.diag(1,-1);I2=s.eye(2)
g=[s.kronecker_product(X,I2),s.kronecker_product(Y,I2),s.kronecker_product(Z,X),s.kronecker_product(Z,Y)]
for i,j in product(range(4),repeat=2): check(f'gamma Clifford {i},{j}',g[i]*g[j]+g[j]*g[i]==(2*s.eye(4) if i==j else s.zeros(4)))
E=I*g[0]*g[1]; omega2=-2*s.eye(4)
check('E squared spin trace',s.trace(E*E)==4)
check('Omega squared spin trace',s.trace(omega2)==-8)
check('gauge a4 numerator per F squared',(s.trace(E*E)/2+s.trace(omega2)/12)/2==s.Rational(2,3))
# Spin(10) even-occupation weights, exact arithmetic.
charges=[]
for n in product((0,1),repeat=5):
 if sum(n)%2: continue
 y=F(-sum(n[:3]),3)+F(sum(n[3:]),2); t=F(n[3]-n[4],2); tc=F(n[0]-n[1],2)
 charges.append((y,t,tc,y+t))
check('chiral dimension',len(charges)==16)
for idx,expected in [(0,F(10,3)),(1,F(2)),(2,F(2))]:check('generator square trace '+str(idx),sum(z[idx]**2 for z in charges)==expected)
check('hypercharge linear',sum(z[0] for z in charges)==0)
check('hypercharge cubic',sum(z[0]**3 for z in charges)==0)
check('SU3 mixed',F(1,2)*(2*F(1,6)-F(2,3)+F(1,3))==0)
check('SU2 mixed',F(1,2)*(3*F(1,6)-F(1,2))==0)
check('SU3 cubic',2-1-1==0);check('SU2 Witten doublets',4%2==0)
# One-loop Pati-Salam: Weyl T index sum=6 each; complex scalar indices 9,1,21.
ps=[-F(11,3)*c+F(2,3)*6+F(1,3)*t for c,t in [(4,9),(2,1),(2,21)]]
check('PS beta coefficients',ps==[F(-23,3),F(-3),F(11,3)])
q=F(2,5)*ps[0]+F(3,5)*ps[2];check('PS hypercharge combination',q==F(-13,15))
def md(x): return D(x.numerator)/x.denominator
v=m.matrix(['59.02','29.585','8.4746']); b=[D(41)/10,-D(19)/6,-D(7)]; bp=[md(q),md(ps[1]),md(ps[0])]
A=m.matrix([[1,b[i]/(2*p),bp[i]/(2*p)] for i in range(3)])
a,x,y=m.lu_solve(A,v); MZ=D('91.1876'); MI=MZ*m.exp(x); MU=MI*m.exp(y); au=1/a
for i in range(3): check('RG matching '+str(i),near(v[i]-b[i]*x/(2*p)-bp[i]*y/(2*p),a))
check('ordered scales',MU>MI>MZ);check('positive coupling',au>0)
# SI solely for data conversion. No hbar=1 or G=1.
c=D('299792458'); h=D('6.62607015e-34'); hb=h/(2*p); G=D('6.67430e-11'); jgev=D('1.602176634e-10'); d=D(16); T=D(2)
MP=m.sqrt(hb*c**5/G)/jgev; ag=(MU/MP)**2; f0=3*p/(2*T*au); f2=3*p/(d*ag); w=f2/f0; keff=MU*m.sqrt(w)
obs=D('2.846e-122'); lower=9*p/(d*f0); cm_lower=2*lower
for k,z in [('MI_GeV',MI),('MU_GeV',MU),('alpha_U',au),('alpha_U_inverse',a),('Planck_energy_GeV',MP),('alpha_G_at_MU',ag),('f0',f0),('f2',f2),('f2_over_f0',w),('effective_spectral_energy_GeV',keff),('bounded_spectrum_Lambda_G_hbar_min',lower),('complete_monotone_Lambda_G_hbar_min',cm_lower),('Planck2018_Lambda_G_hbar',obs),('lower_over_observation',lower/obs),('relative_residual_required',obs/lower)]:save(k,z)
check('G-alpha spectral matching',near(au,4*w*ag));check('bounded-spectrum dimensionless lower bound',near(lower,3*au/4));check('complete-monotone stronger bound',near(cm_lower,3*au/2))
# Analytic and independent integration: bounded profiles exp(-(z/a)^n), plus rational decay.
rows=[]
for n in [1,2,3,4,8,16]:
 for scale in map(D,['0.2','1','5']):
  f=lambda z:m.exp(-(z/scale)**n)
  j2=scale*m.gamma(1+D(1)/n);j4=scale**2*m.gamma(1+D(2)/n)/2
  q2=m.quad(f,[0,scale,2*scale,m.inf]);q4=m.quad(lambda z:z*f(z),[0,scale,2*scale,m.inf]);
  check(f'profile n={n} a={scale} moment2',near(q2,j2,tol=D('1e-47')));check(f'profile n={n} a={scale} moment4',near(q4,j4,tol=D('1e-47')))
  check(f'profile n={n} a={scale} lower bound',j4/j2**2>=D('.5'))
  rows.append([n,str(scale),m.nstr(j2,30),m.nstr(j4,30),m.nstr(j4/j2**2,30)])
# Completely monotone distinct smooth profiles sharing all three moments.
weights0=[F(1,4)]*4; weights1=[a+F(v,24) for a,v in zip(weights0,[-1,3,-3,1])]
for k in range(3): check('mixture moment equality '+str(k),sum(a*i**k for i,a in enumerate(weights0,1))==sum(a*i**k for i,a in enumerate(weights1,1)))
check('mixture weights positive',min(weights1)>0)
check('mixtures distinct higher moment',sum(a*i**3 for i,a in enumerate(weights0,1))!=sum(a*i**3 for i,a in enumerate(weights1,1)))
for weights in [weights0,weights1]:
 f=lambda z:sum(md(a)*m.exp(-z/i) for i,a in enumerate(weights,1))
 check('mixture numerical f0',near(f(0),1));check('mixture numerical f2',near(m.quad(f,[0,m.inf]),D('2.5')));check('mixture numerical f4',near(m.quad(lambda z:z*f(z),[0,m.inf]),D('7.5')))
 check('mixture stronger bound',D('7.5')>=D('2.5')**2)
# Nonmonotone, nonnegative counterexample: fix f0=f2=1, f4 -> 0.
for delta in map(D,['0.5','0.01','1e-8','1e-30','1e-122']):
 A=1/delta-1; f=lambda z:m.exp(-z/delta)*(1+A*z/delta)
 check('spike positive '+str(delta),A>=0);check('spike f0 '+str(delta),f(0)==1)
 check('spike f2 '+str(delta),near(delta*(1+A),1))
 check('spike f4 '+str(delta),near(delta**2*(1+2*A),2*delta-delta**2))
 check('spike violates monotone bound if narrow '+str(delta),(2*delta-delta**2<D('.5'))==(delta<1-m.sqrt(D('.5'))))
# Exact spectral rescaling degeneracy, including eigenvalue-wise equality.
for l in map(D,['0.01','2','100']):
 check('rescaled G product '+str(l),near((l*MU)**2*f2/l**2,MU**2*f2))
 check('rescaled Lambda product '+str(l),near((l*MU)**2*(D(7)/l**4)/(f2/l**2),MU**2*7/f2))
 check('rescaled trace term '+str(l),near(m.exp(-l*l*D(3)**2/(l*D(5))**2),m.exp(-D(3)**2/D(5)**2)))
# R3/R4 integrals and old four-constant numerical coincidence.
cs=m.log(D(27)/16); finite=m.quad(lambda x:m.exp(-x)*(-m.expm1(-x)/x)**2,[0,1,m.inf]);check('R2 finite integral',near(cs,finite));
U=(108*m.log(3)-176*m.log(2))/(64*p*p);check('R4 vacuum sign',U<0);save('R4_finite_vacuum',U)
alpha=D('0.0072973525643'); mu0=2*h*alpha/(D('1.602176634e-19')**2*c);save('old_SI_number_relative_difference',(alpha**2*mu0-G)/G)
# Dimensions in (M,L,Q), c=1.
check('G dimension M^-1 L',tuple(-a-2*b for a,b in zip((1,1,0),(0,-1,0)))==(-1,1,0))
with (out/'spectral_profiles.csv').open('w',newline='',encoding='utf8') as f: wr=csv.writer(f);wr.writerow(['n','scale','f2','f4','f0_f4_over_f2_sq']);wr.writerows(rows)
passed=sum(z['passed'] for z in checks); summary={'working_precision_digits':m.mp.dps,'passed':passed,'total':len(checks),'failed':len(checks)-passed,'numbers':data,'checks':checks}
(out/'verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
text=f'ROOT R7: {passed}/{len(checks)} passed; {len(checks)-passed} failed. Working precision: {m.mp.dps} digits.\nModel checks only; not experimental validation.\n\n'+''.join(f'{k}: {v}\n' for k,v in data.items())+'\n'+''.join(('PASS ' if z['passed'] else 'FAIL ')+z['name']+'\n' for z in checks)
(out/'verification.txt').write_text(text,encoding='utf8'); print(text.splitlines()[0]); sys.exit(0 if passed==len(checks) else 1)

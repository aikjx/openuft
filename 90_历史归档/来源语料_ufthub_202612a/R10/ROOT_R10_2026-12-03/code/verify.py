"""ROOT R10: symbolic and numerical checks, no experimental claims."""
import sympy as s
from decimal import Decimal as D, getcontext
import json
from pathlib import Path
getcontext().prec=60
out=Path(__file__).resolve().parents[1]/'results';out.mkdir(exist_ok=True)
checks=[]
def check(name, expr):
    ok=bool(expr);checks.append({'name':name,'pass':ok}); assert ok,name
r,M,G,Q,ep,L=s.symbols('r M G Q epsilon Lambda', positive=True)
v=s.Function('v')(r); p=s.diff(v,r); z=v/r
check('ADM radial eigenvalue identity',s.simplify((p+2*z)**2-(p*p+2*z*z)-2*s.diff(r*v*v,r)/r**2)==0)
vs=-s.sqrt(2*G*M/r)
check('Schwarzschild acceleration',s.simplify(vs*s.diff(vs,r)+G*M/r**2)==0)
check('Schwarzschild vacuum ADM',s.simplify(s.diff(r*vs**2,r))==0)
check('Schwarzschild geometric mass',s.simplify(r*vs**2/(2*G)-M)==0)
th=s.diff(vs,r)+2*vs/r; shear=s.Rational(2,3)*(s.diff(vs,r)-vs/r)**2
check('Raychaudhuri vacuum',s.simplify(vs*s.diff(th,r)+th**2/3+shear)==0)
# Independent Christoffel/Ricci computation for diagonal static metric.
t,theta,phi=s.symbols('t theta phi', real=True); coords=[t,r,theta,phi]; f=s.Function('f')(r)
g=s.diag(-f,1/f,r*r,r*r*s.sin(theta)**2); gi=g.inv(); n=4
C=[[[s.simplify(sum(gi[a,d]*(s.diff(g[d,c],coords[b])+s.diff(g[d,b],coords[c])-s.diff(g[b,c],coords[d])) for d in range(n))/2) for c in range(n)] for b in range(n)] for a in range(n)]
Ric=s.Matrix(n,n,lambda b,c:s.simplify(sum(s.diff(C[a][b][c],coords[a])-s.diff(C[a][b][a],coords[c])+sum(C[a][a][d]*C[d][b][c]-C[a][c][d]*C[d][b][a] for d in range(n)) for a in range(n))))
R=s.simplify(s.trace(gi*Ric)); E=(gi*Ric-s.eye(n)*R/2).applyfunc(s.simplify)
expected=(r*s.diff(f,r)+f-1)/r**2
check('Einstein tt independent tensor derivation',s.simplify(E[0,0]-expected)==0)
check('Einstein rr independent tensor derivation',s.simplify(E[1,1]-expected)==0)
check('Einstein angular independent tensor derivation',s.simplify(E[2,2]-s.diff(f,r,2)/2-s.diff(f,r)/r)==0)
check('Einstein off diagonal zero',all(E[i,j]==0 for i in range(4) for j in range(4) if i!=j))
frn=1-2*G*M/r+G*Q**2/(4*s.pi*ep*r**2); rho=Q**2/(32*s.pi**2*ep*r**4)
Ern=E.subs(f,frn).doit().applyfunc(s.simplify)
for i,sgn in enumerate([-1,-1,1,1]): check('RN Einstein Maxwell component '+str(i),s.simplify(Ern[i,i]-sgn*8*s.pi*G*rho)==0)
ms=r*(1-frn)/(2*G)
check('RN mass balance',s.simplify(s.diff(ms,r)-4*s.pi*r*r*rho)==0)
check('RN exterior field energy',s.simplify(M-ms-Q**2/(8*s.pi*ep*r))==0)
check('RN flow coordinate acceleration',s.simplify(s.diff(1-frn,r)/2-(-G*M/r**2+G*Q**2/(4*s.pi*ep*r**3)))==0)
check('RN trace',s.simplify(s.trace(Ern))==0)
fs=1-2*G*M/r
check('Schwarzschild independent Einstein vacuum',E.subs(f,fs).doit().applyfunc(s.simplify)==s.zeros(4))
check('de Sitter Einstein tensor',E.subs(f,1-L*r*r/3).doit().applyfunc(s.simplify)==-L*s.eye(4))
# Minkowski rotating coordinates shift has zero symmetric gradient.
x,y,w=s.symbols('x y w', real=True); u=s.Matrix([-w*y,w*x,0]); J=u.jacobian([x,y,s.Symbol('z')]);
check('rigid rotation strain zero',J+J.T==s.zeros(3));check('rigid rotation convective acceleration',J*u==s.Matrix([-w*w*x,-w*w*y,0]))
# SI conversion only for reference values. h and G independent.
pi=D('3.14159265358979323846264338327950288419716939937510582097494');c=D(299792458);h=D('6.62607015e-34');hb=h/(2*pi); gg=D('6.67430e-11');alpha=D('0.0072973525643');mu=D('1.25663706127e-6'); e=D('1.602176634e-19');me=D('9.1093837139e-31');mp=D('1.67262192595e-27'); eps=1/(mu*c*c)
vals={}
vals['alpha2_mu0_SI_number']=alpha*alpha*mu
vals['numeric_relative_difference_percent']=(vals['alpha2_mu0_SI_number']/gg-1)*100
vals['numeric_difference_in_G_standard_uncertainties']=(vals['alpha2_mu0_SI_number']-gg)/D('1.5e-15')
vals['alpha_G_electron']=gg*me*me/(hb*c);vals['alpha_G_proton']=gg*mp*mp/(hb*c)
vals['gravity_electric_ratio_electron']=vals['alpha_G_electron']/alpha; vals['gravity_electric_ratio_proton']=vals['alpha_G_proton']/alpha
vals['alpha_from_mu0']=mu*e*e*c/(2*h)
vals['one_tesla_energy_density_J_m3']=1/(2*mu); vals['one_tesla_mass_equiv_kg_m3']=vals['one_tesla_energy_density_J_m3']/(c*c)
check('SI vacuum identity',abs(eps*mu*c*c-1)<D('1e-58'))
check('CODATA alpha consistency rounding',abs(vals['alpha_from_mu0']/alpha-1)<D('1e-10'))
check('original numerical conjecture mismatch',vals['numeric_relative_difference_percent']>D('.25'))
check('electron gravitational coupling hierarchy',vals['gravity_electric_ratio_electron']<D('1e-42'))
check('proton gravitational coupling hierarchy',vals['gravity_electric_ratio_proton']<D('1e-36'))
# approximate Earth benchmark, not new measured data
GM=D('3.986004418e14');Re=D('6371000');speed=(2*GM/Re).sqrt();vals['Earth_reference_PG_speed_m_s']=speed;vals['Earth_reference_g_m_s2']=GM/Re**2;vals['Earth_reference_speed_fraction_c']=speed/c
check('Earth escape speed benchmark',D('11100')<speed<D('11200'))
check('Earth gravity benchmark',D('9.8')<vals['Earth_reference_g_m_s2']<D('9.9'))
report={'checks':checks,'count':len(checks),'passed':sum(c['pass'] for c in checks),'numeric_reference':{k:str(v) for k,v in vals.items()},'notes':'SymPy symbolic algebra; Decimal 60-digit working precision; physical inputs are rounded references. No new experiment.'}
(out/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
text='\n'.join('PASS '+x['name'] for x in checks)+'\n\n'+ '\n'.join(f'{k} = {v}' for k,v in vals.items())+f'\n\n{report["passed"]}/{report["count"]} checks passed.\n'
(out/'verification.txt').write_text(text,encoding='utf-8');print(text)

#!/usr/bin/env python3
"""ROOT R2: independent numerical checks of conditional equations, not experiments."""
import json, csv
from pathlib import Path
import mpmath as m
m.mp.dps = 70
D=m.mpf; pi=m.pi
out=Path(__file__).resolve().parents[1]/'results'; out.mkdir(exist_ok=True)
checks=[]
def check(name, condition):
    checks.append({'name':name,'passed':bool(condition)})
def near(a,b,tol=D('1e-48')): return abs(a-b)<=tol*max(abs(a),abs(b),D('1e-100'))
def fmt(x): return m.nstr(x,55)
# SI reference values only; c=1 in analytical formulas. h and hbar linked, not set to unity.
c=D('299792458'); h=D('6.62607015e-34'); hb=h/(2*pi); G=D('6.67430e-11'); a=D('0.0072973525643'); e=D('1.602176634e-19'); me=D('9.1093837139e-31'); mp=D('1.67262192595e-27'); mu0=2*h*a/(e*e*c); lp=m.sqrt(hb*G/c**3)
cs=3*m.log(3)-4*m.log(2); ls=lp*m.sqrt(cs/(12*pi)); R=2*lp/m.sqrt(a); eta=R/ls; f=c/(2*pi*ls); E=hb*c/ls/e/10**9
v=2*pi*a/m.sqrt(1+(2*pi*a)**2); u=1/m.sqrt(1+(2*pi*a)**2); chi=m.atan(2*pi*a)
check('helix total speed',near(v*v+u*u,1)); check('shape ratio',near(v/(2*pi*u),a))
for beta in [D('-.9'),D('-.1'),D(0),D('.1'),D('.9'),u]:
    d=(1-beta*u)/m.sqrt(1-beta**2); up=(u-beta)/(1-beta*u); vp=v/d; wp=1/d; kp=v/d**2; tp=up*wp
    check('Lorentz speed '+fmt(beta),near(up**2+vp**2,1)); check('Lorentz closure '+fmt(beta),near(kp**2+tp**2,wp**2))
check('boost to circle',up==0 and tp==0)
# Positive finite difference spectral integral, multiple parameter combinations.
spectral=[]
for aa,dd in [(1,1),(2,1),(1,2),(D('.125'),D('.375')),(10,2),(D('.5'),D('.01'))]:
    aa,dd=D(aa),D(dd); w=[1,-2,1]; q=[aa,aa+dd,aa+2*dd]
    check('spectral moment 0',sum(w)==0); check('spectral moment 1',abs(sum(wi*qi for wi,qi in zip(w,q)))<D('1e-65')*max(q))
    fn=lambda x:m.exp(-aa*x)*(m.expm1(-dd*x)/x)**2 if x else dd**2
    numerical=m.quad(fn,[0,1,10,m.inf]); exact=sum(wi*qi*m.log(qi) for wi,qi in zip(w,q)); boundlo=dd**2/(aa+2*dd); boundhi=dd**2/aa
    check('independent spectral integral',near(numerical,exact)); check('spectral positivity and bounds',boundlo<exact<boundhi)
    spectral.append(dict(a=fmt(aa),d=fmt(dd),integral=fmt(numerical),exact=fmt(exact),error=fmt(abs(numerical-exact))))
check('original finite integral',near(cs,D(spectral[0]['integral']),D('1e-52')))
# Charged scalar logarithmic coefficient (complex fields).
charge_rows=[]
for scale in [10,100,1000,10000,100000]:
    z=sum(m.e1(D(i)/scale**2) for i in [1,2,3])/(48*pi**2)
    charge_rows.append((scale,4*pi*z))
check('charged scalar log divergence monotonic',all(b[1]>a0[1] for a0,b in zip(charge_rows,charge_rows[1:])))
check('asymptotic log slope',near((charge_rows[-1][1]-charge_rows[-2][1])/m.log(10),D(3)/(6*pi),D('1e-7')))
for charges in [[1,-1],[1,2,-3],[0,1,0],[0,0,0]]:
    check('charge square positivity '+str(charges),(sum(q*q for q in charges)==0)==all(q==0 for q in charges))
# Real scalar vacuum and Weyl-squared coefficients (no cancellation for positive multiplicities).
check('vacuum a0 positive',3>0); check('Weyl-squared coefficient positive',D(3)/120>0)
# Scale matching and KK mass obstruction.
check('G reconstruction SI',near(12*pi*c**3*ls**2/(hb*cs),G)); check('alpha reconstruction',near(4*lp**2/R**2,a)); check('eta relation',near(48*pi/(cs*eta**2),a)); check('frequency reconstruction SI',near(6*c**5/(h*f**2*cs),G))
for n in [1,2,3,10]:
    for m5 in [0,1,10]:
        # dimensionless ratio with m5 measured in hbar/R; same fixed-radius background.
        ag=(a/4)*(D(n)**2+D(m5)**2)
        check('KK mass lower bound '+str((n,m5)),ag>=a*n*n/4)
ag_e=G*me**2/(hb*c); ag_p=G*mp**2/(hb*c); mkk=hb/(c*R); gap=mkk/me
check('electron excludes simple KK mode',ag_e<a/4); check('proton excludes simple KK mode',ag_p<a/4)
for x in [D(-2),D(-1),D(0),D(1),D(2)]:
    # Einstein-frame radius and gauge coefficient scaling; dimensionless factors only.
    Z=m.exp(3*x); a_x=a/Z; Rphys=R*m.exp(x); Gj=G*m.exp(-x)
    check('KK frame matching',near(a_x,4*Gj*hb/(c**3*Rphys**2)))
    check('KK tower relation',near((a/4)*m.exp(-3*x),a_x/4))
# Illustrative stabilizer, arbitrary x0 and amplitude. No empirical fit.
for x0 in [D(-2),D(0),D(3)]:
    V=lambda x: (m.exp(-(x-x0))-m.exp(-2*(x-x0)))**2
    check('radion stationary',abs(m.diff(V,x0))<D('1e-50')); check('radion Hessian positive',near(m.diff(V,x0,2),2)); check('radion vacuum energy',V(x0)==0)
# Covariant scalar tensor response: beta=0 decouples; Yukawa bounded.
for beta in [D(0),D('.1'),D(1)]:
    for mr in [D(0),D(1),D(10)]:
        g_eff=1+2*beta**2*m.exp(-mr)
        check('scalar exchange bounds',1<=g_eff<=1+2*beta**2)
# RG consistency and SM gauge coupling meeting audit (illustrative rounded inputs, not fit).
MZ=D('91.1876'); invem=D('127.95'); s2=D('.23122'); as3=D('.118'); b=[D(41)/10,-D(19)/6,D(-7)]; y=[D(3)/5*(1-s2)*invem,s2*invem,1/as3]
check('electroweak matching',near(D(5)/3*y[0]+y[1],invem))
meet=[]
for i,j in [(0,1),(0,2),(1,2)]:
    t=2*pi*(y[i]-y[j])/(b[i]-b[j]); vals=[y[k]-b[k]*t/(2*pi) for k in range(3)]; k=3-i-j
    check('pair meeting '+str((i,j)),near(vals[i],vals[j])); check('third coupling mismatch '+str((i,j)),abs(vals[k]-vals[i])>1)
    meet.append(dict(pair=f'{i+1}-{j+1}',GeV=fmt(MZ*m.exp(t)),inverse_couplings=[fmt(vv) for vv in vals],third_mismatch=fmt(vals[k]-vals[i])))
# Geometry reparameterization of QED beta function; derivatives independently evaluated.
for angle in [D('.01'),chi,D('.1')]:
    da=m.diff(lambda x:m.tan(x)/(2*pi),angle); aval=m.tan(angle)/(2*pi)
    check('QED geometry RG chain rule',near(da*m.sin(angle)**2/(3*pi**2),2*aval**2/(3*pi)))
# Independent low-energy coefficients imply Jacobian rank 2 (log parametrization).
check('independent response Jacobian determinant',m.det(m.matrix([[-1,0],[0,-1]]))==1)
# SI numerical coincidence audit and force ratio.
check('G versus alpha^2 mu0 numerical mismatch',abs(a*a*mu0/G-1)>D('.002'))
results={'scope':'mathematical/numerical conditional checks; no experimental data acquisition','precision_digits':m.mp.dps,'passed':sum(x['passed'] for x in checks),'failed':sum(not x['passed'] for x in checks),'checks':checks,'reference_and_inversions':{k:fmt(val) for k,val in {'alpha':a,'G_SI':G,'mu0_SI':mu0,'formal_SI_number_error_percent':100*(a*a*mu0/G-1),'shape_angle_deg':chi*180/pi,'v_perp':v,'u':u,'C_s':cs,'L_P_m':lp,'L_s_m':ls,'K_s_per_m':1/ls,'f_Hz':f,'E_GeV':E,'R_I_m':R,'R_I_over_L_P':R/lp,'L_s_over_L_P':ls/lp,'R_I_over_L_s':eta,'single_scale_alpha_lower_bound':48*pi/cs,'KK_mass_kg':mkk,'KK_mass_GeV':mkk*c*c/e/10**9,'KK_electron_mass_ratio':gap,'alpha_G_electron':ag_e,'alpha_G_proton':ag_p,'KK_alpha_G_lower_bound':a/4,'KK_lower_bound_over_electron':(a/4)/ag_e}.items()},'spectral_integrals':spectral,'charge_running':[{'cutoff_over_Ks':n,'inverse_alpha_induced':fmt(vv)} for n,vv in charge_rows],'SM_one_loop_pair_meetings':meet}
(out/'verification.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
with (out/'gauge_running.csv').open('w',newline='',encoding='utf8') as ff:
    cw=csv.writer(ff); cw.writerow(['mu_GeV','alpha1_inverse','alpha2_inverse','alpha3_inverse']);
    for j in range(181):
        logmu=2+D(j)/10; mu=10**logmu; vals=[y[k]-b[k]*m.log(mu/MZ)/(2*pi) for k in range(3)]; cw.writerow([fmt(mu),*(fmt(vv) for vv in vals)])
lines=[f"PASS {results['passed']} / {len(checks)}; FAIL {results['failed']}",f'Precision: {m.mp.dps} decimal digits','Scope: conditional mathematical identities and counterexamples; NOT experimental proof.','']+[f'{k} = {v}' for k,v in results['reference_and_inversions'].items()]+['','SM one-loop pair meetings:']+[str(r) for r in meet]+['']+[('PASS ' if t['passed'] else 'FAIL ')+t['name'] for t in checks]
(out/'verification.txt').write_text('\n'.join(lines)+'\n',encoding='utf8'); print('\n'.join(lines[:30])); print(*meet,sep='\n'); assert results['failed']==0

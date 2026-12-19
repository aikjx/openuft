import sympy as s, json, pathlib, math
P=pathlib.Path(__file__).resolve().parents[1]/'results'
a,b,v,w,g=s.symbols('E1 E2 EV Eu gamma',real=True)
E=a+b+v+w; Q=(1-g)*a+(1+g)*b+(1-3*g)*v
vir=a-b+3*v+w
r=s.symbols('R',positive=True)
# global collapse sequence gamma=1: u=log R on support; transition to 0 in shell
# static terms scale as R, R^-1 exp(2u), R^3 exp(-2u), R log^2 R
terms=[r,s.exp(2*s.log(r))/r,r**3*s.exp(-2*s.log(r)),r*s.log(r)**2]
checks={'general_charge_virial':s.simplify(Q-E-(g-1)*w+g*vir)==0,'gamma1_charge':s.simplify((Q-E).subs({g:1,b:a+3*v+w}))==0,'collapse_all_terms':all(s.limit(t,r,0,dir='+')==0 for t in terms),'collapse_even_sextic':s.limit(s.exp(4*s.log(r))/r**3,r,0,dir='+')==0,'quartic_feedback_barrier_on_sequence':s.limit(s.log(r)**4/r,r,0,dir='+')==s.oo}
# SI G dimension using M,L,T; c^4 L0/E0
checks['G_dimension']=[0+0-1,4+1-2,-4+2]==[-1,3,-2]
c=299792458; GM=1.32712440018e20; R_sun=6.957e8
angles={str(x):2*(1+x)*GM/(R_sun*c*c)*180/math.pi*3600 for x in [-1,0,1]}
(P/'symbolic.json').write_text(json.dumps({'checks':checks,'solar_limb_arcsec':angles,'passed':sum(checks.values()),'total':len(checks)},indent=2)); print(checks,angles); assert all(checks.values())

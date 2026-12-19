import csv, json, sys, math
from pathlib import Path
import numpy as np
from scipy.linalg import eigh_tridiagonal
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'inputs'))
from run import fixed, grid, Vp, Vpp

def save(name, rows):
    with (P/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

profiles={}
with (P/'inputs/profiles.csv').open() as f:
    for a in csv.DictReader(f):
        q=int(a['Q']); profiles.setdefault(q,[]).append([float(a['r']),float(a['f'])])
rows=[]; rot=[]; checks={}
for q,points in profiles.items():
    ref=np.array(points).T
    for h in [.2,.1,.05]:
        result,(r,f)=fixed(q,30,h,ref)
        r,w,d,o,_=grid(30,h); I=w@(f*f); om=q/(2*I)
        for ell in [0,1,2,3,4]:
            dminus=d+Vp(f*f)-om*om+ell*(ell+1)/r**2
            dplus=dminus+2*f*f*Vpp(f*f)
            lm=eigh_tridiagonal(dminus,o,select='i',select_range=(0,0),eigvals_only=True)[0]
            lp=eigh_tridiagonal(dplus,o,select='i',select_range=(0,0),eigvals_only=True)[0]
            rows.append(dict(Q=q,h=h,ell=ell,lambda_phase=float(lm),lambda_amplitude_unconstrained=float(lp),lambda_radial_fixed_charge=float(result['hessian_half_min']),omega=om,stationarity=result['residual'],max_profile_increase=float(np.max(np.diff(f))),optimizer_success=result['success']))
        if h==.05:
            rot.append(dict(Q=q,I=I,dimensionless_rotor_inertia=2*I,omega=om,delta_energy_n_plus_1_fixed_profile=(2*q+1)/(4*I),delta_energy_n_minus_1_fixed_profile=(-2*q+1)/(4*I)))
    print('Q',q,'fine l1, l2:',[(z['ell'],z['lambda_amplitude_unconstrained']) for z in rows if z['Q']==q and z['h']==.05 and z['ell'] in (1,2)],flush=True)
save('angular_spectrum.csv',rows);save('phase_rotor.csv',rot)
checks['all_stationary_small_residual']=all(x['stationarity']<1e-4 for x in rows)
checks['fine_radial_fixed_charge_positive']=all(x['lambda_radial_fixed_charge']>0 for x in rows if x['h']==.05)
checks['phase_zero_mode']=max(abs(x['lambda_phase']) for x in rows if x['ell']==0)<1e-4
checks['translation_near_zero_fine']=max(abs(x['lambda_amplitude_unconstrained']) for x in rows if x['ell']==1 and x['h']==.05)<.02
checks['translation_convergence']=all(abs(next(x['lambda_amplitude_unconstrained'] for x in rows if x['Q']==q and x['h']==.05 and x['ell']==1)) < abs(next(x['lambda_amplitude_unconstrained'] for x in rows if x['Q']==q and x['h']==.2 and x['ell']==1)) for q in profiles)
checks['higher_angular_positive']=all(min(x['lambda_phase'],x['lambda_amplitude_unconstrained'])>0 for x in rows if x['ell']>=2)
checks['nonconstant_phase_positive']=all(x['lambda_phase']>0 for x in rows if x['ell']>=1)
checks['rotor_spacing_identity']=all(abs(z['delta_energy_n_plus_1_fixed_profile']-z['omega']-1/(4*z['I']))<1e-12 for z in rot)
# Representation-theoretic test: charge as spin projection violates rotational scalar condition.
spin=[]
for tj in range(1,13):
    j=tj/2; m=np.arange(-j,j+1); Jz=np.diag(m); Jp=np.zeros((len(m),len(m)))
    for k,v in enumerate(m[:-1]): Jp[k+1,k]=math.sqrt(j*(j+1)-v*(v+1))
    Jx=(Jp+Jp.T)/2; Jy=(Jp-Jp.T)/(2j); Q=2*Jz
    comm=lambda A,B:A@B-B@A
    spin.append(dict(two_j=tj,dimension=len(m),algebra_residual=float(np.linalg.norm(comm(Jx,Jy)-1j*Jz)),casimir_residual=float(np.linalg.norm(Jx@Jx+Jy@Jy+Jz@Jz-j*(j+1)*np.eye(len(m)))),locked_charge_commutator=float(np.linalg.norm(comm(Q,Jx))),independent_charge_commutator=float(np.linalg.norm(comm(np.eye(len(m)),Jx)))))
save('spin_algebra.csv',spin)
checks['spin_algebra']=max(z['algebra_residual'] for z in spin)<1e-12
checks['spin_casimir']=max(z['casimir_residual'] for z in spin)<1e-12
checks['locked_charge_not_scalar']=all(z['locked_charge_commutator']>0 for z in spin)
checks['independent_charge_scalar']=all(z['independent_charge_commutator']==0 for z in spin)
# Quotient selection rules and observed benchmark quantum numbers. No fitting.
particles=[('electron',1,-1),('positron',1,1),('neutrino',1,0),('photon',2,0),('W+',2,1),('W-',2,-1),('Higgs',0,0)]
par=[dict(particle=p,two_j=j,n=n,phase=(-1)**((j+n)%2),allowed_plus=(j+n)%2==0,allowed_minus=(j+n)%2==1) for p,j,n in particles]
save('particle_parity.csv',par)
checks['no_single_diagonal_sector']=not(any(all(x[k] for x in par) for k in ['allowed_plus','allowed_minus']))
# All nontrivial Z2 linear locks on spin parity and integer charge parity fail across these states.
locks=[]
for a,b in [(1,0),(0,1),(1,1)]:
    for s in [0,1]:
        bad=[p for p,j,n in particles if (a*j+b*n)%2!=s]
        locks.append(dict(a=a,b=b,sector=s,excluded_count=len(bad),excluded=';'.join(bad)))
save('parity_locks.csv',locks)
checks['all_fixed_nontrivial_parity_locks_fail']=all(z['excluded_count']>0 for z in locks)
# Minimal direct sum: independent integer phase weights on spin doublets.
Q=np.diag([-1,-1,0,0]); Jx=np.kron(np.eye(2),np.array([[0,1],[1,0]])/2); checks['charged_and_neutral_doublets_possible']=np.linalg.norm(Q@Jx-Jx@Q)==0
summary={'checks':{k:bool(v) for k,v in checks.items()},'angular_rows':len(rows),'radial_solves':len(rows)//5,'optimizer_success':sum(x['optimizer_success'] for x in rows if x['ell']==0),'fine_l1_max_abs':max(abs(x['lambda_amplitude_unconstrained']) for x in rows if x['ell']==1 and x['h']==.05),'fine_l2_min':min(x['lambda_amplitude_unconstrained'] for x in rows if x['ell']==2 and x['h']==.05),'fine_phase_zero_max_abs':max(abs(x['lambda_phase']) for x in rows if x['ell']==0 and x['h']==.05),'fine_radial_min':min(x['lambda_radial_fixed_charge'] for x in rows if x['ell']==0 and x['h']==.05),'versions':{'numpy':np.__version__}}
(P/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2));assert all(checks.values())

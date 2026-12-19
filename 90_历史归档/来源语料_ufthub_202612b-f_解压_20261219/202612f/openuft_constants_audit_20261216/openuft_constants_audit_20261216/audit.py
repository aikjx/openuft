#!/usr/bin/env python3
"""Reproducible SI numeric audit; theory uses c=1 only, not hbar=G=1."""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
C = {'G':6.67430e-11, 'u_G':1.5e-15, 'alpha':7.2973525643e-3,
     'mu0':1.25663706127e-6, 'c':299792458, 'h':6.62607015e-34,
     'e_charge':1.602176634e-19, 'NA':6.02214076e23,
     'mp':1.67262192595e-27, 'me':9.1093837139e-31,
     'mp_me':1836.152673426, 'u_mp_me':3.2e-8}

def compute():
    g,u,a,mu,c,h,mp,me,r,ur=(C[k] for k in ('G','u_G','alpha','mu0','c','h','mp','me','mp_me','u_mp_me'))
    hb=h/(2*math.pi)
    pred=a*a*mu
    rows=[]
    for name, x, ref, status in [
        ('G=alpha^2 mu0 (SI numbers)',pred,g,'dimension mismatch; numerically rejected'),
        ('me/mp=alpha/(4pi)',a/(4*math.pi),1/r,'rejected'),
        ('me/mp=alpha^2 pi^2',a*a*math.pi**2,1/r,'rejected'),
        ('me/mp=c G sqrt(alpha)/pi (SI numbers)',c*g*math.sqrt(a)/math.pi,1/r,'dimension mismatch; numerically rejected'),
        ('me/mp=2 alpha/(Euler_e pi^2)',2*a/(math.e*math.pi**2),1/r,'rejected'),
        ('mp/me=6 pi^5',6*math.pi**5,r,'rejected'),
    ]:
        rows.append({'formula':name,'prediction':x,'reference':ref,'signed_relative_error_percent':100*(x/ref-1),'status':status})
    details={'G_residual_over_standard_uncertainty_approx':(pred-g)/u,
             'mass_ratio_residual_over_standard_uncertainty':(6*math.pi**5-r)/ur,
             'mass_ratio_required_relative_correction':r/(6*math.pi**5)-1,
             'claimed_NA_relative_difference':5e-7,
             'claimed_NA_difference_over_G_standard_uncertainty_if_true':5e-7*g/u,
             'G_numeric_ratio_to_alpha2_mu0_SI':g/pred,
             'G_numeric_ratio_to_alpha2_mu0_gram_m_s_A':(g/1000)/(pred*1000),
             'NA_numeric_per_mol':C['NA'],'NA_numeric_per_kmol':C['NA']*1000,
             'alphaG_electron':g*me**2/(hb*c),'alphaG_proton':g*mp**2/(hb*c),
             'proton_gravity_to_electrostatic_force':g*mp**2/(hb*c*a),
             'reduced_compton_e_m':hb/(me*c),'reduced_compton_p_m':hb/(mp*c),
             'gravity_length_e_m':g*me/c**2,'gravity_length_p_m':g*mp/c**2,
             'NA_formula_status':'blocked: image missing; no reconstructed expression'}
    return rows,details

if __name__=='__main__':
    rows,details=compute()
    with (ROOT/'formula_results.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    (ROOT/'results.json').write_text(json.dumps({'constants_SI':C,'results':rows,'derived':details},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(details,ensure_ascii=False,indent=2))

from decimal import Decimal as D, localcontext
import json, csv
from pathlib import Path
ROOT=Path(__file__).resolve().parent
with localcontext() as ctx:
    ctx.prec=60
    c=D('299792458')
    lower,upper=D('-3e-15'),D('7e-16')
    # Observational interval is for the speed ratio minus 1; physical assumption is that the candidate is a frequency-independent mode.
    lo,hi=(1+lower)**2,(1+upper)**2
    examples=[('shared_cone',D(1)),('split_slower_1e-12',(1-D('1e-12'))**2),('split_faster_1e-12',(1+D('1e-12'))**2),('small_split_1e-16',(1+D('1e-16'))**2),('lower_boundary',lo),('upper_boundary',hi),('negative_gradient',D('-1')),('zero_gradient',D(0))]
    rows=[]
    for name,q in examples:
        status='INCONSISTENT_WITH_POSITIVE_PROPAGATION' if q<=0 else ('COMPATIBLE_WITH_THIS_BOUND_ONLY' if lo<=q<=hi else 'EXCLUDED_UNDER_STATED_ASSUMPTIONS')
        rows.append({'candidate':name,'Kspace_over_Ktime':str(q),'delta_v_m_s':str(c*(q.sqrt()-1)) if q>=0 else 'undefined','status':status})
    assert lo-1==D('-5.999999999999991e-15')
    assert hi-1==D('1.40000000000000049e-15')
    assert rows[0]['status']=='COMPATIBLE_WITH_THIS_BOUND_ONLY'
    assert rows[1]['status']==rows[2]['status']=='EXCLUDED_UNDER_STATED_ASSUMPTIONS'
    assert rows[3]['status']==rows[4]['status']==rows[5]['status']=='COMPATIBLE_WITH_THIS_BOUND_ONLY'
    assert rows[6]['status']==rows[7]['status']=='INCONSISTENT_WITH_POSITIVE_PROPAGATION'
    # Counterexample: two observed modes exactly luminal do not constrain a third mode; diagonal K=I, H=diag(1,1,4).
    hidden=[D(1),D(1),D(4)]
    assert all(lo<=x<=hi for x in hidden[:2]) and hidden[2]>hi
    result={'source':'https://dcc-llo.ligo.org/LIGO-P1700308/public','assumptions':'frequency-independent observed gravity and EM modes, source-delay assumptions of published bound, flat local quadratic approximation, EM speed used as reference c','c_m_s':str(c),'delta_v_m_s':[str(c*lower),str(c*upper)],'gradient_time_ratio_minus_one':[str(lo-1),str(hi-1)],'candidate_count':len(rows),'hidden_mode_counterexample':{'K_diag':[1,1,1],'H_diag':[1,1,4],'speeds_over_c':[1,1,2]},'checks':'all assertions passed','not_a_fit':True,'raw_observations_reprocessed':False}
    (ROOT/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    with (ROOT/'candidates.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader();w.writerows(rows)
    print(json.dumps(result,indent=2))

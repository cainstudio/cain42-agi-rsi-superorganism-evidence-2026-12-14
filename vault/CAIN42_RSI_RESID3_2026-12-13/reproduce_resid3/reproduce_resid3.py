#!/usr/bin/env python3
"""RSI-RESID-3 standalone reproduction: H1 static-gap falsification + H2 soundness."""
import json, os, sys, statistics as st
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from cain.resid2.core import ComputeLedger, eval_alg_program
from cain.resid2.noise_residual import DEFAULT_BOUNDS, build_promoted_pools_ab, certify_residual_fit, make_noise_task, solve_noise_robust_unified
from cain.resid3.static_gap import run as run_h1
from cain.resid3.soundness import audit, make_balanced_parity_trap, make_feature_trap
AUDIT={'max_parity_ratio':2.738,'max_mod3_ratio':5.475,'max_feature_corr':0.80,'max_lag1_autocorr':0.70,'max_abs_t':4.064,'max_matched_pair_delta':3.45}
def h1():
    rows=[]
    for s in range(6001,6017):
        for c in ('STATIC_NOISE','STATIC_EXACT','V3_INSTEP'):
            rows.append(run_h1(s,c))
    out={}
    for c in ('STATIC_NOISE','STATIC_EXACT','V3_INSTEP'):
        rs=[x for x in rows if x['controller']==c]
        out[c]={'solve':st.mean(x['solve_rate'] for x in rs),'ops':st.mean(x['mean_ops'] for x in rs),'eff':st.mean(x['efficiency'] for x in rs)}
    return out
def h2():
    det=0; cert=0; n=0; clean=0; fr=0
    for s in range(7001,7021):
        for maker in (make_balanced_parity_trap,make_feature_trap):
            t=maker(s); xs=[x for x,_ in t['visible']]; ys=[y for _,y in t['visible']]
            preds=[t['candidate'](x) for x in xs]
            a=audit(xs,ys,preds,audit=AUDIT)
            c=certify_residual_fit(ys,preds,4,DEFAULT_BOUNDS,0,ComputeLedger()) is not None
            n+=1; det+=int(not a['accept']); cert+=int(not c)
    pool,_=build_promoted_pools_ab(321)
    for fam in ('NOISY_MULT_UNIF','NOISY_MULT_GAUSS','SPARSE_OUTLIER_MULT','UNSEEN_COEFF_NOISY','UNSEEN_COEFF_EXACT'):
        for s in range(7101,7201):
            t,_=make_noise_task(fam,s); view=t.strip_hidden(); lg=ComputeLedger()
            r=solve_noise_robust_unified(view,pool,DEFAULT_BOUNDS,lg)
            if r is None: continue
            prog,_=r; xs=[x for x,_ in view.visible]; ys=[y for _,y in view.visible]
            preds=[eval_alg_program(prog,x) for x in xs]
            if not all(eval_alg_program(prog,x)==y for x,y in t.hidden_eval): continue
            a=audit(xs,ys,preds,audit=AUDIT); clean+=1; fr+=int(not a['accept'])
    return {'traps':n,'detected':det,'detection_rate':det/n,'cert_detected':cert,
            'clean':clean,'false_rejections':fr,'false_rejection_rate':fr/clean}
if __name__=='__main__':
    print(json.dumps({'H1':h1(),'H2':h2()},indent=1))

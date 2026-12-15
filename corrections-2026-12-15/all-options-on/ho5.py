"""EXPLORATORY, POST HOC (2026-12-15). Missing control for RSI-HO-5 and RSI-HO-4:
what does the hand-written engine score with every catalogue lever switched on and NO meta-search?
Uses the prereg-hash-matching public code, the published seeds, and the original task RNG strings.
Usage: python3 ho5.py <code tree> <work dir>"""
import sys,types,json,glob,random,statistics as st
T,A=sys.argv[1:3]; sys.path.insert(0,T)
def absent(*a,**k): raise RuntimeError('unpublished helper called')
m=types.ModuleType('s'); m.paired_stats=absent; m.run_instrumented_static=absent
sys.modules['cain.hda2_rsi.phase1_2_forensics']=m
import cain.meta_evo_v5.phase_rsi_ho5_confirmatory as H
from cain.meta_evo_v4.empty_lib_engine_v4 import M_EL_FULL,EL_LEVER_CATALOG
R=json.load(open(glob.glob(A+'/src/*v5-sup*/CAIN42_SUPER*/RSI_HO5_RESULTS.json')[0]))
P=json.load(open(glob.glob(A+'/src/*v5-sup*/CAIN42_SUPER*/RSI_HO5_PREREG*.json')[0]))
pub={(r['arm'],r['seed']):r for r in R['raw_rows']}; seeds=P['seeds']
strip=lambda r:{k:v for k,v in r.items() if k!='wall_seconds'}
same=0;tot=0
for arm in ('LEVEL4_EVOLVED_Q_LODO','LEVEL3_STATIC_Q1','COMPUTE_MATCHED_UNIVERSAL_NONREC'):
    for s in seeds[:6]:
        r=H.run_ho5_arm_seed((arm,s,P['frozen_level4_q_lodo'],P['frozen_level5_q_l5'])); tot+=1; same+=strip(r)==strip(pub[arm,s])
print('published rows reproduced exactly:',same,'/',tot,flush=True)
def full(seed):
    ev=H.IndependentBlindedEvaluatorV4(); bid=ev.blind_arm_id('ALL_ON'); ops=sol=n=fp=0
    for dom in H.UNSEEN_8_DOMAINS:
        for sp in H.list_domain_specs_v5(dom):
            t=H.build_task_v5(dom,sp,seed+980000,'ho5_final_8unseen')
            r=H.attempt_empty_library_discovery_v4(t,dict(M_EL_FULL),850,random.Random(f"ho5|fe|{seed}|{dom}|{sp['id']}"),evaluator=ev,blind_id=bid)
            ops+=r['total_ops']; fp+=r['false_positives']; n+=1; sol+=bool(r['solved'])
    return dict(seed=seed,solve=sol/n,ops=ops,fp=fp)
rows=[full(s) for s in seeds]
out=dict(note='EXPLORATORY, POST HOC; not preregistered',reproduced=[same,tot],n_levers=len(EL_LEVER_CATALOG),rows=rows,contrasts={})
g=random.Random(7)
print('ALL_LEVERS_ON solve',round(st.fmean(r['solve'] for r in rows),4),'ops',round(st.fmean(r['ops'] for r in rows)),'fp',sum(r['fp'] for r in rows))
for arm in ('LEVEL4_EVOLVED_Q_LODO','LEVEL3_STATIC_Q1','COMPUTE_MATCHED_UNIVERSAL_NONREC'):
    d=[pub[arm,r['seed']]['unseen_8dom_solve']-r['solve'] for r in rows]; bs=sorted(st.fmean(g.choices(d,k=len(d))) for _ in range(10000))
    c=dict(diff=round(st.fmean(d),4),ci95=[round(bs[250],4),round(bs[9749],4)],ops_ratio=round(sum(pub[arm,r['seed']]['full_ops'] for r in rows)/sum(r['ops'] for r in rows),3)); out['contrasts'][arm+' - ALL_LEVERS_ON']=c; print(arm,'- ALL_ON',c)
json.dump(out,open(A+'/results/ho5.json','w'),indent=1)

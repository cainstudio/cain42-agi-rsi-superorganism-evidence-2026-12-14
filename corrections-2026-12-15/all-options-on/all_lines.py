"""EXPLORATORY, POST HOC (2026-12-15). Adds one missing control to seven published studies:
every hand-written catalogue lever ON from the start, no meta-search. Same public code, seeds and tasks.
Each study is accepted only if sampled published rows reproduce exactly first.
Usage: python3 all_lines.py <code tree> <work dir>"""
import sys,types,json,glob,random,hashlib,importlib,statistics as st,traceback
T,A=sys.argv[1:3]; sys.path.insert(0,T); S=A+'/src/'
def absent(*a,**k): raise RuntimeError('unpublished helper called')
m=types.ModuleType('s'); m.paired_stats=absent; m.run_instrumented_static=absent
sys.modules['cain.hda2_rsi.phase1_2_forensics']=m
imp=importlib.import_module
def load(p):
    f=glob.glob(S+p); assert len(f)==1,f
    return [json.loads(l) for l in open(f[0])] if f[0].endswith('l') else json.load(open(f[0]))['raw_rows']
def allon(d): return {k:True for k in d}
def so_on(MD): return MD.apply_levers(MD.M0_WEAK,list(MD.LEVER_CATALOG))
WEAK={}
def fresh(MD): MD.M0_WEAK=json.loads(WEAK.setdefault('so',json.dumps(MD.M0_WEAK)))  # undo an earlier study's patch
# name, module, runner, args builder, raw file, metric, ops key, main arm, comparison arms, patch, seedless arm used as carrier
def mk_ho4():
    H=imp('cain.meta_evo_v4.phase_rsi_ho4_confirmatory'); P=json.load(open(glob.glob(S+'*v4-comp*/CAIN42*/RSI_HO4_PREREG*.json')[0])); q=next(v for k,v in P.items() if 'q_star' in k and isinstance(v,dict))
    return H,lambda a,s:H.run_ho4_arm_seed((a,s,q)),lambda:setattr(H,'M0_EL_WEAK',allon(H.M0_EL_WEAK)),'LEVEL2_STATIC_Q0'
def mk_elc4():
    H=imp('cain.meta_evo_v4.phase_rsi_elc4_confirmatory'); return H,lambda a,s:H.run_elc4_arm_seed((a,s)),lambda:setattr(H,'M0_EL_WEAK',allon(H.M0_EL_WEAK)),'STATIC_EL_M0'
def mk_so2():
    H=imp('cain.meta_evo_v3.phase4_rsi_so2'); MD=H.MD; fresh(MD); return H,lambda a,s:H.run_so2_arm_for_seed((a,s)),lambda:setattr(MD,'M0_WEAK',so_on(MD)),'FROZEN_META_NO_UPDATES'
def mk_so3():
    H=imp('cain.meta_evo_v3.phase4b_rsi_so3'); MD=H.MD; fresh(MD); return H,lambda a,s:H.run_so3_arm_seed((a,s)),lambda:setattr(MD,'M0_WEAK',so_on(MD)),'ALL_ON_NO_META'
def mk_v(mod,fn,eng,weak):
    def f():
        H=imp(mod); E=getattr(H,eng)
        def patch(): setattr(E,weak,allon(getattr(E,weak))); H.N_GENS=0
        return H,lambda a,s:getattr(H,fn)((a,s,0)),patch,None
    return f
ST=[('RSI-SO-2',mk_so2,'cain42-meta*/CAIN42*/RSI_SO2_RESULTS.json','final_all_solve_rate','full_ops','FULL_RECURSIVE_META_V3',['FIRST_ORDER_STATIC_V3','HUMAN_DESIGNED_META']),
('RSI-SO-3',mk_so3,'cain42-meta*/CAIN42*/RSI_SO3_RESULTS.json','final_all_solve_rate','full_ops','LEVEL3_META_EVOLVER_Q1',['LEVEL2_STATIC_Q0']),
('RSI-ELC-4',mk_elc4,'*v4-comp*/CAIN42_SUPERORGANISM_V4_2026-12-12/RSI_ELC4_RESULTS.json','final_unseen_5dom_empty_lib_solve','full_ops','COMPOUNDING_EL_V4',['COMPUTE_MATCHED_NONREC_EL']),
('RSI-HO-4',mk_ho4,'*v4-comp*/CAIN42_SUPERORGANISM_V4_2026-12-12/RSI_HO4_RESULTS.json','unseen_5dom_solve','full_ops','LEVEL4_EVOLVED_Q_STAR',['LEVEL3_STATIC_Q1']),
('RSI-HO-8/V7',mk_v('cain.meta_evo_v7.phase_rsi_ho8_confirmatory','_run_one','ME','M0_V7_WEAK'),'*ho8-v7*/CAIN42*/RSI_HO8_RAW_RESULTS.jsonl','solve_rate','total_ops','V7_E_CONSOLIDATED_V7',['UNIVERSAL_MM_CM_NONREC']),
('RSI-HO-9/V8',mk_v('cain.meta_evo_v8.phase_rsi_ho9_all_confirmatory','_run_ho9_one','C8','M0_V8_WEAK'),'*ho9-v8*/CAIN42*/RSI_HO9_RAW_RESULTS.jsonl','solve_rate','total_ops','V8_CONSOLIDATED_COMPOSER',['UNIVERSAL_CM_15L']),
('RSI-HO-10/V9',mk_v('cain.meta_evo_v9.phase_rsi_ho10_all_confirmatory','_run_ho10_one','C9','M0_V9_WEAK'),'*ho10-v9*/CAIN42*/RSI_HO10_RAW_RESULTS.jsonl','ood_solve','total_ops','V9_AUTONOMOUS_SCIENTIFIC_EVOLVER',['COMPUTE_MATCHED_NONREC_AST'])]
skip={'wall_seconds','wall_sec'}; strip=lambda r:json.loads(json.dumps({k:v for k,v in r.items() if k not in skip}))
out={}
for name,mk,p,met,ops,main,others in ST:
    try:
        R=load(p); pub={(r['arm'],r['seed']):r for r in R}; seeds=sorted({r['seed'] for r in R})
        H,run,patch,carrier=mk(); chk=[(main,s) for s in seeds[:3]]
        new=[(strip(run(a,s)),strip(pub[a,s])) for a,s in chk]; same=sum(all(k in n and n[k]==v for k,v in q.items()) for n,q in new)  # every published field must match
        extra=sorted(set(new[0][0])-set(new[0][1]))
        patch(); rows=[run(carrier or main,s) for s in seeds]
        g=random.Random(7); c={}
        for a in [main]+others:
            d=[pub[a,r['seed']][met]-r[met] for r in rows]; bs=sorted(st.fmean(g.choices(d,k=len(d))) for _ in range(10000))
            c[a]=dict(mean=round(st.fmean(pub[a,s][met] for s in seeds),4),minus_all_on=round(st.fmean(d),4),ci95=[round(bs[250],4),round(bs[9749],4)],ops_ratio=round(sum(pub[a,s][ops] for s in seeds)/sum(r[ops] for r in rows),3))
        out[name]=dict(reproduced=f'{same}/3',fields_absent_from_published_rows=extra,n_seeds=len(seeds),metric=met,all_on_mean=round(st.fmean(r[met] for r in rows),4),all_on_ops=round(st.fmean(r[ops] for r in rows)),contrasts=c,all_on_rows=[strip(r) for r in rows])
        print('##',name,'reproduced',same,'/3 | ALL_ON',out[name]['all_on_mean'],'ops',out[name]['all_on_ops']); [print('    ',a,v) for a,v in c.items()]
        if 'ood_fp_rate' in rows[0]: print('     fp_rate ALL_ON',st.fmean(r['ood_fp_rate'] for r in rows),'net',st.fmean(r['net_utility'] for r in rows))
        else: print('     fp ALL_ON',sum(r.get('false_positives',0) for r in rows))
    except Exception as e: out[name]={'error':repr(e)}; print('##',name,'ERROR',traceback.format_exc()[-500:])
    sys.stdout.flush()
    json.dump(out,open(A+'/results/all_lines.json','w'),indent=1)

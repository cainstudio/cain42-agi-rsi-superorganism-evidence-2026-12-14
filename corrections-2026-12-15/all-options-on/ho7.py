"""EXPLORATORY, POST HOC (2026-12-15). Same missing control for RSI-HO-7 (V6). Usage: python3 ho7.py <code tree> <work dir>"""
import sys; A=sys.argv[2]
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'all_lines.py')).read().split('# name, module')[0])
H=imp('cain.meta_evo_v6.phase_rsi_ho7_confirmatory'); R=load('*ho7*/CAIN42*/RSI_HO7_RESULTS.json'); pub={(r['arm'],r['seed']):r for r in R}; seeds=sorted({r['seed'] for r in R}); arms=sorted({r['arm'] for r in R})
strip=lambda r:json.loads(json.dumps({k:v for k,v in r.items() if k!='wall_seconds'}))
same=sum(strip(H.run_ho7_arm_seed((a,s)))==strip(pub[a,s]) for a in arms[:3] for s in seeds[:2])
H.M0_EL_WEAK=allon(H.M0_EL_WEAK); H.run_v6_meta_step=lambda *a,**k:dict(meta_ops=0,false_positives=0,adopted=None)
c=next(a for a in arms if 'COMPUTE' not in a); rows=[H.run_ho7_arm_seed((c,s)) for s in seeds]; m='unseen_9dom_solve'; g=random.Random(7)
out=dict(reproduced=f'{same}/6',all_on_mean=round(st.fmean(r[m] for r in rows),4),all_on_ops=round(st.fmean(r['full_ops'] for r in rows)),fp=sum(r['false_positives'] for r in rows),contrasts={})
for a in arms:
    d=[pub[a,r['seed']][m]-r[m] for r in rows]; bs=sorted(st.fmean(g.choices(d,k=len(d))) for _ in range(10000))
    out['contrasts'][a]=dict(mean=round(st.fmean(pub[a,s][m] for s in seeds),4),minus_all_on=round(st.fmean(d),4),ci95=[round(bs[250],4),round(bs[9749],4)],ops_ratio=round(sum(pub[a,s]['full_ops'] for s in seeds)/sum(r['full_ops'] for r in rows),3))
json.dump(out,open(A+'/results/ho7.json','w'),indent=1); print(json.dumps(out,indent=0))

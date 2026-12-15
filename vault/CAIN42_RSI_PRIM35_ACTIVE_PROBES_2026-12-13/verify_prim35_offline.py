#!/usr/bin/env python3
import argparse, hashlib, json, math, pathlib, shutil, sys, tempfile
HERE=pathlib.Path(__file__).resolve().parent
STATUS='AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED'
def agg(rows):
    out={}
    for arm,ms in rows.items():
        n=sum(m['n'] for m in ms)
        out[arm]={'n':n,'solve_rate':sum(m['solve_rate']*m['n'] for m in ms)/n,
                  'false_positives':sum(m['false_positives'] for m in ms),
                  'false_alarm_rate':sum(m['false_alarm_rate'] for m in ms)/len(ms),
                  'ops_per_task':sum(m['ops_per_task'] for m in ms)/len(ms),
                  'queries':sum(m.get('queries',0) for m in ms),
                  'ambiguous':sum(m.get('ambiguous',0) for m in ms),
                  'witnessed':sum(m.get('witnessed',0) for m in ms),
                  'resolved':sum(m.get('resolved',0) for m in ms)}
    return out
def sign(w,l):
    n=w+l
    if n==0: return 1.0
    return min(1.0,2.0*sum(math.comb(n,i) for i in range(min(w,l)+1))/2**n)
def check(study,errors):
    pre=json.loads((study/'PRIM35_PREREGISTRATION.json').read_text())
    payload=dict(pre); stored=payload.pop('prereg_payload_sha256',None)
    calc=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if stored!=calc: errors.append({'issue':'prereg payload hash mismatch'})
    ok_pre=stored==calc
    repo=HERE.parent; ok_src=True
    for p,h in pre.get('code_hashes',{}).items():
        fp=repo/p
        if fp.exists() and hashlib.sha256(fp.read_bytes()).hexdigest()!=h:
            ok_src=False; errors.append({'issue':f'source hash mismatch {p}'})
    r=json.loads((study/'PRIM35_RESULTS.json').read_text())
    rows=json.loads((study/'PRIM35_ROWS.json').read_text())
    if r.get('external_replications')!=0: errors.append({'issue':'external_replications must be 0'})
    if r.get('status_line')!=STATUS: errors.append({'issue':'status line changed'})
    for fam in ('hold','s5'):
        rec=agg(rows[fam]); stored_a=r['aggregates'][fam]
        for arm in stored_a:
            for k in ('solve_rate','false_positives','false_alarm_rate','ops_per_task','queries','ambiguous','witnessed','resolved'):
                if abs(rec[arm][k]-stored_a[arm][k])>1e-9:
                    errors.append({'issue':f'aggregate mismatch {fam}.{arm}.{k}','recomputed':rec[arm][k],'stored':stored_a[arm][k]})
    # paired solve/FP hold
    for key,metric in (('hold_solve_ACTIVE_vs_AW','solve_rate'),('s5_solve_ACTIVE_vs_AW','solve_rate')):
        fam='hold' if key.startswith('hold') else 's5'
        a,b=rows[fam]['ACTIVE'],rows[fam]['AW']; w=l=t=0
        for x,y in zip(a,b):
            if x[metric]>y[metric]: w+=1
            elif x[metric]<y[metric]: l+=1
            else: t+=1
        s=r['paired'][key]
        if (w,l,t)!=(s['wins'],s['losses'],s['ties']): errors.append({'issue':f'paired mismatch {key}'})
    # gates
    h=r['aggregates']['hold']; s5=r['aggregates']['s5']
    h1=h['ACTIVE']['false_positives']<=0.20*max(1,h['AW']['false_positives'])
    h2=h['ACTIVE']['solve_rate']>=h['AW']['solve_rate']-0.01 and h['ACTIVE']['false_alarm_rate']<=h['AW']['false_alarm_rate']+0.02
    h3=h['ACTIVE']['witnessed']>0 and h['ACTIVE']['resolved']>=0.80*h['ACTIVE']['witnessed']
    h4=(h['ACTIVE']['false_positives']<h['PASSIVE']['false_positives']) or (h['ACTIVE']['false_positives']==0 and h['PASSIVE']['false_positives']==0 and h['ACTIVE']['resolved']>=h['PASSIVE']['resolved'])
    h5=s5['ACTIVE']['solve_rate']>=s5['AW']['solve_rate']-0.01 and s5['ACTIVE']['false_alarm_rate']<=s5['AW']['false_alarm_rate']+0.02
    rec={'H1_fp_reduction':h1,'H2_solve_fa_preserved':h2,'H3_resolution_rate':h3,'H4_beats_random_probe':h4,'H5_s5_preserved':h5}
    if rec!=r['decision']['gates']: errors.append({'issue':'gate decision mismatch','recomputed':rec,'stored':r['decision']['gates']})
    checks={'prereg_payload_hash':ok_pre,'source_hashes':ok_src,
            'aggregates_recomputed':not any('aggregate' in e['issue'] for e in errors),
            'paired_recomputed':not any('paired' in e['issue'] for e in errors),
            'gates_recomputed':not any('gate decision' in e['issue'] for e in errors),
            'external_replications_zero':r.get('external_replications')==0,
            'status_line':r.get('status_line')==STATUS}
    return {'schema':'cain42.rsi_prim35.offline_verify.v1','checks':checks,'errors':errors,'n_errors':len(errors),'verified':all(checks.values()) and not errors}
def tamper(study):
    tmp=pathlib.Path(tempfile.mkdtemp(prefix='prim35tamper_')); cases=[]
    names=('PRIM35_PREREGISTRATION.json','PRIM35_RESULTS.json','PRIM35_ROWS.json')
    try:
        for n in names: shutil.copy(study/n,tmp/n)
        p=tmp/'PRIM35_PREREGISTRATION.json'; d=json.loads(p.read_text()); d['hypotheses']['H1_fp_reduction']+=' '; p.write_text(json.dumps(d)); cases.append(('T1_prereg_edit',check(tmp,[])['verified'])); shutil.copy(study/'PRIM35_PREREGISTRATION.json',p)
        p=tmp/'PRIM35_RESULTS.json'; d=json.loads(p.read_text()); d['aggregates']['hold']['ACTIVE']['false_positives']+=1; p.write_text(json.dumps(d)); cases.append(('T2_aggregate_edit',check(tmp,[])['verified'])); shutil.copy(study/'PRIM35_RESULTS.json',p)
        p=tmp/'PRIM35_ROWS.json'; d=json.loads(p.read_text()); d['hold']['ACTIVE'][0]['queries']+=1; p.write_text(json.dumps(d)); cases.append(('T3_query_edit',check(tmp,[])['verified'])); shutil.copy(study/'PRIM35_ROWS.json',p)
        p=tmp/'PRIM35_RESULTS.json'; d=json.loads(p.read_text()); d['external_replications']=1; p.write_text(json.dumps(d)); cases.append(('T4_forged_replication',check(tmp,[])['verified']))
    finally: shutil.rmtree(tmp,ignore_errors=True)
    out=[{'id':n,'caught':not v} for n,v in cases]
    return {'schema':'cain42.rsi_prim35.tamper_tests.v1','total':len(out),'caught':sum(c['caught'] for c in out),'all_caught':all(c['caught'] for c in out),'cases':out}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--study-dir',default=str(HERE)); ap.add_argument('--tamper-test',action='store_true'); a=ap.parse_args()
    study=pathlib.Path(a.study_dir); out=check(study,[])
    print(json.dumps(out,indent=1))
    if a.tamper_test:
        t=tamper(study); (study/'TAMPER_TEST_RESULTS.json').write_text(json.dumps(t,indent=1)+'\n'); print(json.dumps(t,indent=1))
    if not out['verified']: sys.exit(1)
    print('PRIM35 VERIFIED')
if __name__=='__main__': main()

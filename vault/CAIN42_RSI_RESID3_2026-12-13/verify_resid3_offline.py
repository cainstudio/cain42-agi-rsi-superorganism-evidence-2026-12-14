#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-RESID-3 (H1 falsification + H2 soundness)."""
from __future__ import annotations
import argparse, hashlib, json, math, pathlib, shutil, sys, tempfile
HERE=pathlib.Path(__file__).resolve().parent
STATUS='AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED'
def wilson(k,n,z=1.959963984540054):
    if n==0: return [0.0,1.0]
    p=k/n; d=1+z*z/n; c=p+z*z/(2*n); h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return [max(0.0,(c-h)/d),min(1.0,(c+h)/d)]
def verify(study):
    err=[]
    pre=json.loads((study/'RESID3_PREREGISTRATION.json').read_text())
    payload=dict(pre); stored=payload.pop('prereg_payload_sha256',None)
    calc=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if stored!=calc: err.append('prereg payload hash mismatch')
    raw=json.loads((study/'RESID3_RAW_RESULTS.json').read_text())
    stats=json.loads((study/'RESID3_STATISTICS.json').read_text())
    rows1=raw['h1_rows']; rows2=raw['h2_rows']
    # H1 aggregates
    for c in ('STATIC_NOISE','STATIC_EXACT','V3_INSTEP'):
        rs=[x for x in rows1 if x['controller']==c]
        solve=sum(x['solve_rate'] for x in rs)/len(rs); ops=sum(x['mean_ops'] for x in rs)/len(rs)
        eff=sum(x['efficiency'] for x in rs)/len(rs)
        stored_h1=stats['H1'][c]
        if abs(solve-stored_h1['solve'])>1e-9 or abs(ops-stored_h1['ops'])>1e-6 or abs(eff-stored_h1['eff'])>1e-9:
            err.append(f'H1 aggregate mismatch {c}')
    A={x['seed']:x for x in rows1 if x['controller']=='V3_INSTEP'}
    B={x['seed']:x for x in rows1 if x['controller']=='STATIC_NOISE'}
    w=sum(1 for s in A if A[s]['efficiency']>B[s]['efficiency'])
    l=sum(1 for s in A if A[s]['efficiency']<B[s]['efficiency'])
    t=sum(1 for s in A if A[s]['efficiency']==B[s]['efficiency'])
    if [w,l,t]!=[0,16,0]: err.append(f'H1 paired mismatch {w,l,t}')
    # H2
    trap=[x for x in rows2 if x['kind'] in ('make_balanced_parity_trap','make_feature_trap')]
    clean=[x for x in rows2 if x['kind'].startswith('CLEAN_')]
    det=sum(1 for x in trap if x['detected']); fr=sum(1 for x in clean if not x['audit_accept'])
    if det!=stats['H2']['detected']: err.append('H2 detection mismatch')
    if fr!=stats['H2']['false_rejections']: err.append('H2 FR mismatch')
    h2=stats['H2']
    h1_gate=(stats['H1']['V3_INSTEP']['solve']>=stats['H1']['STATIC_NOISE']['solve']
             and stats['H1']['V3_INSTEP']['eff']>stats['H1']['STATIC_NOISE']['eff'])
    h2_gate=(h2['detection_rate']>=0.80 and h2['false_rejection_rate']<=0.15
             and h2['detected']>h2['cert_detected'])
    if h1_gate!=stats['gates']['H1_adaptive_beats_static']: err.append('H1 gate mismatch')
    if h2_gate!=stats['gates']['H2_structural_soundness']: err.append('H2 gate mismatch')
    if raw.get('external_replications',0)!=0: err.append('external_replications must be 0')
    checks={'prereg_payload_hash':stored==calc,'h1_aggregates':not any('H1 aggregate' in e for e in err),
            'h1_paired':not any('H1 paired' in e for e in err),
            'h2_detection':not any('H2 detection' in e for e in err),
            'h2_false_rejection':not any('H2 FR' in e for e in err),
            'gates':not any('gate mismatch' in e for e in err),
            'external_zero':raw.get('external_replications',0)==0}
    return {'schema':'cain42.resid3.offline_verify.v1','checks':checks,'errors':err,
            'n_errors':len(err),'verified':all(checks.values()) and not err}
def tamper(study):
    tmp=pathlib.Path(tempfile.mkdtemp(prefix='resid3tamper_')); cases=[]
    try:
        for n in ('RESID3_PREREGISTRATION.json','RESID3_RAW_RESULTS.json','RESID3_STATISTICS.json'):
            shutil.copy(study/n,tmp/n)
        p=tmp/'RESID3_PREREGISTRATION.json'; d=json.loads(p.read_text()); d['hypotheses']['H1_adaptive_beats_static']+=' '; p.write_text(json.dumps(d)); cases.append(('T1_prereg_edit',verify(tmp)['verified'])); shutil.copy(study/'RESID3_PREREGISTRATION.json',p)
        p=tmp/'RESID3_STATISTICS.json'; d=json.loads(p.read_text()); d['H1']['V3_INSTEP']['solve']+=0.1; p.write_text(json.dumps(d)); cases.append(('T2_h1_forgery',verify(tmp)['verified'])); shutil.copy(study/'RESID3_STATISTICS.json',p)
        p=tmp/'RESID3_STATISTICS.json'; d=json.loads(p.read_text()); d['H2']['detected']+=1; p.write_text(json.dumps(d)); cases.append(('T3_h2_forgery',verify(tmp)['verified'])); shutil.copy(study/'RESID3_STATISTICS.json',p)
        p=tmp/'RESID3_RAW_RESULTS.json'; d=json.loads(p.read_text()); d['external_replications']=1; p.write_text(json.dumps(d)); cases.append(('T4_forged_replication',verify(tmp)['verified']))
    finally: shutil.rmtree(tmp,ignore_errors=True)
    out=[{'id':n,'caught':not v} for n,v in cases]
    return {'schema':'cain42.resid3.tamper_tests.v1','total':len(out),'caught':sum(c['caught'] for c in out),'all_caught':all(c['caught'] for c in out),'cases':out}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--study-dir',default=str(HERE)); ap.add_argument('--tamper-test',action='store_true'); a=ap.parse_args()
    study=pathlib.Path(a.study_dir); out=verify(study); print(json.dumps(out,indent=1))
    if a.tamper_test:
        t=tamper(study); (study/'TAMPER_TEST_RESULTS.json').write_text(json.dumps(t,indent=1)+'\n'); print(json.dumps(t,indent=1))
    if not out['verified']: sys.exit(1)
    print('RESID3 VERIFIED')
if __name__=='__main__': main()

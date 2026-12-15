import json, math, pathlib, time
from cain.resid7.budget3 import build_p2, run_seed
HERE=pathlib.Path(__file__).resolve().parent
PRE=json.loads((HERE/'RESID7_PREREGISTRATION.json').read_text())

def sign_test(ds):
    pos=sum(d>0 for d in ds); neg=sum(d<0 for d in ds); n=pos+neg
    if n==0: return 1.0
    k=min(pos,neg); tail=sum(math.comb(n,i) for i in range(k+1))/(2**n)
    return min(1.0,2*tail)

def main():
    p2=build_p2(); rows=[]; t0=time.time()
    for seed in PRE['confirm_seeds']:
        a=run_seed(seed,'STATIC',p2); b=run_seed(seed,'BUDGET3',p2); c=run_seed(seed,'BEAM',p2)
        rows.append({'seed':seed,'static':a,'budget3':b,'beam':c})
        print(seed,'static',round(a['solve'],3),round(a['ops']),'b3',round(b['solve'],3),round(b['ops']),'beam',round(c['solve'],3))
    n=len(rows)
    ds=[r['budget3']['solve']-r['static']['solve'] for r in rows]
    de=[r['budget3']['efficiency']-r['static']['efficiency'] for r in rows]
    ratio=sum(r['budget3']['ops'] for r in rows)/sum(r['static']['ops'] for r in rows)
    phases={}
    for r in rows:
        for arm in ('static','budget3','beam'):
            for x in r[arm]['rows']:
                c=phases.setdefault(x['phase'],{k:[0,0] for k in ('static','budget3','beam')})
                c[arm][0]+=int(x['solved']); c[arm][1]+=1
    per={k:{a:{'solve':v[a][0]/v[a][1]} for a in v} for k,v in phases.items()}
    gains={k:per[k]['budget3']['solve']-per[k]['static']['solve'] for k in per}
    clean=('P1_CLEAN_A','P3_NOISY','P6_GRADUAL','P8_RETURN')
    h1=sum(ds)/n; h1p=sign_test(ds); h3=sum(de)/n; h3p=sign_test(de)
    b3=sum(r['budget3']['solve'] for r in rows)/n; bm=sum(r['beam']['solve'] for r in rows)/n
    gates={
      'H1_capability': bool(h1>=0.05 and h1p<0.05),
      'H2_cost': bool(ratio<=1.5),
      'H3_efficiency': bool(h3>=0.0),
      'H4_specificity': bool(all(g<=1e-12 for k,g in gains.items() if k not in ('P4_SHIFT_B','P5_SIMULTANEOUS')) and all(gains.get(k,0)>=-1e-12 for k in clean)),
      'H5_structure_control': bool(bm<=b3-0.05),
    }
    stats={'schema':'cain42.resid7.statistics.v1','status_line':PRE['status_line'],
      'prereg_sha256':'78592e78217f0656354b1247cea964a24746ed2bbc0570d80df80aadcbd718b4',
      'seeds':PRE['confirm_seeds'],'n':n,
      'STATIC':{'solve':sum(r['static']['solve'] for r in rows)/n,'ops':sum(r['static']['ops'] for r in rows)/n,'efficiency':sum(r['static']['efficiency'] for r in rows)/n},
      'BUDGET3':{'solve':b3,'ops':sum(r['budget3']['ops'] for r in rows)/n,'efficiency':sum(r['budget3']['efficiency'] for r in rows)/n},
      'BEAM':{'solve':bm,'ops':sum(r['beam']['ops'] for r in rows)/n,'efficiency':sum(r['beam']['efficiency'] for r in rows)/n},
      'delta_solve':h1,'sign_test_p':h1p,'ops_ratio':ratio,'delta_efficiency':h3,'eff_sign_test_p':h3p,
      'per_phase':per,'phase_gains':gains,'gates':gates,
      'compute_charged_ops':int(sum(r[a]['ops'] for r in rows for a in ('static','budget3','beam'))),
      'wall_seconds':time.time()-t0,'external_replications':0,'model_calls':0}
    (HERE/'RESID7_RAW_RESULTS.json').write_text(json.dumps({'schema':'cain42.resid7.raw.v1','rows':rows},indent=1)+"\n")
    (HERE/'RESID7_STATISTICS.json').write_text(json.dumps(stats,indent=1)+"\n")
    print(json.dumps({k:stats[k] for k in ('STATIC','BUDGET3','BEAM','delta_solve','sign_test_p','ops_ratio','delta_efficiency','gates','compute_charged_ops','wall_seconds')},indent=1))

if __name__=='__main__': main()

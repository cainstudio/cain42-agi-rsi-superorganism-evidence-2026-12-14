"""IGNITION-1 v2 analysis (pilot or confirmatory). stdlib only. usage: analyze2.py <dir> <out.json>
Unit = lineage. 95% percentile bootstrap, one-sided sign-flip permutation. Contrasts and gates were written before any v2 lineage was run."""
import sys,json,glob,random,statistics as st
LIN=['IGNITE','FROZEN_G0','HUMAN_HC','HUMAN_SA','PLACEBO_SHUFFLED','RANDOM_SEARCH','NO_INHERIT','FROZEN_GEN1']
EXTRA=['HUMAN_HC','HUMAN_SA','RANDOM_SEARCH','KEY_REVERTED','OTHER_REVERTED','RANDOM_EDIT']
SESOI=0.03
def stat(d):
    if len(d)<2: return dict(n=len(d),mean=round(st.mean(d),4) if d else None,note='too few lineages')
    r=random.Random(7); n=len(d); b=sorted(sum(r.choices(d,k=n))/n for _ in range(10000)); N=20000; t=sum(d)
    c=sum(sum(x if r.random()<.5 else -x for x in d)>=t-1e-12 for _ in range(N)); m=st.mean(d); lo,hi=b[250],b[9749]
    return dict(n=n,mean=round(m,4),sd=round(st.stdev(d),4),ci95=[round(lo,4),round(hi,4)],p=round((c+1)/(N+1),5),wins=sum(x>0 for x in d),ties=sum(x==0 for x in d),meets_rule=bool(lo>0 and m>=SESOI))
def main(src,dst):
    reps={}
    for f in sorted(glob.glob(src+'/rep_*.jsonl')):
        for l in open(f):
            r=json.loads(l); reps.setdefault(r['rep'],[]).append(r)
    G=max(r['gen'] for v in reps.values() for r in v if r['kind']=='lineage'); need=1+len(LIN)*G+1+(G+1)+len(EXTRA)
    ok=sorted(k for k,v in reps.items() if len(v)==need); last=f'GEN{G}'; X={}
    for k in ok:
        v=reps[k]; lin={(r['arm'],r['gen']):r for r in v if r['kind']=='lineage'}
        X[k]=dict(lin=lin,ig={r['driver']:r for r in v if r['kind']=='ignition'},ed=next(r for r in v if r['kind']=='edits'),ref=next(r for r in v if r['kind']=='ref'),prom=[g for g in range(1,G+1) if lin[('IGNITE',g)]['promoted']])
    I=lambda a,b,key='val_gain',ks=ok:[X[k]['ig'][a][key]-X[k]['ig'][b][key] for k in ks]
    N=lambda a,b:[X[k]['lin'][(a,G)]['held_fam']-X[k]['lin'][(b,G)]['held_fam'] for k in ok]
    two=[k for k in ok if len(X[k]['prom'])>=2]; ed2=[k for k in ok if X[k]['ed']['n']>=2]
    first=lambda key:[X[k]['ig'][last][key]-X[k]['ig'][f"GEN{X[k]['prom'][0]}"][key] for k in two]
    C={'P1 last driver - original driver':stat(I(last,'GEN0')),
       'P2 mechanism: other edit reverted - key edit reverted (lineages with 2+ edits)':stat(I('OTHER_REVERTED','KEY_REVERTED',ks=ed2)),
       'P3 transfer: last - original, held-out families':stat(I(last,'GEN0','held_fam')),
       'P4 lineage: IGNITE - FROZEN_G0, held-out families':stat(N('IGNITE','FROZEN_G0')),
       'S1 compounding: last - first promoted (lineages with 2+ promotions)':stat(first('val_gain')),
       'S1b same, held-out families':stat(first('held_fam')),
       'S2 higher-order: IGNITE - FROZEN_GEN1':stat(N('IGNITE','FROZEN_GEN1')),'S3 inheritance: IGNITE - NO_INHERIT':stat(N('IGNITE','NO_INHERIT')),
       'S4 last - human annealing':stat(I(last,'HUMAN_SA')),'S4b last - human hill climber':stat(I(last,'HUMAN_HC')),'S5 last - random search':stat(I(last,'RANDOM_SEARCH')),
       'S6 last - same number of random edits':stat(I(last,'RANDOM_EDIT')),
       'PC positive control: human annealing - original':stat(I('HUMAN_SA','GEN0')),'NC negative control: random edits - original':stat(I('RANDOM_EDIT','GEN0'))}
    sp=lambda c:max(c)/min(c)-1
    cost=max([sp([X[k]['lin'][(a,g)]['cost'] for a in LIN]) for k in ok for g in range(1,G+1)]+[sp([r['cost'] for r in X[k]['ig'].values()]) for k in ok])
    gates={'equal cost: worst spread':round(cost,4),'equal cost passes (<=0.05)':cost<=.05,'positive control passes (lower bound > 0)':C['PC positive control: human annealing - original'].get('ci95',[0])[0]>0,'negative control passes (mean < 0.03)':C['NC negative control: random edits - original']['mean']<SESOI}
    mean=lambda f:round(st.mean(f(X[k]) for k in ok),4)
    out=dict(G=G,reps_complete=len(ok),reps_incomplete=sorted(set(reps)-set(ok)),promotions={str(i):sum(len(X[k]['prom'])==i for k in ok) for i in range(G+1)},gates=gates,
      driver_val_gain={d:mean(lambda x:x['ig'][d]['val_gain']) for d in [f'GEN{i}' for i in range(G+1)]+EXTRA},lineage_held={a:[mean(lambda x:x['lin'][(a,g)]['held_fam']) for g in range(1,G+1)] for a in LIN},
      ref={q:[round(st.mean(X[k]['ref'][q][i] for k in ok),4) for i in(0,1)] for q in('G0','HC','SA')},contrasts=C)
    json.dump(out,open(dst,'w'),indent=1); return out
if __name__=='__main__':
    o=main(sys.argv[1],sys.argv[2]); C=o.pop('contrasts'); print(json.dumps(o)); [print(k,'|',v) for k,v in C.items()]

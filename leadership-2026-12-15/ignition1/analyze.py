"""IGNITION-1 analysis. stdlib only. usage: analyze.py <dir> <out.json>
Unit = lineage replicate. Paired contrasts, two-sided 95% percentile bootstrap, one-sided sign-flip permutation, Holm."""
import sys,json,glob,random,statistics as st,collections,math
rows=[json.loads(l) for f in sorted(glob.glob(sys.argv[1]+'/rep_*.jsonl')) for l in open(f)]
by=collections.defaultdict(list)
for r in rows: by[r['rep']].append(r)
G=max(r['gen'] for r in rows if r['kind']=='lineage'); need=1+8*G+G+5
reps=sorted(k for k,v in by.items() if len(v)==need); out={'reps_complete':len(reps),'reps_incomplete':sorted(set(by)-set(reps)),'G':G}
ign={k:{r['driver']:r for r in by[k] if r['kind']=='ignition'} for k in reps}; lin={k:{(r['arm'],r['gen']):r for r in by[k] if r['kind']=='lineage'} for k in reps}
def stat(d):
    r=random.Random(7); n=len(d); m=st.mean(d); b=sorted(sum(r.choices(d,k=n))/n for _ in range(10000)); c=0; N=20000
    for _ in range(N): c+= sum(x if r.random()<.5 else -x for x in d)>=sum(d)-1e-12
    sd=st.stdev(d) if n>1 else 0
    return dict(n=n,mean=round(m,4),sd=round(sd,4),ci95=[round(b[250],4),round(b[9749],4)],p=round((c+1)/(N+1),5),wins=sum(x>0 for x in d),ties=sum(x==0 for x in d))
L=f'GEN{G}'; f='val_gain'
I=lambda a,b,key=f:[ign[k][a][key]-ign[k][b][key] for k in reps]
N=lambda a,b,key='held_fam':[lin[k][(a,G)][key]-lin[k][(b,G)][key] for k in reps]
xs=list(range(G+1)); mx=st.mean(xs); sl=[sum((x-mx)*ign[k][f'GEN{x}'][f] for x in xs)/sum((x-mx)**2 for x in xs) for k in reps]
xs1=xs[1:]; m1=st.mean(xs1); sl1=[sum((x-m1)*ign[k][f'GEN{x}'][f] for x in xs1)/sum((x-m1)**2 for x in xs1) for k in reps]
out['means']={'ignition_val_gain':{d:round(st.mean(ign[k][d][f] for k in reps),4) for d in ign[reps[0]]},'ignition_held_family':{d:round(st.mean(ign[k][d]['held_fam'] for k in reps),4) for d in ign[reps[0]]},
 'ignition_cost':{d:round(st.mean(ign[k][d]['cost'] for k in reps)) for d in ign[reps[0]]},
 'lineage_held_family':{a:[round(st.mean(lin[k][(a,g)]['held_fam'] for k in reps),4) for g in range(1,G+1)] for a in ['IGNITE','FROZEN_G0','HUMAN_HC','HUMAN_SA','PLACEBO_SHUFFLED','RANDOM_SEARCH','NO_INHERIT','FROZEN_GEN1']},
 'ref':{q:[round(st.mean(next(r for r in by[k] if r['kind']=='ref')[q][i] for k in reps),4) for i in (0,1)] for q in('G0','HC','SA')}}
C={'H1 ignition: last-gen driver > original driver':stat(I(L,'GEN0')),'H2 lineage: self-driven > frozen-driver (held-out families)':stat(N('IGNITE','FROZEN_G0')),
 'H3 second step: last-gen driver > GEN1 driver':stat(I(L,'GEN1')),'H4 specificity: last-gen > shuffled last-gen driver':stat(I(L,'GENLAST_SHUFFLED')),
 'H5 vs human hill-climb driver':stat(I(L,'HUMAN_HC')),'H6 vs human annealing driver':stat(I(L,'HUMAN_SA')),
 'H7 lineage: self-driven > human hill-climb-driven (held-out)':stat(N('IGNITE','HUMAN_HC')),
 'H8 vs random-search driver at equal cost':stat(I(L,'RANDOM_SEARCH')),'H9 lineage: inherit > no-inherit (held-out)':stat(N('IGNITE','NO_INHERIT')),'H10 lineage: continued self-updating > driver frozen at GEN1 (held-out)':stat(N('IGNITE','FROZEN_GEN1')),
 'H1b transfer: last-gen driver > original, product on held-out families':stat(I(L,'GEN0','held_fam')),'H3b transfer: last-gen > GEN1, held-out families':stat(I(L,'GEN1','held_fam')),'H8b vs random search, held-out':stat(I(L,'RANDOM_SEARCH','held_fam')),'PC positive control: human annealing > G0 driver':stat(I('HUMAN_SA','GEN0')),'NC negative control: shuffled vs random':stat(I('GENLAST_SHUFFLED','RANDOM_SEARCH')),
 'D1 slope of driver quality over gens 0..G':stat(sl),'D2 slope over gens 1..G (compounding after first jump)':stat(sl1)}
out['contrasts']=C
for k,v in C.items():
    if v['sd']>0: v['n_for_90pct_power_at_observed']=math.ceil(((2.576+1.282)*v['sd']/abs(v['mean']))**2) if v['mean'] else None; v['mde_n64']=round((2.576+1.282)*v['sd']/8,4)
json.dump(out,open(sys.argv[2],'w'),indent=1)
print(json.dumps(out['means'],indent=0)); print('reps',len(reps)); [print(k,v) for k,v in C.items()]

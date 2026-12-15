"""Independent recomputation from published raw rows. stdlib only, no CAIN imports.
Exact-ish paired sign-flip permutation (200k draws) + percentile bootstrap (10k)."""
import json,random,statistics as st,sys,collections
W=sys.argv[1]; out={}
def perm(d,n=50000,seed=1):
    r=random.Random(seed); m=sum(d); c=0; nz=[x for x in d if x]
    for _ in range(n):
        s=sum(x if r.random()<.5 else -x for x in nz); c+= s>=m-1e-12
    return (c+1)/(n+1)
def boot(d,n=10000,seed=2):
    r=random.Random(seed); k=len(d); a=sorted(sum(r.choices(d,k=k))/k for _ in range(n)); return [round(a[int(.025*n)],4),round(a[int(.975*n)],4)]
def pair(rows,key,A,B,val,ops=None):
    a={r[key]:r for r in rows if r['arm']==A}; b={r[key]:r for r in rows if r['arm']==B}; ks=sorted(set(a)&set(b))
    d=[a[k][val]-b[k][val] for k in ks]; o={'n':len(d),'mean':round(st.mean(d),4),'ci95':boot(d),'p_perm_1s':round(perm(d),5),'wins':sum(x>0 for x in d),'ties':sum(x==0 for x in d)}
    if ops: o['ops_ratio']=round(sum(a[k][ops] for k in ks)/sum(b[k][ops] for k in ks),3)
    return o
L=lambda p:json.load(open(W+'/'+p))
s=L('cain42-meta-evolution-rsi-so2-so3/CAIN42_META_EVOLUTION_2026-12-11/RSI_SO2_RESULTS.json')['raw_rows']
for B in ['FIRST_ORDER_STATIC_V3','COMPUTE_MATCHED_SEARCH_CONTROL','NO_INHERITANCE','NO_PRIMITIVE_INVENTION','NO_FAILURE_MEMORY','HUMAN_DESIGNED_META']:
    out['SO2 FULL-'+B]=pair(s,'seed','FULL_RECURSIVE_META_V3',B,'final_all_solve_rate','full_ops')
out['SO2 unseen-domain FULL-FIRST_ORDER']=pair(s,'seed','FULL_RECURSIVE_META_V3','FIRST_ORDER_STATIC_V3','transfer_dynamic_rate')
out['SO2 unseen-domain FULL-COMPUTE_MATCHED']=pair(s,'seed','FULL_RECURSIVE_META_V3','COMPUTE_MATCHED_SEARCH_CONTROL','transfer_dynamic_rate')
out['SO2 pure-mech gen6 FULL-NO_INHERITANCE']=pair(s,'seed','FULL_RECURSIVE_META_V3','NO_INHERITANCE','pure_mech_gen6')
s3=L('cain42-meta-evolution-rsi-so2-so3/CAIN42_META_EVOLUTION_2026-12-11/RSI_SO3_RESULTS.json'); out['SO3 keys']=list(s3)[:20]
b='cain-42-meta-evolution-2026-12-12/CAIN_META_EVOLUTION_2026-12-12/'
for x in 'AB':
    r=L(b+f'RSI_SO4_CONFIRM_{x}.json')['rows']
    for B in ['NO_EVOLUTION','COMPUTE_MATCHED_SEARCH_CONTROL','HUMAN_DESIGNED_META','NO_V7']: out[f'SO4{x} FULL_LADDER-{B}']=pair(r,'seed','FULL_LADDER',B,'final_process_solve','total_ops')
    r=L(b+f'RSI_SO4F_CONFIRM_{x}.json')['rows']
    for A,B in [('SUCCESSOR_V5','PREDECESSOR_BASE'),('SUCCESSOR_V5V6','SUCCESSOR_V5'),('SUCCESSOR_V5V6','PREDECESSOR_BASE')]: out[f'SO4F{x} {A}-{B}']=pair(r,'seed',A,B,'final_process_solve','total_ops')
h=L('cain42-rsi-ho7-predictive-meta-v6/CAIN42_RSI_HO7_2026-12-12/RSI_HO7_RESULTS.json'); k=[q for q in h if isinstance(h[q],list) and h[q] and isinstance(h[q][0],dict)]; out['HO7 rowkeys']={q:list(h[q][0])[:20] for q in k}
t=[json.loads(l) for l in open(W+'/cain-42-rsi-lab/experiments/extbench_rsi1/RAW_TRIALS.jsonl')]; 
for r in t: r['k']=r['dataset']+str(r['seed'])
arms=sorted({r['arm'] for r in t}); out['EXTB arms']=arms
L1=[a for a in arms if 'L1' in a][0]; L2=[a for a in arms if 'L2' in a][0]
for A,B in [(L1,'BASELINE_FIXED'),(L1,'RANDOM_SEARCH_UNGOVERNED'),(L2,L1),(L2,'RANDOM_SEARCH_UNGOVERNED'),(L2,'BASELINE_FIXED'),('RANDOM_SEARCH_UNGOVERNED','BASELINE_FIXED')]:
    o=pair(t,'k',A,B,'heldout_test'); g=collections.defaultdict(list); m={(r['k'],r['arm']):r['heldout_test'] for r in t}
    for r in t:
        if r['arm']==A: g[r['dataset']].append(r['heldout_test']-m[(r['k'],B)])
    dm=[st.mean(v) for v in g.values()]; o['dataset_level_n6']={'mean':round(st.mean(dm),4),'p_perm_1s':round(perm(dm),4),'wins':sum(x>0 for x in dm)}; out[f'EXTB {A}-{B}']=o
json.dump(out,open(sys.argv[2],'w'),indent=1)
for k,v in out.items(): print(k,json.dumps(v))

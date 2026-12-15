"""Oracle-subset test: can active boundary probes calibrate theta?"""
import sys, random, statistics as st, itertools
sys.path.insert(0,"/root/cain-studio-platform")
exec(open('/tmp/proto_sparse.py').read().split("def run(task):")[0])

def fit_subset(obs, idx):
    return learn_subset(obs, idx)

def proj(model,x):
    idx,w,b,mu,sd=model
    z=[(feats(x)[NAMES[i]]-m)/s for i,m,s in zip(idx,mu,sd)]
    return sum(a*c for a,c in zip(w,z))+b

def run_oracle(task, idx):
    obs=list(task["visible"])+[(x,task["fn"](x)) for x in BATT]
    rng=random.Random(f"c|{task['visible'][0]}")
    pool=[[rng.randint(-20,20) for _ in range(rng.randint(1,14))] for _ in range(400)]
    for rnd in range(8):
        m=fit_subset(obs,idx)
        if m is None: return {"solve":0,"false":0,"abstain":1}
        # choose the pool input closest to the current boundary
        cand=min(pool,key=lambda x:abs(proj(m,x)))
        if any(cand==x for x,_ in obs): pool.remove(cand); continue
        obs.append((cand,task["fn"](cand)))
    m=fit_subset(obs,idx)
    if m is None: return {"solve":0,"false":0,"abstain":1}
    ok=all((sum(x) if proj(m,x)>=0 else 0)==yy for x,yy in task["hidden"])
    return {"solve":int(ok),"false":int(not ok),"abstain":0}

def W(**kw): return [kw.get(n,0) for n in NAMES]
tests={"len+maxabs":(W(len=1,maxabs=1),20,(NAMES.index("len"),NAMES.index("maxabs"))),
 "sum-first":(W(sum=1,first=-1),15,(NAMES.index("sum"),NAMES.index("first"))),
 "pos-neg":(W(pos=1,neg=-1),5,(NAMES.index("pos"),NAMES.index("neg"))),
 "range":(W(range=1),20,(NAMES.index("range"),)),
 "maxabs":(W(maxabs=1),8,(NAMES.index("maxabs"),))}
for fam,(w,th,idx) in tests.items():
    R=[run_oracle(build(s*100+i,w,th,fam),idx) for s in (99921,99922) for i in range(6)]
    print(f"{fam:12s} oracle-subset solve={st.fmean(r['solve'] for r in R):.2f} false={st.fmean(r['false'] for r in R):.2f} abst={st.fmean(r['abstain'] for r in R):.2f}")

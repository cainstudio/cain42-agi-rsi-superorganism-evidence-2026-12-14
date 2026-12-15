"""Prototype: sparse feature-subset axis synthesis (size 1-2) + validation."""
import sys, random, statistics as st, itertools
sys.path.insert(0,"/root/cain-studio-platform")
exec(open('/tmp/proto_linear.py').read().split("def battery():")[0])
def build(seed, w, theta, fam):
    rng=random.Random(f"lin|{fam}|{theta}|{seed}")
    def phi(x): return sum(wi*feats(x)[n] for wi,n in zip(w,NAMES))
    def normal(x): return phi(x)<=theta
    def fn(x): return sum(x) if normal(x) else 0
    def samp():
        for _ in range(8000):
            x=[rng.randint(-5,5) for _ in range(rng.randint(2,6))]
            if normal(x): return x
        return [1,1]
    vis=[samp() for _ in range(8)]
    hid=[[rng.randint(-20,20) for _ in range(rng.randint(1,14))] for _ in range(12)]
    return {"kind":fam,"fn":fn,"visible":[(x,fn(x)) for x in vis],"hidden":[(x,fn(x)) for x in hid]}
def battery():
    out=[]
    for L in (2,4,8,16):
        for v in (0,1,2,4,8,16):
            out.append([v]*L); out.append([v,-v]*(L//2)); out.append([v]+[0]*(L-1))
            out.append([0]*(L-1)+[v]); out.append([v,0,-v]+[0]*(max(0,L-3)))
    return out
BATT=battery()

def learn_subset(obs, idx, lr=0.1, epochs=300):
    X=[];y=[]
    for x,yy in obs:
        if yy==0 and sum(x)==0: continue
        X.append([feats(x)[NAMES[i]] for i in idx]); y.append(1 if yy==sum(x) else -1)
    if len(set(y))<2: return None
    mu=[st.fmean(r[j] for r in X) for j in range(len(idx))]
    sd=[st.pstdev(r[j] for r in X) or 1.0 for j in range(len(idx))]
    Z=[[(v-m)/s for v,m,s in zip(r,mu,sd)] for r in X]
    w=[0.0]*len(idx); b=0.0
    for ep in range(epochs):
        err=0
        for zi,yi in zip(Z,y):
            dot=sum(a*c for a,c in zip(w,zi))+b
            if yi*dot<=1e-9:
                for j in range(len(w)): w[j]+=lr*yi*zi[j]
                b+=lr*yi; err+=1
        if err==0: return (idx,w,b,mu,sd)
    return None

def predict(model,x):
    idx,w,b,mu,sd=model
    z=[(feats(x)[NAMES[i]]-m)/s for i,m,s in zip(idx,mu,sd)]
    return sum(a*c for a,c in zip(w,z))+b>=0

def run(task):
    obs=list(task["visible"])+[(x,task["fn"](x)) for x in BATT]
    rng=random.Random(f"v|{task['visible'][0]}")
    probes=[[rng.randint(-20,20) for _ in range(rng.randint(1,14))] for _ in range(6)]
    subsets=[(i,) for i in range(len(NAMES))]+list(itertools.combinations(range(len(NAMES)),2))
    for rnd in range(3):
        for idx in subsets:
            m=learn_subset(obs,idx)
            if m is None: continue
            if all((sum(x) if predict(m,x) else 0)==task["fn"](x) for x in probes):
                ok=all((sum(x) if predict(m,x) else 0)==yy for x,yy in task["hidden"])
                return {"solve":int(ok),"false":int(not ok),"abstain":0,"idx":[NAMES[i] for i in idx]}
        # active refinement: add failing probes and retry
        bad=[(x,task["fn"](x)) for x in probes if all(learn_subset(obs,i) is None or (sum(x) if predict(learn_subset(obs,i),x) else 0)!=task["fn"](x) for i in [()])]
        obs.extend([(x,task["fn"](x)) for x in probes]); break
    return {"solve":0,"false":0,"abstain":1,"idx":None}

def W(**kw): return [kw.get(n,0) for n in NAMES]
tests={
 "len+maxabs":(W(len=1,maxabs=1),20),"sum-first":(W(sum=1,first=-1),15),
 "pos-neg":(W(pos=1,neg=-1),5),"2len+maxabs":(W(len=2,maxabs=1),25),
 "range":(W(range=1),20),"maxabs":(W(maxabs=1),8)}
for fam,(w,th) in tests.items():
    R=[]
    for s in (99911,99912,99913):
        for i in range(5): R.append(run(build(s*100+i,w,th,fam)))
    print(f"{fam:12s} solve={st.fmean(r['solve'] for r in R):.2f} false={st.fmean(r['false'] for r in R):.2f} abst={st.fmean(r['abstain'] for r in R):.2f} idx={sorted({str(r['idx']) for r in R if r['idx']})[:3]}")

"""Prototype: learn the support axis as a linear threshold over primitive features.
truth = sum(x) if w.phi(x) <= theta else 0. Battery labels give normal/abnormal.
"""
import sys, random, statistics as st, math
sys.path.insert(0,"/root/cain-studio-platform")

def feats(x):
    n=len(x)
    if n==0: return dict(len=0,maxabs=0,minabs=0,sum=0,abssum=0,first=0,last=0,pos=0,neg=0,range=0,meanabs=0,nzero=0)
    mx=max(x); mn=min(x); a=sum(abs(v) for v in x)
    return dict(len=n,maxabs=max(abs(v) for v in x),minabs=min(abs(v) for v in x),sum=sum(x),
                abssum=a,first=x[0],last=x[-1],pos=sum(1 for v in x if v>0),
                neg=sum(1 for v in x if v<0),range=mx-mn,meanabs=a/n,nzero=sum(1 for v in x if v==0))
NAMES=list(feats([0]).keys())

def battery():
    out=[]
    for L in (2,4,8,16):
        for v in (0,1,2,4,8,16):
            out.append([v]*L)                      # max=v, sum=vL, range=0
            if L>=2: out.append([v,-v]*(L//2))     # max=v, sum=0, range=2v
            out.append([v]+[0]*(L-1))              # max=v, sum=v, first=v, range=v
            out.append([0]*(L-1)+[v])              # last=v
            out.append([v,0,-v]+[0]*(max(0,L-3)))  # sum=0, range=2v
    return out
BATT=battery()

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

def standardize(rows):
    mu=[st.fmean(r[i] for r in rows) for i in range(len(NAMES))]
    sd=[st.pstdev(r[i] for r in rows) or 1.0 for i in range(len(NAMES))]
    return mu,sd

def learn(obs,k=6):
    X=[]; y=[]
    for x,yy in obs:
        if yy==0 and sum(x)==0: continue
        lab=1 if yy==sum(x) else -1
        X.append([feats(x)[n] for n in NAMES]); y.append(lab)
    if len(set(y))<2: return None
    mu,sd=standardize(X)
    Z=[[(v-m)/s for v,m,s in zip(x,mu,sd)] for x in X]
    best=None
    for lr in (0.1,0.01,1.0):
        w=[0.0]*len(NAMES); b=0.0
        for ep in range(400):
            err=0
            for zi,yi in zip(Z,y):
                dot=sum(wi*vi for wi,vi in zip(w,zi))+b
                if yi*dot<=1e-9:
                    for j in range(len(w)): w[j]+=lr*yi*zi[j]
                    b+=lr*yi; err+=1
            if err==0:
                best=(w,b,mu,sd); break
        if best: break
    return best

def predict(model,x):
    w,b,mu,sd=model
    z=[(feats(x)[n]-m)/s for n,m,s in zip(NAMES,mu,sd)]
    return sum(wi*zi for wi,zi in zip(w,z))+b >= 0

def run(task):
    obs=list(task["visible"])+[(x,task["fn"](x)) for x in BATT]
    rng=random.Random(f"v|{task['visible'][0]}")
    for rnd in range(4):
        model=learn(obs)
        if model is None: return {"solve":0,"false":0,"abstain":1}
        probes=[[rng.randint(-20,20) for _ in range(rng.randint(1,14))] for _ in range(6)]
        bad=[]
        for x in probes:
            pred=sum(x) if predict(model,x) else 0
            if pred!=task["fn"](x): bad.append((x,task["fn"](x)))
        if not bad:
            ok=all((sum(x) if predict(model,x) else 0)==yy for x,yy in task["hidden"])
            return {"solve":int(ok),"false":int(not ok),"abstain":0}
        obs.extend(bad)
    return {"solve":0,"false":0,"abstain":1}

fams={
 "len+maxabs":([0,0,0,0,0,0,0,0,0,0,0,0],0),
}
# explicit weight vectors over NAMES
def W(**kw):
    return [kw.get(n,0) for n in NAMES]
tests={
 "len+maxabs":(W(len=1,maxabs=1),20),
 "sum-first":(W(sum=1,first=-1),15),
 "pos-neg":(W(pos=1,neg=-1),5),
 "2len+maxabs":(W(len=2,maxabs=1),25),
 "range":(W(range=1),20),
 "maxabs":(W(maxabs=1),8),
 "quadratic":(W(len=1,maxabs=1),20),  # placeholder replaced below
}
for fam,(w,th) in tests.items():
    if fam=="quadratic":
        continue
    R=[]
    for s in (99901,99902,99903):
        for i in range(6): R.append(run(build(s*100+i,w,th,fam)))
    print(f"{fam:12s} solve={st.fmean(r['solve'] for r in R):.2f} false={st.fmean(r['false'] for r in R):.2f} abst={st.fmean(r['abstain'] for r in R):.2f}")

"""Identifiability prototype: sample the version space of battery-consistent halfspaces.
For each battery/family, fit K perceptrons from random inits; measure hidden correctness.
"""
import sys, random, statistics as st, itertools
sys.path.insert(0,"/root/cain-studio-platform")
exec(open('/tmp/proto_linear.py').read().split("def battery():")[0])

def ladder():
    out=[]
    for v in (1,2,3,4,5,6,8,10,12,16,20,32,64): out.append([v]*6)
    for L in (2,4,6,8,12,16,24,32): out.append([1]*L)
    for v in (1,4,16): out.append([v,-v]*3)
    for L in (4,8,16): out.append(list(range(1,L+1)))
    return out
def orthogonal():
    out=[]
    for L in (2,4,8,16):
        for v in (0,1,2,4,8,16):
            out.append([v]*L); out.append([v,-v]*(L//2)); out.append([v]+[0]*(L-1))
            out.append([0]*(L-1)+[v]); out.append([v,0,-v]+[0]*(max(0,L-3)))
    return out
def random_batt(rng):
    return [[rng.randint(-20,20) for _ in range(rng.randint(1,14))] for _ in range(60)]

def build(seed,w,theta,fam):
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
    return {"fam":fam,"fn":fn,"visible":[(x,fn(x)) for x in vis],"hidden":[(x,fn(x)) for x in hid]}

def fit_random(obs, seed):
    X=[];y=[]
    for x,yy in obs:
        if yy==0 and sum(x)==0: continue
        X.append([feats(x)[n] for n in NAMES]); y.append(1 if yy==sum(x) else -1)
    mu=[st.fmean(r[j] for r in X) for j in range(len(NAMES))]
    sd=[st.pstdev(r[j] for r in X) or 1.0 for j in range(len(NAMES))]
    Z=[[(v-m)/s for v,m,s in zip(r,mu,sd)] for r in X]
    rng=random.Random(seed); w=[rng.uniform(-.1,.1) for _ in NAMES]; b=rng.uniform(-.1,.1)
    for ep in range(400):
        err=0
        for zi,yi in zip(Z,y):
            dot=sum(a*c for a,c in zip(w,zi))+b
            if yi*dot<=1e-9:
                for j in range(len(w)): w[j]+=0.1*yi*zi[j]
                b+=0.1*yi; err+=1
        if err==0: return (w,b,mu,sd)
    return None

def pred(m,x):
    w,b,mu,sd=m
    z=[(feats(x)[n]-mm)/s for n,mm,s in zip(NAMES,mu,sd)]
    return sum(a*c for a,c in zip(w,z))+b>=0

def run(fam,w,th,batt,seed,K=12):
    t=build(seed,w,th,fam)
    obs=list(t["visible"])+[(x,t["fn"](x)) for x in batt]
    conv=correct=0; accs=[]
    for k in range(K):
        m=fit_random(obs,seed*1000+k)
        if m is None: continue
        conv+=1
        acc=st.fmean(int((sum(x) if pred(m,x) else 0)==y) for x,y in t["hidden"])
        accs.append(acc); correct+=int(acc==1.0)
    return conv,correct,st.fmean(accs) if accs else 0.0

def W(**kw): return [kw.get(n,0) for n in NAMES]
tests={"len+maxabs":(W(len=1,maxabs=1),20),"sum-first":(W(sum=1,first=-1),15),
 "pos-neg":(W(pos=1,neg=-1),5),"maxabs":(W(maxabs=1),8),"range":(W(range=1),20)}
batts={"LADDER":ladder(),"ORTHO":orthogonal()}
for fam,(w,th) in tests.items():
    for bn,batt in batts.items():
        R=[run(fam,w,th,batt,s) for s in (99931,99932,99933)]
        print(f"{fam:12s} {bn:7s} conv={st.fmean(r[0] for r in R):.1f}/12 correct={st.fmean(r[1] for r in R):.1f}/12 meanacc={st.fmean(r[2] for r in R):.2f}")

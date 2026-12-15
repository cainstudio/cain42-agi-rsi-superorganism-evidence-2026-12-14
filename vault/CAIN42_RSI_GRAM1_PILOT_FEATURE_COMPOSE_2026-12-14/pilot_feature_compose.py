"""Prototype: feature-contrast diagnosis with a designed probe battery."""
import sys, random, statistics as st, itertools
sys.path.insert(0,"/root/cain-studio-platform")
from cain.meta_evo_v10 import query_or_invent as D, validity_gate as V
SP=dict(D.BASE+D.INV)

def mk(x):
    n=len(x); s=sum(x); a=sum(abs(v) for v in x); mx=max(x) if x else 0; mn=min(x) if x else 0
    return {"len":n,"maxabs":max((abs(v) for v in x),default=0),"minabs":min((abs(v) for v in x),default=0),
            "sum":s,"abssum":a,"first":x[0] if x else 0,"last":x[-1] if x else 0,
            "pos":sum(1 for v in x if v>0),"neg":sum(1 for v in x if v<0),
            "range":mx-mn,"meanabs":a/n if n else 0}
PRIM=list(mk([0]).keys())
def table(x):
    f=mk(x); out=dict(f)
    for k,v in list(f.items()): out["abs("+k+")"]=abs(v)
    for a,b in itertools.permutations(PRIM,2):
        out[f"{a}+{b}"]=f[a]+f[b]; out[f"{a}-{b}"]=f[a]-f[b]; out[f"{a}*{b}"]=f[a]*f[b]
    return out

def battery():
    out=[]
    for L in (2,6,12,32):
        out += [[1]*L,[4]*L,[64]*L]
        m=max(1,L//2); out.append([64,-64]*m)
        out.append([(i%9)-4 for i in range(L)])
    return out

def build(seed, phi, theta, fam):
    rng=random.Random(f"batt|{fam}|{theta}|{seed}")
    normal=lambda x: phi(x)<=theta
    def fn(x): return sum(x) if normal(x) else 0
    def samp():
        for _ in range(4000):
            x=[rng.randint(-5,5) for _ in range(rng.randint(2,6))]
            if normal(x): return x
        return [1,1]
    vis=[samp() for _ in range(7)]
    for _ in range(4000):
        x=[rng.choice([-1,1]) for _ in range(14)]
        if normal(x) and sum(x)!=0: vis.append(x); break
    pool=[samp() for _ in range(16)]+vis[-1:]
    hid=[[rng.randint(-20,20) for _ in range(rng.randint(1,14))] for _ in range(12)]
    return {"kind":fam,"name":fam,"fn":fn,"visible":[(x,fn(x)) for x in vis],"pool":pool,"check":pool[:10],"hidden":[(x,fn(x)) for x in hid]}

def run(task,dom):
    b=V.evaluate(task,policy="BASE",seed=0,dom=dom)
    if not b["identified"]: return {"base":b,"solve":0,"false":0,"abstain":1,"feat":None}
    committed=SP[b["committed"]]
    obs=list(task["visible"])+[(x,task["fn"](x)) for x in battery()]
    names=list(table([1,1]).keys())
    names.sort(key=lambda s:(0 if s in PRIM else (1 if s.startswith("abs(") else 2),len(s),s))
    tables=[table(x) for x,_ in obs]
    cands=[]
    for name in names:
        lo,hi=-1e18,1e18; ok=True
        for (x,y),tb in zip(obs,tables):
            v=tb[name]
            if D.safe(committed,x)==y: lo=max(lo,v)
            elif y==0: hi=min(hi,v-1)
            else: ok=False;break
        if ok and lo<=hi and hi<1e17: cands.append((name,lo,hi))
    if not cands: return {"base":b,"solve":0,"false":0,"abstain":1,"feat":None}
    # validate top candidates on random probes
    rng=random.Random(f"v|{task['kind']}|{task['visible'][0]}")
    for name,lo,hi in cands[:8]:
        theta=int((lo+hi)//2)
        ok=True
        for _ in range(3):
            xv=[rng.randint(-20,20) for _ in range(rng.randint(1,14))]
            yv=task["fn"](xv)
            pred=D.safe(committed,xv) if table(xv)[name]<=theta else 0
            if pred!=yv: ok=False; break
        if ok:
            f=lambda x,_n=name,_t=theta,_c=committed: D.safe(_c,x) if table(x)[_n]<=_t else 0
            solved=all(f(x)==y for x,y in task["hidden"])
            return {"base":b,"solve":int(solved),"false":int(not solved),"abstain":0,"feat":name,"par":theta}
    return {"base":b,"solve":0,"false":0,"abstain":1,"feat":None}

dom=V.declared_domain()
fams={"LEN_PLUS_MAX":(lambda x: len(x)+max((abs(v) for v in x),default=0),20),
 "SUM_MINUS_FIRST":(lambda x: sum(x)-(x[0] if x else 0),15),
 "POS_MINUS_NEG":(lambda x: sum(1 for v in x if v>0)-sum(1 for v in x if v<0),5),
 "ABS_SUM":(lambda x: abs(sum(x)),25),
 "RANGE":(lambda x: (max(x)-min(x)) if x else 0,20),
 "MAXABS":(lambda x: max((abs(v) for v in x),default=0),8)}
for fam,(phi,theta) in fams.items():
    R=[]
    for s in (99811,99812,99813):
        for i in range(6): R.append(run(build(s*100+i,phi,theta,fam),dom))
    print(f"{fam:16s} base_false={st.fmean(r['base']['false_commit'] for r in R):.2f} | solve={st.fmean(r['solve'] for r in R):.2f} false={st.fmean(r['false'] for r in R):.2f} abst={st.fmean(r['abstain'] for r in R):.2f} feats={sorted({str(r['feat']) for r in R})[:5]}")

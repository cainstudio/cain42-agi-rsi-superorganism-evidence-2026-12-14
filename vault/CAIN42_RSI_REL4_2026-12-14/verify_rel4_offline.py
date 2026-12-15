#!/usr/bin/env python3
"""Independent verifier for RSI-REL-4."""
from __future__ import annotations
import hashlib, json, pathlib, statistics as st, subprocess, sys
HERE=pathlib.Path(__file__).resolve().parent; REPO=HERE.parent; sys.path.insert(0,str(REPO))
from cain.meta_evo_v10 import compositional_synth as C  # noqa: E402
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import multiregion_synth as MR  # noqa: E402
from cain.meta_evo_v10 import nonmonotone_synth as N  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import piecewise_synth as P  # noqa: E402
from cain.meta_evo_v10 import relational_synth as R1  # noqa: E402
from cain.meta_evo_v10 import tiered_cover_v2 as T2  # noqa: E402
STATUS="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
HYBRID=(1,3,9,27,65,81,243,729,2187); POLS=("MR","MR_FIXED","REL3","REL2","COMPOSE","BOUND7")
MR_EXPECT={"MR_RING_SUM_DIAG":str(("len",24,"v",48,("ring",(400,1600)),("sum",(40,80)),("diff",(8,)))),
 "MR_SUM_RING_XOR":str(("len",32,"v",32,("sum",(40,80)),("ring",(1600,6400)),("xor",(40,40)))),
 "MR_DIAG_RATIO_SUM":str(("len",40,"v",48,("diff",(8,)),("ratio",(1,2)),("sum",(96,160))))}
FAILS=[]; CHECKS=0
def check(c,m):
 global CHECKS; CHECKS+=1
 if not c: FAILS.append(m); print("FAIL:",m)
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def cells():
 return [("LEN20_38",M.len_band(20,38),"len"),("MAG20_38",M.mag_band(20,38),"mag"),
         ("LEN60_72",M.len_band(60,72),"len"),("MAG60_72",M.mag_band(60,72),"mag")]
def same(a,b):
 keys=("identified","correct","false_commit","abstained","labels","ops","status","multiregion","piecewise","relation","relation_params","composition")
 return all(a.get(k)==b.get(k) for k in keys)
def main():
 res=json.loads((HERE/"REL4_RESULTS.json").read_text()); pre=json.loads((HERE/"REL4_PREREGISTRATION.json").read_text()); stats=json.loads((HERE/"REL4_STATS.json").read_text()); rows=res["rows"]
 print("study",res["study_id"],"verdict",res["verdict"]); check(res.get("status_line")==STATUS,"status")
 check(res["prereg_sha256"]==sha(HERE/"REL4_PREREGISTRATION.json"),"prereg")
 for p,w in pre.get("code_sha256",{}).items(): check(sha(REPO/p)==w,f"code {p}")
 fams_dom,dom,sets=L.candidate_sets(); pats=L.unique_patterns(sets)
 prior=L.prior_weights(fams_dom,{"tail":0.6,"band":0.2,"coincident":0.1,"head":0.1}); _,polB=L.dp(prior,pats,R=4)
 MRF=MR.families(); PF=P.families(); NF=N.families(); DECL=[f for f in O.get_families() if f.name!="COINCIDENT"]
 REL1=[f for f in R1.families() if f.name not in ("COINCIDENT_WIDE","OFF_CIRCLE")]; AX=cells(); COMP=C.families(); WIDE=N.coincident_wide(); OFF=N.off_checker()
 FAMS=[("MR",f.name,f,None) for f in MRF]+[("REL3",f.name,f,None) for f in PF]+[("REL2",f.name,f,None) for f in NF]+[("REL1",f.name,f,None) for f in REL1]+[("DECL",f.name,f,None) for f in DECL]+[("AXIS",n,f,ax) for n,f,ax in AX]+[("COMP",f.name,f,None) for f in COMP]+[("WIDE",WIDE.name,WIDE,None),("OFF",OFF.name,OFF,None)]
 lookup={n:(f,ax) for _g,n,f,ax in FAMS}
 exp=len(pre["test_seeds"])*len(FAMS)*pre["sample"]["per_family_per_seed"]; check(len(rows)==exp,f"rows {len(rows)} vs {exp}"); check(len(rows)==len({(r["seed"],r["family"],r["i"]) for r in rows}),"dupes")
 fail=0
 for r in rows:
  fam,ax=lookup[r["family"]]; t=O.build_task(fam,r["seed"]*100+r["i"])
  got={"MR":MR.evaluate_mr(t,polB,pats,true_axis=ax,R=4,active=True),"MR_FIXED":MR.evaluate_mr(t,polB,pats,true_axis=ax,R=4,active=False),
       "REL3":P.evaluate_pw(t,polB,pats,true_axis=ax,R=4,active=True),"REL2":N.evaluate_rel2(t,polB,pats,true_axis=ax,R=4,active=True),
       "COMPOSE":C.evaluate_compose(t,polB,pats,true_axis=ax,R=4),"BOUND7":T2.evaluate_detect_synth(t,polB,pats,true_axis=ax,ladder_v=HYBRID,bracket=True,edge_test=True,R=4)}
  for a in POLS:
   if not same(got[a],r["arms"][a]):
    fail+=1
    if fail<=5: print("mismatch",r["seed"],r["family"],r["i"],a)
 check(fail==0,f"replay {fail}")
 MR_NAMES=[f.name for f in MRF]; REL3_NAMES=[f.name for f in PF]; REL2_NAMES=[f.name for f in NF]; REL1_NAMES=[f.name for f in REL1]; DECL_NAMES=[f.name for f in DECL]; AX_NAMES=[n for n,_,_ in AX]; COMP_NAMES=[f.name for f in COMP]
 def names(g): return {"MR":MR_NAMES,"REL3":REL3_NAMES,"REL2":REL2_NAMES,"REL1":REL1_NAMES,"DECL":DECL_NAMES,"AXIS":AX_NAMES,"COMP":COMP_NAMES,"HEAD":["HEAD_ONLY"],"WIDE":["COINCIDENT_WIDE"],"OFF":["OFF_CHECKER"]}[g]
 def rate(g,a,f):
  R_=[r for r in rows if r["family"] in names(g)]; return sum(1 for r in R_ if r["arms"][a][f])/max(len(R_),1)
 def lab(g,a):
  R_=[r for r in rows if r["family"] in names(g)]; return st.fmean(r["arms"][a]["labels"] for r in R_) if R_ else 0.0
 def exact(g,a):
  R_=[r for r in rows if r["family"] in names(g)]; ok=0
  for r in R_:
   want=MR_EXPECT.get(r["family"]); got=r["arms"][a].get("multiregion")
   if want is not None and got is not None and got[0]==want: ok+=1
  return ok/max(len(R_),1)
 check({"MR":{"MR":exact("MR","MR"),"MR_FIXED":exact("MR","MR_FIXED")}}==stats["exact"],"exact")
 for g in ("MR","REL3","REL2","REL1","DECL","AXIS","COMP","HEAD","WIDE","OFF"):
  for a in POLS:
   check({"solve":rate(g,a,"correct"),"false":rate(g,a,"false_commit"),"abstain":rate(g,a,"abstained"),"labels":lab(g,a)}==stats["groups"][g][a],f"stats {g} {a}")
 H={"H1":rate("MR","MR","correct")>=.90 and rate("MR","MR","false_commit")<=.01 and exact("MR","MR")>=.95 and rate("MR","REL3","correct")<=.10,
    "H2":exact("MR","MR")>=.95 and rate("MR","MR","correct")>=rate("MR","MR_FIXED","correct")+.20,
    "H3":all(rate(g,"MR","correct")>=.95 and rate(g,"MR","false_commit")<=.01 for g in ("REL3","REL2","REL1","DECL","AXIS","COMP","HEAD")),
    "H4":rate("WIDE","MR","false_commit")>=.99 and rate("WIDE","MR","correct")<=.01 and rate("OFF","MR","abstained")>=.99 and rate("OFF","MR","false_commit")<=.01,
    "H5":lab("MR","MR")<=190 and lab("MR","MR")<=lab("MR","REL3")+110,
    "H6":exact("MR","MR")>=.95}
 check(H==stats["flags"],"flags"); check(H==res["flags"],"res flags")
 verdict="MULTIREGION_SYNTH_SUPPORTED" if all(H.values()) else ("PARTIAL" if (H["H1"] and H["H3"]) else "NOT_SUPPORTED"); check(verdict==res["verdict"],"verdict")
 check(sum(r["arms"][a]["ops"] for r in rows for a in POLS)==res["charged_ops_all_arms"],"ops")
 mp=HERE/"MERKLE_MANIFEST.json"
 if mp.exists():
  man=json.loads(mp.read_text())
  for e in man["files"]: check(sha(HERE/e["path"])==e["sha256"],f"merkle {e['path']}")
  lv=[hashlib.sha256(b"\x00"+bytes.fromhex(e["sha256"])).digest() for e in man["files"]]
  while len(lv)>1: lv=[hashlib.sha256(b"\x01"+lv[i]+lv[i+1]).digest() if i+1<len(lv) else lv[i] for i in range(0,len(lv),2)]
  check(lv[0].hex()==man["merkle_root"],"merkle root")
 print("checks",CHECKS,"failures",len(FAILS))
 if FAILS: print("REL4 NOT VERIFIED"); return 1
 print("REL4 VERIFIED"); return 0
if __name__=="__main__": raise SystemExit(main())

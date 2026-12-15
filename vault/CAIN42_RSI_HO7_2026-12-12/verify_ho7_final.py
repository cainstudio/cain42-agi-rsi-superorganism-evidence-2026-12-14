#!/usr/bin/env python3
"""Standalone zero-CAIN-import verifier for RSI-HO7-FINAL."""
from __future__ import annotations
import hashlib,json,math,os,pathlib,statistics as st,subprocess,sys
ROOT=pathlib.Path(os.environ.get("CAIN_ROOT","/root/cain-studio-platform")); PKG=ROOT/"CAIN42_RSI_HO7_2026-12-12"
PRE=PKG/"RSI_HO7_FINAL_PREREGISTRATION.json"; RES=PKG/"RSI_HO7_FINAL_RESULTS.json"; FAILS=[]
def chk(n,ok):
 print(("PASS " if ok else "FAIL ")+n)
 if not ok: FAILS.append(n)
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def paired(a,b):
 d=[x-y for x,y in zip(a,b)]; m=st.fmean(d); sd=st.stdev(d); se=sd/math.sqrt(len(d)); q=2.010
 t=m/se if se else float('inf'); p=0.5*math.erfc(t/math.sqrt(2)) if se else (0.0 if m>0 else 1.0)
 return {"n":len(d),"mean":m,"ci95":[m-q*se,m+q*se],"p":p}
def main():
 pre=json.loads(PRE.read_text()); res=json.loads(RES.read_text())
 v=subprocess.run(["openssl","ts","-verify","-data",str(PRE),"-in",str(PRE.with_suffix(".tsr")),"-CAfile","/etc/ssl/certs/ca-certificates.crt"],capture_output=True,text=True)
 chk("RFC3161", "Verification: OK" in v.stdout+v.stderr)
 chk("prereg hash", res["prereg_sha256"]==sha(PRE))
 rows=res["raw_rows"]; by={}
 for r in rows:
  if "error" not in r: by.setdefault(r["arm"],{})[r["seed"]]=r
 seeds=pre["seeds"]
 chk("all arms/seeds", set(by)==set(pre["arms"]) and all(sorted(by[a])==sorted(seeds) for a in by))
 chk("no errors", all("error" not in r for r in rows))
 vv=lambda a:[by[a][s]["unseen_5dom_solve"] for s in seeds]
 p1=paired(vv("Q1_META5200"),vv("COMPUTE_MATCHED")); p2=paired(vv("Q1_META5200"),vv("HO6_SELECTED"))
 ops_cm=st.fmean(by["Q1_META5200"][s]["full_ops"] for s in seeds)/st.fmean(by["COMPUTE_MATCHED"][s]["full_ops"] for s in seeds)
 ops_ho6=st.fmean(by["Q1_META5200"][s]["full_ops"] for s in seeds)/st.fmean(by["HO6_SELECTED"][s]["full_ops"] for s in seeds)
 fp=sum(by["Q1_META5200"][s]["false_positives"] for s in seeds)
 chk("P1 recomputed", abs(res["hypotheses"]["P1_vs_CM"]["mean"]-round(p1["mean"],6))<1e-6)
 chk("P2 recomputed", abs(res["hypotheses"]["P2_vs_HO6"]["mean"]-round(p2["mean"],6))<1e-6)
 chk("ops recomputed", abs(res["ops_ratio_vs_CM"]-round(ops_cm,4))<1e-4 and abs(res["ops_ratio_vs_HO6"]-round(ops_ho6,4))<1e-4)
 chk("zero FP",fp==0)
 expected=("HO7_FINAL_SELECTOR_SUPPORTED" if (p1["mean"]>=0.03 and p1["ci95"][0]>0 and ops_cm<=1.10 and p2["mean"]>=0.03 and p2["ci95"][0]>0 and ops_ho6<=1.10 and fp==0) else "HO7_FINAL_SELECTOR_NOT_SUPPORTED")
 chk("verdict matches exact rule",res["verdict"]==expected)
 print(f"  P1 {p1['mean']:+.4f} CI {[round(x,4) for x in p1['ci95']]} opsCM={ops_cm:.3f}")
 print(f"  P2 {p2['mean']:+.4f} CI {[round(x,4) for x in p2['ci95']]} opsHO6={ops_ho6:.3f}")
 print("VERDICT",res["verdict"]); print("INTEGRITY","PASS" if not FAILS else f"FAIL ({len(FAILS)})")
 return 0 if not FAILS else 1
if __name__=="__main__": sys.exit(main())

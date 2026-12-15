#!/usr/bin/env python3
"""Standalone zero-CAIN-import verifier for R2_G proxy confirmation."""
from __future__ import annotations
import hashlib,json,math,os,pathlib,statistics as st,subprocess,sys
ROOT=pathlib.Path(os.environ.get("CAIN_ROOT","/root/cain-studio-platform")); P=ROOT/"CAIN42_RSI_HO7_2026-12-12"
PRE=P/"RSI_HO7_R2G_PREREGISTRATION.json"; RES=P/"RSI_HO7_R2G_RESULTS.json"; F=[]
def chk(n,ok):
 print(("PASS " if ok else "FAIL ")+n)
 if not ok: F.append(n)
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def main():
 pre=json.loads(PRE.read_text()); res=json.loads(RES.read_text())
 v=subprocess.run(["openssl","ts","-verify","-data",str(PRE),"-in",str(PRE.with_suffix(".tsr")),"-CAfile","/etc/ssl/certs/ca-certificates.crt"],capture_output=True,text=True)
 chk("RFC3161","Verification: OK" in v.stdout+v.stderr)
 chk("prereg hash",res["prereg_sha256"]==sha(PRE))
 rows=res["raw_rows"]; by={}
 for r in rows:
  if "error" not in r: by.setdefault(r["arm"],{})[r["seed"]]=r
 ss=pre["seeds"]; chk("arms/seeds",set(by)=={"R2_G","COMPUTE_MATCHED"} and all(sorted(by[a])==sorted(ss) for a in by))
 chk("no errors",all("error" not in r for r in rows))
 d=[by["R2_G"][s]["unseen_5dom_solve"]-by["COMPUTE_MATCHED"][s]["unseen_5dom_solve"] for s in ss]
 m=st.fmean(d); sd=st.stdev(d); se=sd/math.sqrt(len(d)); q=2.010
 ops=st.fmean(by["R2_G"][s]["full_ops"] for s in ss)/st.fmean(by["COMPUTE_MATCHED"][s]["full_ops"] for s in ss)
 fp=sum(by["R2_G"][s]["false_positives"] for s in ss)
 chk("mean diff",abs(res["mean_diff"]-round(m,6))<1e-6); chk("ops",abs(res["ops_ratio"]-round(ops,4))<1e-4); chk("fp",fp==0)
 exp=("PROXY_R2G_SUPPORTED" if (m>=0.03 and m-q*se>0 and ops<=1.10 and fp==0) else "PROXY_R2G_NOT_SUPPORTED")
 chk("verdict",res["verdict"]==exp)
 print(f"  diff={m:+.4f} CI=[{m-q*se:.4f},{m+q*se:.4f}] ops={ops:.4f} fp={fp}")
 print("VERDICT",res["verdict"]); print("INTEGRITY","PASS" if not F else f"FAIL ({len(F)})")
 return 0 if not F else 1
if __name__=="__main__": sys.exit(main())

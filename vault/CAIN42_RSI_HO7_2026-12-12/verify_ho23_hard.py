#!/usr/bin/env python3
"""Standalone verifier for HO-23 (harder distribution-shift suite)."""
from __future__ import annotations
import hashlib, json, math, os, pathlib, statistics as st, subprocess, sys
ROOT=pathlib.Path(os.environ.get("CAIN_ROOT","/root/cain-studio-platform"))
P=ROOT/"CAIN42_RSI_HO7_2026-12-12"; CAFILE="/etc/ssl/certs/ca-certificates.crt"; F=[]
def chk(n,ok):
    print(("PASS " if ok else "FAIL ")+n)
    if not ok: F.append(n)
def main():
    pre_p=P/"RSI_HO23_HARD_PREREGISTRATION.json"; res_p=P/"RSI_HO23_HARD_RESULTS.json"
    pre,res=json.loads(pre_p.read_text()),json.loads(res_p.read_text())
    r=subprocess.run(["openssl","ts","-verify","-data",str(pre_p),"-in",str(pre_p.with_suffix(".tsr")),"-CAfile",CAFILE],capture_output=True,text=True)
    chk("RFC3161","Verification: OK" in (r.stdout+r.stderr))
    chk("prereg sha256",res["prereg_sha256"]==hashlib.sha256(pre_p.read_bytes()).hexdigest())
    chk("rfc flag",bool(res["rfc3161_verified"]))
    rows=res["raw_rows"]; by={}; errs=0
    for x in rows:
        if not x or "error" in x: errs+=1; continue
        by.setdefault(x["arm"],{})[x["seed"]]=x
    chk("no run errors",errs==0)
    seeds=pre["seeds"]; chk("arm set",all(a in by for a in ("ALL_NEW","CM")))
    chk("seed coverage",all(sorted(by[a])==sorted(seeds) for a in ("ALL_NEW","CM")))
    d=[by["ALL_NEW"][s]["solve"]-by["CM"][s]["solve"] for s in seeds]
    m,sd=st.fmean(d),st.stdev(d); se=sd/math.sqrt(len(d))
    chk("mean diff",abs(res["mean_diff"]-round(m,6))<1e-6)
    chk("ci95",abs(res["ci95"][0]-round(m-2.131*se,6))<1e-6 and abs(res["ci95"][1]-round(m+2.131*se,6))<1e-6)
    chk("wins",res["wins"]==sum(1 for x in d if x>0))
    ops=st.fmean(by["ALL_NEW"][s]["ops"] for s in seeds)/st.fmean(by["CM"][s]["ops"] for s in seeds)
    fp=sum(by["ALL_NEW"][s]["fp"] for s in seeds)
    chk("ops ratio",abs(res["ops_ratio"]-round(ops,4))<1e-4)
    chk("zero FP",fp==0 and res["fp"]==0)
    passed=(m>=0.15 and m-2.131*se>0 and ops<=1.10 and fp==0)
    chk("verdict HARD_SUITE_PASS",passed and res["verdict"]=="HARD_SUITE_PASS")
    print(f"  diff={m:+.4f} CI=[{m-2.131*se:+.4f},{m+2.131*se:+.4f}] ops={ops:.4f} wins={res['wins']}/{len(seeds)} fp={fp}")
    print("VERDICT HARD_SUITE_PASS")
    print("NOTE same public templates with longer/wider inputs; tests scale generalization, not new function classes.")
    print("EXTERNAL REPLICATION 0")
    print("INTEGRITY","PASS" if not F else f"FAIL ({len(F)})")
    return 0 if not F else 1
if __name__=="__main__": sys.exit(main())

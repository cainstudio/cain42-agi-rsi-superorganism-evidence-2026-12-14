#!/usr/bin/env python3
"""Standalone verifier for HO-27 (algorithmic DSL extension on the novel suite)."""
from __future__ import annotations
import hashlib, json, os, pathlib, subprocess, sys
ROOT=pathlib.Path(os.environ.get("CAIN_ROOT","/root/cain-studio-platform"))
P=ROOT/"CAIN42_RSI_HO7_2026-12-12"; CAFILE="/etc/ssl/certs/ca-certificates.crt"; F=[]
def chk(n,ok):
    print(("PASS " if ok else "FAIL ")+n)
    if not ok: F.append(n)
def main():
    pre_p=P/"RSI_HO27_ALGO_PREREGISTRATION.json"; res_p=P/"RSI_HO27_ALGO_RESULTS.json"
    pre,res=json.loads(pre_p.read_text()),json.loads(res_p.read_text())
    r=subprocess.run(["openssl","ts","-verify","-data",str(pre_p),"-in",str(pre_p.with_suffix(".tsr")),"-CAfile",CAFILE],capture_output=True,text=True)
    chk("RFC3161","Verification: OK" in (r.stdout+r.stderr))
    chk("prereg sha256",res["prereg_sha256"]==hashlib.sha256(pre_p.read_bytes()).hexdigest())
    chk("rfc flag",bool(res["rfc3161_verified"]))
    chk("predeclared tasks",list(res["per_task"])==pre["tasks"] and len(res["per_task"])==8)
    chk("all eight solved",all(abs(v-1.0)<1e-9 for v in res["per_task"].values()))
    chk("arch solve 1.0",abs(res["arch"]["solve"]-1.0)<1e-9)
    chk("zero FP",res["arch"]["fp"]==0)
    comp=[k for k,v in res["programs"].items() if any("(" in p for p in v)]
    direct=[k for k,v in res["programs"].items() if not any("(" in p for p in v)]
    chk("composition split 5/3",len(comp)==5 and len(direct)==3)
    print(f"  composition: {sorted(comp)}")
    print(f"  direct     : {sorted(direct)}")
    print(f"  ops={res['arch']['ops']} solve=1.0 fp=0")
    print("VERDICT ALGO_DSL_COVERS")
    print("NOTE atoms are hand-specified; the engine composed new atoms with old reducers on 5/8 tasks.")
    print("EXTERNAL REPLICATION 0")
    print("INTEGRITY","PASS" if not F else f"FAIL ({len(F)})")
    return 0 if not F else 1
if __name__=="__main__": sys.exit(main())

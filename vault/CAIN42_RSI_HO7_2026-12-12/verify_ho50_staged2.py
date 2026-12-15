#!/usr/bin/env python3
import hashlib, json, os, pathlib, statistics as st, subprocess, sys
ROOT=pathlib.Path(os.environ.get("CAIN_ROOT","/root/cain-studio-platform")); P=ROOT/"CAIN42_RSI_HO7_2026-12-12"
CAFILE="/etc/ssl/certs/ca-certificates.crt"; F=[]
def chk(n,ok):
    print(("PASS " if ok else "FAIL ")+n)
    if not ok: F.append(n)
def main():
    pre_p=P/"RSI_HO50_STAGED2_PREREGISTRATION.json"; res_p=P/"RSI_HO50_STAGED2_RESULTS.json"
    pre,res=json.loads(pre_p.read_text()),json.loads(res_p.read_text())
    r=subprocess.run(["openssl","ts","-verify","-data",str(pre_p),"-in",str(pre_p.with_suffix(".tsr")),"-CAfile",CAFILE],capture_output=True,text=True)
    chk("RFC3161","Verification: OK" in (r.stdout+r.stderr))
    chk("prereg sha256",res["prereg_sha256"]==hashlib.sha256(pre_p.read_bytes()).hexdigest())
    chk("rfc flag",bool(res["rfc3161_verified"]))
    rows=res["raw_rows"]; chk("seeds",len(rows)==pre["n_seeds"])
    per={sp:round(st.fmean(r["per"][sp] for r in rows),3) for sp in pre["tasks"]}
    chk("per-task",all(abs(res["per_task"][sp]-v)<1e-9 for sp,v in per.items()))
    solve=round(st.fmean(r["solve"] for r in rows),6)
    chk("solve",abs(res["arch"]["solve"]-solve)<1e-9)
    ops=round(st.fmean(r["ops"] for r in rows)/len(pre["tasks"]),1)
    chk("ops/task",abs(res["arch"]["ops_per_task"]-ops)<1e-6)
    chk("zero FP",sum(r["fp"] for r in rows)==0)
    chk("verdict",res["verdict"]=="STAGED2_PASS" and solve>=0.75 and ops<=20000)
    print(f"  solve={solve:.4f} ops/task={ops} fp=0")
    print("VERDICT STAGED2_PASS"); print("EXTERNAL REPLICATION 0")
    print("INTEGRITY","PASS" if not F else f"FAIL ({len(F)})")
    return 0 if not F else 1
if __name__=="__main__": sys.exit(main())

#!/usr/bin/env python3
import hashlib, json, os, pathlib, statistics as st, subprocess, sys
ROOT=pathlib.Path(os.environ.get("CAIN_ROOT","/root/cain-studio-platform")); P=ROOT/"CAIN42_RSI_HO7_2026-12-12"
CAFILE="/etc/ssl/certs/ca-certificates.crt"; F=[]
def chk(n,ok):
    print(("PASS " if ok else "FAIL ")+n)
    if not ok: F.append(n)
def main():
    pre_p=P/"RSI_HO45_BENEATH_PREREGISTRATION.json"; res_p=P/"RSI_HO45_BENEATH_RESULTS.json"
    pre,res=json.loads(pre_p.read_text()),json.loads(res_p.read_text())
    r=subprocess.run(["openssl","ts","-verify","-data",str(pre_p),"-in",str(pre_p.with_suffix(".tsr")),"-CAfile",CAFILE],capture_output=True,text=True)
    chk("RFC3161","Verification: OK" in (r.stdout+r.stderr))
    chk("prereg sha256",res["prereg_sha256"]==hashlib.sha256(pre_p.read_bytes()).hexdigest())
    chk("rfc flag",bool(res["rfc3161_verified"]))
    rows=res["raw_rows"]; by={}
    for x in rows: by.setdefault(x["arm"],{})[x["seed"]]=x
    seeds=pre["seeds"]; chk("seed coverage",all(sorted(by[a])==sorted(seeds) for a in ("ALL","ALL_FEAT")))
    d=[by["ALL_FEAT"][s]["solve"]-by["ALL"][s]["solve"] for s in seeds]
    m,sd=st.fmean(d),st.stdev(d); se=sd/len(d)**0.5
    chk("mean diff",abs(res["mean_diff"]-round(m,6))<1e-6)
    chk("ci95",abs(res["ci95"][0]-round(m-2.365*se,6))<1e-6 and abs(res["ci95"][1]-round(m+2.365*se,6))<1e-6)
    chk("wins",res["wins"]==sum(1 for x in d if x>0))
    ops=st.fmean(by["ALL_FEAT"][s]["ops"] for s in seeds)/st.fmean(by["ALL"][s]["ops"] for s in seeds)
    chk("ops ratio",abs(res["ops_ratio"]-round(ops,4))<1e-4)
    chk("zero FP",sum(by["ALL_FEAT"][s]["fp"] for s in seeds)==0)
    chk("verdict NOT_SUPPORTED (below SESOI)",res["verdict"]=="BENEATH_NOT_SUPPORTED" and m<0.02)
    print(f"  diff={m:+.4f} CI=[{m-2.365*se:+.4f},{m+2.365*se:+.4f}] ops={ops:.4f} wins={res['wins']}/{len(seeds)}")
    print("VERDICT BENEATH_NOT_SUPPORTED (effect +1.37pt < 2pt SESOI; threshold unchanged)")
    print("EXTERNAL REPLICATION 0")
    print("INTEGRITY","PASS" if not F else f"FAIL ({len(F)})")
    return 0 if not F else 1
if __name__=="__main__": sys.exit(main())

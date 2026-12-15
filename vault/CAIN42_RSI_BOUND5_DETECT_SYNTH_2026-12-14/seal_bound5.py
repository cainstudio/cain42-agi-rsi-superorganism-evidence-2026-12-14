#!/usr/bin/env python3
import hashlib,json,pathlib,subprocess,time
H=pathlib.Path(__file__).resolve().parent; K=pathlib.Path("/root/.cain-meta-evo-ed25519.pem")
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
A=["BOUND5_PREREGISTRATION.json","BOUND5_PREREGISTRATION.tsq","BOUND5_PREREGISTRATION.tsr","BOUND5_FREEZE.json","BOUND5_DEV.json","BOUND5_RESULTS.json","REPORT.md","run_bound5.py","verify_bound5_offline.py","VERIFY_LOG.txt","CHECKPOINT.jsonl","seal_bound5.py"]
def h(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def m(hs):
 lv=[hashlib.sha256(b"\x00"+bytes.fromhex(x)).digest() for x in hs]
 while len(lv)>1: lv=[hashlib.sha256(b"\x01"+lv[i]+lv[i+1]).digest() if i+1<len(lv) else lv[i] for i in range(0,len(lv),2)]
 return lv[0].hex()
miss=[f for f in A if not (H/f).exists()]
if miss: raise SystemExit("missing "+str(miss))
pub=subprocess.run(["openssl","pkey","-in",str(K),"-pubout"],capture_output=True,text=True,check=True).stdout
(H/"SIGNING_PUBLIC_KEY.pem").write_text(pub)
e=[{"path":f,"bytes":(H/f).stat().st_size,"sha256":h(H/f)} for f in A]; r=m([x["sha256"] for x in e]); now=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())
man={"schema":"cain42.rfc6962_merkle_manifest.v1","generated_at":now,"organization":"FIRME AI CORPORATION","status_line":S,"study_dir":H.name,"file_count":len(e),"covers_bytes":sum(x["bytes"] for x in e),"merkle_root":r,"key_disclosure":"Internal Ed25519 key; not an external CA signature and not a truth claim.","files":e}
mp=H/"MERKLE_MANIFEST.json"; mp.write_text(json.dumps(man,indent=1)+"\n")
sig=H/"MERKLE_MANIFEST.json.sig"; subprocess.run(["openssl","pkeyutl","-sign","-rawin","-inkey",str(K),"-in",str(mp),"-out",str(sig)],check=True)
v=subprocess.run(["openssl","pkeyutl","-verify","-pubin","-inkey",str(H/"SIGNING_PUBLIC_KEY.pem"),"-rawin","-in",str(mp),"-sigfile",str(sig)],capture_output=True,text=True)
ok=v.returncode==0 and "Signature Verified Successfully" in (v.stdout+v.stderr)
if not ok: raise SystemExit("sig fail")
allf=sorted(p for p in H.iterdir() if p.is_file() and p.name!="SHA256SUMS.txt")
(H/"SHA256SUMS.txt").write_text("".join(f"{h(p)}  {p.name}\n" for p in allf))
(H/"PUBLICATION_LOG.json").write_text(json.dumps({"schema":"cain42.publication_log.v1","generated_at":now,"status_line":S,"directory":H.name,"sealed_files":len(e),"merkle_root":r,"signature_verified_locally":ok,"external_replications":0,"external_review":"NOT OBTAINED","note":"Internal integrity only; no external replication; no AGI/RSI/Level-E upgrade."},indent=1)+"\n")
print("sealed",H.name,len(e),"merkle",r,"sig",ok)

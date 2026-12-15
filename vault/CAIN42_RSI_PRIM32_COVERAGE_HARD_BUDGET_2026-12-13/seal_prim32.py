#!/usr/bin/env python3
import hashlib, json, pathlib, subprocess, time
HERE=pathlib.Path(__file__).resolve().parent
KEY=pathlib.Path('/root/.cain-meta-evo-ed25519.pem')
STATUS='AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED'
ALLOW=['PRIM32_PREREGISTRATION.json','PRIM32_PREREGISTRATION.tsq','PRIM32_PREREGISTRATION.tsr',
 'PRIM32_RESULTS.json','PRIM32_ROWS.json','PRIM32_GATE_TABLE.json','PRIM32_FAILURE_TASKS.json',
 'PRIM32_REPORT.md','PUBLIC_DISCLOSURE.md','PRIM32_EVIDENCE_LEDGER.json',
 'verify_prim32_offline.py','VERIFY_LOG.txt','TAMPER_TEST_RESULTS.json']
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def merkle(hs):
    lv=[hashlib.sha256(b'\x00'+bytes.fromhex(h)).digest() for h in hs]
    while len(lv)>1:
        lv=[hashlib.sha256(b'\x01'+lv[i]+lv[i+1]).digest() if i+1<len(lv) else lv[i] for i in range(0,len(lv),2)]
    return lv[0].hex()
missing=[f for f in ALLOW if not (HERE/f).exists()]
if missing: raise SystemExit(f'missing {missing}')
pub=subprocess.run(['openssl','pkey','-in',str(KEY),'-pubout'],capture_output=True,text=True,check=True).stdout
(HERE/'SIGNING_PUBLIC_KEY.pem').write_text(pub)
entries=[{'path':f,'bytes':(HERE/f).stat().st_size,'sha256':sha(HERE/f)} for f in ALLOW]
root=merkle([e['sha256'] for e in entries]); now=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
man={'schema':'cain42.rfc6962_merkle_manifest.v1','generated_at':now,'organization':'FIRME AI CORPORATION','status_line':STATUS,'study_dir':HERE.name,'file_count':len(entries),'merkle_root':root,'key_disclosure':'Internal FIRME AI CORPORATION Ed25519 key. NOT an external CA signature and NOT a statement of scientific truth.','files':entries}
mp=HERE/'MERKLE_MANIFEST.json'; mp.write_text(json.dumps(man,indent=1)+'\n')
sig=HERE/'MERKLE_MANIFEST.json.sig'
subprocess.run(['openssl','pkeyutl','-sign','-rawin','-inkey',str(KEY),'-in',str(mp),'-out',str(sig)],check=True)
v=subprocess.run(['openssl','pkeyutl','-verify','-pubin','-inkey',str(HERE/'SIGNING_PUBLIC_KEY.pem'),'-rawin','-in',str(mp),'-sigfile',str(sig)],capture_output=True,text=True)
verified=v.returncode==0 and 'Signature Verified Successfully' in (v.stdout+v.stderr)
if not verified: raise SystemExit('sig fail')
log={'schema':'cain42.publication_log.v1','generated_at':now,'status_line':STATUS,'directory':HERE.name,'sealed_files':len(entries),'merkle_root':root,'signature_verified_locally':verified,'prereg_payload_sha256':'3f4d68660416ec6953784ceca24b31f3dd97dc2e822fe7e11d7e0383aeaf7a97','external_replications':0,'external_review':'NOT OBTAINED','verdict':'COVERAGE_AND_INHERITANCE_NOT_SUPPORTED','note':'Negative S4/hard-budget result preserved; default-relative coverage S1/S2/S3 reliability and 48/48 inheritance at 24 ops vs 910. No external replication. No AGI/RSI upgrade.'}
(HERE/'PUBLICATION_LOG.json').write_text(json.dumps(log,indent=1)+'\n')
files=sorted(p for p in HERE.iterdir() if p.is_file() and p.name!='SHA256SUMS.txt')
(HERE/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in files))
print('sealed',len(entries),'merkle',root[:16],'sig',verified)

#!/usr/bin/env python3
"""Zero-CAIN verifier for CAIN-RSI-Bench v1: rebuilds the suite and re-runs the baselines."""
import hashlib, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from cain.rsi_bench.bench import build_suite
from cain.rsi_bench.solvers import run_arm
HERE=pathlib.Path(__file__).resolve().parent
man=json.loads((HERE/'BENCH_MANIFEST.json').read_text())
res=json.loads((HERE/'BENCH_RESULTS.json').read_text())
tasks=build_suite(7)
meta=[{"task_id":t.task_id,"tier":t.tier,"split":t.split,"domain":t.domain,"family":t.family,
       "target":t.meta.get("target"),"noise":t.meta.get("noise"),"decoys":t.meta.get("decoys"),
       "budget_ops":t.budget_ops,"affordable":t.affordable,"n_visible":len(t.visible)} for t in tasks]
errs=[]
sha=hashlib.sha256(json.dumps(meta,sort_keys=True).encode()).hexdigest()
if sha!=man['suite_sha256']: errs.append('suite hash mismatch')
prot=[t for t in tasks if t.split=='protected']
for arm in ('STATIC','RANDOM','HUMAN_BEST','CM_NONREC','ORACLE'):
    got=sum(run_arm(t,arm,seed=7)['correct'] for t in prot)/len(prot)
    want=res['arms'][arm]['overall']['correct']
    if abs(got-want)>1e-12: errs.append(f'{arm} correct {got} != {want}')
print(json.dumps({'suite_sha256':sha,'protected_tasks':len(prot),'errors':errs},indent=1))
print('VERIFY: PASS (0 errors)' if not errs else 'VERIFY: FAIL')
sys.exit(0 if not errs else 1)

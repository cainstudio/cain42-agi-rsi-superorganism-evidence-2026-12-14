#!/usr/bin/env python3
"""Frozen-salt internal rerun of COMP-2's core arms.

Regenerates the exact held-out family (salt 31911), verifies the manifest hash, reruns
ALL10 / NO_3STAGE / 3STAGE_ONLY / FWD with the frozen RNG keys, and compares means to the
published results. This is an internal rerun, not an external replication.
"""
import hashlib
import json
import pathlib
import statistics as st
import sys
from multiprocessing import get_context

REPO = pathlib.Path("/root/cain-studio-platform")
HERE = pathlib.Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(REPO))

from cain.meta_evo_v10 import comp2_depth3 as c  # noqa: E402

pre = json.loads((STUDY / "COMP2_PREREGISTRATION.json").read_text())
res = json.loads((STUDY / "COMP2_RESULTS.json").read_text())
salt = res["confirm_salt"]
tasks = c.make_family(salt, 48)
manifest = [{"task_id": t["task_id"], "domain": t["domain"], "train": t["train"],
             "val": t["val"], "adv": t["adv"], "test": t["test"],
             "hidden_eval": t["hidden_eval"]} for t in tasks]
mh = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()
if mh != pre["family"]["manifest_sha256"]:
    print("REPRO FAIL: manifest hash", mh)
    raise SystemExit(1)

arms = {
    "ALL10": set(c.KEYS),
    "NO_3STAGE": set(c.KEYS) - {"el_three_stage_pipeline_synth"},
    "3STAGE_ONLY": {"el_three_stage_pipeline_synth"},
    "FWD": set(pre["dev_selection"]["fwd_bundle"]),
}
for arm, active in arms.items():
    with get_context("fork").Pool(8) as p:
        rows = p.map(c._bundle_job, [(t, active, arm, i) for i, t in enumerate(tasks)],
                     chunksize=1)
    solve = st.fmean(r["solved"] for r in rows)
    ops = st.fmean(r["ops"] for r in rows)
    exp = res["arms"][arm]
    if abs(solve - exp["solve"]) > 1e-9 or abs(ops - exp["ops"]) > 0.1:
        print(f"REPRO FAIL: {arm} got solve={solve:.6f} ops={ops:.1f}, "
              f"expected {exp['solve']:.6f}/{exp['ops']:.1f}")
        raise SystemExit(1)
    print(f"REPRO OK: {arm} solve={solve:.6f} ops={ops:.1f}")

print("REPRO PASS: ALL10, NO_3STAGE, 3STAGE_ONLY, FWD match the frozen means within 1e-9")

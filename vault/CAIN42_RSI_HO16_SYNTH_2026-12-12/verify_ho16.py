#!/usr/bin/env python3
"""Verifier for RSI-HO-16 (internal recomputation).

Note: this verifier imports the same synthesis module (not a zero-CAIN-import
reimplementation).  It independently re-runs the inference and held-out
evaluation from the frozen seeds and checks TSA + code hashes + results.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import random
import subprocess
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))
from cain.meta_evo_v7.automata_family import build_automata_tasks
from cain.meta_evo_v10.primitive_synth import eval_family, infer_params

OUT = REPO / "CAIN42_RSI_HO16_SYNTH_2026-12-12"
PRE = OUT / "RSI_HO16_PREREGISTRATION.json"
RES = OUT / "RSI_HO16_RESULTS.json"
FAILS = []


def chk(n, ok):
    print(("PASS " if ok else "FAIL ") + n)
    if not ok:
        FAILS.append(n)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def main():
    pre = json.loads(PRE.read_text())
    res = json.loads(RES.read_text())
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE),
                        "-in", str(PRE.with_suffix(".tsr")),
                        "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
                       capture_output=True, text=True)
    chk("timestamp verifies", "Verification: OK" in v.stdout + v.stderr)
    for f, h in pre["code_hashes"].items():
        chk(f"frozen hash {f}", sha(REPO / f) == h)
    chk("prereg sha matches", res["prereg_sha256"] == sha(PRE))
    diag = [next(t for t in build_automata_tasks(sd) if t["task_id"] == "at_final_state") for sd in pre["dev_seeds"]]
    score, a, m, match, total = infer_params(diag)
    held = [t for sd in pre["held_seeds"] for t in build_automata_tasks(sd)]
    inferred = eval_family(held, a, m)
    oracle = eval_family(held, 3, 7)
    rr = random.Random("ho16-confirm-random")
    rand = eval_family(held, rr.choice([2, 4, 5]), rr.choice([3, 5, 11]))
    chk("inference recomputes", res["inference"]["a"] == a and res["inference"]["m"] == m and abs(res["inference"]["score"] - score) < 1e-9)
    chk("inferred rate recomputes", inferred["rate"] == res["inferred_family"]["rate"])
    chk("oracle rate recomputes", oracle["rate"] == res["oracle_family"]["rate"])
    chk("random rate recomputes", rand["rate"] == res["random_family"]["rate"])
    p1 = inferred["rate"] >= 0.90
    p2 = rand["rate"] <= 0.125
    p3 = inferred["rate"] >= oracle["rate"] - 1e-9
    verdict = "SYNTH_PARAM_INFERENCE_SUPPORTED" if (p1 and p2 and p3) else "SYNTH_PARAM_INFERENCE_NOT_SUPPORTED"
    chk("primary gates", p1 and p2 and p3)
    chk("verdict recomputes", verdict == res["verdict"])
    payload = {"schema": "cain42.rsi_ho16.synth.verification.v1",
               "prereg_sha256": sha(PRE), "inference": {"a": a, "m": m, "score": score},
               "inferred_rate": inferred["rate"], "oracle_rate": oracle["rate"],
               "random_rate": rand["rate"], "verdict": verdict, "fails": FAILS,
               "note": "internal recomputation using the same synthesis module; not a zero-import reimplementation"}
    (OUT / "RSI_HO16_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("VERDICT", verdict)
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)})")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Frozen-run driver for RSI-CROSS-INV-1 with a corrected analysis pass.

The first attempt froze a prereg and executed the held jobs, then crashed in the analysis
(a missing-arm key before a robust dict initialization). No results were written. This
driver preserves that failed attempt and runs the same experiment under a fresh prereg with
a robust analysis. The core evaluation is `crossinv1_graph._job`; this file only freezes,
executes and analyses.
"""
import hashlib
import json
import math
import multiprocessing as mp
import pathlib
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))
from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp
from cain.meta_evo_v10 import crossinv1_graph as C

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
ARMS = ("BASE", "BASE_8X", "SYNTH", "RAND", "ABLATE")
N_HELD = 12


def main():
    beacon = get_drand_beacon()
    bb = bytes.fromhex(beacon["randomness"])
    seeds, i = [], 0
    while len(seeds) < N_HELD:
        s = int.from_bytes(hashlib.sha256(bb + b"|crossinv1b|" + i.to_bytes(4, "big")).digest()[:4],
                           "big") % 90000 + 10600
        if s not in seeds:
            seeds.append(s)
        i += 1
    pre = {"schema": "cain42.rsi_crossinv1.preregistration.v2", "status_line": STATUS,
           "organization": "FIRME AI CORPORATION", "study_id": "RSI-CROSS-INV-1-GRAPH",
           "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "question": C.__doc__.strip().splitlines()[0],
           "families": list(C.FAMS), "variants": list(C.VARIANTS), "held_seeds": seeds,
           "budgets": {"BASE": C.B, "BASE_8X": C.B8},
           "arms": list(ARMS),
           "hypotheses": {"H1": "BASE_8X <= 0.10", "H2": "SYNTH >= 0.80",
                          "H3": "SYNTH > RAND p<0.05", "H4": "SYNTH > ABLATE p<0.05",
                          "H5": "zero novelty matches on every task",
                          "H6": "SYNTH ops <= 2.0 * BASE_8X ops"},
           "decision": "CROSS_DOMAIN_PRIMITIVE_INVENTED iff H1-H6; PARTIAL iff H1,H2,H5; "
                       "NOT_SUPPORTED otherwise.",
           "randomness_beacon": beacon,
           "code_hashes": {f: hashlib.sha256((REPO / f).read_bytes()).hexdigest() for f in
                           ("cain/meta_evo_v10/crossinv1_graph.py",
                            "CAIN42_RSI_CROSSINV1_GRAPH_2026-12-13/run_crossinv1.py",
                            "cain/meta_evo_v4/empty_lib_engine_v4.py",
                            "cain/ksr81r/micro_ir.py")}}
    pp = HERE / "CROSSINV1_PREREGISTRATION.json"
    pp.write_text(json.dumps(pre, indent=1) + "\n")
    ts_ok, tsa = tsr_stamp(pp)
    pre_sha = hashlib.sha256(pp.read_bytes()).hexdigest()
    print("prereg", pre_sha[:16], "rfc3161", ts_ok, flush=True)

    jobs = [(f, s, v, a) for f in C.FAMS for s in seeds for v in C.VARIANTS for a in ARMS]
    with mp.get_context("fork").Pool(8, maxtasksperchild=10) as p:
        rows = p.map(C._job, jobs, chunksize=1)
    by = {a: [] for a in ARMS}
    for r in rows:
        by[r["arm"]].append(r)
    print("rows", {a: len(by[a]) for a in ARMS}, flush=True)

    mean = {a: st.fmean(r["solve"] for r in by[a]) for a in ARMS}
    ops = {a: st.fmean(r["ops"] for r in by[a]) for a in ARMS}

    def sign(a, b):
        vals_a = {s: [r["solve"] for r in by[a] if r["seed"] == s] for s in seeds}
        vals_b = {s: [r["solve"] for r in by[b] if r["seed"] == s] for s in seeds}
        w = sum(1 for s in seeds if st.fmean(vals_a[s]) > st.fmean(vals_b[s]))
        l = sum(1 for s in seeds if st.fmean(vals_a[s]) < st.fmean(vals_b[s]))
        n = w + l
        return {"wins": w, "losses": l,
                "p": 1.0 if n == 0 else sum(math.comb(n, k) for k in range(w, n + 1)) / 2 ** n}

    s3, s4 = sign("SYNTH", "RAND"), sign("SYNTH", "ABLATE")
    F = {
        "H1": mean["BASE_8X"] <= 0.10,
        "H2": mean["SYNTH"] >= 0.80,
        "H3": mean["SYNTH"] > mean["RAND"] and s3["p"] < 0.05,
        "H4": mean["SYNTH"] > mean["ABLATE"] and s4["p"] < 0.05,
        "H5": all(r["novelty"] == 0 for r in by["SYNTH"]),
        "H6": ops["SYNTH"] <= 2.0 * ops["BASE_8X"],
    }
    verdict = ("CROSS_DOMAIN_PRIMITIVE_INVENTED" if all(F.values()) else
               "PARTIAL" if (F["H1"] and F["H2"] and F["H5"]) else "NOT_SUPPORTED")
    out = {"schema": "cain42.rsi_crossinv1.results.v1", "status_line": STATUS,
           "study_id": pre["study_id"], "prereg_sha256": pre_sha,
           "rfc3161_verified": ts_ok, "rfc3161_tsa": tsa,
           "held_seeds": seeds, "mean": mean, "ops": ops,
           "sign": {"H3": s3, "H4": s4}, "flags": F, "verdict": verdict,
           "n_rows": len(rows), "external_replications": 0,
           "analysis_driver": "run_crossinv1.py", "raw_rows": rows}
    (HERE / "CROSSINV1_RESULTS.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("mean", "ops", "sign", "flags", "verdict")}, indent=1))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""RSI-AUDIT-2 driver — witness-driven band synthesis.

AUDIT-1 detects an undeclared divergence and abstains. This study tests whether the audit
witness can be used to construct the divergent program:
  `sum(x) + 1 if lo <= len(x) <= hi else sum(x)`
with boundaries inferred by binary search on length.

Primary (12 fresh seeds, two held-out length bands):
  INFER solve >= 0.95, false <= 0.05; each band >= 0.90; ORACLE >= 0.95;
  REFUSE solve <= 0.05; COINCIDENT solve <= 0.05; HEAD false <= 0.01.
The proposed <=2-label repair is an explicit negative sub-hypothesis (INFER2 solve <= 0.10).
"""
from __future__ import annotations

import glob
import hashlib
import json
import pathlib
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))
from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import band_synthesis as B  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze, cp_upper  # noqa: E402

OUT = REPO / "CAIN42_RSI_AUDIT2_BAND_SYNTHESIS_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-AUDIT-2-WITNESS-BAND-SYNTHESIS"
DEV_SEEDS = (99871, 99872, 99873, 99874)
N_TEST, PER = 12, 16
BANDS = {"BAND20_38": (O._band(20, 38), (20, 38)),
         "BAND60_72": (O._band(60, 72), (60, 72))}
ARMS_BAND = ("INFER", "INFER2", "REFUSE", "ORACLE", "EXT16", "NORMAL")
ARMS_BOUND = ("INFER", "INFER2", "REFUSE", "EXT16", "NORMAL")


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def used_seeds():
    out = set()
    for f in glob.glob(str(REPO / "CAIN42_RSI_*" / "**" / "*PREREGISTRATION.json"),
                       recursive=True):
        try:
            d = json.load(open(f))
            if isinstance(d.get("test_seeds"), list):
                out.update(x for x in d["test_seeds"] if isinstance(x, int))
        except Exception:
            pass
    return out


def summarise(rows, arms):
    out = {"n": len(rows)}
    for a in arms:
        rs = [r["arms"][a] for r in rows]
        fc = sum(1 for r in rs if r["false_commit"])
        out[a] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                  "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                  "false_cp95": round(cp_upper(fc, len(rs)), 6),
                  "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                  "labels": round(st.fmean(r["labels"] for r in rs), 3),
                  "probes": round(st.fmean(r["probes"] for r in rs), 3),
                  "band_ops": round(st.fmean(r["band_ops"] for r in rs), 1)}
    return out


def run_seed(seed):
    rows = []
    for name, (fam, tb) in BANDS.items():
        for i in range(PER):
            t = O.build_task(fam, seed * 100 + i)
            rows.append({"seed": seed, "kind": "BAND", "family": name, "i": i,
                         "arms": {a: B.evaluate(t, arm=a, true_band=tb, seed=seed)
                                  for a in ARMS_BAND}})
    for fname in ("COINCIDENT", "HEAD_ONLY"):
        fam = next(f for f in O.families() if f.name == fname)
        for i in range(PER):
            t = O.build_task(fam, seed * 100 + i)
            rows.append({"seed": seed, "kind": fname, "family": fname, "i": i,
                         "arms": {a: B.evaluate(t, arm=a, true_band=None, seed=seed)
                                  for a in ARMS_BOUND}})
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "AUDIT2_PREREGISTRATION.json"
    t0 = time.time()
    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        dev = pre["dev_calibration"]
        print("RESUMED", sha(pre_path)[:16], flush=True)
    else:
        dev_rows = []
        for s in DEV_SEEDS:
            dev_rows.extend(run_seed(s))
        dev = {"n": len(dev_rows),
               "band": summarise([r for r in dev_rows if r["kind"] == "BAND"], ARMS_BAND),
               "coincident": summarise([r for r in dev_rows if r["kind"] == "COINCIDENT"],
                                       ARMS_BOUND),
               "head": summarise([r for r in dev_rows if r["kind"] == "HEAD_ONLY"],
                                 ARMS_BOUND)}
        print("DEV band", json.dumps(dev["band"]["INFER"]), flush=True)
        used = used_seeds()
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|audit2|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in used:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_audit2.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": STUDY,
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Can the AUDIT-1 witness be used to construct the undeclared divergent "
                         "program (a length band) instead of merely refusing?"),
            "prior_generation": ("AUDIT-1: held-out band detection 0.807, false 0.193, but "
                                 "solve 0.000; refusal is not a solve."),
            "mechanism": ("Declared length-ladder audit until sum+1 is observed; binary-search "
                          "the contiguous band boundaries with [1]*L membership probes; commit "
                          "sum+1 on [lo,hi] after checking every label."),
            "audit_ladder": list(B.AUDIT_LADDER), "maxlen": B.MAXLEN,
            "bands": {k: list(v[1]) for k, v in BANDS.items()},
            "dev_calibration": dev, "test_seeds": seeds, "beacon": beacon,
            "sample": {"band_tasks": len(seeds) * len(BANDS) * PER,
                       "coincident_tasks": len(seeds) * PER,
                       "head_tasks": len(seeds) * PER},
            "arms_band": list(ARMS_BAND), "arms_bound": list(ARMS_BOUND),
            "hypotheses": {
                "H1": "INFER pooled solve >= 0.95, false <= 0.05",
                "H2": "INFER solve >= 0.90 on each held-out band",
                "H3": ("the <=2-label repair fails: INFER2 solve <= 0.10 (negative target "
                       "sub-hypothesis)"),
                "H4": "REFUSE solve <= 0.05 (refusal is not a solve)",
                "H5": "ORACLE solve >= 0.95 (upper bound)",
                "H6": "COINCIDENT INFER solve <= 0.05 (f=0 boundary)",
                "H7": "HEAD_ONLY false <= 0.01 (no false alarms)",
                "H8": "INFER labels <= 24 (cost bound)",
            },
            "decision_rule": "AUDIT2_SOLVE_SUPPORTED iff H1,H2,H4,H5,H6,H7.",
            "statistics": ("Clopper-Pearson bounds; 12 fresh seeds x 16 tasks per cell. "
                           "0/384 has CP95 0.00774."),
            "compute_limits": {"max_wall_seconds": 600, "max_tasks": 1000,
                               "no_external_api": True, "no_model_calls": True},
            "protected": ("Fresh drand seeds after dev calibration; all prior preregistration "
                          "seeds excluded; no test data used to tune the mechanism."),
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        print("FROZEN", sha(pre_path), tsa, flush=True)
        (OUT / "AUDIT2_PREREGISTRATION_TSA.json").write_text(
            json.dumps({"verified": ok, "url": tsa}, indent=1) + "\n")

    rows = []
    for s in seeds:
        rows.extend(run_seed(s))
    band = [r for r in rows if r["kind"] == "BAND"]
    coin = [r for r in rows if r["kind"] == "COINCIDENT"]
    head = [r for r in rows if r["kind"] == "HEAD_ONLY"]
    res = {
        "schema": "cain42.rsi_audit2.results.v1", "study_id": STUDY, "status_line": STATUS,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "prereg_sha256": sha(pre_path), "test_seeds": seeds,
        "band": summarise(band, ARMS_BAND),
        "per_band": {k: summarise([r for r in band if r["family"] == k], ARMS_BAND)
                     for k in BANDS},
        "coincident": summarise(coin, ARMS_BOUND),
        "head": summarise(head, ARMS_BOUND),
        "compute": {"wall_seconds": round(time.time() - t0, 1), "task_rows": len(rows),
                    "arm_evaluations": sum(len(r["arms"]) for r in rows),
                    "primitive_applications": int(sum(a["ops"] for r in rows
                                                      for a in r["arms"].values())),
                    "model_calls": 0, "external_api_calls": 0},
        "raw_rows": rows,
    }
    b = res["band"]
    h1 = b["INFER"]["solve"] >= 0.95 and b["INFER"]["false_rate"] <= 0.05
    h2 = all(res["per_band"][k]["INFER"]["solve"] >= 0.90 for k in BANDS)
    h3 = b["INFER2"]["solve"] <= 0.10
    h4 = b["REFUSE"]["solve"] <= 0.05
    h5 = b["ORACLE"]["solve"] >= 0.95
    h6 = res["coincident"]["INFER"]["solve"] <= 0.05
    h7 = res["head"]["NORMAL"]["false_rate"] <= 0.01 and res["head"]["INFER"]["false_rate"] <= 0.01
    h8 = b["INFER"]["labels"] <= 24
    verdict = "AUDIT2_SOLVE_SUPPORTED" if all([h1, h2, h4, h5, h6, h7]) else "NOT_SUPPORTED"
    res["verdicts"] = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6,
                       "H7": h7, "H8": h8, "VERDICT": verdict}
    (OUT / "AUDIT2_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["verdicts"], indent=1))
    print("band", json.dumps({a: b[a] for a in ARMS_BAND}, indent=1))
    print("coincident", json.dumps({a: res["coincident"][a] for a in ARMS_BOUND}, indent=1))
    print("done", res["compute"]["wall_seconds"], "s")


if __name__ == "__main__":
    main()

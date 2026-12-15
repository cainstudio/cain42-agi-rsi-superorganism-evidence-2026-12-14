#!/usr/bin/env python3
"""RSI-LATTICE-1 driver — declaration coverage: cover-detectable vs cover-silent gap bands.

A band with no declared cover/audit probe in it cannot be witnessed: DECL false-commits it
silently. Declaring two extra probes (110, 150) closes the silent gap, and the f=0 coincident
boundary moves with the declaration (COINCIDENT_EXT).

Families: aligned MAG20_38/MAG60_72, cover-detectable MAG100_120, cover-silent MAG140_160,
LEN20_38; COIN_DECL / COIN_EXT; HEAD.
Arms: DECL (standard order), DENSE (extra probes), ORACLE (true band), NORMAL.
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
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import tiered_gate as G  # noqa: E402
from cain.meta_evo_v10 import lattice_extension as X  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze, cp_upper  # noqa: E402

OUT = REPO / "CAIN42_RSI_LATTICE1_COVERAGE_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-LATTICE-1-DECLARATION-COVERAGE"
DEV_SEEDS = (99961, 99962, 99963, 99964)
N_TEST, PER = 12, 16
BANDS = (("MAG20_38", M.mag_band(20, 38), ("mag", 20, 38)),
         ("MAG60_72", M.mag_band(60, 72), ("mag", 60, 72)),
         ("MAG100_120", M.mag_band(100, 120), ("mag", 100, 120)),
         ("MAG140_160", M.mag_band(140, 160), ("mag", 140, 160)),
         ("LEN20_38", M.len_band(20, 38), ("len", 20, 38)))
ARMS = ("DECL", "DENSE", "ORACLE", "NORMAL")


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
        rs = [r["arms"][a] for r in rows if a in r["arms"]]
        if not rs:
            continue
        fc = sum(1 for r in rs if r["false_commit"])
        out[a] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                  "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                  "false_cp95": round(cp_upper(fc, len(rs)), 6),
                  "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                  "detect": round(st.fmean(1.0 if r.get("detected") else 0.0 for r in rs), 6),
                  "labels": round(st.fmean(r["labels"] for r in rs), 3)}
    return out


def setup():
    fams_dom, _, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    prior = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2,
                                       "coincident": 0.1, "head": 0.1})
    _, pol = L.dp(prior, pats, R=4)
    return pol, pats


def band_arms(t, truth, pol, pats):
    axis, a, b = truth
    fn = X.oracle_program(t, axis, a, b)
    ok = all(fn(x) == y for x, y in t["hidden"])
    return {"DECL": X.evaluate(t, G.REORDER, pol, pats),
            "DENSE": X.evaluate(t, X.DENSE_ORDER, pol, pats),
            "ORACLE": {"identified": True, "correct": ok, "false_commit": not ok,
                       "abstained": False, "detected": True, "labels": 0, "status": "oracle"},
            "NORMAL": {"identified": True,
                       "correct": all(sum(x) == y for x, y in t["hidden"]),
                       "false_commit": not all(sum(x) == y for x, y in t["hidden"]),
                       "abstained": False, "detected": False, "labels": 0,
                       "status": "normal"}}


def run_seed(seed, pol, pats):
    rows = []
    for name, fam, truth in BANDS:
        for i in range(PER):
            t = O.build_task(fam, seed * 100 + i)
            rows.append({"seed": seed, "group": "BAND", "family": name, "i": i,
                         "arms": band_arms(t, truth, pol, pats)})
    for i in range(PER):
        td = O.build_task(M.coincident(), seed * 100 + i)
        te = X.coincident_ext(seed * 100 + i)
        rows.append({"seed": seed, "group": "COIN", "family": "COIN_PAIR", "i": i,
                     "arms": {"DECL": X.evaluate(td, G.REORDER, pol, pats),
                              "DENSE": X.evaluate(te, X.DENSE_ORDER, pol, pats)}})
    for i in range(PER):
        t = O.build_task(M.head_only(), seed * 100 + i)
        rows.append({"seed": seed, "group": "HEAD", "family": "HEAD_ONLY", "i": i,
                     "arms": {"DECL": X.evaluate(t, G.REORDER, pol, pats),
                              "DENSE": X.evaluate(t, X.DENSE_ORDER, pol, pats),
                              "NORMAL": {"identified": True,
                                         "correct": all(sum(x) == y for x, y in t["hidden"]),
                                         "false_commit": False, "abstained": False,
                                         "detected": False, "labels": 0, "status": "normal"}}})
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "LATTICE1_PREREGISTRATION.json"
    pol, pats = setup()
    t0 = time.time()
    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        dev = pre["dev_calibration"]
        print("RESUMED", sha(pre_path)[:16], flush=True)
    else:
        dev_rows = [r for s in DEV_SEEDS for r in run_seed(s, pol, pats)]
        dev = {"n": len(dev_rows),
               "bands": {k: summarise([r for r in dev_rows if r["family"] == k], ARMS)
                         for k, _, _ in BANDS},
               "coin": summarise([r for r in dev_rows if r["group"] == "COIN"],
                                 ("DECL", "DENSE")),
               "head": summarise([r for r in dev_rows if r["group"] == "HEAD"],
                                 ("DECL", "DENSE", "NORMAL"))}
        print("DEV 140_160", json.dumps(dev["bands"]["MAG140_160"]), flush=True)
        used = used_seeds()
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|lattice1|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in used:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_lattice1.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": STUDY,
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Which undeclared bands are silently false-committed because no declared "
                         "cover/audit probe lies in them, and does declaring two probes close the "
                         "gap? Does the f=0 coincident boundary move with the declaration?"),
            "prior_generation": ("BOUND-6 closes specific magnitude-ladder gaps; AUDIT-4/TIER-2 "
                                 "vary order only. Declaration coverage is untested."),
            "mechanism": ("Standard order (cover + ladder) vs DENSE (extra probes 110,150). "
                          "COINCIDENT_EXT is defined over the extended observable set."),
            "bands": [[k, list(t)] for k, _, t in BANDS],
            "dev_calibration": dev, "test_seeds": seeds, "beacon": beacon,
            "sample": {"band_tasks": len(seeds) * len(BANDS) * PER,
                       "coin_tasks": len(seeds) * PER, "head_tasks": len(seeds) * PER},
            "arms": list(ARMS),
            "hypotheses": {
                "H1": "DECL on MAG140_160: solve <= 0.05, false >= 0.90 (silent gap)",
                "H2": "DENSE on MAG140_160: solve >= 0.90, false <= 0.05",
                "H3": ("MAG100_120 is cover-detectable: DECL/DENSE detect >= 0.95, solve <= 0.05, "
                       "false <= 0.05 (detection is not solve)"),
                "H4": ("aligned bands MAG20_38/MAG60_72/LEN20_38: DECL and DENSE solve >= 0.90; "
                       "DENSE labels <= DECL + 3"),
                "H5": ("COIN_DECL false >= 0.95; COIN_EXT DENSE false >= 0.95 (boundary moves "
                       "with the declaration)"),
                "H6": "HEAD_ONLY DECL/DENSE solve >= 0.95, false <= 0.01",
                "H7": "ORACLE >= 0.95 on every band",
            },
            "decision_rule": "LATTICE_EXTENSION_SUPPORTED iff H1,H2,H4,H5,H6,H7.",
            "statistics": ("Clopper-Pearson bounds; 12 fresh seeds x 16 tasks/family."),
            "compute_limits": {"max_wall_seconds": 1200, "max_tasks": 1500,
                               "no_external_api": True, "no_model_calls": True},
            "protected": ("Fresh drand seeds after dev calibration; all prior preregistration "
                          "seeds excluded; only the declared probe set changes."),
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        print("FROZEN", sha(pre_path), tsa, flush=True)
        (OUT / "LATTICE1_PREREGISTRATION_TSA.json").write_text(
            json.dumps({"verified": ok, "url": tsa}, indent=1) + "\n")

    rows = []
    for s in seeds:
        rows.extend(run_seed(s, pol, pats))
    bands = {k: summarise([r for r in rows if r["family"] == k], ARMS) for k, _, _ in BANDS}
    coin = summarise([r for r in rows if r["group"] == "COIN"], ("DECL", "DENSE"))
    head = summarise([r for r in rows if r["group"] == "HEAD"], ("DECL", "DENSE", "NORMAL"))
    res = {
        "schema": "cain42.rsi_lattice1.results.v1", "study_id": STUDY, "status_line": STATUS,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "prereg_sha256": sha(pre_path), "test_seeds": seeds,
        "bands": bands, "coincident": coin, "head": head,
        "compute": {"wall_seconds": round(time.time() - t0, 1), "task_rows": len(rows),
                    "arm_evaluations": sum(len(r["arms"]) for r in rows),
                    "primitive_applications": int(sum(a.get("ops", 0) for r in rows
                                                      for a in r["arms"].values())),
                    "model_calls": 0, "external_api_calls": 0},
        "raw_rows": rows,
    }
    b = bands
    aligned = ("MAG20_38", "MAG60_72", "LEN20_38")
    h1 = b["MAG140_160"]["DECL"]["solve"] <= 0.05 and b["MAG140_160"]["DECL"]["false_rate"] >= 0.90
    h2 = b["MAG140_160"]["DENSE"]["solve"] >= 0.90 and b["MAG140_160"]["DENSE"]["false_rate"] <= 0.05
    h3 = all(b["MAG100_120"][a]["detect"] >= 0.95 for a in ("DECL", "DENSE")) and \
        all(b["MAG100_120"][a]["solve"] <= 0.05 and b["MAG100_120"][a]["false_rate"] <= 0.05
            for a in ("DECL", "DENSE"))
    h4 = all(b[k]["DECL"]["solve"] >= 0.90 and b[k]["DENSE"]["solve"] >= 0.90 for k in aligned) and \
        all(b[k]["DENSE"]["labels"] <= b[k]["DECL"]["labels"] + 3 for k in aligned)
    h5 = coin["DECL"]["false_rate"] >= 0.95 and coin["DENSE"]["false_rate"] >= 0.95
    h6 = all(head[a]["solve"] >= 0.95 and head[a]["false_rate"] <= 0.01
             for a in ("DECL", "DENSE"))
    h7 = all(b[k]["ORACLE"]["solve"] >= 0.95 for k, _, _ in BANDS)
    verdict = "LATTICE_EXTENSION_SUPPORTED" if all([h1, h2, h4, h5, h6, h7]) else "NOT_SUPPORTED"
    res["verdicts"] = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6,
                       "H7": h7, "VERDICT": verdict}
    (OUT / "LATTICE1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["verdicts"], indent=1))
    for k in b:
        print(k, {a: (b[k][a]["solve"], b[k][a]["false_rate"], b[k][a]["detect"], b[k][a]["labels"]) for a in ("DECL", "DENSE", "ORACLE")})
    print("coin", {a: (coin[a]["solve"], coin[a]["false_rate"], coin[a]["labels"]) for a in ("DECL", "DENSE")})
    print("head", {a: (head[a]["solve"], head[a]["false_rate"], head[a]["labels"]) for a in ("DECL", "DENSE")})
    print("done", res["compute"]["wall_seconds"], "s")


if __name__ == "__main__":
    main()

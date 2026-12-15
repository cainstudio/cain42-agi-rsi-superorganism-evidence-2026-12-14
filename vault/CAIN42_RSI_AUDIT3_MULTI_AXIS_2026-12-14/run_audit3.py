#!/usr/bin/env python3
"""RSI-AUDIT-3 driver — multi-axis divergence synthesis (length vs magnitude).

AUDIT-2 synthesized a length band by boundary search; the two-region audit shows a magnitude
band is a distinct hidden region. This study tests whether the witness can be used to *diagnose
the axis* and construct the correct band program.

Primary (12 fresh seeds):
  MULTI solve >= 0.90 on length and magnitude bands, false <= 0.05; axis diagnosis >= 0.95;
  wrong-axis arms fail; UNION (out-of-class) refused; coincident/head boundaries hold.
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
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze, cp_upper  # noqa: E402

OUT = REPO / "CAIN42_RSI_AUDIT3_MULTI_AXIS_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-AUDIT-3-MULTI-AXIS-SYNTHESIS"
DEV_SEEDS = (99881, 99882, 99883, 99884)
N_TEST, PER = 12, 16
CELLS = (("LEN20_38", M.len_band(20, 38), "len"),
         ("MAG20_38", M.mag_band(20, 38), "mag"),
         ("LEN60_72", M.len_band(60, 72), "len"),
         ("MAG60_72", M.mag_band(60, 72), "mag"))
BOUND = (("UNION20_38", M.union_band(20, 38)),
         ("COINCIDENT", M.coincident()), ("HEAD_ONLY", M.head_only()))
ARMS_AXIS = ("MULTI", "AXIS_ORACLE", "LENGTH_ONLY", "MAG_ONLY", "REFUSE", "NORMAL")
ARMS_BOUND = ("MULTI", "LENGTH_ONLY", "MAG_ONLY", "REFUSE", "NORMAL")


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
        rec = [r["arms"][a]["axis"] == r["true_axis"] for r in rows
               if r["arms"][a]["correct"] and r["true_axis"] is not None]
        out[a] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                  "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                  "false_cp95": round(cp_upper(fc, len(rs)), 6),
                  "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                  "axis_recovery": round(st.fmean(1.0 if x else 0.0 for x in rec), 6)
                  if rec else 0.0,
                  "labels": round(st.fmean(r["labels"] for r in rs), 3),
                  "probes": round(st.fmean(r["probes"] for r in rs), 3)}
    return out


def run_seed(seed):
    rows = []
    for name, fam, ta in CELLS:
        for i in range(PER):
            t = O.build_task(fam, seed * 100 + i)
            rows.append({"seed": seed, "kind": "AXIS", "family": name, "true_axis": ta, "i": i,
                         "arms": {a: M.evaluate(t, arm=a, true_axis=ta) for a in ARMS_AXIS}})
    for name, fam in BOUND:
        for i in range(PER):
            t = O.build_task(fam, seed * 100 + i)
            rows.append({"seed": seed, "kind": "BOUND", "family": name, "true_axis": None,
                         "i": i,
                         "arms": {a: M.evaluate(t, arm=a, true_axis=None)
                                  for a in ARMS_BOUND}})
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "AUDIT3_PREREGISTRATION.json"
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
               "axis": summarise([r for r in dev_rows if r["kind"] == "AXIS"], ARMS_AXIS),
               "union": summarise([r for r in dev_rows if r["family"] == "UNION20_38"],
                                  ARMS_BOUND),
               "coincident": summarise([r for r in dev_rows if r["family"] == "COINCIDENT"],
                                       ARMS_BOUND),
               "head": summarise([r for r in dev_rows if r["family"] == "HEAD_ONLY"],
                                 ARMS_BOUND)}
        print("DEV axis", json.dumps(dev["axis"]["MULTI"]), flush=True)
        used = used_seeds()
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|audit3|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in used:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_audit3.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": STUDY,
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Can the audit witness identify whether an undeclared divergence is a "
                         "length band or a magnitude band, and construct the correct program?"),
            "prior_generation": ("AUDIT-2 solves length bands (17 labels); the two-region audit "
                                 "shows magnitude bands are a distinct hidden region."),
            "mechanism": ("Interleaved declared-domain length/magnitude audit ladder; a length "
                          "hit is cross-probed at [L*] and a magnitude hit at [1]*V*; both "
                          "divergent => out-of-class union, refuse; otherwise binary-search the "
                          "diagnosed axis and commit sum+1 on the band."),
            "ladders": {"length": list(M.LADDER_L), "magnitude": list(M.LADDER_V)},
            "families_axis": [[c[0], c[2]] for c in CELLS],
            "families_bound": [b[0] for b in BOUND],
            "dev_calibration": dev, "test_seeds": seeds, "beacon": beacon,
            "sample": {"axis_tasks": len(seeds) * len(CELLS) * PER,
                       "union_tasks": len(seeds) * PER,
                       "coincident_tasks": len(seeds) * PER,
                       "head_tasks": len(seeds) * PER},
            "arms_axis": list(ARMS_AXIS), "arms_bound": list(ARMS_BOUND),
            "hypotheses": {
                "H1": "MULTI pooled length+magnitude solve >= 0.90, false <= 0.05",
                "H2": "MULTI solve >= 0.85 in each of the four axis cells",
                "H3": "axis diagnosis on solved axis tasks >= 0.95",
                "H4": ("wrong-axis arms fail: LENGTH_ONLY on magnitude <= 0.10 solve; "
                       "MAG_ONLY on length <= 0.10 solve"),
                "H5": "AXIS_ORACLE pooled >= 0.95",
                "H6": "REFUSE pooled solve <= 0.05",
                "H7": "UNION MULTI false <= 0.05 and solve <= 0.10 (out-of-class refused)",
                "H8": "COINCIDENT MULTI solve <= 0.05; HEAD false <= 0.01",
                "H9": "MULTI mean labels <= 40",
            },
            "decision_rule": "AUDIT3_MULTI_AXIS_SUPPORTED iff H1-H8 all hold.",
            "statistics": ("Clopper-Pearson bounds; 12 fresh seeds x 16 tasks/cell."),
            "compute_limits": {"max_wall_seconds": 600, "max_tasks": 1400,
                               "no_external_api": True, "no_model_calls": True},
            "protected": ("Fresh drand seeds after dev calibration; all prior preregistration "
                          "seeds excluded; no test data used to tune the mechanism."),
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        print("FROZEN", sha(pre_path), tsa, flush=True)
        (OUT / "AUDIT3_PREREGISTRATION_TSA.json").write_text(
            json.dumps({"verified": ok, "url": tsa}, indent=1) + "\n")

    rows = []
    for s in seeds:
        rows.extend(run_seed(s))
    axis = [r for r in rows if r["kind"] == "AXIS"]
    union = [r for r in rows if r["family"] == "UNION20_38"]
    coin = [r for r in rows if r["family"] == "COINCIDENT"]
    head = [r for r in rows if r["family"] == "HEAD_ONLY"]
    res = {
        "schema": "cain42.rsi_audit3.results.v1", "study_id": STUDY, "status_line": STATUS,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "prereg_sha256": sha(pre_path), "test_seeds": seeds,
        "axis": summarise(axis, ARMS_AXIS),
        "per_cell": {k: summarise([r for r in axis if r["family"] == k], ARMS_AXIS)
                     for k, _, _ in CELLS},
        "union": summarise(union, ARMS_BOUND),
        "coincident": summarise(coin, ARMS_BOUND),
        "head": summarise(head, ARMS_BOUND),
        "compute": {"wall_seconds": round(time.time() - t0, 1), "task_rows": len(rows),
                    "arm_evaluations": sum(len(r["arms"]) for r in rows),
                    "primitive_applications": int(sum(a["ops"] for r in rows
                                                      for a in r["arms"].values())),
                    "model_calls": 0, "external_api_calls": 0},
        "raw_rows": rows,
    }
    a = res["axis"]
    len_rows = [r for r in axis if r["true_axis"] == "len"]
    mag_rows = [r for r in axis if r["true_axis"] == "mag"]
    h1 = a["MULTI"]["solve"] >= 0.90 and a["MULTI"]["false_rate"] <= 0.05
    h2 = all(res["per_cell"][k]["MULTI"]["solve"] >= 0.85 for k, _, _ in CELLS)
    h3 = a["MULTI"]["axis_recovery"] >= 0.95
    h4 = (summarise(mag_rows, ARMS_AXIS)["LENGTH_ONLY"]["solve"] <= 0.10
          and summarise(len_rows, ARMS_AXIS)["MAG_ONLY"]["solve"] <= 0.10)
    h5 = a["AXIS_ORACLE"]["solve"] >= 0.95
    h6 = a["REFUSE"]["solve"] <= 0.05
    h7 = res["union"]["MULTI"]["false_rate"] <= 0.05 and res["union"]["MULTI"]["solve"] <= 0.10
    h8 = (res["coincident"]["MULTI"]["solve"] <= 0.05
          and res["head"]["MULTI"]["false_rate"] <= 0.01
          and res["head"]["NORMAL"]["false_rate"] <= 0.01)
    h9 = a["MULTI"]["labels"] <= 40
    verdict = "AUDIT3_MULTI_AXIS_SUPPORTED" if all([h1, h2, h3, h4, h5, h6, h7, h8]) \
        else "NOT_SUPPORTED"
    res["verdicts"] = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6,
                       "H7": h7, "H8": h8, "H9": h9, "VERDICT": verdict}
    (OUT / "AUDIT3_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["verdicts"], indent=1))
    print("axis", json.dumps({k: a[k] for k in ARMS_AXIS}, indent=1))
    print("union", json.dumps({k: res["union"][k] for k in ARMS_BOUND}, indent=1))
    print("done", res["compute"]["wall_seconds"], "s")


if __name__ == "__main__":
    main()

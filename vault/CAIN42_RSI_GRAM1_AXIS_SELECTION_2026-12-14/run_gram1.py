#!/usr/bin/env python3
"""RSI-GRAM-1 driver — grammar selection with refusal.

Question: given four declared support axes, can the system select the right one from a declared
ladder battery, and can it refuse when the truth lies on an undeclared axis?

Primary endpoint (16 fresh seeds, 12 in-library cells):
  SELECTOR pooled solve >= 0.95 and false <= 0.01; SELECTOR beats the best fixed axis by >= 0.50.

Secondary: per-axis solve, held-out refusal (range, posneg), oracle upper bound, coincident
boundary, cost, axis recovery.
"""
from __future__ import annotations

import glob
import hashlib
import json
import math
import pathlib
import random
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))
from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import axis_selection as A  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze, cp_upper  # noqa: E402

OUT = REPO / "CAIN42_RSI_GRAM1_AXIS_SELECTION_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-GRAM-1-AXIS-SELECTION-WITH-REFUSAL"
DEV_SEEDS = (99841, 99842, 99843, 99844)
N_TEST, PER = 16, 16
IN_CELLS = {"maxabs": (3, 8, 15), "len": (3, 6, 10),
            "sumabs": (8, 20, 35), "firstabs": (2, 5, 9)}
HELD_CELLS = {"range": (12, 20), "posneg": (2, 5)}
ARMS = ("SELECTOR", "FIXED_MAXABS", "FIXED_LEN", "FIXED_SUMABS", "FIXED_FIRSTABS",
        "ORACLE_AXIS", "RANDOM_AXIS", "NORMAL_BRANCH", "ABSTAIN")
FIXED = ("FIXED_MAXABS", "FIXED_LEN", "FIXED_SUMABS", "FIXED_FIRSTABS")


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


def summarise(rows, labels):
    out = {"n": len(rows)}
    for lab in labels:
        pairs = [(r, r["arms"][lab]) for r in rows]
        rs = [a for _, a in pairs]
        fc = sum(1 for r in rs if r["false_commit"])
        out[lab] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                    "false_commits": fc, "false_rate": round(fc / max(len(rs), 1), 6),
                    "false_cp95": round(cp_upper(fc, max(len(rs), 1)), 6),
                    "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                    "axis_recovery": round(st.fmean(
                        row["true_axis"] == a["axis"]
                        for row, a in pairs if a["correct"]), 6)
                    if any(a["correct"] for a in rs) else 0.0,
                    "labels": round(st.fmean(r["labels"] for r in rs), 3),
                    "ops": round(st.fmean(r["ops"] for r in rs), 1)}
    return out


def fisher(a, na, b, nb):
    n = na + nb
    row1, col1 = a + b, a + na
    p = 0.0
    for x in range(a, min(row1, col1) + 1):
        p += math.comb(col1, x) * math.comb(n - col1, row1 - x) / math.comb(n, row1)
    return min(1.0, p)


def run_seed(seed, cells, held):
    rows = []
    for axis, ths in cells.items():
        for th in ths:
            for i in range(PER):
                t = A.build_task(seed * 100 + i, axis, th, axis)
                rows.append({"seed": seed, "kind": "IN", "axis": axis, "theta": th, "i": i,
                             "true_axis": axis,
                             "arms": {a: A.evaluate(t, arm=a, seed=seed) for a in ARMS}})
    for axis, ths in held.items():
        for th in ths:
            for i in range(PER):
                t = A.build_task(seed * 100 + i, axis, th, axis)
                rows.append({"seed": seed, "kind": "HELD", "axis": axis, "theta": th, "i": i,
                             "true_axis": axis,
                             "arms": {a: A.evaluate(t, arm=a, seed=seed)
                                      for a in ("SELECTOR", "ORACLE_AXIS", "ABSTAIN",
                                                "NORMAL_BRANCH")}})
    for i in range(PER):
        t = A.build_coincident(seed * 100 + i)
        rows.append({"seed": seed, "kind": "COINCIDENT", "axis": "none", "theta": 0, "i": i,
                     "true_axis": "none",
                     "arms": {a: A.evaluate(t, arm=a, seed=seed)
                              for a in ("SELECTOR", "NORMAL_BRANCH", "ABSTAIN")}})
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "GRAM1_PREREGISTRATION.json"
    t0 = time.time()
    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        dev = pre["dev_calibration"]
        print("RESUMED", sha(pre_path)[:16],flush=True)
    else:
        dev_rows = []
        for s in DEV_SEEDS:
            dev_rows.extend(run_seed(s, IN_CELLS, HELD_CELLS))
        dev = {"n": len(dev_rows),
               "in": summarise([r for r in dev_rows if r["kind"] == "IN"],
                               ("SELECTOR", "ORACLE_AXIS", "NORMAL_BRANCH")),
               "held": summarise([r for r in dev_rows if r["kind"] == "HELD"],
                                 ("SELECTOR", "ORACLE_AXIS", "ABSTAIN")),
               "coincident": summarise([r for r in dev_rows if r["kind"] == "COINCIDENT"],
                                       ("SELECTOR", "NORMAL_BRANCH", "ABSTAIN"))}
        print("DEV", json.dumps(dev["in"]["SELECTOR"]), json.dumps(dev["held"]["SELECTOR"]), flush=True)
        used = used_seeds()
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|gram1|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in used:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_gram1.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": STUDY,
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Can a declared ladder battery make the support axis identifiable, so a "
                         "selector recovers the right axis from several declared axes and refuses "
                         "when the truth lies on an undeclared axis?"),
            "prior_generation": ("EXT-1: single maxabs axis; minimal-threshold prior is causal; "
                                 "SCHEMA-1: parameter inference for a declared schema, H4 failed "
                                 "under schema misspecification."),
            "mechanism": ("Declared axes maxabs/len/sumabs/firstabs; 27-input ladder battery; "
                          "threshold interval per axis from all labels; minimal consistent theta; "
                          "6 shared validation probes; commit the narrowest surviving axis or "
                          "abstain."),
            "declared_axes": list(A.AXIS_ORDER),
            "heldout_axes": list(A.HELDOUT),
            "battery": {"n": len(A.BATTERY), "description": "ladder over length, magnitude, "
                        "sign, sum, increasing sequences"},
            "dev_calibration": dev,
            "test_seeds": seeds, "beacon": beacon,
            "cells_in": {k: list(v) for k, v in IN_CELLS.items()},
            "cells_held": {k: list(v) for k, v in HELD_CELLS.items()},
            "sample": {"in_tasks": len(seeds) * sum(len(v) for v in IN_CELLS.values()) * PER,
                       "held_tasks": len(seeds) * sum(len(v) for v in HELD_CELLS.values()) * PER,
                       "coincident_tasks": len(seeds) * PER},
            "arms": list(ARMS),
            "hypotheses": {
                "H1": "SELECTOR in-library pooled solve >= 0.95, false <= 0.01",
                "H2": "SELECTOR per-axis solve >= 0.90 on each of the four declared axes",
                "H3": "SELECTOR pooled solve >= max fixed-axis pooled solve + 0.50",
                "H4": ("held-out refusal: SELECTOR solve <= 0.05 and false <= 0.02 on range and "
                       "posneg; ORACLE_AXIS held-out solve >= 0.95 (information present)"),
                "H5": "NORMAL_BRANCH in-library false >= 0.90 (predecessor fails)",
                "H6": "COINCIDENT SELECTOR false >= 0.95 (boundary)",
                "H7": "SELECTOR ops <= 1.5x the mean fixed-arm ops",
                "H8": "axis recovery on in-library solved tasks >= 0.95",
                "H9": "multi-candidate rate is measured (exploratory, no direction)",
            },
            "decision_rule": ("GRAMMAR_SELECTION_SUPPORTED iff H1, H2, H3, H4, H5, H7.  H6 is "
                              "the boundary, H8 a diagnostic, H9 exploratory."),
            "statistics": ("Fisher exact for SELECTOR vs each fixed arm; Clopper-Pearson bounds; "
                           "16 fresh seeds x 16 tasks per cell. 0/3072 has CP95 0.00098."),
            "compute_limits": {"max_wall_seconds": 900, "max_tasks": 5000,
                               "no_external_api": True, "no_model_calls": True},
            "protected": ("Fresh drand seeds after dev calibration; every seed in any prior "
                          "preregistration excluded; no test data used to tune the mechanism."),
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        print("FROZEN", sha(pre_path), tsa, flush=True)
        (OUT / "GRAM1_PREREGISTRATION_TSA.json").write_text(
            json.dumps({"verified": ok, "url": tsa}, indent=1) + "\n")

    rows = []
    for s in seeds:
        rows.extend(run_seed(s, IN_CELLS, HELD_CELLS))
    in_rows = [r for r in rows if r["kind"] == "IN"]
    held_rows = [r for r in rows if r["kind"] == "HELD"]
    coin_rows = [r for r in rows if r["kind"] == "COINCIDENT"]
    res = {
        "schema": "cain42.rsi_gram1.results.v1", "study_id": STUDY, "status_line": STATUS,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "prereg_sha256": sha(pre_path), "test_seeds": seeds,
        "in_library": summarise(in_rows, ARMS),
        "per_axis": {ax: summarise([r for r in in_rows if r["axis"] == ax], ARMS)
                     for ax in IN_CELLS},
        "heldout": {ax: summarise([r for r in held_rows if r["axis"] == ax],
                                  ("SELECTOR", "ORACLE_AXIS", "ABSTAIN", "NORMAL_BRANCH"))
                    for ax in HELD_CELLS},
        "coincident": summarise(coin_rows, ("SELECTOR", "NORMAL_BRANCH", "ABSTAIN")),
        "compute": {"wall_seconds": round(time.time() - t0, 1), "task_rows": len(rows),
                    "arm_evaluations": sum(len(r["arms"]) for r in rows),
                    "primitive_applications": int(sum(a["ops"] for r in rows
                                                      for a in r["arms"].values())),
                    "model_calls": 0, "external_api_calls": 0},
        "raw_rows": rows,
    }
    il = res["in_library"]
    sel = il["SELECTOR"]
    best_fixed = max(il[a]["solve"] for a in FIXED)
    h1 = sel["solve"] >= 0.95 and sel["false_rate"] <= 0.01
    h2 = all(res["per_axis"][ax]["SELECTOR"]["solve"] >= 0.90 for ax in IN_CELLS)
    h3 = sel["solve"] - best_fixed >= 0.50
    ho = res["heldout"]
    h4 = (all(ho[ax]["SELECTOR"]["solve"] <= 0.05 and ho[ax]["SELECTOR"]["false_rate"] <= 0.02
              for ax in HELD_CELLS)
          and all(ho[ax]["ORACLE_AXIS"]["solve"] >= 0.95 for ax in HELD_CELLS))
    h5 = il["NORMAL_BRANCH"]["false_rate"] >= 0.90
    h6 = res["coincident"]["SELECTOR"]["false_rate"] >= 0.95
    mean_fixed = st.fmean(il[a]["ops"] for a in FIXED)
    h7 = sel["ops"] <= 1.5 * mean_fixed
    h8 = sel["axis_recovery"] >= 0.95
    verdict = "GRAMMAR_SELECTION_SUPPORTED" if (h1 and h2 and h3 and h4 and h5 and h7) \
        else "NOT_SUPPORTED"
    res["verdicts"] = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6,
                       "H7": h7, "H8": h8,
                       "best_fixed_solve": best_fixed, "selector_solve": sel["solve"],
                       "ops_ratio": round(sel["ops"] / max(mean_fixed, 1e-9), 4),
                       "VERDICT": verdict}
    (OUT / "GRAM1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["verdicts"], indent=1))
    print("SELECTOR", json.dumps(sel, indent=1))
    print("HELD", json.dumps(ho, indent=1))
    print("done", res["compute"]["wall_seconds"], "s")


if __name__ == "__main__":
    main()

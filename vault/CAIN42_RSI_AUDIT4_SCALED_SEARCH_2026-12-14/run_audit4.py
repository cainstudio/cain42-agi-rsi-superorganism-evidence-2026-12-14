#!/usr/bin/env python3
"""RSI-AUDIT-4 driver — witness-scaled magnitude search.

AUDIT-3 measured magnitude synthesis at 32–35 labels vs length at 19–25 with a fixed 4096
bound. This study varies ONLY the magnitude search upper bound after the witness:
FIXED (4096) vs SCALED (2*V*+2), same audit, diagnosis and length search.

Primary: SCALED solve >= 0.95, false <= 0.05 on three magnitude bands; labels strictly lower than
FIXED on >= 90% of magnitude tasks and mean reduction >= 3; length unchanged.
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
from cain.meta_evo_v10 import scaled_axis as S  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze, cp_upper  # noqa: E402

OUT = REPO / "CAIN42_RSI_AUDIT4_SCALED_SEARCH_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-AUDIT-4-WITNESS-SCALED-MAGNITUDE"
DEV_SEEDS = (99901, 99902, 99903, 99904)
N_TEST, PER = 12, 16
CELLS = (("MAG20_38", M.mag_band(20, 38), ("mag", 20, 38)),
         ("MAG60_72", M.mag_band(60, 72), ("mag", 60, 72)),
         ("MAG200_260", M.mag_band(200, 260), ("mag", 200, 260)),
         ("LEN20_38", M.len_band(20, 38), ("len", 20, 38)))
BOUND = (("COINCIDENT", M.coincident()), ("HEAD_ONLY", M.head_only()))
ARMS_AXIS = ("FIXED", "SCALED", "ORACLE", "REFUSE", "NORMAL")
ARMS_BOUND = ("FIXED", "SCALED", "REFUSE", "NORMAL")
MAG_CELLS = ("MAG20_38", "MAG60_72", "MAG200_260")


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
                  "probes": round(st.fmean(r["probes"] for r in rs), 3)}
    return out


def run_seed(seed):
    rows = []
    for name, fam, truth in CELLS:
        for i in range(PER):
            t = O.build_task(fam, seed * 100 + i)
            rows.append({"seed": seed, "kind": "AXIS", "family": name, "i": i,
                         "truth": truth,
                         "arms": {a: S.evaluate(t, arm=a, truth=truth) for a in ARMS_AXIS}})
    for name, fam in BOUND:
        for i in range(PER):
            t = O.build_task(fam, seed * 100 + i)
            rows.append({"seed": seed, "kind": "BOUND", "family": name, "i": i,
                         "truth": None,
                         "arms": {a: S.evaluate(t, arm=a, truth=None) for a in ARMS_BOUND}})
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "AUDIT4_PREREGISTRATION.json"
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
               "coincident": summarise([r for r in dev_rows if r["family"] == "COINCIDENT"],
                                       ARMS_BOUND),
               "head": summarise([r for r in dev_rows if r["family"] == "HEAD_ONLY"],
                                 ARMS_BOUND)}
        print("DEV axis", json.dumps(dev["axis"]["SCALED"]), flush=True)
        used = used_seeds()
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|audit4|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in used:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_audit4.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": STUDY,
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Is the magnitude-band label cost driven by the declared boundary search "
                         "range? Does a witness-scaled bound (2*V*+2) reduce labels with no "
                         "change in solve?"),
            "prior_generation": ("AUDIT-3: magnitude 32–35 labels vs length 19–25 with MAXV=4096."),
            "mechanism": ("Same audit, cross-probe diagnosis and length search as AUDIT-3. "
                          "FIXED uses MAXV=4096; SCALED uses min(4096, 2*V*+2) after the "
                          "magnitude witness."),
            "families_axis": [[c[0], list(c[2])] for c in CELLS],
            "families_bound": [b[0] for b in BOUND],
            "dev_calibration": dev, "test_seeds": seeds, "beacon": beacon,
            "sample": {"axis_tasks": len(seeds) * len(CELLS) * PER,
                       "coincident_tasks": len(seeds) * PER,
                       "head_tasks": len(seeds) * PER},
            "arms_axis": list(ARMS_AXIS), "arms_bound": list(ARMS_BOUND),
            "hypotheses": {
                "H1": "SCALED solve >= 0.95, false <= 0.05 on all three magnitude bands",
                "H2": ("paired FIXED-SCALED label reduction: mean >= 3 on magnitude tasks and "
                       "strictly lower on >= 90% of them"),
                "H3": "LEN20_38: SCALED solve >= 0.95 and labels equal FIXED (length unchanged)",
                "H4": "ORACLE solve >= 0.95 on magnitude bands; REFUSE solve <= 0.05; NORMAL false >= 0.90",
                "H5": "COINCIDENT SCALED solve <= 0.05; HEAD_ONLY SCALED false <= 0.01",
                "H6": "SCALED mean labels over magnitude bands <= 32",
            },
            "decision_rule": "SCALED_SEARCH_SUPPORTED iff H1-H5 all hold.",
            "statistics": ("Clopper-Pearson bounds; paired per-task label differences; "
                           "12 fresh seeds x 16 tasks/cell."),
            "compute_limits": {"max_wall_seconds": 600, "max_tasks": 1400,
                               "no_external_api": True, "no_model_calls": True},
            "protected": ("Fresh drand seeds after dev calibration; all prior preregistration "
                          "seeds excluded; only the search bound changes."),
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        print("FROZEN", sha(pre_path), tsa, flush=True)
        (OUT / "AUDIT4_PREREGISTRATION_TSA.json").write_text(
            json.dumps({"verified": ok, "url": tsa}, indent=1) + "\n")

    rows = []
    for s in seeds:
        rows.extend(run_seed(s))
    axis = [r for r in rows if r["kind"] == "AXIS"]
    mag = [r for r in axis if r["family"] in MAG_CELLS]
    lenr = [r for r in axis if r["family"] == "LEN20_38"]
    coin = [r for r in rows if r["family"] == "COINCIDENT"]
    head = [r for r in rows if r["family"] == "HEAD_ONLY"]
    diffs = [r["arms"]["FIXED"]["labels"] - r["arms"]["SCALED"]["labels"] for r in mag]
    res = {
        "schema": "cain42.rsi_audit4.results.v1", "study_id": STUDY, "status_line": STATUS,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "prereg_sha256": sha(pre_path), "test_seeds": seeds,
        "axis": summarise(axis, ARMS_AXIS),
        "per_cell": {k: summarise([r for r in axis if r["family"] == k], ARMS_AXIS)
                     for k, _, _ in CELLS},
        "mag_paired": {"n": len(diffs), "mean_reduction": round(st.fmean(diffs), 4),
                       "strict_rate": round(st.fmean(1.0 if d > 0 else 0.0 for d in diffs), 6)},
        "coincident": summarise(coin, ARMS_BOUND),
        "head": summarise(head, ARMS_BOUND),
        "compute": {"wall_seconds": round(time.time() - t0, 1), "task_rows": len(rows),
                    "arm_evaluations": sum(len(r["arms"]) for r in rows),
                    "primitive_applications": int(sum(a["ops"] for r in rows
                                                      for a in r["arms"].values())),
                    "model_calls": 0, "external_api_calls": 0},
        "raw_rows": rows,
    }
    pc = res["per_cell"]
    h1 = all(pc[k]["SCALED"]["solve"] >= 0.95 and pc[k]["SCALED"]["false_rate"] <= 0.05
             for k in MAG_CELLS)
    h2 = res["mag_paired"]["mean_reduction"] >= 3.0 and res["mag_paired"]["strict_rate"] >= 0.90
    h3 = (pc["LEN20_38"]["SCALED"]["solve"] >= 0.95
          and pc["LEN20_38"]["SCALED"]["labels"] == pc["LEN20_38"]["FIXED"]["labels"])
    h4 = (all(pc[k]["ORACLE"]["solve"] >= 0.95 for k in MAG_CELLS)
          and pc["MAG20_38"]["REFUSE"]["solve"] <= 0.05
          and pc["MAG20_38"]["NORMAL"]["false_rate"] >= 0.90)
    h5 = (res["coincident"]["SCALED"]["solve"] <= 0.05
          and res["head"]["SCALED"]["false_rate"] <= 0.01)
    h6 = st.fmean(pc[k]["SCALED"]["labels"] for k in MAG_CELLS) <= 32
    verdict = "SCALED_SEARCH_SUPPORTED" if all([h1, h2, h3, h4, h5]) else "NOT_SUPPORTED"
    res["verdicts"] = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6,
                       "VERDICT": verdict}
    (OUT / "AUDIT4_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["verdicts"], indent=1))
    print("per_cell", json.dumps({k: {a: (pc[k][a]["solve"], pc[k][a]["labels"]) for a in ("FIXED", "SCALED")} for k in pc}, indent=1))
    print("paired", json.dumps(res["mag_paired"]))
    print("done", res["compute"]["wall_seconds"], "s")


if __name__ == "__main__":
    main()

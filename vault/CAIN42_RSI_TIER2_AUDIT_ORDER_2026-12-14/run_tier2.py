#!/usr/bin/env python3
"""RSI-TIER-2 driver — audit order and the no-error/synthesis frontier.

The scaled tier pays 25 labels on head/coincident. Label-free gating is impossible (POL-1), so
this study varies the audit ORDER and an early stop k:
  FULL (current tier), R2/R4/R6 (declared early-coverage order), LF4/MF4 (axis-priority controls).

Primary: R4 held-out AXIS solve >= 0.95, false <= 0.05; head/coincident labels <= 10; R4 labels
below FULL on AXIS; axis-priority controls fail the other axis; union refused; the <=6-label
target (R2) fails for the four-cell set.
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
from cain.meta_evo_v10 import tiered_scaled as TS  # noqa: E402
from cain.meta_evo_v10 import tiered_gate as G  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze, cp_upper  # noqa: E402

OUT = REPO / "CAIN42_RSI_TIER2_AUDIT_ORDER_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-TIER-2-AUDIT-ORDER"
DEV_SEEDS = (99941, 99942, 99943, 99944)
N_TEST, PER = 12, 16
ARMS = ("FULL", "R2", "R4", "R6", "LF4", "MF4")
CELLS = (("LEN20_38", M.len_band(20, 38)),
         ("MAG20_38", M.mag_band(20, 38)),
         ("LEN60_72", M.len_band(60, 72)),
         ("MAG60_72", M.mag_band(60, 72)))
MAG_CELLS = ("MAG20_38", "MAG60_72")
LEN_CELLS = ("LEN20_38", "LEN60_72")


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
                  "detect": round(st.fmean(1.0 if r.get("detected") else 0.0 for r in rs), 6),
                  "labels": round(st.fmean(r["labels"] for r in rs), 3)}
    return out


def setup():
    fams_dom, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    prior = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2,
                                       "coincident": 0.1, "head": 0.1})
    _, pol = L.dp(prior, pats, R=4)
    return pol, pats


def run_seed(seed, pol, pats):
    rows = []
    decl = next(f for f in O.get_families() if f.f > 0)
    fams = [("AXIS", n, f) for n, f in CELLS] + \
           [("DECL", decl.name, decl),
            ("UNION", "UNION20_38", M.union_band(20, 38)),
            ("COINCIDENT", "COINCIDENT", M.coincident()),
            ("HEAD_ONLY", "HEAD_ONLY", M.head_only())]
    for group, name, fam in fams:
        for i in range(PER):
            t = O.build_task(fam, seed * 100 + i)
            arms = {"FULL": TS.evaluate_tier(t, pol, pats, R=4)}
            for lab, order, k in (("R2", G.REORDER, 2), ("R4", G.REORDER, 4),
                                  ("R6", G.REORDER, 6), ("LF4", G.LEN_FIRST, 4),
                                  ("MF4", G.MAG_FIRST, 4)):
                arms[lab] = G.evaluate_tier(t, pol, pats, order=order, k=k, R=4)
            rows.append({"seed": seed, "group": group, "family": name, "i": i,
                         "f": fam.f, "arms": arms})
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "TIER2_PREREGISTRATION.json"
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
               "axis": summarise([r for r in dev_rows if r["group"] == "AXIS"], ARMS),
               "coincident": summarise([r for r in dev_rows if r["group"] == "COINCIDENT"], ARMS),
               "head": summarise([r for r in dev_rows if r["group"] == "HEAD_ONLY"], ARMS)}
        print("DEV axis R4", json.dumps(dev["axis"]["R4"]), flush=True)
        used = used_seeds()
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|tier2|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in used:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_tier2.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": STUDY,
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Can a reordered audit ladder cut the tier's no-error cost without "
                         "losing held-out band solve? Is the <=6-label target attainable for a "
                         "four-cell band set?"),
            "prior_generation": ("TIER-1: scaled tier 28.5 AXIS labels, 25 no-error labels; "
                                 "POL-1: label-free gating impossible."),
            "mechanism": ("Cover first; on cover silence, probe the first k of a declared order; "
                          "on a witness, cross-probe diagnosis + scaled boundary search; else "
                          "commit base. Orders: REORDER (four cell witnesses first), axis-"
                          "priority controls."),
            "orders": {"reorder": G.REORDER[:6], "len_first": G.LEN_FIRST[:6],
                       "mag_first": G.MAG_FIRST[:6]},
            "dev_calibration": dev, "test_seeds": seeds, "beacon": beacon,
            "sample": {"tasks_per_seed": (len(CELLS) + 4) * PER},
            "arms": list(ARMS),
            "hypotheses": {
                "H1": "R4 AXIS solve >= 0.95, false <= 0.05",
                "H2": ("R4 HEAD_ONLY solve >= 0.95, false <= 0.01; COINCIDENT false >= 0.95; "
                       "no-error labels <= 10"),
                "H3": "R2 AXIS solve <= 0.60 (the <=6-label target fails for four cells)",
                "H4": ("R4 AXIS paired labels below FULL: mean reduction >= 5 and strict on "
                       ">= 90% of tasks"),
                "H5": ("axis-priority controls fail the other axis: LF4 on MAG solve <= 0.10; "
                       "MF4 on LEN solve <= 0.10"),
                "H6": "UNION R4 false <= 0.05, solve <= 0.10",
                "H7": "declared spot check: R4 detect 1.0 and labels == FULL (cover path)",
            },
            "decision_rule": "AUDIT_ORDER_SUPPORTED iff H1,H2,H4,H5,H6,H7.",
            "statistics": ("Clopper-Pearson bounds; paired per-task label differences; "
                           "12 fresh seeds x 16 tasks/family."),
            "compute_limits": {"max_wall_seconds": 1200, "max_tasks": 1400,
                               "no_external_api": True, "no_model_calls": True},
            "protected": ("Fresh drand seeds after dev calibration; all prior preregistration "
                          "seeds excluded; only the audit order/stop changes."),
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        print("FROZEN", sha(pre_path), tsa, flush=True)
        (OUT / "TIER2_PREREGISTRATION_TSA.json").write_text(
            json.dumps({"verified": ok, "url": tsa}, indent=1) + "\n")

    rows = []
    for s in seeds:
        rows.extend(run_seed(s, pol, pats))
    axis = [r for r in rows if r["group"] == "AXIS"]
    mag = [r for r in axis if r["family"] in MAG_CELLS]
    lenr = [r for r in axis if r["family"] in LEN_CELLS]
    decl = [r for r in rows if r["group"] == "DECL"]
    union = [r for r in rows if r["group"] == "UNION"]
    coin = [r for r in rows if r["group"] == "COINCIDENT"]
    head = [r for r in rows if r["group"] == "HEAD_ONLY"]
    diffs = [r["arms"]["FULL"]["labels"] - r["arms"]["R4"]["labels"] for r in axis]
    res = {
        "schema": "cain42.rsi_tier2.results.v1", "study_id": STUDY, "status_line": STATUS,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "prereg_sha256": sha(pre_path), "test_seeds": seeds,
        "axis": summarise(axis, ARMS),
        "per_cell": {k: summarise([r for r in axis if r["family"] == k], ARMS)
                     for k, _ in CELLS},
        "axis_paired": {"n": len(diffs), "mean_reduction": round(st.fmean(diffs), 4),
                        "strict_rate": round(st.fmean(1.0 if d > 0 else 0.0 for d in diffs), 6)},
        "decl": summarise(decl, ARMS), "union": summarise(union, ARMS),
        "coincident": summarise(coin, ARMS), "head": summarise(head, ARMS),
        "compute": {"wall_seconds": round(time.time() - t0, 1), "task_rows": len(rows),
                    "arm_evaluations": sum(len(r["arms"]) for r in rows),
                    "primitive_applications": int(sum(a.get("ops", 0) for r in rows
                                                      for a in r["arms"].values())),
                    "model_calls": 0, "external_api_calls": 0},
        "raw_rows": rows,
    }
    a = res["axis"]
    h1 = a["R4"]["solve"] >= 0.95 and a["R4"]["false_rate"] <= 0.05
    h2 = (res["head"]["R4"]["solve"] >= 0.95 and res["head"]["R4"]["false_rate"] <= 0.01
          and res["coincident"]["R4"]["false_rate"] >= 0.95
          and res["head"]["R4"]["labels"] <= 10 and res["coincident"]["R4"]["labels"] <= 10)
    h3 = a["R2"]["solve"] <= 0.60
    h4 = (res["axis_paired"]["mean_reduction"] >= 5.0
          and res["axis_paired"]["strict_rate"] >= 0.90)
    h5 = (summarise(mag, ARMS)["LF4"]["solve"] <= 0.10
          and summarise(lenr, ARMS)["MF4"]["solve"] <= 0.10)
    h6 = (res["union"]["R4"]["false_rate"] <= 0.05 and res["union"]["R4"]["solve"] <= 0.10)
    h7 = (res["decl"]["R4"]["detect"] >= 0.99
          and res["decl"]["R4"]["labels"] == res["decl"]["FULL"]["labels"])
    verdict = "AUDIT_ORDER_SUPPORTED" if all([h1, h2, h4, h5, h6, h7]) else "NOT_SUPPORTED"
    res["verdicts"] = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6,
                       "H7": h7, "VERDICT": verdict}
    (OUT / "TIER2_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["verdicts"], indent=1))
    print("axis", json.dumps({x: (a[x]["solve"], a[x]["false_rate"], a[x]["labels"]) for x in ARMS}))
    print("per_cell", json.dumps({k: {x: (res["per_cell"][k][x]["solve"], res["per_cell"][k][x]["labels"]) for x in ("FULL", "R2", "R4")} for k in res["per_cell"]}, indent=1))
    print("coincident/head", json.dumps({g: {x: (res[g][x]["solve"], res[g][x]["false_rate"], res[g][x]["labels"]) for x in ("FULL", "R2", "R4")} for g in ("coincident", "head")}, indent=1))
    print("paired", json.dumps(res["axis_paired"]), "done", res["compute"]["wall_seconds"], "s")


if __name__ == "__main__":
    main()

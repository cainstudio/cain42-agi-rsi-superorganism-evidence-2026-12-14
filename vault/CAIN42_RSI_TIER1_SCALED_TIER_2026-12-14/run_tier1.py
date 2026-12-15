#!/usr/bin/env python3
"""RSI-TIER-1 driver — cost-aware tier with witness-scaled synthesis.

BOUND-4's tier uses AUDIT-3's fixed-bound synthesis. AUDIT-4 cut magnitude synthesis 4–7 labels
by scaling the boundary search to the witness. This study composes them: exact 4-label cover
first, AUDIT-4 scaled synthesis only on cover silence.

Primary: held-out AXIS solve >= 0.95, false <= 0.05; magnitude AXIS paired label reduction
>= 2.5 (strict >= 90%); declared path unchanged; union refused; coincident/head boundaries.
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
from cain.meta_evo_v10 import scaled_axis as S  # noqa: E402
from cain.meta_evo_v10 import tiered_cover as T  # noqa: E402
from cain.meta_evo_v10 import tiered_scaled as TS  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze, cp_upper  # noqa: E402

OUT = REPO / "CAIN42_RSI_TIER1_SCALED_TIER_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-TIER-1-SCALED-TIER"
DEV_SEEDS = (99921, 99922, 99923, 99924)
N_TEST, PER = 12, 16
ARMS = ("TIER_FIXED", "TIER_SCALED", "COVER", "SYNTH_FIXED", "SYNTH_SCALED", "NORMAL")
AX_CELLS = (("LEN20_38", M.len_band(20, 38), "len"),
            ("MAG20_38", M.mag_band(20, 38), "mag"),
            ("LEN60_72", M.len_band(60, 72), "len"),
            ("MAG60_72", M.mag_band(60, 72), "mag"))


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
        det = sum(1 for r in rs if r.get("detected", False))
        out[a] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                  "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                  "false_cp95": round(cp_upper(fc, len(rs)), 6),
                  "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                  "detect": round(st.fmean(1.0 if r.get("detected") else 0.0 for r in rs), 6),
                  "labels": round(st.fmean(r["labels"] for r in rs), 3),
                  "ops": round(st.fmean(r["ops"] for r in rs), 1)}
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
    decl = O.get_families()
    fams = [("DECL", f.name, f, None) for f in decl] + \
           [("AXIS", n, f, ax) for n, f, ax in AX_CELLS] + \
           [("UNION", "UNION20_38", M.union_band(20, 38), None),
            ("COINCIDENT", "COINCIDENT", M.coincident(), None),
            ("HEAD_ONLY", "HEAD_ONLY", M.head_only(), None)]
    for group, name, fam, ax in fams:
        for i in range(PER):
            t = O.build_task(fam, seed * 100 + i)
            cover = L.evaluate_dp(t, pol, pats, R=4)
            rows.append({"seed": seed, "group": group, "family": name, "i": i,
                         "f": fam.f,
                         "arms": {
                             "TIER_FIXED": T.evaluate_tier(t, pol, pats, true_axis=ax, R=4),
                             "TIER_SCALED": TS.evaluate_tier(t, pol, pats, R=4),
                             "COVER": cover,
                             "SYNTH_FIXED": M.evaluate(t, arm="MULTI", true_axis=ax),
                             "SYNTH_SCALED": S.evaluate(t, arm="SCALED", truth=None),
                             "NORMAL": M.evaluate(t, arm="NORMAL", true_axis=ax)}})
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "TIER1_PREREGISTRATION.json"
    pol, pats = setup()
    t0 = time.time()
    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        dev = pre["dev_calibration"]
        print("RESUMED", sha(pre_path)[:16], flush=True)
    else:
        dev_rows = []
        for s in DEV_SEEDS:
            dev_rows.extend(run_seed(s, pol, pats))
        dev = {"n": len(dev_rows),
               "axis": summarise([r for r in dev_rows if r["group"] == "AXIS"], ARMS),
               "decl_nonempty": summarise([r for r in dev_rows if r["group"] == "DECL"
                                           and r["f"] > 0], ARMS),
               "union": summarise([r for r in dev_rows if r["group"] == "UNION"], ARMS),
               "coincident": summarise([r for r in dev_rows if r["group"] == "COINCIDENT"], ARMS),
               "head": summarise([r for r in dev_rows if r["group"] == "HEAD_ONLY"], ARMS)}
        print("DEV axis", json.dumps(dev["axis"]["TIER_SCALED"]), flush=True)
        used = used_seeds()
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|tier1|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in used:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_tier1.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": STUDY,
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Does AUDIT-4's witness-scaled synthesis compose into BOUND-4's tier, "
                         "reducing held-out band labels with unchanged solve and boundaries?"),
            "prior_generation": ("BOUND-4 tier: held-out AXIS solve 1.000 at 31.75 labels; "
                                 "AUDIT-4 scaled search: magnitude 4–7 labels cheaper."),
            "mechanism": ("Exact 4-label cover first; on cover silence, AUDIT-4 SCALED synthesis "
                          "(min(4096, 2V*+2)); identical tier status mapping to BOUND-4."),
            "dev_calibration": dev,
            "test_seeds": seeds, "beacon": beacon,
            "families": {"declared": len(O.get_families()), "axis": [c[0] for c in AX_CELLS],
                         "union": 1, "coincident": 1, "head": 1},
            "sample": {"tasks_per_seed": (len(O.get_families()) + len(AX_CELLS) + 3) * PER},
            "arms": list(ARMS),
            "hypotheses": {
                "H1": "TIER_SCALED AXIS solve >= 0.95, false <= 0.05",
                "H2": ("magnitude AXIS paired TIER_FIXED-TIER_SCALED labels: mean >= 2.5 and "
                       "strictly lower on >= 90% of tasks"),
                "H3": ("declared nonempty: TIER_SCALED detect >= 0.99, labels equal COVER, "
                       "solve 0 (detection only, as BOUND-4)"),
                "H4": "UNION TIER_SCALED false <= 0.05 and solve <= 0.10",
                "H5": "COINCIDENT TIER_SCALED false >= 0.95",
                "H6": "HEAD_ONLY TIER_SCALED solve >= 0.95, false <= 0.01",
                "H7": "AXIS TIER_SCALED mean labels <= 32; no-error labels <= 26",
            },
            "decision_rule": "TIER_SCALED_SUPPORTED iff H1-H6 all hold.",
            "statistics": ("Clopper-Pearson bounds; paired per-task label differences; "
                           "12 fresh seeds x 16 tasks/family."),
            "compute_limits": {"max_wall_seconds": 1200, "max_tasks": 4200,
                               "no_external_api": True, "no_model_calls": True},
            "protected": ("Fresh drand seeds after dev calibration; all prior preregistration "
                          "seeds excluded; only the synthesis bound inside the tier changes."),
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        print("FROZEN", sha(pre_path), tsa, flush=True)
        (OUT / "TIER1_PREREGISTRATION_TSA.json").write_text(
            json.dumps({"verified": ok, "url": tsa}, indent=1) + "\n")

    rows = []
    for s in seeds:
        rows.extend(run_seed(s, pol, pats))
    axis = [r for r in rows if r["group"] == "AXIS"]
    mag = [r for r in axis if r["family"].startswith("MAG")]
    decl = [r for r in rows if r["group"] == "DECL" and r["f"] > 0]
    union = [r for r in rows if r["group"] == "UNION"]
    coin = [r for r in rows if r["group"] == "COINCIDENT"]
    head = [r for r in rows if r["group"] == "HEAD_ONLY"]
    diffs = [r["arms"]["TIER_FIXED"]["labels"] - r["arms"]["TIER_SCALED"]["labels"] for r in mag]
    res = {
        "schema": "cain42.rsi_tier1.results.v1", "study_id": STUDY, "status_line": STATUS,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "prereg_sha256": sha(pre_path), "test_seeds": seeds,
        "axis": summarise(axis, ARMS),
        "per_cell": {k: summarise([r for r in axis if r["family"] == k], ARMS)
                     for k, _, _ in AX_CELLS},
        "mag_paired": {"n": len(diffs), "mean_reduction": round(st.fmean(diffs), 4),
                       "strict_rate": round(st.fmean(1.0 if d > 0 else 0.0 for d in diffs), 6)},
        "decl_nonempty": summarise(decl, ARMS),
        "union": summarise(union, ARMS),
        "coincident": summarise(coin, ARMS),
        "head": summarise(head, ARMS),
        "compute": {"wall_seconds": round(time.time() - t0, 1), "task_rows": len(rows),
                    "arm_evaluations": sum(len(r["arms"]) for r in rows),
                    "primitive_applications": int(sum(a.get("ops", 0) for r in rows
                                                      for a in r["arms"].values())),
                    "model_calls": 0, "external_api_calls": 0},
        "raw_rows": rows,
    }
    pc = res["per_cell"]
    h1 = (res["axis"]["TIER_SCALED"]["solve"] >= 0.95
          and res["axis"]["TIER_SCALED"]["false_rate"] <= 0.05)
    h2 = res["mag_paired"]["mean_reduction"] >= 2.5 and res["mag_paired"]["strict_rate"] >= 0.90
    h3 = (res["decl_nonempty"]["TIER_SCALED"]["detect"] >= 0.99
          and res["decl_nonempty"]["TIER_SCALED"]["labels"]
          == res["decl_nonempty"]["COVER"]["labels"]
          and res["decl_nonempty"]["TIER_SCALED"]["solve"] <= 0.05)
    h4 = (res["union"]["TIER_SCALED"]["false_rate"] <= 0.05
          and res["union"]["TIER_SCALED"]["solve"] <= 0.10)
    h5 = res["coincident"]["TIER_SCALED"]["false_rate"] >= 0.95
    h6 = (res["head"]["TIER_SCALED"]["solve"] >= 0.95
          and res["head"]["TIER_SCALED"]["false_rate"] <= 0.01)
    h7 = (res["axis"]["TIER_SCALED"]["labels"] <= 32
          and res["head"]["TIER_SCALED"]["labels"] <= 26)
    verdict = "TIER_SCALED_SUPPORTED" if all([h1, h2, h3, h4, h5, h6]) else "NOT_SUPPORTED"
    res["verdicts"] = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6,
                       "H7": h7, "VERDICT": verdict}
    (OUT / "TIER1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["verdicts"], indent=1))
    print("axis", json.dumps({a: (res["axis"][a]["solve"], res["axis"][a]["labels"]) for a in ("TIER_FIXED", "TIER_SCALED")}))
    print("per_cell", json.dumps({k: {a: (pc[k][a]["solve"], pc[k][a]["labels"]) for a in ("TIER_FIXED", "TIER_SCALED")} for k in pc}, indent=1))
    print("paired", json.dumps(res["mag_paired"]))
    print("decl", json.dumps({a: (res["decl_nonempty"][a]["detect"], res["decl_nonempty"][a]["labels"]) for a in ("TIER_SCALED", "COVER")}))
    print("done", res["compute"]["wall_seconds"], "s")


if __name__ == "__main__":
    main()

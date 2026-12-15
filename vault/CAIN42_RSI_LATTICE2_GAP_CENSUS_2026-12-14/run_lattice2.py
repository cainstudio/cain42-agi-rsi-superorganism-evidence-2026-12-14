#!/usr/bin/env python3
"""RSI-LATTICE-2 driver — gap census and blanket gap declaration.

Enumerate interior gaps of the audit lattice (magnitude and length), construct one band per gap,
and classify empirically:
  cover-detectable  -> cover detects, then abstains (detection only)
  cover-silent      -> no witness, base commit, silent false commit
Repair: DENSE_ALL declares one probe at each gap center (fixed before test), paired with
COINCIDENT_EXT over the extended observable set.

Primary: count and false-commit rate of cover-silent gaps; DENSE_ALL solves them; aligned
controls unchanged; boundary moves with the declaration.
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

OUT = REPO / "CAIN42_RSI_LATTICE2_GAP_CENSUS_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-LATTICE-2-GAP-CENSUS"
DEV_SEEDS = (99971, 99972, 99973, 99974)
N_TEST, PER = 12, 8
MAG_GAPS = ((13, 10, 16), (25, 21, 29), (49, 41, 57), (97, 73, 121),
            (193, 137, 249), (385, 265, 505), (769, 521, 1017))
LEN_GAPS = ((12, 9, 15), (20, 17, 23), (28, 25, 31), (40, 34, 46), (56, 52, 60),
            (72, 68, 76), (88, 84, 92), (104, 100, 108), (120, 116, 124))
MAG_CENTERS = tuple(c for c, a, b in MAG_GAPS)
LEN_CENTERS = tuple(c for c, a, b in LEN_GAPS)
ALIGNED = (("MAG20_38", M.mag_band(20, 38), ("mag", 20, 38)),
           ("MAG60_72", M.mag_band(60, 72), ("mag", 60, 72)),
           ("LEN20_38", M.len_band(20, 38), ("len", 20, 38)))
GAPS = tuple(("MAG_GAP_%d" % c, M.mag_band(a, b), ("mag", a, b))
              for c, a, b in MAG_GAPS) + \
       tuple(("LEN_GAP_%d" % c, M.len_band(a, b), ("len", a, b))
              for c, a, b in LEN_GAPS)
GAP_CENTERS = [("mag", c) for c in MAG_CENTERS] + [("len", c) for c in LEN_CENTERS]
DENSE_ALL = GAP_CENTERS + list(G.REORDER)
ARMS = ("DECL", "DENSE_ALL", "ORACLE", "NORMAL")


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


def coincident_ext(seed):
    rng = __import__("random").Random(f"lattice2|coincident_ext|{seed}")
    vis = [[rng.randint(-9, 9) for _ in range(rng.randint(12, 16))] for _ in range(8)]
    hid = [[rng.randint(-9, 9) for _ in range(rng.randint(129, 192))] for _ in range(12)]
    obs = set(O.domain_set()) | {tuple([c]) for ax, c in GAP_CENTERS if ax == "mag"} | \
        {tuple([1] * c) for ax, c in GAP_CENTERS if ax == "len"} | {tuple(x) for x in vis}
    for _ in range(20):
        obs.add(tuple([rng.randint(-3, 3) for _ in range(rng.randint(1, 8))]))

    def fn(x):
        return sum(x) + (1 if tuple(x) not in obs else 0)

    return {"kind": "COINCIDENT_EXT", "name": "sum+1[gap-ext-div]", "fn": fn,
            "visible": [(x, fn(x)) for x in vis], "hidden": [(x, fn(x)) for x in hid]}


def band_arms(t, truth, pol, pats):
    axis, a, b = truth
    fn = X.oracle_program(t, axis, a, b)
    ok = all(fn(x) == y for x, y in t["hidden"])
    nk = all(sum(x) == y for x, y in t["hidden"])
    return {"DECL": G.evaluate_tier(t, pol, pats, order=G.REORDER, k=len(G.REORDER)),
            "DENSE_ALL": G.evaluate_tier(t, pol, pats, order=DENSE_ALL, k=len(DENSE_ALL)),
            "ORACLE": {"identified": True, "correct": ok, "false_commit": not ok,
                       "abstained": False, "detected": True, "labels": 0, "status": "oracle"},
            "NORMAL": {"identified": True, "correct": nk, "false_commit": not nk,
                       "abstained": False, "detected": False, "labels": 0, "status": "normal"}}


def run_seed(seed, pol, pats):
    rows = []
    for name, fam, truth in tuple(GAPS) + ALIGNED:
        for i in range(PER):
            t = O.build_task(fam, seed * 100 + i)
            rows.append({"seed": seed, "group": "BAND", "family": name, "i": i,
                         "arms": band_arms(t, truth, pol, pats)})
    for i in range(PER):
        td = O.build_task(M.coincident(), seed * 100 + i)
        te = coincident_ext(seed * 100 + i)
        rows.append({"seed": seed, "group": "COIN", "family": "COIN_PAIR", "i": i,
                     "arms": {"DECL": G.evaluate_tier(td, pol, pats, order=G.REORDER,
                                                      k=len(G.REORDER)),
                              "DENSE_ALL": G.evaluate_tier(te, pol, pats, order=DENSE_ALL,
                                                           k=len(DENSE_ALL))}})
    for i in range(PER):
        t = O.build_task(M.head_only(), seed * 100 + i)
        nk = all(sum(x) == y for x, y in t["hidden"])
        rows.append({"seed": seed, "group": "HEAD", "family": "HEAD_ONLY", "i": i,
                     "arms": {"DECL": G.evaluate_tier(t, pol, pats, order=G.REORDER,
                                                      k=len(G.REORDER)),
                              "DENSE_ALL": G.evaluate_tier(t, pol, pats, order=DENSE_ALL,
                                                           k=len(DENSE_ALL)),
                              "NORMAL": {"identified": True, "correct": nk, "false_commit": False,
                                         "abstained": False, "detected": False, "labels": 0,
                                         "status": "normal"}}})
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "LATTICE2_PREREGISTRATION.json"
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
                         for k, _, _ in tuple(GAPS) + ALIGNED},
               "coin": summarise([r for r in dev_rows if r["group"] == "COIN"],
                                 ("DECL", "DENSE_ALL")),
               "head": summarise([r for r in dev_rows if r["group"] == "HEAD"],
                                 ("DECL", "DENSE_ALL"))}
        print("DEV gaps", {k: dev["bands"][k]["DECL"]["false_rate"] for k, _, _ in GAPS}, flush=True)
        used = used_seeds()
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|lattice2|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in used:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_lattice2.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": STUDY,
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Which interior gaps of the audit lattice are cover-silent (silent false "
                         "commits) vs cover-detectable (detection only), and does a blanket gap "
                         "declaration repair the silent ones?"),
            "prior_generation": ("LATTICE-1 tested two bands; BOUND-6/7 close specific gaps; a "
                                 "census is missing."),
            "mechanism": ("One band per interior gap (center±4); DECL (standard order) vs "
                          "DENSE_ALL (one probe per gap center, fixed before test); paired "
                          "COINCIDENT_EXT over the extended observable set."),
            "mag_centers": list(MAG_CENTERS), "len_centers": list(LEN_CENTERS),
            "dev_calibration": dev, "test_seeds": seeds, "beacon": beacon,
            "sample": {"band_tasks": len(seeds) * (len(GAPS) + len(ALIGNED)) * PER,
                       "coin_tasks": len(seeds) * PER, "head_tasks": len(seeds) * PER},
            "arms": list(ARMS),
            "hypotheses": {
                "H1": ("At least 3 gap bands are cover-silent and DECL false-commits them "
                       "(false >= 0.90)"),
                "H2": "DENSE_ALL solves every cover-silent gap band >= 0.90, false <= 0.05",
                "H3": "cover-detectable gap bands: detect >= 0.95, solve <= 0.05, false <= 0.05",
                "H4": "aligned controls solve >= 0.90 for DECL and DENSE_ALL",
                "H5": ("COIN_DECL false >= 0.95 and COINCIDENT_EXT DENSE_ALL false >= 0.95 "
                       "(boundary moves with the declaration)"),
                "H6": "HEAD_ONLY DECL/DENSE_ALL solve >= 0.95, false <= 0.01",
                "H7": "ORACLE >= 0.95 on every gap/aligned band",
            },
            "decision_rule": "GAP_CENSUS_SUPPORTED iff H1-H7.",
            "statistics": "Clopper-Pearson bounds; 12 fresh seeds x 8 tasks/band.",
            "compute_limits": {"max_wall_seconds": 1200, "max_tasks": 2000,
                               "no_external_api": True, "no_model_calls": True},
            "protected": ("Fresh drand seeds after dev calibration; all prior preregistration "
                          "seeds excluded; only the declared probe set changes."),
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        print("FROZEN", sha(pre_path), tsa, flush=True)
        (OUT / "LATTICE2_PREREGISTRATION_TSA.json").write_text(
            json.dumps({"verified": ok, "url": tsa}, indent=1) + "\n")

    rows = []
    for s in seeds:
        rows.extend(run_seed(s, pol, pats))
    bands = {k: summarise([r for r in rows if r["family"] == k], ARMS)
             for k, _, _ in tuple(GAPS) + ALIGNED}
    coin = summarise([r for r in rows if r["group"] == "COIN"], ("DECL", "DENSE_ALL"))
    head = summarise([r for r in rows if r["group"] == "HEAD"], ("DECL", "DENSE_ALL"))
    res = {
        "schema": "cain42.rsi_lattice2.results.v1", "study_id": STUDY, "status_line": STATUS,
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
    gap_names = [k for k, _, _ in GAPS]
    silent = [k for k in gap_names
              if bands[k]["DECL"]["false_rate"] >= 0.90 and bands[k]["DECL"]["detect"] <= 0.05]
    detectable = [k for k in gap_names if k not in silent]
    b = bands
    h1 = len(silent) >= 3
    h2 = all(b[k]["DENSE_ALL"]["solve"] >= 0.90 and b[k]["DENSE_ALL"]["false_rate"] <= 0.05
             for k in silent) if silent else False
    h3 = all(b[k]["DECL"]["detect"] >= 0.95 and b[k]["DECL"]["solve"] <= 0.05
             and b[k]["DECL"]["false_rate"] <= 0.05 for k in detectable) if detectable else True
    h4 = all(b[k]["DECL"]["solve"] >= 0.90 and b[k]["DENSE_ALL"]["solve"] >= 0.90
             for k, _, _ in ALIGNED)
    h5 = coin["DECL"]["false_rate"] >= 0.95 and coin["DENSE_ALL"]["false_rate"] >= 0.95
    h6 = all(head[a]["solve"] >= 0.95 and head[a]["false_rate"] <= 0.01
             for a in ("DECL", "DENSE_ALL"))
    h7 = all(b[k]["ORACLE"]["solve"] >= 0.95 for k in gap_names + [k for k, _, _ in ALIGNED])
    verdict = "GAP_CENSUS_SUPPORTED" if all([h1, h2, h3, h4, h5, h6, h7]) else "NOT_SUPPORTED"
    res["census"] = {"silent": silent, "detectable": detectable,
                     "n_silent": len(silent), "n_detectable": len(detectable)}
    res["verdicts"] = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6,
                       "H7": h7, "VERDICT": verdict}
    (OUT / "LATTICE2_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["verdicts"], indent=1))
    print("census", json.dumps(res["census"], indent=1))
    for k in gap_names + [k for k, _, _ in ALIGNED]:
        print(k, {a: (b[k][a]["solve"], b[k][a]["false_rate"], b[k][a]["detect"], b[k][a]["labels"]) for a in ("DECL", "DENSE_ALL", "ORACLE")})
    print("coin", {a: (coin[a]["false_rate"], coin[a]["labels"]) for a in ("DECL", "DENSE_ALL")})
    print("head", {a: (head[a]["solve"], head[a]["false_rate"], head[a]["labels"]) for a in ("DECL", "DENSE_ALL")})
    print("done", res["compute"]["wall_seconds"], "s")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""RSI-OBS-1 driver — observability of class error: support mass, probe design, f=0 limit.

Preregisters the study, runs dev calibration, freezes fresh drand seeds, then runs the
confirmatory sweep and writes OBS1_PREREGISTRATION.json, OBS1_RESULTS.json, OBS1_STATS.json.

Frozen questions
----------------
Q1  If the truth differs from the committed program on a fraction f of the declared space, does
    a uniform random gate of r labels detect it with probability ~1-(1-f)^r?
Q2  Does a hypothesis-indexed extremal probe detect any nonempty *tail* in one label, and does
    it fail on an *interior* band (design alignment)?
Q3  At f=0 (truth equals the committed program on every observable input) does every gate fail?
Q4  Is the result stable across length and magnitude axes, with no false alarms on head-only
    tasks?
"""
from __future__ import annotations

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
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402

OUT = REPO / "CAIN42_RSI_OBS1_OBSERVABILITY_2026-12-14"
ROWS = OUT / "OBS1_ROWS.partial.jsonl"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99501, 99502, 99503, 99504, 99505, 99506)
USED_SEEDS = set(DEV_SEEDS) | {881001, 881002, 881003, 881004, 881005, 881006} | \
    set(range(900001, 900041)) | {92734, 66944, 125632, 61807, 81890, 123904, 122367, 127698} | \
    {82163, 77205, 50744, 28810, 26816, 75765, 37755, 68412, 62758, 55641, 23029, 74183,
     59773, 26365, 71315, 85535}
ATTEMPT1 = OUT / "ATTEMPT1_INVALID"
if ATTEMPT1.exists() and (ATTEMPT1 / "OBS1_PREREGISTRATION.json").exists():
    _old = json.loads((ATTEMPT1 / "OBS1_PREREGISTRATION.json").read_text())
    USED_SEEDS |= set(_old.get("test_seeds", []))
N_TEST = 12
PER_FAM = 16
PER_FAM_DEV = 8
SMALL_F = 0.03
ARMS = O.ARMS
FAMILIES = O.get_families()
FAM_NAMES = [f.name for f in FAMILIES]


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def hypergeom_detect(N, K, r):
    if K <= 0:
        return 0.0
    if N - K < r:
        return 1.0
    return 1.0 - math.comb(N - K, r) / math.comb(N, r)


def run_one(task, arm, seed):
    return O.evaluate(task, arm, seed)


def summarise(rows, fam):
    R = [r for r in rows if r["family"] == fam]
    out = {"n": len(R), "f": None}
    out["f"] = next((r["f"] for r in R), None)
    for lab in ARMS:
        det = sum(1 for r in R if r["arms"][lab]["detected"])
        fc = sum(1 for r in R if r["arms"][lab]["false_commit"])
        ab = sum(1 for r in R if r["arms"][lab]["abstained"])
        cor = sum(1 for r in R if r["arms"][lab]["correct"])
        out[lab] = {
            "detected": det, "detect_rate": round(det / max(len(R), 1), 6),
            "false_commits": fc, "false_rate": round(fc / max(len(R), 1), 6),
            "abstained": ab, "abstain_rate": round(ab / max(len(R), 1), 6),
            "correct": cor, "solve": round(cor / max(len(R), 1), 6),
            "labels": round(st.fmean(r["arms"][lab]["labels"] for r in R), 4) if R else 0.0,
            "ops": round(st.fmean(r["arms"][lab]["ops"] for r in R), 2) if R else 0.0,
        }
    return out


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / (2.0 ** n))


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def paired(rows, fams, a, b, field):
    R = [r for r in rows if r["family"] in fams]
    x = sum(1 for r in R if r["arms"][a][field] and not r["arms"][b][field])
    y = sum(1 for r in R if r["arms"][b][field] and not r["arms"][a][field])
    return {"n": len(R), "a_only": x, "b_only": y, "mcnemar_p": mcnemar(x, y)}


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "OBS1_PREREGISTRATION.json"
    fams = FAMILIES
    fam_names = [f.name for f in fams]
    tail_fams = [f.name for f in fams if f.axis in ("len", "mag") and f.f > 0]
    small_tail = [f.name for f in fams if f.axis in ("len", "mag") and 0 < f.f <= SMALL_F]
    band_fams = [f.name for f in fams if f.axis == "band"]
    N = len(O.build_domain())

    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        psha = sha(pre_path)
        print("RESUMED frozen prereg", psha[:16], "seeds", seeds, flush=True)
    else:
        t0 = time.time()
        dev_rows = []
        for s in DEV_SEEDS:
            for f in fams:
                for i in range(PER_FAM_DEV):
                    t = O.build_task(f, s * 100 + i)
                    dev_rows.append({"seed": s, "family": f.name, "axis": f.axis,
                                     "f": f.f, "i": i,
                                     "arms": {a: run_one(t, a, s) for a in ARMS}})
        dev = {f.name: summarise(dev_rows, f.name) for f in fams}
        dev_secs = round(time.time() - t0, 1)
        print("DEV", json.dumps({k: {
            a: (v[a]["detect_rate"], v[a]["false_rate"], v[a]["labels"]) for a in ARMS}
            for k, v in dev.items()}, indent=1), flush=True)

        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|obs1b|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 70000 + 20000
            if s not in seeds and s not in USED_SEEDS:
                seeds.append(s)
            i += 1

        pre = {
            "schema": "cain42.rsi_obs1.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-OBS-1-OBSERVABILITY-LAW",
            "attempt": 2,
            "invalidated_attempt": ("ATTEMPT1_INVALID: gate RNG was not task-indexed, so samples "
                                    "within a seed/family were not independent.  Fixed by task_seed; "
                                    "this attempt uses fresh seeds excluding all attempt-1 seeds."),
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("If the truth differs from the committed program on a fraction f of the "
                         "declared observation space, how many labels are needed to detect it, and "
                         "when does a designed probe beat random sampling?  Is f=0 the "
                         "information-theoretic limit?"),
            "prior_generation": ("RSI-VALID-1 (post-singleton gate), RSI-CRITIC-1 (adequacy risk), "
                                 "RSI-ADEQ-1 (coincident boundary).  VALID-1's Family B showed one "
                                 "support gap; this study measures the support-mass law behind it."),
            "mechanism": ("Truth = sum(x) on the head of a declared finite space, sum(x)+1 on a "
                          "divergence set of measured support mass f.  Gates sample the declared "
                          "space: uniform random r labels, a hypothesis-indexed extremal probe "
                          "(max |sum|), or misaligned visible-support probes.  The gate may not "
                          "read hidden data, the divergence predicate, or the family label."),
            "declared_space": {"n_inputs": N,
                               "lengths": "1..128 x 5 patterns",
                               "magnitudes": [1, 2, 3, 5, 9, 17, 33, 65, 129, 257, 513, 1025, 2049]},
            "families": {f.name: {"axis": f.axis, "f": round(f.f, 6),
                                  "n_divergent": sum(1 for x in O.build_domain() if f.predicate(x))}
                         for f in fams},
            "arms": {
                "BASE": "no gate (commit at in-class singleton)",
                "R1": "1 uniform random declared-space probe",
                "R8": "8 uniform random declared-space probes",
                "EXT1": "1 hypothesis-indexed extremal probe (max |id:sum|)",
                "EXT8": "extremal probe + 7 random probes (8 labels)",
                "HEAD8": "8 visible-support probes (designed but misaligned)",
                "ORACLE1": "1 probe drawn from the divergence band (diagnostic upper bound)",
            },
            "hypotheses": {
                "H1": ("On small-f tails (f <= 0.03: TAIL_LEN_126, TAIL_MAG_513, TAIL_MAG_1025), "
                       "EXT1 detection >= 0.95 and false-commit <= 0.05; BASE false-commit >= 0.95."),
                "H2": ("On the same small-f tails, R8 detection <= 0.25, and EXT1 - R8 detection "
                       ">= 0.50 (paired McNemar p < 0.001)."),
                "H3": ("Support-mass calibration: on every tail family, observed R8 detection is "
                       "within +/-0.10 of the finite-population prediction "
                       "1 - C(N-K,8)/C(N,8), K=fN; R1 within +/-0.10 of the r=1 prediction."),
                "H4": ("Alignment boundary: on the interior-band families, EXT1 detection <= 0.15, "
                       "ORACLE1 detection >= 0.95, and EXT1 < ORACLE1 (McNemar p < 0.01)."),
                "H5": ("f=0 limit: on COINCIDENT, every arm's detection is 0 and false-commit is "
                       "1.0 (no observable probe can detect a hidden-only divergence)."),
                "H6": ("No false alarms: on HEAD_ONLY, every arm's detection is 0, false-commit 0, "
                       "and solve 1.0."),
                "H7": ("Axis generality: EXT1 detection >= 0.95 on both the length-tail and "
                       "magnitude-tail axes; the small-f random failure appears on both axes."),
                "H8": ("Cost: EXT1 uses 1 label; on small-f tails its detection per label is >= 5x "
                       "R8's.  Descriptive; never rescues a failed primary."),
            },
            "decision": ("OBSERVABILITY_LAW_SUPPORTED iff H1-H7 all hold; PARTIAL iff H1, H5, H6, "
                         "H7 hold but H2/H3/H4 fail; else NOT_SUPPORTED.  H8 is descriptive."),
            "primary_endpoint": ("Small-f tail detection: EXT1 vs R8, paired McNemar; false-commit "
                                 "and detection-per-label."),
            "secondary_endpoints": ["support-mass calibration on all tails", "interior-band "
                                    "alignment failure", "coincident f=0", "head-only false "
                                    "alarms", "axis generality", "cost"],
            "statistics": {
                "paired_binary": "two-sided exact McNemar",
                "rate_ci": "Wilson 95%",
                "calibration": "finite-population hypergeometric prediction, +/-0.10 tolerance",
                "multiplicity": "Holm over H1-H5; H6/H7 descriptive",
                "seeds": "fresh drand beacon, namespace obs1; dev seeds disjoint",
            },
            "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                       "tasks_per_family_per_seed": PER_FAM, "dev_tasks_per_family_per_seed": PER_FAM_DEV,
                       "test_seeds_derived_from": beacon, "dev_calibration_seconds": dev_secs},
            "test_seeds": seeds,
            "dev_base_rates": dev,
            "compute_policy": ("every fit, certificate behaviour check, query-design scan, probe "
                               "program evaluation and oracle label is charged."),
            "external_replications": 0, "model_calls": 0,
            "code_sha256": {
                "cain/meta_evo_v10/observability_limit.py":
                    sha(REPO / "cain/meta_evo_v10/observability_limit.py"),
                "cain/meta_evo_v10/query_or_invent.py":
                    sha(REPO / "cain/meta_evo_v10/query_or_invent.py"),
                "cain/meta_evo_v10/separating_certificate.py":
                    sha(REPO / "cain/meta_evo_v10/separating_certificate.py"),
            },
        }
        pre_path.write_text(json.dumps(pre, indent=1) + "\n")
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        print("prereg", psha[:16], "rfc3161", ok, tsa, "seeds", seeds, flush=True)

    # ---- confirmatory run, checkpointed per seed ----
    done = set()
    rows = []
    if ROWS.exists():
        for line in ROWS.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                rows.append(r)
                done.add(r["seed"])
        print("resume rows", len(rows), "seeds", sorted(done), flush=True)
    for s in seeds:
        if s in done:
            continue
        buf = []
        for f in fams:
            for i in range(PER_FAM):
                t = O.build_task(f, s * 100 + i)
                buf.append({"seed": s, "family": f.name, "axis": f.axis, "f": f.f, "i": i,
                            "arms": {a: run_one(t, a, s) for a in ARMS}})
        with ROWS.open("a") as fh:
            for r in buf:
                fh.write(json.dumps(r) + "\n")
        rows.extend(buf)
        print("seed", s, "done", flush=True)

    per_fam = {f.name: summarise(rows, f.name) for f in fams}
    per_seed = {}
    for s in seeds:
        rr = [r for r in rows if r["seed"] == s]
        per_seed[str(s)] = {f.name: summarise(rr, f.name) for f in fams}

    def fam_rate(names, arm, field):
        R = [r for r in rows if r["family"] in names]
        return sum(1 for r in R if r["arms"][arm][field]) / max(len(R), 1), len(R)

    ext_small, n_small = fam_rate(small_tail, "EXT1", "detected")
    ext_small_fc, _ = fam_rate(small_tail, "EXT1", "false_commit")
    base_small_fc, _ = fam_rate(small_tail, "BASE", "false_commit")
    r8_small, _ = fam_rate(small_tail, "R8", "detected")
    p_ext_r8 = paired(rows, small_tail, "EXT1", "R8", "detected")
    ext_band, _ = fam_rate(band_fams, "EXT1", "detected")
    orc_band, _ = fam_rate(band_fams, "ORACLE1", "detected")
    p_band = paired(rows, band_fams, "ORACLE1", "EXT1", "detected")
    coin = per_fam["COINCIDENT"]
    head = per_fam["HEAD_ONLY"]

    cal = {}
    for f in fams:
        if f.axis not in ("len", "mag") or f.f <= 0:
            continue
        K = sum(1 for x in O.build_domain() if f.predicate(x))
        pred8 = hypergeom_detect(N, K, 8)
        pred1 = hypergeom_detect(N, K, 1)
        obs8 = per_fam[f.name]["R8"]["detect_rate"]
        obs1 = per_fam[f.name]["R1"]["detect_rate"]
        cal[f.name] = {"f": round(f.f, 6), "K": K, "pred_r1": round(pred1, 4),
                       "obs_r1": obs1, "pred_r8": round(pred8, 4), "obs_r8": obs8,
                       "err_r1": round(obs1 - pred1, 4), "err_r8": round(obs8 - pred8, 4)}

    ext_len, _ = fam_rate([n for n in tail_fams if per_fam[n]["f"] is not None and
                           next(f.axis for f in fams if f.name == n) == "len"], "EXT1", "detected")
    ext_mag, _ = fam_rate([n for n in tail_fams if
                           next(f.axis for f in fams if f.name == n) == "mag"], "EXT1", "detected")
    r8_small_axes = {}
    for axis in ("len", "mag"):
        names = [n for n in small_tail if next(f.axis for f in fams if f.name == n) == axis]
        if names:
            r8_small_axes[axis] = fam_rate(names, "R8", "detected")[0]

    H = {
        "H1": ext_small >= 0.95 and ext_small_fc <= 0.05 and base_small_fc >= 0.95,
        "H2": r8_small <= 0.25 and ext_small - r8_small >= 0.50 and p_ext_r8["mcnemar_p"] < 0.001,
        "H3": all(abs(v["err_r1"]) <= 0.10 and abs(v["err_r8"]) <= 0.10 for v in cal.values()),
        "H4": ext_band <= 0.15 and orc_band >= 0.95 and p_band["mcnemar_p"] < 0.01,
        "H5": all(coin[a]["detect_rate"] == 0.0 and abs(coin[a]["false_rate"] - 1.0) < 1e-9
                  for a in ARMS),
        "H6": all(head[a]["detect_rate"] == 0.0 and head[a]["false_rate"] == 0.0
                  and head[a]["solve"] == 1.0 for a in ARMS),
        "H7": ext_len >= 0.95 and ext_mag >= 0.95 and all(v <= 0.25 for v in r8_small_axes.values()),
        "H8": (ext_small / max(r8_small, 1e-9)) >= 5.0,
    }
    if all(H[k] for k in ("H1", "H2", "H3", "H4", "H5", "H6", "H7")):
        verdict = "OBSERVABILITY_LAW_SUPPORTED"
    elif all(H[k] for k in ("H1", "H5", "H6", "H7")):
        verdict = "PARTIAL"
    else:
        verdict = "NOT_SUPPORTED"

    stats = {
        "schema": "cain42.rsi_obs1.stats.v1",
        "study_id": "RSI-OBS-1-OBSERVABILITY-LAW",
        "small_f_tails": small_tail,
        "EXT1_small": {"detect": ext_small, "false": ext_small_fc, "n": n_small,
                       "wilson": wilson(sum(1 for r in rows if r["family"] in small_tail
                                            and r["arms"]["EXT1"]["detected"]), n_small)},
        "R8_small": {"detect": r8_small, "wilson": wilson(
            sum(1 for r in rows if r["family"] in small_tail and r["arms"]["R8"]["detected"]), n_small)},
        "BASE_small_false": base_small_fc,
        "paired_EXT1_vs_R8_small": p_ext_r8,
        "band_EXT1": ext_band, "band_ORACLE1": orc_band,
        "paired_ORACLE1_vs_EXT1_band": p_band,
        "calibration": cal,
        "axis_EXT1_detect": {"len": ext_len, "mag": ext_mag},
        "axis_R8_small_detect": r8_small_axes,
        "coincident": {a: {"detect": coin[a]["detect_rate"], "false": coin[a]["false_rate"]}
                       for a in ARMS},
        "head_only": {a: {"detect": head[a]["detect_rate"], "false": head[a]["false_rate"],
                          "solve": head[a]["solve"]} for a in ARMS},
        "flags": H,
    }

    res = {
        "schema": "cain42.rsi_obs1.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-OBS-1-OBSERVABILITY-LAW",
        "prereg_sha256": psha, "test_seeds": seeds,
        "n_tasks": len(rows), "n_arms": len(ARMS),
        "declared_space_n": N,
        "per_family": per_fam, "per_seed": per_seed, "stats": stats,
        "flags": H, "verdict": verdict,
        "charged_ops_all_arms": sum(r["arms"][a]["ops"] for r in rows for a in ARMS),
        "external_replications": 0, "model_calls": 0,
        "rows": rows,
    }
    (OUT / "OBS1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "OBS1_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1))
    print("verdict", verdict, "flags", H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

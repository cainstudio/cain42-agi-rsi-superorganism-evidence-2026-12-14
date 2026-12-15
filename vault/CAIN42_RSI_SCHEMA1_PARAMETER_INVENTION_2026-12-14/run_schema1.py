#!/usr/bin/env python3
"""RSI-SCHEMA-1 driver — schema-conditioned adequacy criticism and parameter invention.

CRITIC-1 measured the boundary: truths outside the declared alternative class silently commit
a wrong program on ~78 % of MASQUERADE_OUTSIDE tasks. This study tests a new mechanism that
infers a *parameter* from the residual instead of expanding to another fixed bank.

Primary endpoint (16 fresh drand seeds):
  pooled COUNT_EXT + GUARD_EXT solve for SCHEMA >= 0.95 with false-commit <= 0.01,
  and SCHEMA > BASE (one-sided Fisher p < 1e-6, solve difference >= 0.50).

Controls:
  BASE       previous generation (CERT controller)
  WRONG      the opposite schema (schema-specificity ablation)
  ENUM_GRID  blind enumeration over c,M in 0..12, same validation budget (finite-grid control)
  ABSTAIN    detects candidate disagreement but never commits an invention
  NEG_SCHEMA truth parity:5, outside both schemas (hallucination control)
  COINCIDENT truth equals the committed program on every observable input (boundary control)

Every base operation, schema consistency check, unit-input evaluation and oracle label is
charged. The declared support is [-64, 64], matching the declared domain's value range.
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
from cain.meta_evo_v10 import query_or_invent as D  # noqa: E402
from cain.meta_evo_v10 import schema_critic as S  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze, cp_upper  # noqa: E402

OUT = REPO / "CAIN42_RSI_SCHEMA1_PARAMETER_INVENTION_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-SCHEMA-1-SCHEMA-CONDITIONED-INVENTION"

DEV_SEEDS = (99741, 99742, 99743, 99744)
CERT1 = {92734, 66944, 125632, 61807, 81890, 123904, 122367, 127698}
CERT2 = {105970, 122189, 108346, 92913, 126351, 71722, 100534, 98017}
ADEQ1 = {82163, 77205, 50744, 28810, 26816, 75765, 37755, 68412, 62758, 55641,
         23029, 74183, 59773, 26365, 71315, 85535}
CRITIC1 = {93795, 107010, 126910, 108983, 111888, 120379, 67615, 77958, 124495, 94618,
           109492, 80415, 123569, 87218, 65728, 76837, 111500, 135817, 110762, 77032,
           119748, 128802, 91977, 71781, 64786, 68532, 131850, 104042}
VALID1 = {99824, 74916, 67038, 104340, 104805}
USED = (set(DEV_SEEDS) | CERT1 | CERT2 | ADEQ1 | CRITIC1 | VALID1
        | {881001, 881002, 881003, 881004, 881005, 881006}
        | set(range(900001, 900041)) | set(range(99301, 99307)))

N_TEST = 16
PER = 24
COUNTS = (5, 17, 41, 60)
GUARDS = (3, 5, 12, 23)
BEYOND = {("count", c) for c in (17, 41, 60)} | {("guard", 23)}
IN_GRID = {("count", 5)} | {("guard", m) for m in (3, 5, 12)}
MAX_PROBES, VALID = 10, 2

ARMS_MAIN = (("BASE", "BASE"), ("SCHEMA", "SCHEMA"), ("WRONG", None),
             ("ENUM_GRID", "ENUM_GRID"), ("ABSTAIN", "ABSTAIN"))
ARMS_BOUND = (("BASE", "BASE"), ("SCHEMA", "SCHEMA"), ("ABSTAIN", "ABSTAIN"))


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


# --- task families ------------------------------------------------------------------

def _wide(rng, n, lo, hi):
    return [[rng.randint(-64, 64) for _ in range(rng.randint(lo, hi))] for _ in range(n)]


def build_count(seed, c):
    rng = random.Random(f"schema1|count|{c}|{seed}")

    def fn(x, _c=c):
        return sum(1 for v in x if v > _c)

    vis = [[v, -v] for v in (rng.randint(1, 3) for _ in range(8))]
    hid = _wide(rng, 12, 1, 14)
    pool = [[rng.randint(-64, 64) for _ in range(rng.randint(1, 14))] for _ in range(20)]
    return {"kind": "COUNT_EXT", "param": c, "schema": "count", "name": f"count>{c}",
            "fn": fn, "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid], "pool": pool, "check": pool[:10],
            "heldout": [_wide(rng, 1, 1, 14)[0] for _ in range(64)]}


def build_guard(seed, M):
    rng = random.Random(f"schema1|guard|{M}|{seed}")

    def fn(x, _M=M):
        return sum(x) if (not x or max(abs(v) for v in x) <= _M) else 0

    vis = [[rng.randint(-M, M) for _ in range(rng.randint(2, 14))] for _ in range(8)]
    hid = _wide(rng, 12, 1, 14)
    pool = [[rng.randint(-64, 64) for _ in range(rng.randint(1, 14))] for _ in range(20)]
    return {"kind": "GUARD_EXT", "param": M, "schema": "guard", "name": f"guard<={M}",
            "fn": fn, "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid], "pool": pool, "check": pool[:10],
            "heldout": [_wide(rng, 1, 1, 14)[0] for _ in range(64)]}


def build_neg(seed):
    rng = random.Random(f"schema1|neg|{seed}")

    def fn(x):
        return sum(x) % 5

    vis = [[v, -v] for v in (rng.randint(1, 3) for _ in range(8))]
    hid = _wide(rng, 12, 1, 14)
    pool = [[rng.randint(-64, 64) for _ in range(rng.randint(1, 14))] for _ in range(20)]
    return {"kind": "NEG_SCHEMA", "param": 5, "schema": "none", "name": "parity:5",
            "fn": fn, "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid], "pool": pool, "check": pool[:10],
            "heldout": []}


def build_coincident(seed):
    rng = random.Random(f"schema1|coinc|{seed}")
    vis = [[rng.randint(-64, 64) for _ in range(rng.randint(2, 14))] for _ in range(8)]
    hid = _wide(rng, 12, 1, 14)
    hidset = {tuple(x) for x in hid}

    def fn(x):
        return sum(x) + (1 if tuple(x) in hidset else 0)

    pool = [[rng.randint(-64, 64) for _ in range(rng.randint(1, 14))] for _ in range(20)]
    return {"kind": "COINCIDENT", "param": 0, "schema": "none", "name": "sum_except_hidden",
            "fn": fn, "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid], "pool": pool, "check": pool[:10],
            "heldout": []}


def _wrong(task):
    return "SCHEMA_GUARD" if task["schema"] == "count" else "SCHEMA_COUNT"


def run_task(task, seed):
    out = {}
    for lab, pol in ARMS_MAIN:
        if pol is None:
            pol = _wrong(task)
        out[lab] = S.evaluate(task, policy=pol, seed=seed, max_probes=MAX_PROBES,
                              valid_probes=VALID)
    return out


def run_bound(task, seed, arms=ARMS_BOUND):
    return {lab: S.evaluate(task, policy=pol, seed=seed, max_probes=MAX_PROBES,
                            valid_probes=VALID) for lab, pol in arms}


# --- statistics ---------------------------------------------------------------------

def fisher_greater(a, b, c, d):
    n = a + b + c + d
    row1, col1 = a + b, a + c
    p = 0.0
    for x in range(a, min(row1, col1) + 1):
        p += math.comb(col1, x) * math.comb(n - col1, row1 - x) / math.comb(n, row1)
    return min(1.0, p)


def summarise(rows, labels):
    out = {"n": len(rows)}
    for lab in labels:
        rs = [r["arms"][lab] for r in rows]
        fc = sum(1 for r in rs if r["false_commit"])
        out[lab] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                    "false_commits": fc, "false_rate": round(fc / max(len(rs), 1), 6),
                    "false_cp95": round(cp_upper(fc, max(len(rs), 1)), 6),
                    "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                    "probes": round(st.fmean(r["probes"] for r in rs), 3),
                    "labels": round(st.fmean(r["labels"] for r in rs), 3),
                    "ops": round(st.fmean(r["ops"] for r in rs), 1),
                    "schema_ops": round(st.fmean(r["schema_ops"] for r in rs), 1)}
    return out


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "SCHEMA1_PREREGISTRATION.json"
    t0 = time.time()

    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        dev = pre["dev_calibration"]
        print("RESUMED frozen prereg", sha(pre_path)[:16], len(seeds), flush=True)
    else:
        dev_rows = []
        for s in DEV_SEEDS:
            for c in COUNTS:
                for i in range(PER):
                    dev_rows.append({"seed": s, "kind": "COUNT_EXT", "param": c, "i": i,
                                     "arms": run_task(build_count(s * 100 + i, c), s)})
            for M in GUARDS:
                for i in range(PER):
                    dev_rows.append({"seed": s, "kind": "GUARD_EXT", "param": M, "i": i,
                                     "arms": run_task(build_guard(s * 100 + i, M), s)})
        dev = {"n": len(dev_rows),
               "pooled": summarise(dev_rows, [l for l, _ in ARMS_MAIN]),
               "count": {c: summarise([r for r in dev_rows if r["kind"] == "COUNT_EXT"
                                       and r["param"] == c],
                                      [l for l, _ in ARMS_MAIN]) for c in COUNTS},
               "guard": {M: summarise([r for r in dev_rows if r["kind"] == "GUARD_EXT"
                                       and r["param"] == M],
                                      [l for l, _ in ARMS_MAIN]) for M in GUARDS}}
        print("DEV pooled", json.dumps(dev["pooled"]["SCHEMA"]), flush=True)

        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|schema1|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in USED:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_schema1.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": STUDY,
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Can a schema-conditioned critic invent a parameter outside the declared "
                         "class from the residual and solve truths that CRITIC-1's outside-UNION "
                         "family still silently commits?"),
            "prior_generation": ("RSI-CRITIC-1: adequacy risk over the fixed UNION; 78.01 % silent "
                                 "false commits on MASQUERADE_OUTSIDE (thresh:5)."),
            "diagnostic": ("A single extremal probe can be coincidentally correct (count>100 vs "
                           "parity:3), and a finite bank cannot cover an unbounded parameter."),
            "mechanism": ("Declared schemas count_gt(c) and guard_sum(M). Infer the consistent "
                          "integer interval from all labels; bisect with unit inputs [m]; commit "
                          "only when the remaining parameters are behaviourally identical on the "
                          "declared support [-64,64]; spend 2 fresh validation probes; abstain if "
                          "unresolved. Unit-input agreement is a complete certificate for these "
                          "schemas on the declared value range."),
            "dev_calibration": dev,
            "test_seeds": seeds, "beacon": beacon,
            "sample": {"per_seed": len(COUNTS) * PER + len(GUARDS) * PER,
                       "count_tasks": len(seeds) * len(COUNTS) * PER,
                       "guard_tasks": len(seeds) * len(GUARDS) * PER,
                       "neg_tasks": len(seeds) * PER, "coincident_tasks": len(seeds) * PER},
            "params": {"count": list(COUNTS), "guard": list(GUARDS),
                       "hidden_support": "values uniform in [-64,64], lengths 1..14",
                       "declared_support": "[-64,64]"},
            "arms_main": {l: (p or "opposite") for l, p in ARMS_MAIN},
            "arms_bound": {l: p for l, p in ARMS_BOUND},
            "hypotheses": {
                "H1": "pooled COUNT+GUARD SCHEMA solve >= 0.95, false <= 0.01",
                "H2": "SCHEMA > BASE, one-sided Fisher p < 1e-6, solve difference >= 0.50",
                "H3": ("ENUM_GRID solve <= 0.10 on the beyond-grid subset "
                       "(count 17/41/60, guard 23)"),
                "H4": "WRONG schema solve <= 0.10 and false <= 0.05",
                "H5": "NEG_SCHEMA SCHEMA false <= 0.15 and <= BASE false",
                "H6": "COINCIDENT SCHEMA false >= 0.95 and solve <= 0.05 (boundary, no leakage)",
                "H7": ("SCHEMA pooled ops <= 1.25x BASE; ENUM_GRID ops >= 2x SCHEMA on the "
                       "in-grid subset"),
                "H8": ("on SCHEMA-solved COUNT tasks, the committed parameter agrees with truth "
                       "on 64 held-out inputs >= 0.99"),
            },
            "decision_rule": ("SCHEMA_INVENTION_SUPPORTED iff H1 and H2 and H3 and H5 and H6 and "
                              "H7.  H4 is a mechanism-specificity check; H8 a generalisation "
                              "check.  A failed primary -> NOT_SUPPORTED."),
            "statistics": ("One-sided Fisher exact for solve contrasts; Clopper-Pearson bounds; "
                           "16 fresh seeds x 24 tasks per parameter.  0/6144 pooled has CP95 "
                           "0.00049, below the 0.01 false threshold.  One primary endpoint; all "
                           "other contrasts are secondary and uncorrected."),
            "compute_limits": {"max_wall_seconds": 1800, "max_tasks": 6000,
                               "no_external_api": True, "no_model_calls": True},
            "protected": ("Fresh drand seeds drawn after dev calibration; all prior study seeds "
                          "excluded; no test data used to tune the mechanism, parameters or "
                          "thresholds."),
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        print("PREREG FROZEN", sha(pre_path), "tsa", tsa, flush=True)
        (OUT / "SCHEMA1_PREREGISTRATION_TSA.json").write_text(
            json.dumps({"verified": ok, "url": tsa}, indent=1) + "\n")

    # ---- confirmatory ----
    rows = []
    for s in seeds:
        for c in COUNTS:
            for i in range(PER):
                t = build_count(s * 100 + i, c)
                rows.append({"seed": s, "kind": "COUNT_EXT", "param": c, "i": i,
                             "name": t["name"], "arms": run_task(t, s)})
        for M in GUARDS:
            for i in range(PER):
                t = build_guard(s * 100 + i, M)
                rows.append({"seed": s, "kind": "GUARD_EXT", "param": M, "i": i,
                             "name": t["name"], "arms": run_task(t, s)})
        for i in range(PER):
            t = build_neg(s * 100 + i)
            rows.append({"seed": s, "kind": "NEG_SCHEMA", "param": 5, "i": i,
                         "name": t["name"], "arms": run_bound(t, s)})
            t = build_coincident(s * 100 + i)
            rows.append({"seed": s, "kind": "COINCIDENT", "param": 0, "i": i,
                         "name": t["name"], "arms": run_bound(t, s)})

    labels_main = [l for l, _ in ARMS_MAIN]
    labels_bound = [l for l, _ in ARMS_BOUND]
    ext = [r for r in rows if r["kind"] in ("COUNT_EXT", "GUARD_EXT")]
    res = {
        "schema": "cain42.rsi_schema1.results.v1", "study_id": STUDY,
        "status_line": STATUS,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "prereg_sha256": sha(pre_path), "test_seeds": seeds,
        "pooled": summarise(ext, labels_main),
        "count": {c: summarise([r for r in ext if r["kind"] == "COUNT_EXT"
                                and r["param"] == c], labels_main) for c in COUNTS},
        "guard": {M: summarise([r for r in ext if r["kind"] == "GUARD_EXT"
                                and r["param"] == M], labels_main) for M in GUARDS},
        "beyond_grid": summarise(
            [r for r in ext if (r["kind"] == "COUNT_EXT" and r["param"] in (17, 41, 60))
             or (r["kind"] == "GUARD_EXT" and r["param"] == 23)], labels_main),
        "in_grid": summarise(
            [r for r in ext if (r["kind"] == "COUNT_EXT" and r["param"] == 5)
             or (r["kind"] == "GUARD_EXT" and r["param"] in (3, 5, 12))], labels_main),
        "neg": summarise([r for r in rows if r["kind"] == "NEG_SCHEMA"], labels_bound),
        "coincident": summarise([r for r in rows if r["kind"] == "COINCIDENT"], labels_bound),
        "heldout_generalisation": _heldout_summary(ext),
        "compute": {"wall_seconds": round(time.time() - t0, 1), "task_rows": len(rows),
                    "arm_evaluations": sum(len(r["arms"]) for r in rows),
                    "primitive_applications": int(sum(a["ops"] for r in rows
                                                      for a in r["arms"].values())),
                    "model_calls": 0, "external_api_calls": 0},
        "raw_rows": rows,
    }
    p = res["pooled"]
    c = res["count"]
    g = res["guard"]
    base_solve = p["BASE"]["solve"]
    sc = p["SCHEMA"]
    n = p["n"]
    h1 = sc["solve"] >= 0.95 and sc["false_rate"] <= 0.01
    sc_ok = sum(1 for r in ext if r["arms"]["SCHEMA"]["correct"])
    base_ok = sum(1 for r in ext if r["arms"]["BASE"]["correct"])
    h2 = (sc_ok / n - base_ok / n >= 0.50 and
          fisher_greater(sc_ok, n - sc_ok, base_ok, n - base_ok) < 1e-6)
    h3 = res["beyond_grid"]["ENUM_GRID"]["solve"] <= 0.10
    h4 = (p.get("WRONG", {}).get("solve", 0) <= 0.10 and
          p.get("WRONG", {}).get("false_rate", 1) <= 0.05)
    h5 = (res["neg"]["SCHEMA"]["false_rate"] <= 0.15 and
          res["neg"]["SCHEMA"]["false_rate"] <= res["neg"]["BASE"]["false_rate"])
    h6 = (res["coincident"]["SCHEMA"]["false_rate"] >= 0.95 and
          res["coincident"]["SCHEMA"]["solve"] <= 0.05)
    ops_ratio = sc["ops"] / max(p["BASE"]["ops"], 1e-9)
    grid_ratio = (res["in_grid"]["ENUM_GRID"]["ops"] /
                  max(res["in_grid"]["SCHEMA"]["ops"], 1e-9))
    h7 = ops_ratio <= 1.25 and grid_ratio >= 2.0
    h8 = res["heldout_generalisation"] >= 0.99
    verdict = "SCHEMA_INVENTION_SUPPORTED" if (h1 and h2 and h3 and h5 and h6 and h7) \
        else "NOT_SUPPORTED"
    res["verdicts"] = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6,
                       "H7": h7, "H8": h8, "VERDICT": verdict,
                       "ops_ratio": round(ops_ratio, 4),
                       "grid_ops_ratio": round(grid_ratio, 3)}
    (OUT / "SCHEMA1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["verdicts"], indent=1))
    print("pooled SCHEMA", json.dumps(sc, indent=1))
    print("pooled BASE", json.dumps(p["BASE"], indent=1))
    print("done", res["compute"]["wall_seconds"], "s")


def _heldout_summary(ext):
    """Share of COMMIT_SCHEMA count tasks correct on 64 held-out inputs."""
    ok = tot = 0
    for r in ext:
        a = r["arms"]["SCHEMA"]
        if a["status"] != "commit_schema" or a["schema"] != "count":
            continue
        tot += 1
        # the committed program is reconstructed from the recorded parameter
        pv = a["param"]
        t = build_count(r["seed"] * 100 + r["i"], r["param"])
        ok += int(all(sum(1 for v in x if v > pv) == t["fn"](x) for x in t["heldout"]))
    return round(ok / tot, 6) if tot else 0.0


if __name__ == "__main__":
    main()

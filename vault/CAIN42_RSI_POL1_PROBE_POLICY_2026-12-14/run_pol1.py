#!/usr/bin/env python3
"""RSI-POL-1 driver — probe policy under unidentifiable alignment.

Dev: 6 seeds, select the best fixed policy under a detection floor.
Test: 12 fresh seeds, two protected mixtures (A: band-heavy; B: tail-heavy).
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import probe_policy as P  # noqa: E402

OUT = REPO / "CAIN42_RSI_POL1_PROBE_POLICY_2026-12-14"
ROWS = OUT / "POL1_ROWS.partial.jsonl"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99601, 99602, 99603, 99604, 99605, 99606)
USED_SEEDS = set(DEV_SEEDS) | {881001, 881002, 881003, 881004, 881005, 881006} | \
    set(range(900001, 900041)) | {92734, 66944, 125632, 61807, 81890, 123904, 122367, 127698} | \
    {82163, 77205, 50744, 28810, 26816, 75765, 37755, 68412, 62758, 55641, 23029, 74183,
     59773, 26365, 71315, 85535} | {64037, 71360, 49385, 33759, 74948, 59979, 38600, 55783,
                                    85030, 27256, 37102, 46682}
ATTEMPT1 = OUT / "ATTEMPT1_INVALID"
if ATTEMPT1.exists() and (ATTEMPT1 / "POL1_PREREGISTRATION.json").exists():
    _old = json.loads((ATTEMPT1 / "POL1_PREREGISTRATION.json").read_text())
    USED_SEEDS |= set(_old.get("test_seeds", []))
N_TEST = 12
PER_FAM = 16
PER_FAM_DEV = 8
FIXED = ("EXT1", "R4", "R8", "R16", "EXT4", "EXT8", "EXT16")
POLICIES = P.POLICIES
FAMILIES = O.get_families()
TAIL = [f.name for f in FAMILIES if f.axis in ("len", "mag") and f.f > 0]
BAND = [f.name for f in FAMILIES if f.axis == "band"]
COIN = ["COINCIDENT"]
HEAD = ["HEAD_ONLY"]
GROUPS = {"tail": TAIL, "band": BAND, "coincident": COIN, "head": HEAD}
W_DEV = {"tail": 0.5, "band": 0.3, "coincident": 0.1, "head": 0.1}
W_A = {"tail": 0.3, "band": 0.3, "coincident": 0.2, "head": 0.2}
W_B = {"tail": 0.6, "band": 0.2, "coincident": 0.1, "head": 0.1}
DIV_DEV = {"tail": 0.5, "band": 0.5}
DIV_A = {"tail": 0.5, "band": 0.5}
DIV_B = {"tail": 0.75, "band": 0.25}
FLOOR = 0.90


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def summarise(rows, fam):
    R = [r for r in rows if r["family"] == fam]
    out = {"n": len(R)}
    for pol in POLICIES:
        det = sum(1 for r in R if r["arms"][pol]["detected"])
        fc = sum(1 for r in R if r["arms"][pol]["false_commit"])
        cor = sum(1 for r in R if r["arms"][pol]["correct"])
        out[pol] = {
            "detect_rate": round(det / max(len(R), 1), 6),
            "false_rate": round(fc / max(len(R), 1), 6),
            "solve": round(cor / max(len(R), 1), 6),
            "labels": round(st.fmean(r["arms"][pol]["labels"] for r in R), 4) if R else 0.0,
            "ops": round(st.fmean(r["arms"][pol]["ops"] for r in R), 2) if R else 0.0,
        }
    return out


def _group_mean(per_fam, names, field):
    return st.fmean(per_fam[f][pol][field] for f in names) if names else 0.0


def combine(per_fam, div_weights, cost_weights):
    """Divergent detection on tails+bands; label/ops cost on the full mixture."""
    out = {}
    for pol in POLICIES:
        det = sum(w * st.fmean(per_fam[f][pol]["detect_rate"] for f in GROUPS[g])
                  for g, w in div_weights.items())
        false = sum(w * st.fmean(per_fam[f][pol]["false_rate"] for f in GROUPS[g])
                    for g, w in div_weights.items())
        labels = sum(w * st.fmean(per_fam[f][pol]["labels"] for f in GROUPS[g])
                     for g, w in cost_weights.items())
        ops = sum(w * st.fmean(per_fam[f][pol]["ops"] for f in GROUPS[g])
                  for g, w in cost_weights.items())
        out[pol] = {"detection": round(det, 6), "false": round(false, 6),
                    "labels": round(labels, 4), "ops": round(ops, 2),
                    "detection_per_label": round(det / labels, 6) if labels > 0 else 0.0}
    return out


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "POL1_PREREGISTRATION.json"

    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        psha = sha(pre_path)
        best_fixed = pre["selected_fixed"]
        print("RESUMED", psha[:16], "seeds", seeds, "best", best_fixed, flush=True)
    else:
        # ---- dev: select the best fixed policy under the detection floor ----
        t0 = time.time()
        dev_rows = []
        for s in DEV_SEEDS:
            for fam in FAMILIES:
                for i in range(PER_FAM_DEV):
                    t = P.build_task(fam, s * 100 + i)
                    base = O.identify(t)
                    sc = P.alignment_score(t, base)
                    dev_rows.append({"seed": s, "family": fam.name, "axis": fam.axis,
                                     "f": fam.f, "i": i, "alignment_score": sc,
                                     "arms": {pol: P.evaluate(t, pol, s, base) for pol in POLICIES}})
        dev_fam = {f.name: summarise(dev_rows, f.name) for f in FAMILIES}
        dev_w = combine(dev_fam, DIV_DEV, W_DEV)
        eligible = [pol for pol in FIXED if dev_w[pol]["detection"] >= FLOOR]
        if eligible:
            best_fixed = min(eligible, key=lambda p: (dev_w[p]["labels"], -dev_w[p]["detection"]))
        else:
            best_fixed = max(FIXED, key=lambda p: dev_w[p]["detection"])
        dev_secs = round(time.time() - t0, 1)
        print("DEV", json.dumps({p: dev_w[p] for p in POLICIES}, indent=1), flush=True)
        print("best fixed", best_fixed, flush=True)

        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|pol1b|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 70000 + 20000
            if s not in seeds and s not in USED_SEEDS:
                seeds.append(s)
            i += 1

        pre = {
            "schema": "cain42.rsi_pol1.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-POL-1-PROBE-POLICY",
            "attempt": 2,
            "invalidated_attempt": ("ATTEMPT1_INVALID: detection was averaged over no-error tasks "
                                    "(0 by definition), making the floor impossible and rewarding "
                                    "cheap partial detection.  Fixed: divergent-conditional "
                                    "detection + full-mixture label cost + non-inferiority."),
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Can an adaptive probe policy beat the best fixed hedge when tail-vs-band "
                         "alignment is not observable?  The observable data are identical across "
                         "families; only hidden truth differs."),
            "prior_generation": ("RSI-OBS-1 (observability law), RSI-VALID-1/CRITIC-1 (gate), "
                                 "RSI-SCHEMA-1 (schema invention), RSI-EXT-1 (falsifier not causal), "
                                 "RSI-BUDGET-3 (query-space closure)."),
            "mechanism": ("Families share visible/pool/check for a fixed seed; only the hidden "
                          "divergence set differs.  Fixed policies: EXT1, random-r, extremal+r. "
                          "SEQ4/8/16T25: extremal + random with a Bayesian stop rule (prior over f, "
                          "stop when P(f>=0.05 | non-detections) < tau).  ADAPT_RIVAL: label-free "
                          "rival-disagreement score chooses EXT1 or R8.  ORACLE_POLICY: family-aware "
                          "upper bound (diagnostic)."),
            "identifiability": ("All families share the same observable inputs, so any label-free "
                                "score is identical across families.  Label-free adaptivity is "
                                "therefore impossible by construction; only label-dependent stopping "
                                "can adapt."),
            "priors": {"f_prior": P.F_PRIOR, "f_min": P.F_MIN, "tau": P.STOP_TAU},
            "mixtures": {"cost_dev": W_DEV, "cost_A": W_A, "cost_B": W_B,
                         "div_dev": DIV_DEV, "div_A": DIV_A, "div_B": DIV_B,
                         "groups": {g: names for g, names in GROUPS.items()}},
            "hypotheses": {
                "H1": ("Label-free unidentifiability: within each seed the alignment score is "
                       "identical across families (max-min <= 1e-9); ADAPT_RIVAL tail detection "
                       ">= 0.95 and band detection <= 0.10."),
                "H2": ("Fixed hedge: the dev-selected fixed policy has divergent-task detection "
                       ">= 0.90 on dev and >= 0.85 on test A."),
                "H3": ("Price of unidentifiability: ORACLE_POLICY test-A detection minus the best "
                       "fixed detection <= 0.10, and best-fixed labels <= 1.5 x oracle labels."),
                "H4": ("Label-dependent adaptivity: the best SEQ policy on test A has divergent-task "
                       "detection >= best fixed - 0.05 AND full-mixture labels <= best fixed - 1.0. "
                       "Cheap partial detection does not pass."),
                "H5": ("Boundaries: COINCIDENT every policy detection 0 and false 1; HEAD_ONLY every "
                       "policy detection 0, false 0, solve 1."),
                "H6": ("Mixture shift: report the best fixed on test A and B; descriptive, never "
                       "rescues a failed primary."),
            },
            "decision": ("LABEL_DEPENDENT_ADAPTIVITY_SUPPORTED iff H4 and H5; "
                         "UNIDENTIFIABILITY_CONFIRMED iff H1, H2, H3, H5 and not H4; else PARTIAL."),
            "primary_endpoint": ("Test-A divergent-task detection and full-mixture label cost of "
                                 "the best SEQ vs the dev-selected best fixed policy."),
            "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                       "tasks_per_family_per_seed": PER_FAM,
                       "dev_tasks_per_family_per_seed": PER_FAM_DEV,
                       "test_seeds_derived_from": beacon, "dev_seconds": dev_secs},
            "test_seeds": seeds,
            "selected_fixed": best_fixed,
            "dev_metrics": dev_w,
            "dev_family_metrics": dev_fam,
            "compute_policy": ("every base identification, certificate check, probe evaluation, "
                               "label and post-detection refit is charged."),
            "external_replications": 0, "model_calls": 0,
            "code_sha256": {
                "cain/meta_evo_v10/probe_policy.py": sha(REPO / "cain/meta_evo_v10/probe_policy.py"),
                "cain/meta_evo_v10/observability_limit.py": sha(REPO / "cain/meta_evo_v10/observability_limit.py"),
                "cain/meta_evo_v10/separating_certificate.py": sha(REPO / "cain/meta_evo_v10/separating_certificate.py"),
                "cain/meta_evo_v10/query_or_invent.py": sha(REPO / "cain/meta_evo_v10/query_or_invent.py"),
            },
        }
        pre_path.write_text(json.dumps(pre, indent=1) + "\n")
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        print("prereg", psha[:16], "rfc3161", ok, tsa, "seeds", seeds, flush=True)

    # ---- test ----
    done, rows = set(), []
    if ROWS.exists():
        for line in ROWS.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                rows.append(r)
                done.add(r["seed"])
        print("resume", len(rows), "rows", flush=True)
    for s in seeds:
        if s in done:
            continue
        buf = []
        for fam in FAMILIES:
            for i in range(PER_FAM):
                t = P.build_task(fam, s * 100 + i)
                base = O.identify(t)
                sc = P.alignment_score(t, base)
                buf.append({"seed": s, "family": fam.name, "axis": fam.axis, "f": fam.f, "i": i,
                            "alignment_score": sc,
                            "arms": {pol: P.evaluate(t, pol, s, base) for pol in POLICIES}})
        with ROWS.open("a") as fh:
            for r in buf:
                fh.write(json.dumps(r) + "\n")
        rows.extend(buf)
        print("seed", s, "done", flush=True)

    per_fam = {f.name: summarise(rows, f.name) for f in FAMILIES}
    test_A = combine(per_fam, DIV_A, W_A)
    test_B = combine(per_fam, DIV_B, W_B)

    # H1 identifiability: score identical across families within each seed
    score_spread = {}
    for s in seeds:
        ss = [r["alignment_score"] for r in rows if r["seed"] == s]
        score_spread[str(s)] = round(max(ss) - min(ss), 12) if ss else 0.0
    h1_score = all(v <= 1e-9 for v in score_spread.values())
    adapt_tail = st.fmean(per_fam[f]["ADAPT_RIVAL"]["detect_rate"] for f in TAIL)
    adapt_band = st.fmean(per_fam[f]["ADAPT_RIVAL"]["detect_rate"] for f in BAND)

    # H4: best SEQ by detection per label on test A
    seqs = ("SEQ4T25", "SEQ8T25", "SEQ16T25")
    best_seq = max(seqs, key=lambda p: (test_A[p]["detection_per_label"], test_A[p]["detection"]))
    bf = test_A[best_fixed]
    sq = test_A[best_seq]
    h4 = (sq["detection"] >= bf["detection"] - 0.05
          and sq["labels"] <= bf["labels"] - 1.0)

    H = {
        "H1": h1_score and adapt_tail >= 0.95 and adapt_band <= 0.10,
        "H2": (pre["dev_metrics"][best_fixed]["detection"] >= FLOOR
               and bf["detection"] >= 0.85),
        "H3": ((test_A["ORACLE_POLICY"]["detection"] - bf["detection"] <= 0.10)
               and (bf["labels"] <= 1.5 * test_A["ORACLE_POLICY"]["labels"] + 1e-9)),
        "H4": h4,
        "H5": (all(per_fam["COINCIDENT"][p]["detect_rate"] == 0.0
                   and per_fam["COINCIDENT"][p]["false_rate"] == 1.0 for p in POLICIES)
               and all(per_fam["HEAD_ONLY"][p]["detect_rate"] == 0.0
                       and per_fam["HEAD_ONLY"][p]["false_rate"] == 0.0
                       and per_fam["HEAD_ONLY"][p]["solve"] == 1.0 for p in POLICIES)),
    }
    if H["H4"] and H["H5"]:
        verdict = "LABEL_DEPENDENT_ADAPTIVITY_SUPPORTED"
    elif H["H1"] and H["H2"] and H["H3"] and H["H5"] and not H["H4"]:
        verdict = "UNIDENTIFIABILITY_CONFIRMED"
    else:
        verdict = "PARTIAL"

    stats = {
        "schema": "cain42.rsi_pol1.stats.v1",
        "study_id": "RSI-POL-1-PROBE-POLICY",
        "selected_fixed": best_fixed,
        "dev_weighted": pre["dev_metrics"],
        "test_A": test_A, "test_B": test_B,
        "score_spread_by_seed": score_spread,
        "adapt_rival_tail_detect": round(adapt_tail, 6),
        "adapt_rival_band_detect": round(adapt_band, 6),
        "best_seq": best_seq,
        "best_fixed_test_A": bf, "best_seq_test_A": sq,
        "oracle_test_A": test_A["ORACLE_POLICY"],
        "flags": H,
    }
    res = {
        "schema": "cain42.rsi_pol1.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-POL-1-PROBE-POLICY",
        "prereg_sha256": psha, "test_seeds": seeds, "selected_fixed": best_fixed,
        "n_tasks": len(rows), "n_arms": len(POLICIES),
        "per_family": per_fam, "stats": stats, "flags": H, "verdict": verdict,
        "charged_ops_all_arms": sum(r["arms"][p]["ops"] for r in rows for p in POLICIES),
        "external_replications": 0, "model_calls": 0,
        "rows": rows,
    }
    (OUT / "POL1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "POL1_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1))
    print("verdict", verdict, "flags", H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

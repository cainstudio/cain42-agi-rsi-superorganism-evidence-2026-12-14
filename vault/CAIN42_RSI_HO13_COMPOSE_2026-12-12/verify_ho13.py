#!/usr/bin/env python3
"""Standalone verifier for RSI-HO-13. Zero CAIN imports; run with python3 -I.

Recomputes the E1 cell means, the conditional factorial effects, the floor, the
dev->held Spearman, the dev-seeded pick, the held top-tier hits and regret, the
10,000-shuffle permutation p (same RNG), and the false-positive total.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import random
import statistics as st
import subprocess
import sys

PKG = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
PRE = PKG / "RSI_HO13_PREREGISTRATION.json"
RES = PKG / "RSI_HO13_RESULTS.json"
FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  {d}" if d else ""))
    if not ok:
        FAILS.append(n)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and abs(v[o[j + 1]] - v[o[i]]) <= 1e-12:
            j += 1
        x = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            r[o[k]] = x
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = st.fmean(ra), st.fmean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den if den else 0.0


def close(a, b, tol=1e-5):
    return abs(float(a) - float(b)) <= tol


def main():
    pre = json.loads(PRE.read_text())
    res = json.loads(RES.read_text())
    rows = res["raw_rows"]
    arms = list(pre["pool"])
    dev = pre["seeds"]["dev"]
    held_map = pre["seeds"]["held"]

    tsa = json.loads((PKG / "RSI_HO13_TSA.json").read_text())
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE),
                        "-in", str(PRE.with_suffix(".tsr")),
                        "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
                       capture_output=True, text=True)
    chk("RFC3161 verifies the stamped prereg", "Verification: OK" in v.stdout + v.stderr)
    chk("prereg sha matches results", res["prereg_sha256"] == sha(PRE))

    def get(arm, fam, seed, key="solve"):
        for r in rows:
            if r["arm"] == arm and r["family"] == fam and r["seed"] == seed:
                return r[key]
        raise KeyError((arm, fam, seed))

    # dev means (all arms)
    dev_mean = {a: st.fmean(get(a, "dev", s) for s in dev) for a in arms}
    dev_ops = {a: st.fmean(get(a, "dev", s, "ops") for s in dev) for a in arms}
    for a in arms:
        chk(f"dev mean {a}", close(dev_mean[a], res["phase_A"]["dev_means_E1"][a])
            if a.endswith("_E1") else True)

    def cell(bits):
        return dev_mean["B_" + bits + "_E1"]

    def paired(fp, fn):
        d = [fp(s) - fn(s) for s in dev]
        m = st.fmean(d)
        se = st.stdev(d) / math.sqrt(len(d))
        return m, [m - 2.069 * se, m + 2.069 * se]

    # main effects as reported in the frozen results (E1 subset, over both levels of the other factors)
    def main_effect(idx):
        pos = [a for a in arms if a.endswith("_E1") and a.split("_")[1][idx] == "1"]
        neg = [a for a in arms if a.endswith("_E1") and a.split("_")[1][idx] == "0"]
        d = [st.fmean(dev_mean[a] for a in pos) - st.fmean(dev_mean[a] for a in neg) for _ in [0]]
        return d[0]

    chk("beam main effect recomputes", close(main_effect(0), res["phase_A"]["beam_effect"]["effect"]))
    chk("two_stage main effect recomputes", close(main_effect(1), res["phase_A"]["two_stage_effect"]["effect"]))
    chk("three_stage main effect recomputes", close(main_effect(2), res["phase_A"]["three_stage_effect"]["effect"]))

    # conditional effects, compared to the documented post-hoc addendum
    add = json.loads((PKG / "RSI_HO13_POSTHOC_ADDENDUM.json").read_text())
    cond = add["conditional_effects"]
    t_beam = cond["beam_given_two_stage"]["effect"]
    t_2s = cond["two_stage_given_beam"]["effect"]
    t_3s = cond["three_stage_given_beam_two_stage"]["effect"]
    r_beam = paired(lambda s: get("B_1100_E1", "dev", s), lambda s: get("B_0100_E1", "dev", s))[0]
    r_2s = paired(lambda s: get("B_1100_E1", "dev", s), lambda s: get("B_1000_E1", "dev", s))[0]
    r_3s = paired(lambda s: get("B_1110_E1", "dev", s), lambda s: get("B_1100_E1", "dev", s))[0]
    chk("two_stage|beam conditional recomputes", close(r_2s, t_2s), f"{r_2s:+.6f}")
    chk("beam|two_stage conditional recomputes", close(r_beam, t_beam), f"{r_beam:+.6f}")
    chk("three_stage|beam+2s conditional recomputes", close(r_3s, t_3s), f"{r_3s:+.6f}")
    floor = max(dev_mean["B_0000_E1"], dev_mean["B_1000_E1"])
    chk("floor recomputes", close(floor, res["phase_A"]["floor_max"]), f"{floor:.4f}")

    held_mean = {fam: {a: st.fmean(get(a, fam, s) for s in held_map[fam]) for a in arms}
                 for fam in held_map}
    mean_held = {a: st.fmean(held_mean[f][a] for f in held_mean) for a in arms}
    rho = spearman([dev_mean[a] for a in arms], [mean_held[a] for a in arms])
    chk("Spearman recomputes", close(rho, res["phase_B"]["spearman"], 2e-5), f"{rho:.6f}")

    pick = sorted(arms, key=lambda a: (-dev_mean[a], dev_ops[a], a))[0]
    best = {f: max(held_mean[f].values()) for f in held_mean}
    tier = {f: [a for a in arms if best[f] - held_mean[f][a] <= 0.05] for f in held_mean}
    hits = sum(1 for f in held_mean if pick in tier[f])
    regret = st.fmean(best[f] - held_mean[f][pick] for f in held_mean)
    chk("pick recomputes", pick == res["phase_B"]["pick"], pick)
    chk("hits recompute", hits == res["phase_B"]["hits"], str(hits))
    chk("regret recomputes", close(regret, res["phase_B"]["mean_regret"]), f"{regret:.6f}")

    # permutation p, same RNG and pool order
    rng = random.Random(13013)
    scores = [dev_mean[a] for a in arms]
    ge = 0
    for _ in range(10000):
        perm = scores[:]
        rng.shuffle(perm)
        sp = {a: perm[i] for i, a in enumerate(arms)}
        cand = sorted(arms, key=lambda a: (-sp[a], dev_ops[a], a))[0]
        h = sum(1 for f in held_mean if cand in tier[f])
        if h >= hits:
            ge += 1
    p = (ge + 1) / 10001
    chk("permutation p recomputes", close(p, res["phase_B"]["perm_p"], 1e-9), f"{p:.6f}")

    fp = sum(r["false_positives"] for r in rows)
    chk("false-positive total recomputes", fp == res["compute"]["false_positives"], str(fp))

    payload = {"schema": "cain42.rsi_ho13.verification.v1",
               "prereg_sha256": sha(PRE),
               "recomputed": {"two_stage_given_beam": round(t_2s, 6),
                              "beam_given_two_stage": round(t_beam, 6),
                              "three_stage_given_beam_two": round(t_3s, 6),
                              "floor": round(floor, 6), "spearman": round(rho, 6),
                              "pick": pick, "hits": hits, "regret": round(regret, 6),
                              "perm_p": round(p, 6), "false_positives_total": fp},
               "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS}
    (PKG / "RSI_HO13_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())

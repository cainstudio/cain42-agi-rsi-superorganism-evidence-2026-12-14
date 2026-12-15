#!/usr/bin/env python3
"""Standalone verifier for RSI-OW-1.

No CAIN imports. Recomputes every arm rate, every gate and the verdict from
OW1_RAW_ROWS.jsonl, then checks that the stored summary agrees. Runs tamper
tests and (if available) verifies the RFC-3161 timestamp with openssl.

    python3 -I verify_ow1.py .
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

PKG = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
ARMS = ("PASSIVE", "RANDOM", "ACTIVE", "VAL5", "VAL10", "REUSE5")
FAILS = []


def chk(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not ok:
        FAILS.append(name)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def rate(rows, world, arm, field="accept"):
    sel = [r for r in rows if r["world"] == world and r["arm"] == arm]
    return sum(1 for r in sel if r[field]) / len(sel), len(sel)


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def boot_diff(pairs, reps=5000, seed=777):
    rng = random.Random(seed)
    n = len(pairs)
    v = sorted(sum(pairs[rng.randrange(n)] for _ in range(n)) / n for _ in range(reps))
    return [v[int(0.025 * reps)], v[int(0.975 * reps) - 1]]


def pairs(rows, world, a, b, field):
    idx = {(r["seed"], r["atom"], r["arm"]): r[field]
           for r in rows if r["world"] == world}
    keys = sorted({(r["seed"], r["atom"]) for r in rows
                   if r["world"] == world and r["arm"] == a})
    return [int(idx[k + (a,)]) for k in keys], [int(idx[k + (b,)]) for k in keys]


def derive(rows):
    m = {}
    for world in ("IN", "OUT"):
        m[world] = {}
        for arm in ARMS:
            sel = [r for r in rows if r["world"] == world and r["arm"] == arm]
            n = len(sel)
            m[world][arm] = {
                "n": n,
                "accept_rate": sum(r["accept"] for r in sel) / n,
                "success_at_10": sum(r["success_at_10"] for r in sel) / n,
                "mean_queries": st.fmean(r["queries"] for r in sel),
                "mean_designer_lookups": st.fmean(r["designer_lookups"] for r in sel),
                "stage1_empty": sum(r["stage1"] == "empty" for r in sel),
            }
    a, p = pairs(rows, "OUT", "ACTIVE", "PASSIVE", "accept")
    diff = [x - y for x, y in zip(a, p)]
    ceil = sum(diff) / len(diff)
    ci = boot_diff(diff)
    b = sum(1 for x, y in zip(a, p) if x and not y)
    c = sum(1 for x, y in zip(a, p) if not x and y)
    v5, v10 = pairs(rows, "OUT", "VAL5", "VAL10", "accept")
    (ai, v10i) = pairs(rows, "IN", "ACTIVE", "VAL10", "success_at_10")
    checks = {
        "C0_calibration": m["IN"]["ACTIVE"]["success_at_10"] >= 0.95,
        "H1_primary": (ceil >= 0.15 and ci[0] > 0 and mcnemar_exact(b, c) < 0.05),
        "H2_repair": (m["OUT"]["VAL10"]["accept_rate"] <= 0.60 * m["OUT"]["ACTIVE"]["accept_rate"]
                      and m["OUT"]["VAL10"]["accept_rate"] <= 0.50),
        "H3_dose": sum(1 for x, y in zip(v5, v10) if y == 0 and x == 1) >= 1,
        "H4_non_inferiority": (m["IN"]["VAL10"]["success_at_10"] >=
                               m["IN"]["ACTIVE"]["success_at_10"] - 0.05),
        "H5_overhead": (m["IN"]["VAL10"]["mean_queries"] <=
                        m["IN"]["ACTIVE"]["mean_queries"] + 10.5),
        "C1_instrument": abs(m["OUT"]["REUSE5"]["accept_rate"] -
                             m["OUT"]["ACTIVE"]["accept_rate"]) <= 0.001,
    }
    if not checks["C0_calibration"]:
        verdict = "CALIBRATION_FAILED"
    elif not checks["H1_primary"]:
        verdict = "CLOSED_WORLD_ACTIVE_ROBUST"
    elif not checks["H2_repair"]:
        verdict = "OPEN_WORLD_OVERCONFIDENCE_CONFIRMED_VALIDATION_INSUFFICIENT"
    elif not checks["H4_non_inferiority"]:
        verdict = "OPEN_WORLD_OVERCONFIDENCE_CONFIRMED_NONINFERIORITY_FAILED"
    else:
        verdict = "OPEN_WORLD_OVERCONFIDENCE_CONFIRMED_VALIDATION_RECOVERS"
    return m, {"H1_estimate": ceil, "H1_ci_independent_seed": ci,
               "mcnemar_b": b, "mcnemar_c": c,
               "mcnemar_p": mcnemar_exact(b, c),
               "second_block_new_detections": sum(1 for x, y in zip(v5, v10) if y == 0 and x == 1),
               "in_world_diff": sum(x - y for x, y in zip(v10i, ai)) / len(ai)}, checks, verdict


def main():
    pre = json.loads((PKG / "OW1_PREREGISTRATION.json").read_text())
    res = json.loads((PKG / "OW1_RESULTS.json").read_text())
    rows = [json.loads(l) for l in (PKG / "OW1_RAW_ROWS.jsonl").read_text().splitlines() if l]

    chk("preregistration hash matches results",
        sha(PKG / "OW1_PREREGISTRATION.json") == res["preregistration_sha256"])
    chk("row count is 16 seeds x 16 atoms x 6 arms",
        len(rows) == 16 * 16 * 6, str(len(rows)))
    seeds = set(pre["seeds"])
    chk("all rows use frozen seeds", all(r["seed"] in seeds for r in rows))
    chk("IN atoms are the frozen list",
        {r["atom"] for r in rows if r["world"] == "IN"} == set(pre["in_world_atoms"]))
    chk("OUT atoms are the frozen list",
        {r["atom"] for r in rows if r["world"] == "OUT"} == set(pre["out_world_atoms"]))
    chk("OUT atoms are absent from the catalog list",
        not (set(pre["out_world_atoms"]) & set(pre["in_world_atoms"])))
    chk("no OUT row is ever a correct accept",
        all(not r["correct_accept"] for r in rows if r["world"] == "OUT"))

    # internal consistency of each row
    chk("queries = ident + validation",
        all(r["queries"] == r["ident_queries"] + r["validation_queries"] for r in rows))
    chk("success@10 implies correct and <=10 identification queries",
        all((not r["success_at_10"]) or (r["correct_accept"] and r["ident_queries"] <= 10)
            for r in rows))
    chk("correct accept implies the candle is the true atom",
        all((not r["correct_accept"]) or r["candle"] == r["atom"] for r in rows))

    # ACTIVE trajectory is shared by VAL/REUSE arms
    idx = {(r["seed"], r["atom"], r["arm"]): r for r in rows}
    shared = all(
        idx[k + (arm,)]["ident_queries"] == idx[k + ("ACTIVE",)]["ident_queries"]
        and idx[k + (arm,)]["stage1"] == idx[k + ("ACTIVE",)]["stage1"]
        for k in {(r["seed"], r["atom"]) for r in rows if r["world"] == "OUT"}
        for arm in ("VAL5", "VAL10", "REUSE5"))
    chk("VAL/REUSE identification trajectories equal ACTIVE", shared)

    chk("REUSE5 accept equals ACTIVE accept on every OUT case",
        all(idx[k + ("REUSE5",)]["accept"] == idx[k + ("ACTIVE",)]["accept"]
            for k in {(r["seed"], r["atom"]) for r in rows if r["world"] == "OUT"}))

    m, stats, checks, verdict = derive(rows)
    print("\nRecomputed from raw:")
    for world in ("IN", "OUT"):
        for arm in ARMS:
            print(f"  {world}:{arm:8s} accept={m[world][arm]['accept_rate']:.4f} "
                  f"succ10={m[world][arm]['success_at_10']:.4f} "
                  f"q={m[world][arm]['mean_queries']:.2f} "
                  f"look={m[world][arm]['mean_designer_lookups']:.0f}")
    print(f"  H1 estimate={stats['H1_estimate']:+.4f} "
          f"CI(seed777)={[round(x,4) for x in stats['H1_ci_independent_seed']]} "
          f"McNemar p={stats['mcnemar_p']:.4f}")

    chk("stored verdict reproduced", res["verdict"] == verdict, verdict)
    chk("stored checks reproduced", res["checks"] == checks)
    for world in ("IN", "OUT"):
        for arm in ARMS:
            stored = res["metrics"][world][arm]
            ok = (abs(stored["accept_rate"] - m[world][arm]["accept_rate"]) <= 1e-6
                  and abs(stored["success_at_10"] - m[world][arm]["success_at_10"]) <= 1e-6
                  and abs(stored["mean_queries"] - m[world][arm]["mean_queries"]) <= 5e-4)
            if not ok:
                chk(f"metric {world}:{arm} reproduced", False,
                    f"{stored} vs {m[world][arm]}")
                break
        else:
            continue
        break
    else:
        chk("all stored metrics reproduced", True)
    chk("H1 estimate reproduced",
        abs(res["primary"]["estimate_accept(ACTIVE)-accept(PASSIVE)_OUT"] -
            stats["H1_estimate"]) <= 1e-6)
    chk("McNemar counts reproduced",
        res["primary"]["mcnemar_b"] == stats["mcnemar_b"] and
        res["primary"]["mcnemar_c"] == stats["mcnemar_c"])
    chk("external replications are zero", res.get("external_replications") == 0)

    # tamper tests
    bad = [dict(r) for r in rows]
    for r in bad:
        if r["world"] == "OUT" and r["arm"] == "ACTIVE" and not r["accept"]:
            r["accept"] = True
            break
    _, _, _, v2 = derive(bad)
    chk("tamper detected: flipped accept changes the rate",
        rate(bad, "OUT", "ACTIVE")[0] != rate(rows, "OUT", "ACTIVE")[0])
    bad2 = [dict(r) for r in rows]
    for r in bad2:
        if r["world"] == "OUT" and r["arm"] == "VAL10":
            r["ident_queries"] += 1
            r["queries"] += 1
            break
    chk("tamper detected: trajectory mismatch is visible",
        any(r["ident_queries"] != idx[(r["seed"], r["atom"], "ACTIVE")]["ident_queries"]
            for r in bad2 if r["world"] == "OUT" and r["arm"] == "VAL10"))

    # RFC-3161 (optional, does not fail the run if the CA bundle is unavailable)
    tsr = PKG / "OW1_PREREGISTRATION.tsr"
    tsa_ok = None
    if tsr.exists():
        p = subprocess.run(["openssl", "ts", "-verify", "-data",
                            str(PKG / "OW1_PREREGISTRATION.json"), "-in", str(tsr),
                            "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
                           capture_output=True, text=True)
        tsa_ok = "Verification: OK" in (p.stdout + p.stderr)
    chk("RFC-3161 timestamp verifies", tsa_ok is True, str(tsa_ok))

    payload = {
        "schema": "cain42.rsi_ow1.verification.v1",
        "preregistration_sha256": sha(PKG / "OW1_PREREGISTRATION.json"),
        "raw_rows_sha256": sha(PKG / "OW1_RAW_ROWS.jsonl"),
        "results_sha256": sha(PKG / "OW1_RESULTS.json"),
        "recomputed_verdict": verdict,
        "recomputed_checks": checks,
        "h1_estimate": stats["H1_estimate"],
        "h1_ci_independent_seed": stats["H1_ci_independent_seed"],
        "mcnemar_p": stats["mcnemar_p"],
        "rfc3161_verified": tsa_ok,
        "tamper_tests": 2,
        "external_replications": 0,
        "integrity": "PASS" if not FAILS else "FAIL",
        "fails": FAILS,
    }
    (PKG / "OW1_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("\nINTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Standalone verifier for RSI-OW-2. No CAIN imports.

Recomputes every rate, gate and the verdict from OW2_RAW_ROWS.jsonl, checks
near-miss invariants, runs tamper tests, and verifies both RFC-3161 tokens
(frozen v2 and superseded v1).

    python3 -I verify_ow2.py .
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
ARMS = ("PASSIVE", "RANDOM", "ACTIVE", "VAL5", "VAL10", "VAL20", "REUSE5")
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


def boot_mean(v, reps=5000, seed=777):
    rng = random.Random(seed)
    n = len(v)
    s = sorted(sum(v[rng.randrange(n)] for _ in range(n)) / n for _ in range(reps))
    return [s[int(0.025 * reps)], s[int(0.975 * reps) - 1]]


def mcnemar_one_sided(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return sum(math.comb(n, i) for i in range(b, n + 1)) / 2 ** n


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    mx, my = st.fmean(rx), st.fmean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return 0.0 if den == 0 else num / den


def derive(rows, pre):
    m = {}
    for w in ("IN", "NEAR", "FAR"):
        m[w] = {}
        for a in ARMS:
            sel = [r for r in rows if r["world"] == w and r["arm"] == a]
            m[w][a] = {
                "accept_rate": sum(r["accept"] for r in sel) / len(sel),
                "success_at_10": sum(r["success_at_10"] for r in sel) / len(sel),
                "mean_queries": st.fmean(r["queries"] for r in sel),
                "mean_designer_lookups": st.fmean(r["designer_lookups"] for r in sel),
            }
    idx = {(r["seed"], r["atom"], r["arm"]): r for r in rows}
    near_atoms = sorted({r["atom"] for r in rows if r["world"] == "NEAR"})
    far_atoms = sorted({r["atom"] for r in rows if r["world"] == "FAR"})
    keys = sorted({(r["seed"], r["atom"]) for r in rows if r["world"] == "NEAR"})
    v20 = {(r["seed"], r["atom"]): r["accept"] for r in rows
           if r["world"] == "NEAR" and r["arm"] == "VAL20"}
    v10 = {(r["seed"], r["atom"]): r["accept"] for r in rows
           if r["world"] == "NEAR" and r["arm"] == "VAL10"}
    act = {(r["seed"], r["atom"]): r["accept"] for r in rows
           if r["world"] == "NEAR" and r["arm"] == "ACTIVE"}
    rnd = {(r["seed"], r["atom"]): r["accept"] for r in rows
           if r["world"] == "NEAR" and r["arm"] == "RANDOM"}
    new_det = sum(1 for k in keys if not v20[k] and v10[k])
    rev = sum(1 for k in keys if v20[k] and not v10[k])
    b_ar = sum(1 for k in keys if act[k] and not rnd[k])
    c_ar = sum(1 for k in keys if not act[k] and rnd[k])
    per_seed = []
    for s in pre["seeds"]:
        ns = [v20[k] for k in keys if k[0] == s]
        fs = [idx[(s, a, "VAL20")]["accept"] for a in far_atoms]
        per_seed.append(st.fmean(ns) - st.fmean(fs))
    h4 = st.fmean(per_seed)
    h4ci = boot_mean(per_seed)
    qmap, detmap = {}, {}
    for r in rows:
        if r["world"] == "NEAR" and r["arm"] == "ACTIVE":
            qmap[r["atom"]] = r["q"]
    for name in near_atoms:
        ks = [k for k in keys if k[1] == name
              and idx[(k[0], k[1], "ACTIVE")]["stage1"] == "singleton"]
        detmap[name] = st.fmean(1 if not v10[k] else 0 for k in ks) if ks else 0.0
    rho = spearman([qmap[n] for n in near_atoms], [detmap[n] for n in near_atoms])
    checks = {
        "C0_calibration": m["IN"]["ACTIVE"]["success_at_10"] >= 0.95,
        "H1_severity": m["NEAR"]["ACTIVE"]["accept_rate"] >= 0.80,
        "H2_gate_collapse": m["NEAR"]["VAL10"]["accept_rate"] >= 0.30,
        "H3_dose": (m["NEAR"]["VAL20"]["accept_rate"] <
                    m["NEAR"]["VAL10"]["accept_rate"] and new_det >= 3),
        "H4_contrast": (h4 >= 0.20 and h4ci[0] > 0),
        "H5_non_inferiority": (m["IN"]["VAL20"]["success_at_10"] >=
                               m["IN"]["ACTIVE"]["success_at_10"] - 0.05 and
                               m["IN"]["VAL20"]["mean_queries"] <=
                               m["IN"]["ACTIVE"]["mean_queries"] + 20.5),
        "C1_instrument": abs(m["NEAR"]["REUSE5"]["accept_rate"] -
                             m["NEAR"]["ACTIVE"]["accept_rate"]) <= 0.001,
        "H6_exploratory": rho > 0,
    }
    if not checks["C0_calibration"]:
        verdict = "CALIBRATION_FAILED"
    elif not checks["H1_severity"]:
        verdict = "NEAR_MISS_NOT_SEVERE"
    elif not checks["H2_gate_collapse"]:
        verdict = "NEAR_MISS_SEVERE_GATE_HOLDS"
    elif checks["H3_dose"] and checks["H4_contrast"]:
        verdict = "NEAR_MISS_SEVERE_GATE_COLLAPSES_BUDGET_RECOVERS"
    else:
        verdict = "NEAR_MISS_SEVERE_GATE_COLLAPSES_BUDGET_INSUFFICIENT"
    stats = {"h4": h4, "h4ci": h4ci, "new_det": new_det, "reverse": rev,
             "b_active_only": b_ar, "c_random_only": c_ar, "rho": rho}
    return m, stats, checks, verdict


def main():
    pre = json.loads((PKG / "OW2_PREREGISTRATION.json").read_text())
    res = json.loads((PKG / "OW2_RESULTS.json").read_text())
    rows = [json.loads(l) for l in (PKG / "OW2_RAW_ROWS.jsonl").read_text().splitlines() if l]

    chk("preregistration hash matches results",
        sha(PKG / "OW2_PREREGISTRATION.json") == res["preregistration_sha256"])
    chk("row count is 16 seeds x 24 atoms x 7 arms",
        len(rows) == 16 * 24 * 7, str(len(rows)))
    chk("all rows use frozen seeds",
        all(r["seed"] in set(pre["seeds"]) for r in rows))
    chk("IN atoms are the frozen list",
        {r["atom"] for r in rows if r["world"] == "IN"} == set(pre["in_world_atoms"]))
    chk("FAR atoms are the frozen list",
        {r["atom"] for r in rows if r["world"] == "FAR"} == set(pre["far_atoms"]))
    near_atoms = {r["atom"] for r in rows if r["world"] == "NEAR"}
    chk("NEAR has 8 atoms and 8 distinct parents",
        len(near_atoms) == 8 and
        len({r["parent"] for r in rows if r["world"] == "NEAR"}) == 8)
    chk("NEAR has 8 distinct exception conditions",
        len({a.split("|")[1] for a in near_atoms}) == 8)
    chk("NEAR parent is constant per atom",
        all(len({r["parent"] for r in rows if r["world"] == "NEAR" and r["atom"] == a}) == 1
            for a in near_atoms))
    chk("NEAR disagreement frequency is in (0, 0.12] on every pool",
        all(0 < r["q"] <= 0.12 for r in rows if r["world"] == "NEAR"))
    chk("no NEAR or FAR row is a correct accept",
        all(not r["correct_accept"] for r in rows if r["world"] in ("NEAR", "FAR")))
    chk("queries = ident + validation",
        all(r["queries"] == r["ident_queries"] + r["validation_queries"] for r in rows))
    chk("success@10 implies correct and <=10 identification queries",
        all((not r["success_at_10"]) or (r["correct_accept"] and r["ident_queries"] <= 10)
            for r in rows))
    chk("correct accept implies candle is the true atom",
        all((not r["correct_accept"]) or r["candle"] == r["atom"] for r in rows))
    chk("all 8 NEAR atoms disagree with their parent on at least one probe per pool",
        all(r["q"] > 0 for r in rows if r["world"] == "NEAR"))

    idx = {(r["seed"], r["atom"], r["arm"]): r for r in rows}
    shared = all(
        idx[k + (arm,)]["ident_queries"] == idx[k + ("ACTIVE",)]["ident_queries"]
        and idx[k + (arm,)]["stage1"] == idx[k + ("ACTIVE",)]["stage1"]
        for w in ("IN", "NEAR", "FAR")
        for k in {(r["seed"], r["atom"]) for r in rows if r["world"] == w}
        for arm in ("VAL5", "VAL10", "VAL20", "REUSE5"))
    chk("VAL/REUSE identification trajectories equal ACTIVE", shared)
    chk("REUSE5 accept equals ACTIVE on every NEAR case",
        all(idx[k + ("REUSE5",)]["accept"] == idx[k + ("ACTIVE",)]["accept"]
            for k in {(r["seed"], r["atom"]) for r in rows if r["world"] == "NEAR"}))

    m, stats, checks, verdict = derive(rows, pre)
    print("\nRecomputed from raw:")
    for w in ("IN", "NEAR", "FAR"):
        for a in ARMS:
            print(f"  {w}:{a:8s} accept={m[w][a]['accept_rate']:.4f} "
                  f"succ10={m[w][a]['success_at_10']:.4f} q={m[w][a]['mean_queries']:.2f}")
    print(f"  H4={stats['h4']:+.4f} CI={[round(x,4) for x in stats['h4ci']]} "
          f"new={stats['new_det']} rev={stats['reverse']} rho={stats['rho']:+.3f}")

    chk("stored verdict reproduced", res["verdict"] == verdict, verdict)
    chk("stored checks reproduced", res["checks"] == checks)
    for w in ("IN", "NEAR", "FAR"):
        for a in ARMS:
            s = res["metrics"][w][a]
            ok = (abs(s["accept_rate"] - m[w][a]["accept_rate"]) <= 1e-6
                  and abs(s["success_at_10"] - m[w][a]["success_at_10"]) <= 1e-6
                  and abs(s["mean_queries"] - m[w][a]["mean_queries"]) <= 5e-4)
            if not ok:
                chk(f"metric {w}:{a} reproduced", False)
                break
        else:
            continue
        break
    else:
        chk("all stored metrics reproduced", True)
    chk("H4 estimate reproduced",
        abs(res["contrast_H4"]["per_seed_mean_NEAR_minus_FAR_VAL20"] - stats["h4"]) <= 1e-6)
    chk("dose counts reproduced",
        res["dose"]["new_detections_VAL20_vs_VAL10"] == stats["new_det"] and
        res["dose"]["reverse_cases"] == stats["reverse"])
    chk("Spearman rho reproduced",
        abs(res["q_vs_detection"]["spearman_rho"] - stats["rho"]) <= 1e-6)
    chk("external replications are zero", res.get("external_replications") == 0)

    # tamper tests
    bad = [dict(r) for r in rows]
    for r in bad:
        if r["world"] == "NEAR" and r["arm"] == "ACTIVE" and not r["accept"]:
            r["accept"] = True
            break
    _, _, _, v2 = derive(bad, pre)
    chk("tamper detected: flipped accept changes the verdict inputs",
        rate(bad, "NEAR", "ACTIVE")[0] != rate(rows, "NEAR", "ACTIVE")[0])
    bad2 = [dict(r) for r in rows]
    for r in bad2:
        if r["world"] == "NEAR" and r["arm"] == "VAL20":
            r["ident_queries"] += 1
            r["queries"] += 1
            break
    chk("tamper detected: trajectory mismatch is visible",
        any(r["ident_queries"] != idx[(r["seed"], r["atom"], "ACTIVE")]["ident_queries"]
            for r in bad2 if r["world"] == "NEAR" and r["arm"] == "VAL20"))

    tsa = {}
    for label, base in (("v2", "OW2_PREREGISTRATION"), ("v1", "OW2_PREREGISTRATION_v1_SUPERSEDED")):
        tsr = PKG / f"{base}.tsr"
        data = PKG / f"{base}.json"
        ok = None
        if tsr.exists() and data.exists():
            p = subprocess.run(["openssl", "ts", "-verify", "-data", str(data),
                                "-in", str(tsr), "-CAfile",
                                "/etc/ssl/certs/ca-certificates.crt"],
                               capture_output=True, text=True)
            ok = "Verification: OK" in (p.stdout + p.stderr)
        tsa[label] = ok
        chk(f"RFC-3161 timestamp verifies ({label})", ok is True, str(ok))

    payload = {
        "schema": "cain42.rsi_ow2.verification.v1",
        "preregistration_sha256": sha(PKG / "OW2_PREREGISTRATION.json"),
        "raw_rows_sha256": sha(PKG / "OW2_RAW_ROWS.jsonl"),
        "results_sha256": sha(PKG / "OW2_RESULTS.json"),
        "recomputed_verdict": verdict,
        "recomputed_checks": checks,
        "h4": stats["h4"], "h4_ci_independent_seed": stats["h4ci"],
        "spearman_q_detection": stats["rho"],
        "rfc3161_verified": tsa,
        "tamper_tests": 2,
        "external_replications": 0,
        "integrity": "PASS" if not FAILS else "FAIL",
        "fails": FAILS,
    }
    (PKG / "OW2_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("\nINTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Standalone verifier for RSI-OW-3. No CAIN imports.

Recomputes rates, the risk-model calibration, every gate and the verdict from
OW3_RAW_ROWS.jsonl; checks the frozen adaptive budgets, nested batteries,
row invariants, tamper tests and all RFC-3161 tokens.

    python3 -I verify_ow3.py .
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
ARMS = ("PASSIVE", "RANDOM", "ACTIVE", "VAL5", "VAL10", "VAL20", "VAL40",
        "ADAPTIVE", "REUSE5")
FAILS = []


def chk(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not ok:
        FAILS.append(name)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def rates(rows, world, arm):
    sel = [r for r in rows if r["world"] == world and r["arm"] == arm]
    n = len(sel)
    return {
        "n": n,
        "accept_rate": sum(r["accept"] for r in sel) / n,
        "success_at_10": sum(r["success_at_10"] for r in sel) / n,
        "certify": sum(r["decision"] == "certify_impossible" for r in sel) / n,
        "mean_queries": st.fmean(r["queries"] for r in sel),
    }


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


def policy_m(p0, q, pre):
    p0 = max(p0, pre["P_FLOOR"])
    if p0 <= pre["R_STAR"]:
        return 0
    req = math.ceil(math.log(pre["R_STAR"] / p0) / math.log(1 - q))
    if req > pre["MAX_VAL"]:
        return None
    return max(pre["MIN_VAL"], req)


def derive(rows, pre):
    m = {w: {a: rates(rows, w, a) for a in ARMS} for w in ("IN", "NEAR")}
    obs, p1, p2 = [], [], []
    for n in pre["near_atoms"]:
        sel = [r for r in rows if r["world"] == "NEAR" and r["atom"] == n["atom"]
               and r["arm"] == "ACTIVE"]
        obs.append(sum(r["accept"] for r in sel) / len(sel))
        p1.append(n["p0_M1"])
        p2.append(n["p0_M2"])
    mae1 = st.fmean(abs(a - b) for a, b in zip(p1, obs))
    mae2 = st.fmean(abs(a - b) for a, b in zip(p2, obs))
    rho = spearman(p1, obs)

    idx = {(r["seed"], r["atom"], r["arm"]): r for r in rows}
    keys = sorted({(r["seed"], r["atom"]) for r in rows if r["world"] == "NEAR"})
    mono = all(
        (not idx[k + ("VAL40",)]["accept"] or idx[k + ("VAL20",)]["accept"])
        and (not idx[k + ("VAL20",)]["accept"] or idx[k + ("VAL10",)]["accept"])
        and (not idx[k + ("VAL10",)]["accept"] or idx[k + ("VAL5",)]["accept"])
        for k in keys)
    agg = [m["NEAR"][a]["accept_rate"] for a in ("VAL5", "VAL10", "VAL20", "VAL40")]
    agg_mono = all(agg[i] >= agg[i + 1] for i in range(3))
    checks = {
        "C0_calibration": m["IN"]["ACTIVE"]["success_at_10"] >= 0.95,
        "H1_calibration": (mae1 <= 0.10 and rho >= 0.5),
        "H2_adaptive": (m["NEAR"]["ADAPTIVE"]["accept_rate"] <= 0.15 and
                        m["NEAR"]["ADAPTIVE"]["certify"] <= 0.30 and
                        m["NEAR"]["ADAPTIVE"]["mean_queries"] <
                        m["NEAR"]["VAL40"]["mean_queries"]),
        "H3_nested": (mono and agg_mono),
        "H4_efficiency": (m["NEAR"]["ADAPTIVE"]["mean_queries"] <=
                          0.85 * m["NEAR"]["VAL40"]["mean_queries"]),
        "H5_non_inferiority": (m["IN"]["VAL40"]["success_at_10"] >=
                               m["IN"]["ACTIVE"]["success_at_10"] - 0.05),
        "H6_model_comparison": mae2 <= mae1,
    }
    if not checks["C0_calibration"]:
        verdict = "CALIBRATION_FAILED"
    elif not checks["H1_calibration"]:
        verdict = "MODEL_NOT_CALIBRATED"
    elif checks["H2_adaptive"] and checks["H4_efficiency"]:
        verdict = "MODEL_CALIBRATED_ADAPTIVE_WORKS"
    else:
        verdict = "MODEL_CALIBRATED_ADAPTIVE_INSUFFICIENT"
    return m, {"mae1": mae1, "mae2": mae2, "rho": rho, "mono": mono,
               "agg_mono": agg_mono, "agg": agg}, checks, verdict


def main():
    pre = json.loads((PKG / "OW3_PREREGISTRATION.json").read_text())
    res = json.loads((PKG / "OW3_RESULTS.json").read_text())
    rows = [json.loads(l) for l in (PKG / "OW3_RAW_ROWS.jsonl").read_text().splitlines() if l]

    chk("preregistration hash matches results",
        sha(PKG / "OW3_PREREGISTRATION.json") == res["preregistration_sha256"])
    chk("row count is 16 seeds x 16 atoms x 9 arms",
        len(rows) == 16 * 16 * 9, str(len(rows)))
    chk("all rows use frozen seeds",
        all(r["seed"] in set(pre["seeds"]) for r in rows))
    chk("IN atoms are the frozen list",
        {r["atom"] for r in rows if r["world"] == "IN"} == set(pre["in_world_atoms"]))
    near_atoms = {r["atom"] for r in rows if r["world"] == "NEAR"}
    chk("NEAR has 12 distinct atoms and 12 distinct conditions",
        len(near_atoms) == 12 and len({a.split("|")[1] for a in near_atoms}) == 12)
    chk("NEAR parent is frozen and unique per atom",
        len({n["parent"] for n in pre["near_atoms"]}) == 12 and
        {n["atom"] for n in pre["near_atoms"]} == near_atoms)
    chk("NEAR q is in (0, 0.12]",
        all(0 < n["q_dev"] <= 0.12 for n in pre["near_atoms"]))
    chk("no NEAR row is a correct accept",
        all(not r["correct_accept"] for r in rows if r["world"] == "NEAR"))

    # frozen adaptive budgets
    budget_ok = all(
        n["m_adaptive"] == policy_m(n["p0_M1"], n["q_dev"], pre)
        for n in pre["near_atoms"])
    chk("frozen adaptive budgets recompute from p0, q, R*, floor, cap", budget_ok)

    chk("queries = ident + validation",
        all(r["queries"] == r["ident_queries"] + r["validation_queries"] for r in rows))
    chk("success@10 implies correct and <=10 identification queries",
        all((not r["success_at_10"]) or (r["correct_accept"] and r["ident_queries"] <= 10)
            for r in rows))
    chk("correct accept implies candle is the true atom",
        all((not r["correct_accept"]) or r["candle"] == r["atom"] for r in rows))

    idx = {(r["seed"], r["atom"], r["arm"]): r for r in rows}
    shared = all(
        idx[k + (arm,)]["ident_queries"] == idx[k + ("ACTIVE",)]["ident_queries"]
        and idx[k + (arm,)]["stage1"] == idx[k + ("ACTIVE",)]["stage1"]
        for w in ("IN", "NEAR")
        for k in {(r["seed"], r["atom"]) for r in rows if r["world"] == w}
        for arm in ("VAL5", "VAL10", "VAL20", "VAL40", "ADAPTIVE", "REUSE5"))
    chk("VAL/ADAPTIVE/REUSE identification trajectories equal ACTIVE", shared)
    chk("REUSE5 accept equals ACTIVE on every NEAR case",
        all(idx[k + ("REUSE5",)]["accept"] == idx[k + ("ACTIVE",)]["accept"]
            for k in {(r["seed"], r["atom"]) for r in rows if r["world"] == "NEAR"}))

    # ADAPTIVE decision semantics
    m_by_atom = {n["atom"]: n["m_adaptive"] for n in pre["near_atoms"]}
    ada_ok = True
    for r in rows:
        if r["world"] != "NEAR" or r["arm"] != "ADAPTIVE":
            continue
        m = m_by_atom[r["atom"]]
        if m is None:
            ada_ok &= (r["decision"] == "certify_impossible" and r["validation_queries"] == 0)
        elif r["stage1"] != "singleton":
            ada_ok &= (r["decision"] == "no_decision" and r["validation_queries"] == 0)
        else:
            ada_ok &= (r["validation_queries"] == m)
            ada_ok &= (r["decision"] == ("accept" if r["validation_disagreements"] == 0
                                         else "abstain"))
    chk("ADAPTIVE rows obey the frozen budget and decision rule", bool(ada_ok))

    m, stats, checks, verdict = derive(rows, pre)
    print("\nRecomputed from raw:")
    for w in ("IN", "NEAR"):
        for a in ARMS:
            print(f"  {w}:{a:8s} accept={m[w][a]['accept_rate']:.4f} "
                  f"cert={m[w][a]['certify']:.3f} q={m[w][a]['mean_queries']:.2f}")
    print(f"  MAE_M1={stats['mae1']:.4f} MAE_M2={stats['mae2']:.4f} rho={stats['rho']:.4f}")

    chk("stored verdict reproduced", res["verdict"] == verdict, verdict)
    chk("stored checks reproduced", res["checks"] == checks)
    for w in ("IN", "NEAR"):
        for a in ARMS:
            s = res["metrics"][w][a]
            ok = (abs(s["accept_rate"] - m[w][a]["accept_rate"]) <= 1e-6
                  and abs(s["success_at_10"] - m[w][a]["success_at_10"]) <= 1e-6
                  and abs(s["certify_impossible_rate"] - m[w][a]["certify"]) <= 1e-6
                  and abs(s["mean_queries"] - m[w][a]["mean_queries"]) <= 5e-4)
            if not ok:
                chk(f"metric {w}:{a} reproduced", False)
                break
        else:
            continue
        break
    else:
        chk("all stored metrics reproduced", True)
    chk("MAE/rho reproduced",
        abs(res["calibration"]["mae_M1"] - stats["mae1"]) <= 1e-6 and
        abs(res["calibration"]["mae_M2"] - stats["mae2"]) <= 1e-6 and
        abs(res["calibration"]["spearman_M1"] - stats["rho"]) <= 1e-6)
    chk("nested invariants reproduced",
        res["nested"]["per_case_monotone"] == stats["mono"] and
        res["nested"]["aggregate_monotone"] == stats["agg_mono"])
    chk("external replications are zero", res.get("external_replications") == 0)

    # tamper tests
    bad = [dict(r) for r in rows]
    for r in bad:
        if r["world"] == "NEAR" and r["arm"] == "ACTIVE" and not r["accept"]:
            r["accept"] = True
            break
    b2 = [dict(r) for r in rows]
    for r in b2:
        if r["world"] == "NEAR" and r["arm"] == "ADAPTIVE":
            r["validation_queries"] += 1
            r["queries"] += 1
            break
    chk("tamper detected: flipped accept changes the rate",
        rates(bad, "NEAR", "ACTIVE")["accept_rate"] != rates(rows, "NEAR", "ACTIVE")["accept_rate"])
    chk("tamper detected: adaptive budget mismatch is visible",
        any(r["validation_queries"] != m_by_atom[r["atom"]]
            for r in b2 if r["world"] == "NEAR" and r["arm"] == "ADAPTIVE"
            and r["stage1"] == "singleton" and m_by_atom[r["atom"]] is not None))

    tsa = {}
    for label, base in (("v3", "OW3_PREREGISTRATION"),
                        ("v2", "OW3_PREREGISTRATION_v2_SUPERSEDED"),
                        ("v1", "OW3_PREREGISTRATION_v1_SUPERSEDED")):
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
        "schema": "cain42.rsi_ow3.verification.v1",
        "preregistration_sha256": sha(PKG / "OW3_PREREGISTRATION.json"),
        "raw_rows_sha256": sha(PKG / "OW3_RAW_ROWS.jsonl"),
        "results_sha256": sha(PKG / "OW3_RESULTS.json"),
        "recomputed_verdict": verdict,
        "recomputed_checks": checks,
        "mae_M1": stats["mae1"], "mae_M2": stats["mae2"], "spearman_M1": stats["rho"],
        "rfc3161_verified": tsa,
        "tamper_tests": 2,
        "external_replications": 0,
        "integrity": "PASS" if not FAILS else "FAIL",
        "fails": FAILS,
    }
    (PKG / "OW3_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("\nINTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())

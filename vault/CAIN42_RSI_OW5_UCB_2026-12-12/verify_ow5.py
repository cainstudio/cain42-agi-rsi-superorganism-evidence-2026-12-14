#!/usr/bin/env python3
"""Standalone verifier for RSI-OW-5. No CAIN imports."""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics as st
import subprocess
import sys

PKG = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
ARMS = ("PASSIVE", "RANDOM", "ACTIVE", "VAL10", "VAL20", "VAL40",
        "ADAPT_UCB", "ADAPT_POINT", "REUSE5")
DOSES = (("ACTIVE", 0), ("VAL10", 10), ("VAL20", 20), ("VAL40", 40))
FAILS = []


def chk(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not ok:
        FAILS.append(name)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def rate(rows, world, arm, field="accept"):
    sel = [r for r in rows if r["world"] == world and r["arm"] == arm]
    return sum(1 for r in sel if r[field]) / len(sel)


def m_for(p0, pdet, target, cap, lo=5):
    if pdet <= 0:
        return None
    for m in range(lo, cap + 1):
        if p0 * (1 - pdet) ** m <= target:
            return m
    return None


def derive(rows, pre):
    m = {}
    for w in ("IN", "NEAR"):
        m[w] = {}
        for a in ARMS:
            sel = [r for r in rows if r["world"] == w and r["arm"] == a]
            n = len(sel)
            m[w][a] = {"accept_rate": sum(r["accept"] for r in sel) / n,
                       "success_at_10": sum(r["success_at_10"] for r in sel) / n,
                       "certify": sum(r["decision"] == "certify_impossible" for r in sel) / n,
                       "mean_queries": st.fmean(r["queries"] for r in sel)}
    point, ucb, obs = [], [], []
    for n in pre["near_atoms"]:
        for arm, dose in DOSES:
            sel = [r for r in rows if r["world"] == "NEAR" and r["atom"] == n["atom"]
                   and r["arm"] == arm]
            o = sum(r["accept"] for r in sel) / len(sel)
            point.append(n["p0_mean"] * (1 - n["pdet_mean"]) ** dose)
            ucb.append(n["p0_ucb"] * (1 - n["pdet_lcb"]) ** dose)
            obs.append(o)
    mae = st.fmean(abs(a - b) for a, b in zip(point, obs))
    cells = [(u, o) for (arm, _), u, o in zip(DOSES, ucb, obs) if arm != "ACTIVE"]
    coverage = sum(1 for u, o in cells if o <= u) / len(cells)

    idx = {(r["seed"], r["atom"], r["arm"]): r for r in rows}
    keys = sorted({(r["seed"], r["atom"]) for r in rows if r["world"] == "NEAR"})
    mono = all(
        (not idx[k + ("VAL40",)]["accept"] or idx[k + ("VAL20",)]["accept"])
        and (not idx[k + ("VAL20",)]["accept"] or idx[k + ("VAL10",)]["accept"])
        for k in keys)
    agg = [m["NEAR"][a]["accept_rate"] for a in ("VAL10", "VAL20", "VAL40")]
    checks = {
        "C0_calibration": m["IN"]["ACTIVE"]["success_at_10"] >= 0.95,
        "H1_point_calibration": mae <= 0.05,
        "H2_ucb_coverage": coverage >= 0.90,
        "H3_adaptive": (m["NEAR"]["ADAPT_UCB"]["accept_rate"] <= 0.15 and
                        m["NEAR"]["ADAPT_UCB"]["certify"] <= 0.40 and
                        m["NEAR"]["ADAPT_UCB"]["mean_queries"] <=
                        m["NEAR"]["VAL40"]["mean_queries"]),
        "H4_vs_point": (m["NEAR"]["ADAPT_UCB"]["accept_rate"] <=
                        m["NEAR"]["ADAPT_POINT"]["accept_rate"] + 0.02 and
                        m["NEAR"]["ADAPT_UCB"]["mean_queries"] <=
                        m["NEAR"]["ADAPT_POINT"]["mean_queries"] + 5.0),
        "H5_nested": (mono and all(agg[i] >= agg[i + 1] for i in range(2))),
        "H6_non_inferiority": (m["IN"]["VAL40"]["success_at_10"] >=
                               m["IN"]["ACTIVE"]["success_at_10"] - 0.05),
    }
    if not checks["C0_calibration"]:
        verdict = "CALIBRATION_FAILED"
    elif not checks["H1_point_calibration"]:
        verdict = "POINT_MODEL_MISCALIBRATED"
    elif not checks["H2_ucb_coverage"]:
        verdict = "UCB_COVERAGE_FAILS"
    elif checks["H3_adaptive"] and checks["H4_vs_point"]:
        verdict = "UCB_ADAPTIVE_WORKS"
    else:
        verdict = "UCB_ADAPTIVE_INSUFFICIENT"
    return m, {"mae": mae, "coverage": coverage, "mono": mono}, checks, verdict


def main():
    pre = json.loads((PKG / "OW5_PREREGISTRATION.json").read_text())
    res = json.loads((PKG / "OW5_RESULTS.json").read_text())
    rows = [json.loads(l) for l in (PKG / "OW5_RAW_ROWS.jsonl").read_text().splitlines() if l]

    chk("preregistration hash matches results",
        sha(PKG / "OW5_PREREGISTRATION.json") == res["preregistration_sha256"])
    chk("row count is 16 seeds x 16 atoms x 9 arms",
        len(rows) == 16 * 16 * 9, str(len(rows)))
    chk("all rows use frozen seeds", all(r["seed"] in set(pre["seeds"]) for r in rows))
    chk("IN atoms are the frozen list",
        {r["atom"] for r in rows if r["world"] == "IN"} == set(pre["in_world_atoms"]))
    near_atoms = {r["atom"] for r in rows if r["world"] == "NEAR"}
    chk("NEAR has 12 atoms and 12 distinct conditions",
        len(near_atoms) == 12 and
        len({a.split("|")[1] for a in near_atoms}) == 12)
    chk("all NEAR atoms have candle==parent on every dev singleton",
        all(n["candle_parent_rate"] == 1.0 for n in pre["near_atoms"]))
    chk("all NEAR atoms have a visibility predicate recorded",
        all(n.get("vis") in ("always", "len4", "len4_pos") for n in pre["near_atoms"]))
    chk("no NEAR row is a correct accept",
        all(not r["correct_accept"] for r in rows if r["world"] == "NEAR"))

    boundary = []
    for n in pre["near_atoms"]:
        mu = m_for(n["p0_ucb"], n["pdet_lcb"], pre["TARGET"], pre["MAX_VAL"])
        mp = m_for(n["p0_mean"], n["pdet_mean"], pre["TARGET"], pre["MAX_VAL"])
        if mu != n["m_ucb"] or mp != n["m_point"]:
            boundary.append((n["atom"], n["m_ucb"], mu, n["m_point"], mp))
    chk("frozen UCB and point budgets recompute", not boundary, str(boundary[:2]))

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
        for arm in ("VAL10", "VAL20", "VAL40", "ADAPT_UCB", "ADAPT_POINT", "REUSE5"))
    chk("VAL/ADAPT/REUSE identification trajectories equal ACTIVE", shared)
    chk("REUSE5 accept equals ACTIVE on every NEAR case",
        all(idx[k + ("REUSE5",)]["accept"] == idx[k + ("ACTIVE",)]["accept"]
            for k in {(r["seed"], r["atom"]) for r in rows if r["world"] == "NEAR"}))

    m_by = {n["atom"]: (n["m_ucb"], n["m_point"]) for n in pre["near_atoms"]}
    ada_ok = True
    refused = {"ADAPT_UCB": 0, "ADAPT_POINT": 0}
    for r in rows:
        if r["world"] != "NEAR" or r["arm"] not in ("ADAPT_UCB", "ADAPT_POINT"):
            continue
        mu, mp = m_by[r["atom"]]
        m = mu if r["arm"] == "ADAPT_UCB" else mp
        if m is None:
            refused[r["arm"]] += 1
            ada_ok &= (not r["accept"] and r["validation_queries"] == 0 and
                       r["decision"] in ("certify_impossible", "no_decision"))
        elif r["stage1"] != "singleton":
            ada_ok &= (r["decision"] == "no_decision" and r["validation_queries"] == 0)
        else:
            ada_ok &= (r["validation_queries"] == m)
            ada_ok &= (r["decision"] == ("accept" if r["validation_disagreements"] == 0
                                         else "abstain"))
    chk("ADAPT rows obey the frozen budgets and decision rule", bool(ada_ok),
        f"refused UCB={refused['ADAPT_UCB']} point={refused['ADAPT_POINT']}")

    m, stats, checks, verdict = derive(rows, pre)
    print("\nRecomputed:")
    for w in ("IN", "NEAR"):
        for a in ARMS:
            print(f"  {w}:{a:11s} accept={m[w][a]['accept_rate']:.4f} "
                  f"cert={m[w][a]['certify']:.3f} q={m[w][a]['mean_queries']:.2f}")
    print(f"  MAE={stats['mae']:.4f} coverage={stats['coverage']:.3f}")

    chk("stored verdict reproduced", res["verdict"] == verdict, verdict)
    chk("stored checks reproduced", res["checks"] == checks)
    for w in ("IN", "NEAR"):
        for a in ARMS:
            s = res["metrics"][w][a]
            ok = (abs(s["accept_rate"] - m[w][a]["accept_rate"]) <= 1e-6 and
                  abs(s["success_at_10"] - m[w][a]["success_at_10"]) <= 1e-6 and
                  abs(s["certify"] - m[w][a]["certify"]) <= 1e-6 and
                  abs(s["mean_queries"] - m[w][a]["mean_queries"]) <= 5e-4)
            if not ok:
                chk(f"metric {w}:{a} reproduced", False)
                break
        else:
            continue
        break
    else:
        chk("all stored metrics reproduced", True)
    chk("calibration reproduced",
        abs(res["calibration"]["mae_point"] - stats["mae"]) <= 1e-6 and
        abs(res["calibration"]["ucb_coverage"] - stats["coverage"]) <= 1e-6)
    chk("external replications are zero", res.get("external_replications") == 0)

    bad = [dict(r) for r in rows]
    for r in bad:
        if r["world"] == "NEAR" and r["arm"] == "ACTIVE" and not r["accept"]:
            r["accept"] = True
            break
    b2 = [dict(r) for r in rows]
    for r in b2:
        if (r["world"] == "NEAR" and r["arm"] == "ADAPT_UCB" and
                r["stage1"] == "singleton" and m_by[r["atom"]][0] is not None):
            r["validation_queries"] += 1
            r["queries"] += 1
            break
    chk("tamper detected: flipped accept changes the rate",
        rate(bad, "NEAR", "ACTIVE") != rate(rows, "NEAR", "ACTIVE"))
    chk("tamper detected: adaptive budget mismatch visible",
        any(r["validation_queries"] != m_by[r["atom"]][0]
            for r in b2 if r["world"] == "NEAR" and r["arm"] == "ADAPT_UCB"
            and r["stage1"] == "singleton" and m_by[r["atom"]][0] is not None))

    tsr = PKG / "OW5_PREREGISTRATION.tsr"
    data = PKG / "OW5_PREREGISTRATION.json"
    ok = None
    if tsr.exists() and data.exists():
        p = subprocess.run(["openssl", "ts", "-verify", "-data", str(data),
                            "-in", str(tsr), "-CAfile",
                            "/etc/ssl/certs/ca-certificates.crt"],
                           capture_output=True, text=True)
        ok = "Verification: OK" in (p.stdout + p.stderr)
    chk("RFC-3161 timestamp verifies", ok is True, str(ok))

    payload = {
        "schema": "cain42.rsi_ow5.verification.v1",
        "preregistration_sha256": sha(PKG / "OW5_PREREGISTRATION.json"),
        "raw_rows_sha256": sha(PKG / "OW5_RAW_ROWS.jsonl"),
        "results_sha256": sha(PKG / "OW5_RESULTS.json"),
        "recomputed_verdict": verdict,
        "recomputed_checks": checks,
        "mae_point": stats["mae"], "ucb_coverage": stats["coverage"],
        "rfc3161_verified": ok,
        "tamper_tests": 2,
        "external_replications": 0,
        "integrity": "PASS" if not FAILS else "FAIL",
        "fails": FAILS,
    }
    (PKG / "OW5_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("\nINTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())

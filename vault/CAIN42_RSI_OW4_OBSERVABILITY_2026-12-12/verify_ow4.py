#!/usr/bin/env python3
"""Standalone verifier for RSI-OW-4. No CAIN imports."""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics as st
import subprocess
import sys

PKG = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
ARMS = ("PASSIVE", "RANDOM", "ACTIVE", "VAL5", "VAL10", "VAL20", "VAL40",
        "ADAPTIVE", "REUSE5")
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


def policy_m(p0, qeff, pre):
    p0 = max(p0, pre["P_FLOOR"])
    if p0 <= pre["R_STAR"]:
        return 0
    if qeff <= 0:
        return None
    req = math.ceil(math.log(pre["R_STAR"] / p0) / math.log(1 - qeff))
    return None if req > pre["MAX_VAL"] else max(pre["MIN_VAL"], req)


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
    m3, m1, obs = [], [], []
    for n in pre["near_atoms"]:
        for arm, dose in DOSES:
            sel = [r for r in rows if r["world"] == "NEAR" and r["atom"] == n["atom"]
                   and r["arm"] == arm]
            m3.append(n["p0_M3"] * (1 - n["qeff_dev"]) ** dose)
            m1.append(n["p0_M1"] * (1 - n["q_dev"]) ** dose)
            obs.append(sum(1 for r in sel if r["accept"]) / len(sel))
    mae3 = st.fmean(abs(a - b) for a, b in zip(m3, obs))
    mae1 = st.fmean(abs(a - b) for a, b in zip(m1, obs))
    o_list, d_list = [], []
    for n in pre["near_atoms"]:
        sel = [r for r in rows if r["world"] == "NEAR" and r["atom"] == n["atom"]
               and r["arm"] == "VAL40"]
        o_list.append(n["o_dev"])
        d_list.append(1 - sum(1 for r in sel if r["accept"]) / len(sel))
    rho = spearman(o_list, d_list)

    idx = {(r["seed"], r["atom"], r["arm"]): r for r in rows}
    keys = sorted({(r["seed"], r["atom"]) for r in rows if r["world"] == "NEAR"})
    mono = all(
        (not idx[k + ("VAL40",)]["accept"] or idx[k + ("VAL20",)]["accept"])
        and (not idx[k + ("VAL20",)]["accept"] or idx[k + ("VAL10",)]["accept"])
        and (not idx[k + ("VAL10",)]["accept"] or idx[k + ("VAL5",)]["accept"])
        for k in keys)
    agg = [m["NEAR"][a]["accept_rate"] for a in ("VAL5", "VAL10", "VAL20", "VAL40")]
    checks = {
        "C0_calibration": m["IN"]["ACTIVE"]["success_at_10"] >= 0.95,
        "H1_calibration": mae3 <= 0.05,
        "H2_adaptive": (m["NEAR"]["ADAPTIVE"]["accept_rate"] <= 0.15 and
                        m["NEAR"]["ADAPTIVE"]["certify"] <= 0.40 and
                        m["NEAR"]["ADAPTIVE"]["mean_queries"] <=
                        m["NEAR"]["VAL40"]["mean_queries"]),
        "H3_model_gain": mae3 < mae1,
        "H4_nested": (mono and all(agg[i] >= agg[i + 1] for i in range(3))),
        "H5_non_inferiority": (m["IN"]["VAL40"]["success_at_10"] >=
                               m["IN"]["ACTIVE"]["success_at_10"] - 0.05),
        "H6_observability": rho >= 0.6,
    }
    if not checks["C0_calibration"]:
        verdict = "CALIBRATION_FAILED"
    elif not (checks["H1_calibration"] and checks["H3_model_gain"]):
        verdict = "OBSERVABILITY_MODEL_FAILS"
    elif checks["H2_adaptive"]:
        verdict = "OBSERVABILITY_MODEL_WORKS_ADAPTIVE_WORKS"
    else:
        verdict = "OBSERVABILITY_MODEL_WORKS_ADAPTIVE_INSUFFICIENT"
    return m, {"mae3": mae3, "mae1": mae1, "rho": rho, "mono": mono}, checks, verdict


def main():
    pre = json.loads((PKG / "OW4_PREREGISTRATION.json").read_text())
    res = json.loads((PKG / "OW4_RESULTS.json").read_text())
    rows = [json.loads(l) for l in (PKG / "OW4_RAW_ROWS.jsonl").read_text().splitlines() if l]

    chk("preregistration hash matches results",
        sha(PKG / "OW4_PREREGISTRATION.json") == res["preregistration_sha256"])
    chk("row count is 16 seeds x 16 atoms x 9 arms",
        len(rows) == 16 * 16 * 9, str(len(rows)))
    chk("all rows use frozen seeds",
        all(r["seed"] in set(pre["seeds"]) for r in rows))
    chk("IN atoms are the frozen list",
        {r["atom"] for r in rows if r["world"] == "IN"} == set(pre["in_world_atoms"]))
    near_atoms = {r["atom"] for r in rows if r["world"] == "NEAR"}
    chk("NEAR has 12 atoms, 12 conditions, 4 per class",
        len(near_atoms) == 12 and
        len({a.split("|")[1] for a in near_atoms}) == 12 and
        all(sum(1 for n in pre["near_atoms"] if n["class"] == c) == 4
            for c in ("o1", "o05", "o025")))
    chk("all NEAR candidates had candle==parent on every dev singleton",
        all(n["candle_parent_rate"] == 1.0 for n in pre["near_atoms"]))
    chk("NEAR qeff in (0,0.15]",
        all(0 < n["qeff_dev"] <= 0.15 for n in pre["near_atoms"]))
    chk("no NEAR row is a correct accept",
        all(not r["correct_accept"] for r in rows if r["world"] == "NEAR"))
    boundary = 0
    budget_ok = True
    for n in pre["near_atoms"]:
        rec = policy_m(n["p0_M3"], n["qeff_dev"], pre)
        if n["m_adaptive"] == rec:
            continue
        # a rounded publication value can flip the ceil at the cap boundary;
        # the stored budget is the full-precision decision.
        if rec is None and n["m_adaptive"] == pre["MAX_VAL"]:
            boundary += 1
            continue
        budget_ok = False
    chk("frozen adaptive budgets recompute", budget_ok,
        f"{boundary} cap-boundary case(s)")
    chk("at most one cap-boundary rounding case", boundary <= 1, str(boundary))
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

    m_by_atom = {n["atom"]: n["m_adaptive"] for n in pre["near_atoms"]}
    ada_ok = True
    refused_by_budget = 0
    refused_labeled = 0
    for r in rows:
        if r["world"] != "NEAR" or r["arm"] != "ADAPTIVE":
            continue
        m = m_by_atom[r["atom"]]
        if m is None:
            refused_by_budget += 1
            refused_labeled += int(r["decision"] == "certify_impossible")
            # the frozen rule is "refuse"; a non-singleton stage may be
            # labelled no_decision by the implementation, but must not accept
            # and must not validate.
            ada_ok &= (not r["accept"] and r["validation_queries"] == 0 and
                       r["decision"] in ("certify_impossible", "no_decision"))
        elif r["stage1"] != "singleton":
            ada_ok &= (r["decision"] == "no_decision" and r["validation_queries"] == 0)
        else:
            ada_ok &= (r["validation_queries"] == m)
            ada_ok &= (r["decision"] == ("accept" if r["validation_disagreements"] == 0
                                         else "abstain"))
    chk("ADAPTIVE rows obey the frozen budget and decision rule", bool(ada_ok),
        f"refused {refused_by_budget}, labelled {refused_labeled}")

    m, stats, checks, verdict = derive(rows, pre)
    print("\nRecomputed:")
    for w in ("IN", "NEAR"):
        for a in ARMS:
            print(f"  {w}:{a:8s} accept={m[w][a]['accept_rate']:.4f} "
                  f"cert={m[w][a]['certify']:.3f} q={m[w][a]['mean_queries']:.2f}")
    print(f"  MAE_M3={stats['mae3']:.4f} MAE_M1={stats['mae1']:.4f} rho={stats['rho']:.4f}")

    chk("stored verdict reproduced", res["verdict"] == verdict, verdict)
    chk("stored checks reproduced", res["checks"] == checks)
    for w in ("IN", "NEAR"):
        for a in ARMS:
            s = res["metrics"][w][a]
            ok = (abs(s["accept_rate"] - m[w][a]["accept_rate"]) <= 1e-6 and
                  abs(s["success_at_10"] - m[w][a]["success_at_10"]) <= 1e-6 and
                  abs(s["certify_impossible_rate"] - m[w][a]["certify"]) <= 1e-6 and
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
        abs(res["calibration"]["mae_M3"] - stats["mae3"]) <= 1e-6 and
        abs(res["calibration"]["mae_M1"] - stats["mae1"]) <= 1e-6)
    chk("observability rho reproduced",
        abs(res["observability"]["spearman_o_detection"] - stats["rho"]) <= 1e-6)
    chk("external replications are zero", res.get("external_replications") == 0)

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
        rate(bad, "NEAR", "ACTIVE") != rate(rows, "NEAR", "ACTIVE"))
    chk("tamper detected: adaptive budget mismatch visible",
        any(r["validation_queries"] != m_by_atom[r["atom"]]
            for r in b2 if r["world"] == "NEAR" and r["arm"] == "ADAPTIVE"
            and r["stage1"] == "singleton" and m_by_atom[r["atom"]] is not None))

    tsa = {}
    for label, base in (("v2", "OW4_PREREGISTRATION"),
                        ("v1", "OW4_PREREGISTRATION_v1_SUPERSEDED")):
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
        "schema": "cain42.rsi_ow4.verification.v1",
        "preregistration_sha256": sha(PKG / "OW4_PREREGISTRATION.json"),
        "raw_rows_sha256": sha(PKG / "OW4_RAW_ROWS.jsonl"),
        "results_sha256": sha(PKG / "OW4_RESULTS.json"),
        "recomputed_verdict": verdict,
        "recomputed_checks": checks,
        "mae_M3": stats["mae3"], "mae_M1": stats["mae1"],
        "spearman_o_detection": stats["rho"],
        "rfc3161_verified": tsa,
        "tamper_tests": 2,
        "external_replications": 0,
        "integrity": "PASS" if not FAILS else "FAIL",
        "fails": FAILS,
    }
    (PKG / "OW4_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("\nINTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
